"""Build the SpecSense synthetic gold set from taxonomy.py.

Every row is a realistic buyer query (English, Hinglish, typos, units written many ways, order and
qty / city noise) with an exact gold answer computed by the SpecSense rules, so the labels are
consistent by construction. Train / val share phrasing templates; test uses held-out templates.

usage: python -m specsense.data.build_synthetic --out data/synthetic --train 3600 --val 300 --test 400
"""
from __future__ import annotations

import argparse
import json
import random
import re
from pathlib import Path

from specsense.schema import TIER_ORDER, build_prompt, dumps, validate
from specsense.data.taxonomy import CITIES, PRODUCT_TYPES, QTY, RULE_TIER

EXCLUSIVE = [{"colour", "colour temperature"}, {"speed", "number of poles"}]

TRAIN_TEMPLATES = [
    "{specs} {product}", "{specs} {product}", "{specs} {product}", "{product} {specs}", "{product} {specs}",
    "need {specs} {product}", "looking for {specs} {product}", "{specs} {product} price", "buy {specs} {product}",
    "{product} - {specs_c}", "{specs} {product} supplier", "{specs} {product} manufacturer", "{product} {specs} wholesale",
    "best {specs} {product}", "{specs} {product} for sale", "required {product} {specs}",
]
HINGLISH_TRAIN = ["{specs} wala {product} chahiye", "{product} {specs} ka rate", "mujhe {specs} {product} chahiye",
                  "{specs} {product} kitne ka hai", "{specs} ka {product}"]
TEST_TEMPLATES = ["can you get me {specs} {product}", "{product} required, {specs_c}", "pls quote {specs} {product}",
                  "want to purchase {product} with {specs_c}", "{specs} {product} urgently needed", "enquiry for {product} {specs}"]
HINGLISH_TEST = ["{specs} {product} ka best price batao", "humein {specs} {product} chahiye bulk mein"]
CITY_PHRASES = ["in {c}", "near {c}", "{c}", "dealer in {c}"]


def typo(word: str, rng: random.Random) -> str:
    if len(word) < 5:
        return word
    i = rng.randrange(1, len(word) - 2)
    return word[:i] + word[i + 1] + word[i] + word[i + 2:]


def fmt_num(v) -> str:
    return (f"{v:.2f}".rstrip("0").rstrip(".")) if isinstance(v, float) else str(v)


def sample_value(sp: dict, rng: random.Random, pt: dict, hinglish: bool) -> tuple[str, str]:
    g = sp["gen"]
    if g["kind"] == "num":
        v = rng.choice(g["values"])
        s = fmt_num(v)
        surf = rng.choice(g["surfaces"]).format(v=s)
        if sp.get("label") and rng.random() < 0.45:
            surf += " " + sp["label"]
        return surf, g["norm"].format(v=s)
    norm, forms = rng.choice(g["options"])
    if sp["key"] == "colour" and not hinglish:
        forms = [f for f in forms if f.isascii() and f in ("red", "green", "blue", "yellow", "white", "black", "pink", "orange",
                                                            "brown", "grey", "gray", "silver", "gold", "golden", "purple",
                                                            "ivory", "rgb", "multicolour", "multicolor", "multi colour")] or forms
    return rng.choice(forms), norm


def decide_tier(sp: dict, norm: str, pt: dict) -> str:
    rule = sp["rule"]
    if rule == "colour":
        if pt.get("colour_always_must"):
            return "must"
        return "prefer" if norm in pt.get("default_colours", []) else "must"
    return RULE_TIER[rule]


