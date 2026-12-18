"""Score SpecSense outputs against gold.

usage: python -m specsense.eval.score GOLD.jsonl PRED.jsonl [--name base-qwen3.5-4b] [--out results/scores.jsonl] [--subset]
  GOLD rows: {"id", "query", "completion"}   PRED rows: {"id", "output"}

Metrics (all in %):
  parse            output contains a JSON object we can read (code fences tolerated)
  strict_json      output is exactly one JSON object, nothing around it
  schema_valid     object follows the SpecSense contract (fields, rank 1..n, tier order)
  product_acc      product matches gold (normalised; lenient = gold head noun appears)
  category_leaf    leaf category matches gold
  value_p/r/f1     spec values found vs gold (unit and case normalised)
  key_exact        of matched values, key equals the gold canonical key
  key_synonym      ... or is one of the gold also_called names (right meaning, other name)
  syn_precision    of the predicted also_called names on matched specs, share that are the gold key or a gold synonym
  syn_recall       of the gold also_called names on matched specs, share that the prediction lists (key or also_called)
  tier_acc         of matched values, must/near/prefer equals gold
  top1_acc         the first-ranked spec is the gold rank-1 spec (queries with >= 1 gold spec)
  pair_order       of matched spec pairs with different gold ranks, the order agrees with gold
  must_f1          F1 of the set of deal-breaker (must) values
  ungrounded       predicted values whose numbers/words are not in the query (hallucination proxy)
  key_consistency  for each gold spec name seen >= 3 times, the share of matched predictions that use the model's
                   single most common name for it (100 = one name per attribute; low = many names for one attribute)
  names_per_key    average number of distinct predicted names per gold spec name (1.0 = perfectly consistent)
"""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from specsense.schema import grounded, norm_key, norm_text, parse_output, validate


def load(path: str) -> dict[str, dict]:
    with open(path, encoding="utf-8") as f:
        return {r["id"]: r for r in (json.loads(l) for l in f if l.strip())}


_UNITS = {"in": ("inches", "inch", "in"), "ft": ("feet", "foot", "ft"), "l": ("litres", "litre", "liters", "liter", "ltrs", "ltr", "lt", "l"),
          "m": ("meters", "meter", "metres", "metre", "mtrs", "mtr", "m"), "kg": ("kgs", "kg", "kilogram", "kilograms"),
          "g": ("grams", "gram", "gms", "gm", "g"), "ton": ("tonnes", "tonne", "tons", "ton"), "a": ("amperes", "ampere", "amps", "amp", "a"),
          "pc": ("pieces", "piece", "pcs", "pc", "nos", "no")}
_UNIT_RE = re.compile(r"(\d)(" + "|".join(sorted({u for us in _UNITS.values() for u in us}, key=len, reverse=True)) + r")\b")
_UNIT_OF = {u: k for k, us in _UNITS.items() for u in us}


def vnorm(v) -> str:
    """Value as compared by the scorer: case, spacing, and unit spelling ("15 ltr" = "15 Litre", "9 x 4 inches" = "9x4 in")."""
    t = norm_text(v)
    for a, b in (("three phase", "3phase"), ("single phase", "1phase"), ("3 phase", "3phase"), ("1 phase", "1phase"),
                 ("horsepower", "hp"), ("kilowatt", "kw"), ("volt", "v"), ("watts", "w"), ("watt", "w")):
        t = t.replace(a, b)
    t = _UNIT_RE.sub(lambda m: m.group(1) + _UNIT_OF[m.group(2)], t)
    return t.replace(" ", "")


def leaf(cat: str) -> str:
    return norm_text(str(cat).split(">")[-1]).rstrip("s")


def score(gold: dict, pred: dict) -> dict:
    n = len(gold)
    names = defaultdict(Counter)  # gold key -> predicted key names used for it
    c = dict.fromkeys(["parse", "strict", "valid", "prod", "prod_len", "cat", "top1", "top1_n", "pairs", "pairs_ok",
                       "vm", "vp", "vg", "key_e", "key_s", "tier", "mm", "mp", "mg", "ungr",
                                 "syn_p", "syn_pn", "syn_r", "syn_rn"], 0)
    for gid, g in gold.items():
        go = json.loads(g["completion"])
        out = (pred.get(gid) or {}).get("output", "")
        po = parse_output(out)
        gspecs = go["specs"]
        c["vg"] += len(gspecs)
        c["mg"] += sum(s["match"] == "must" for s in gspecs)
        if gspecs:
            c["top1_n"] += 1
        if po is None:
            continue
        c["parse"] += 1
        c["strict"] += out.strip().startswith("{") and out.strip().endswith("}")
        c["valid"] += not validate(po)
        gp, pp = norm_text(go["product"]), norm_text(po.get("product", ""))
        c["prod"] += gp == pp
        c["prod_len"] += bool(pp) and bool(gp.split()) and (gp.split()[-1][:5] in pp or pp in gp)
        c["cat"] += leaf(go["category"]) == leaf(po.get("category", ""))
        pspecs = [s for s in po.get("specs") or [] if isinstance(s, dict)]
        c["vp"] += len(pspecs)
        c["mp"] += sum(s.get("match") == "must" for s in pspecs)
        c["ungr"] += sum(not grounded(str(s.get("value", "")), g["query"]) for s in pspecs)
        # match by normalised value (first unused)
        used, pairs = set(), []
        for gi, gs in enumerate(gspecs):
            for pi, ps in enumerate(pspecs):
                if pi not in used and vnorm(ps.get("value")) == vnorm(gs["value"]):
                    used.add(pi)
                    pairs.append((gi, pi, gs, ps))
                    break
        c["vm"] += len(pairs)
        for gi, pi, gs, ps in pairs:
            pk = norm_key(ps.get("key"))
            names[norm_key(gs["key"])][pk] += 1
            ke = pk == norm_key(gs["key"])
            c["key_e"] += ke
            c["key_s"] += ke or pk in {norm_key(x) for x in gs.get("also_called", [])}
            c["tier"] += ps.get("match") == gs["match"]
            gnames = {norm_key(x) for x in gs.get("also_called", []) or []} - {""}
            pnames = {norm_key(x) for x in ps.get("also_called", []) or [] if isinstance(x, str)} - {"", pk}
            if gnames:  # key-priority quality: does the synonym list name the attribute the way the gold does?
                c["syn_pn"] += len(pnames)
                c["syn_p"] += len(pnames & (gnames | {norm_key(gs["key"])}))
                c["syn_rn"] += len(gnames)
                c["syn_r"] += len(gnames & (pnames | {pk}))
            c["mm"] += ps.get("match") == "must" and gs["match"] == "must"
        if gspecs and pspecs:
            c["top1"] += vnorm(pspecs[0].get("value")) == vnorm(gspecs[0]["value"])
        for i in range(len(pairs)):
            for j in range(i + 1, len(pairs)):
                gi1, pi1, gs1, _ = pairs[i]
                gi2, pi2, gs2, _ = pairs[j]
                if gs1["match"] == gs2["match"]:
                    continue  # only judge order across tiers (within a tier the order is a soft preference)
                c["pairs"] += 1
                c["pairs_ok"] += (gi1 < gi2) == (pi1 < pi2)

    def pct(a, b):
        return round(100 * a / b, 1) if b else None

    big = {k: v for k, v in names.items() if sum(v.values()) >= 3}
    kc_num = sum(v.most_common(1)[0][1] for v in big.values())
    kc_den = sum(sum(v.values()) for v in big.values())
    npk = round(sum(len(v) for v in big.values()) / len(big), 2) if big else None
    p, r = pct(c["vm"], c["vp"]), pct(c["vm"], c["vg"])
    mp_, mr_ = pct(c["mm"], c["mp"]), pct(c["mm"], c["mg"])
    f1 = lambda x, y: round(2 * x * y / (x + y), 1) if x and y else 0.0  # noqa: E731
    return {"n": n, "parse": pct(c["parse"], n), "strict_json": pct(c["strict"], n), "schema_valid": pct(c["valid"], n),
            "product_acc": pct(c["prod"], n), "product_lenient": pct(c["prod_len"], n), "category_leaf": pct(c["cat"], n),
            "value_p": p, "value_r": r, "value_f1": f1(p or 0, r or 0), "key_exact": pct(c["key_e"], c["vm"]),
            "key_synonym": pct(c["key_s"], c["vm"]), "tier_acc": pct(c["tier"], c["vm"]), "top1_acc": pct(c["top1"], c["top1_n"]),
            "pair_order": pct(c["pairs_ok"], c["pairs"]), "must_f1": f1(mp_ or 0, mr_ or 0),
            "ungrounded": pct(c["ungr"], c["vp"]), "syn_precision": pct(c["syn_p"], c["syn_pn"]),
            "syn_recall": pct(c["syn_r"], c["syn_rn"]), "key_consistency": pct(kc_num, kc_den), "names_per_key": npk}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("gold")
    ap.add_argument("pred")
    ap.add_argument("--name", default="")
    ap.add_argument("--out", default="")
    ap.add_argument("--subset", action="store_true", help="score only the gold rows that have a prediction (sampled runs)")
    a = ap.parse_args()
    gold, pred = load(a.gold), load(a.pred)
    if a.subset:
        gold = {k: v for k, v in gold.items() if k in pred}
    res = {"name": a.name or Path(a.pred).stem, "gold": a.gold, **score(gold, pred)}
    print(json.dumps(res, indent=1))
    if a.out:
        with open(a.out, "a", encoding="utf-8") as f:
            f.write(json.dumps(res) + "\n")


if __name__ == "__main__":
    main()