def make_row(pt: dict, rng: random.Random, templates: list[str], hinglish_templates: list[str], split: str) -> dict:
    n_specs = rng.choices([0, 1, 2, 3, 4], weights=[4, 22, 34, 28, 12])[0]
    pool = list(pt["specs"])
    rng.shuffle(pool)
    chosen, keys = [], set()
    for sp in pool:
        if len(chosen) >= n_specs:
            break
        if any(sp["key"] in g and keys & (g - {sp["key"]}) for g in EXCLUSIVE):
            continue
        chosen.append(sp)
        keys.add(sp["key"])
    # smartphones / laptops: keep RAM below storage so the numbers stay realistic
    hinglish = rng.random() < 0.16
    items = []
    for sp in chosen:
        surf, norm = sample_value(sp, rng, pt, hinglish)
        items.append({"sp": sp, "surf": surf, "norm": norm, "tier": decide_tier(sp, norm, pt)})
    # cue words override the default tier
    for it in items:
        r = rng.random()
        rule = it["sp"]["rule"]
        if rule.startswith("brand") and r < 0.18:
            it["surf"] = rng.choice(["only {x}", "{x} only", "original {x}", "genuine {x}"]).format(x=it["surf"])
            it["tier"] = "must"
        elif rule in ("cap_i", "cap_c", "grade") and it["sp"]["gen"]["kind"] == "num" and r < 0.14:
            it["surf"] = rng.choice(["approx {x}", "around {x}", "{x} or above", "minimum {x}", "min {x}"]).format(x=it["surf"])
            it["tier"] = "near"
        elif rule == "cap_c" and r < 0.22:
            it["surf"] = rng.choice(["exactly {x}", "{x} only"]).format(x=it["surf"])
            it["tier"] = "must"
    rng.shuffle(items)
    # brand-led queries put the brand first, as buyers often do
    items.sort(key=lambda it: 0 if it["sp"]["key"] == "brand" and rng.random() < 0.6 else 1)
    product_surface = rng.choice(pt["names"])
    if rng.random() < 0.07:
        product_surface = " ".join(typo(w, rng) for w in product_surface.split())
    tpl = rng.choice(hinglish_templates if hinglish else templates)
    specs_s = " ".join(it["surf"] for it in items)
    specs_c = ", ".join(it["surf"] for it in items)
    if not items:  # product-only query
        tpl = rng.choice(["{product}", "{product} price", "need {product}", "{product} chahiye" if hinglish else "{product} dealer"])
    q = tpl.format(specs=specs_s, specs_c=specs_c, product=product_surface)
    out = {"product": pt["product"], "category": pt["category"]}
    qty = city = None
    if rng.random() < 0.12:
        n = rng.choice([2, 5, 10, 20, 25, 50, 100, 200, 500])
        qs, qn = rng.choice(QTY)
        qty = qn.format(n=n)
        q = (qs.format(n=n) + " " + q) if rng.random() < 0.5 else (q + " " + qs.format(n=n))
    if rng.random() < 0.12:
        city = rng.choice(CITIES)
        q = q + " " + rng.choice(CITY_PHRASES).format(c=city if rng.random() < 0.7 else city.lower())
    if rng.random() < 0.5:
        q = q.lower()
    q = re.sub(r"\s+", " ", q).strip()
    items.sort(key=lambda it: (TIER_ORDER[it["tier"]], -it["sp"]["w"]))
    out["specs"] = [{"rank": i, "key": it["sp"]["key"], "value": it["norm"], "match": it["tier"],
                     "also_called": it["sp"]["also_called"][:3]} for i, it in enumerate(items, 1)]
    if qty:
        out["qty"] = qty
    if city:
        out["city"] = city
    return {"query": q, "gold": out, "product_type": pt["id"], "split": split, "hinglish": hinglish}


def fix_phone_numbers(row: dict) -> bool:
    """Reject phone/laptop rows where RAM >= storage (unrealistic)."""
    vals = {s["key"]: s["value"] for s in row["gold"]["specs"]}
    if "ram" in vals and "internal storage" in vals:
        return int(vals["ram"].split()[0]) < int(vals["internal storage"].split()[0])
    return True


def build(n: int, split: str, seed: int, templates, hinglish_templates, seen: set) -> list[dict]:
    rng = random.Random(seed)
    rows = []
    while len(rows) < n:
        pt = rng.choice(PRODUCT_TYPES)
        r = make_row(pt, rng, templates, hinglish_templates, split)
        if r["query"] in seen or not fix_phone_numbers(r):
            continue
        assert not validate(r["gold"]), validate(r["gold"])
        seen.add(r["query"])
        rows.append(r)
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/synthetic")
    ap.add_argument("--train", type=int, default=3600)
    ap.add_argument("--val", type=int, default=300)
    ap.add_argument("--test", type=int, default=400)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    seen: set = set()
    test = build(a.test, "test", 7, TEST_TEMPLATES, HINGLISH_TEST, seen)
    train = build(a.train, "train", 1, TRAIN_TEMPLATES, HINGLISH_TRAIN, seen)
    val = build(a.val, "val", 2, TRAIN_TEMPLATES, HINGLISH_TRAIN, seen)
    for name, rows in (("train", train), ("val", val), ("test", test)):
        with open(out / f"{name}.jsonl", "w", encoding="utf-8") as f:
            for i, r in enumerate(rows):
                rec = {"id": f"syn-{name}-{i:05d}", "query": r["query"], "prompt": build_prompt(r["query"]),
                       "completion": dumps(r["gold"]), "product_type": r["product_type"], "hinglish": r["hinglish"],
                       "source": "synthetic-rules"}
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(name, len(rows))


if __name__ == "__main__":
    main()
