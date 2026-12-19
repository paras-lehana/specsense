"""Build SpecSense v2 data from Invent batches (+ second-opinion labels) and the v1 data.

  python -m specsense.invent.build_v2 parse INVENT.jsonl [...] --out runs/v2/invent_parsed.jsonl
      parse Invent rows: query, label (Invent's), _meta; drop unusable rows; report stats
  python -m specsense.invent.build_v2 agree PARSED.jsonl LABELS.jsonl --out runs/v2/invent_agreed.jsonl
      compare Invent's label with the second-opinion label per row; pick the final label; report agreement
  python -m specsense.invent.build_v2 assemble --invented runs/v2/invent_agreed.jsonl --out data/v2
      split held-out broad test (unseen products + random rows), add v1 data, write train/test files

Grounding (grounded2) extends v1's check with abbreviations sellers and buyers use (ss = stainless steel, ms = mild
steel, gi = galvanised iron, ci = cast iron, Hinglish colour words) and skips the word check for Devanagari queries.
"""
from __future__ import annotations

import argparse
import collections
import json
import random
import re
from pathlib import Path

from specsense.schema import build_prompt, dumps, grounded, norm_key, norm_text, parse_output, repair, validate

ABBR = {"stainless steel": ["ss"], "mild steel": ["ms"], "galvanised": ["gi"], "galvanized": ["gi"],
        "cast iron": ["ci"], "three phase": ["3 phase", "3ph", "3 fase", "3 phse", "3phase"], "single phase": ["1 phase", "1ph"],
        "red": ["laal", "lal"], "green": ["hara", "hari"], "white": ["safed", "safaid"], "black": ["kala", "kaala", "kali"],
        "yellow": ["peela", "pila"], "blue": ["neela", "nila"], "brass": ["peetal", "pital"], "copper": ["tamba", "cu"],
        "aluminium": ["al", "alu"], "polyvinyl chloride": ["pvc"], "high density polyethylene": ["hdpe"],
        "tubeless": ["tl"], "automatic": ["auto"], "inch": ["\"", "''"], "pieces": ["pcs"], "hexagonal": ["hex"]}
_DEVA = re.compile(r"[ऀ-ॿ]")
_NUM = re.compile(r"\d+(?:\.\d+)?")


def grounded2(value: str, query: str) -> bool:
    if grounded(value, query):
        return True
    q = " " + norm_text(query) + " "
    v = norm_text(value)
    nums = _NUM.findall(v)
    if nums and not all(n in set(_NUM.findall(q)) or n.rstrip("0").rstrip(".") in q for n in nums):
        return False
    if _DEVA.search(query):
        return True  # Devanagari query, English value: only the numbers can be checked
    q = " " + re.sub(r"[^a-z0-9.\u0900-\u097f\"']+", " ", str(query).lower()) + " "  # raw tokens: norm_text glues "pn16 ci"
    for full, shorts in ABBR.items():
        if full in v and any(f" {s} " in q or f" {s}" in q for s in shorts):
            return True
    return False


def _first(r: dict, *names):
    for n in names:
        if r.get(n) not in (None, ""):
            return r[n]
    return ""


PSEUDO_KEYS = {"authenticity", "genuineness", "originality", "condition of purchase", "price", "price range", "budget"}
CUE_VALUES = {"original", "genuine", "only", "authentic", "100 original", "original only", "sasta", "cheap", "best"}


def clean_query(q: str) -> str:
    q = str(q).strip()
    q = re.sub(r"^(prompt|query|search query|buyer query)\s*[:=-]\s*", "", q, flags=re.I)
    q = q.strip().strip('"').strip("'").strip()
    return re.sub(r"\s+", " ", q)


def clean_label(obj: dict | None, query: str, stats: collections.Counter, tag: str) -> dict | None:
    if not isinstance(obj, dict):
        stats[f"{tag}_unparseable"] += 1
        return None
    obj = dict(obj)
    obj.pop("_meta", None)
    if not str(obj.get("product", "")).strip():
        stats[f"{tag}_no_product"] += 1
        return None
    fixed = repair(obj)
    keep = []
    for s in fixed["specs"]:
        if s["key"] in PSEUDO_KEYS or norm_text(s["value"]) in CUE_VALUES or "price" in s["key"] or "budget" in s["key"]:
            stats[f"{tag}_spec_pseudo"] += 1  # cue words make a spec must; they are not specs themselves
            continue
        if grounded2(s["value"], query):
            keep.append(s)
        else:
            stats[f"{tag}_spec_ungrounded"] += 1
    fixed["specs"] = [dict(s, rank=i) for i, s in enumerate(keep, 1)]
    if validate(fixed):
        stats[f"{tag}_invalid"] += 1
        return None
    return fixed


HINGLISH = {"chahiye", "chahie", "wala", "wali", "wale", "ka", "ki", "ke", "hai", "dena", "sasta", "achha", "accha", "kitna",
            "kya", "mein", "me", "ke liye", "liye", "bhai", "rate", "batao", "milega", "chaiye", "chiye", "wla"}


OFF_TOPIC = re.compile(r"\b(guidelines?|support groups?|referral forms?|resources for|therapy|counsel+ing|syllabus|course|"
                       r"jobs?|salary|license key|pdf|how to|what is|meaning|recipe|tutorial|near me jobs)\b", re.I)
FILLER = {"approx", "need", "needed", "looking", "for", "supplier", "suppliers", "of", "sasta", "chahiye", "original",
          "only", "genuine", "wholesale", "mein", "wala", "wali", "in", "with", "price", "rate", "the", "a", "pcs", "buy",
          "best", "milega", "bhi", "chalega", "required", "want", "list", "kitne", "ka"}


def core_tokens(q: str) -> frozenset:
    return frozenset(t for t in re.findall(r"[a-z0-9.]+", q.lower()) if t not in FILLER)


def guess_lang(q: str) -> str:
    if _DEVA.search(q):
        return "hi"
    words = set(re.findall(r"[a-z]+", q.lower()))
    return "hinglish" if len(words & (HINGLISH - {"rate"})) else "en"


def guess_industry(q: str, industries: list[str]) -> str:
    """Industry whose product list best matches the query (longest product phrase whose words all appear)."""
    from specsense.invent.spec import INDUSTRIES, UNIVERSE, UNIVERSE2
    if len(industries) == 1:  # a one-industry batch (the v3 universe batches)
        return industries[0]
    words = set(re.findall(r"[a-z0-9]+", q.lower()))
    words |= {w[:-1] for w in words if w.endswith("s")}
    best, best_score = "", 0
    for ind in industries:
        for prod in (INDUSTRIES.get(ind) or {**UNIVERSE, **UNIVERSE2}[ind][0]).split(","):
            pw = re.findall(r"[a-z0-9]+", prod.lower())
            if pw and all(w in words for w in pw) and len(pw) > best_score:
                best, best_score = ind, len(pw)
    return best


def cmd_parse(a):
    from specsense.invent.run_invent import BATCHES
    stats, out, seen, cores = collections.Counter(), [], set(), {}
    for path in a.exclude or []:
        for line in open(path, encoding="utf-8"):
            if line.strip():
                seen.add(clean_query(json.loads(line).get("query", "")).lower())
    stats["excluded_queries"] = len(seen)
    for path in a.files:
        batch = Path(path).stem
        inds = BATCHES.get(batch, {}).get("industries", [])
        for line in open(path, encoding="utf-8"):
            if not line.strip():
                continue
            r = json.loads(line)
            stats["rows"] += 1
            q = clean_query(_first(r, "enhanced_prompt", "prompt", "original_prompt", "query"))
            comp = _first(r, "enhanced_completion", "completion", "original_completion")
            long_ok = batch in (a.long_batches or [])  # batches asked for long RFQ-style queries
            if not q or len(q) > (320 if long_ok else 200) or len(q.split()) > (45 if long_ok else 30) or "\n" in q:
                stats["drop_query_shape"] += 1
                continue
            if q.lower() in seen:
                stats["drop_duplicate"] += 1
                continue
            seen.add(q.lower())
            if OFF_TOPIC.search(q):
                stats["drop_off_topic"] += 1
                continue
            ct = core_tokens(q)  # near-duplicates: same words up to filler, or >= 75% token overlap with a kept row
            if ct and any(len(ct & c) / len(ct | c) >= a.near_dup for t in ct for c in cores.get(t, [])):
                stats["drop_near_duplicate"] += 1
                continue
            for t in ct:
                cores.setdefault(t, []).append(ct)
            obj = parse_output(comp)
            meta = (obj or {}).get("_meta") or {}
            lab = clean_label(obj, q, stats, "invent")
            out.append({"id": f"inv-{batch}-{len(out):05d}", "query": q, "invent_label": lab, "batch": batch,
                        "industry": meta.get("industry") or guess_industry(q, inds), "style": meta.get("style", ""),
                        "difficulty": meta.get("difficulty", ""), "lang": meta.get("lang") or guess_lang(q)})
    with open(a.out, "w", encoding="utf-8") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    if a.csv:  # labelling input for Adapt + Blueprint (run.py upload-label)
        import csv
        with open(a.csv, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["id", "prompt", "query", "source"])
            for r in out:
                if not a.csv_batches or r["batch"] in a.csv_batches:
                    w.writerow([r["id"], build_prompt(r["query"]), r["query"], "invented"])
    stats["kept"] = len(out)
    stats["industry_guessed"] = sum(bool(r["industry"]) for r in out)
    stats["lang"] = dict(collections.Counter(r["lang"] for r in out))
    stats["with_valid_invent_label"] = sum(r["invent_label"] is not None for r in out)
    print(json.dumps(dict(stats), indent=1))


def agreement(a: dict, b: dict) -> dict:
    """Field-level agreement between two labels of one query."""
    va = {re.sub(r"\s+", "", norm_text(s["value"])): s for s in a["specs"]}
    vb = {re.sub(r"\s+", "", norm_text(s["value"])): s for s in b["specs"]}
    both = set(va) & set(vb)
    union = set(va) | set(vb)
    return {"product": norm_text(a["product"]) == norm_text(b["product"]),
            "leaf": norm_text(a["category"].split(">")[-1]).rstrip("s") == norm_text(b["category"].split(">")[-1]).rstrip("s"),
            "values_jaccard": len(both) / len(union) if union else 1.0,
            "keys": sum(norm_key(va[v]["key"]) == norm_key(vb[v]["key"]) for v in both) / len(both) if both else 1.0,
            "tiers": sum(va[v]["match"] == vb[v]["match"] for v in both) / len(both) if both else 1.0}


def cmd_agree(a):
    second = {}
    for p in a.labels:
        for line in open(p, encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                second[r["id"]] = r
    stats = collections.Counter()
    agg = collections.defaultdict(float)
    out = []
    for line in open(a.parsed, encoding="utf-8"):
        r = json.loads(line)
        s = second.get(r["id"])
        lab2 = clean_label(parse_output(s.get("output")) if s else None, r["query"], stats, "second")
        lab1 = r["invent_label"]
        if lab1 and lab2:
            ag = agreement(lab1, lab2)
            for k, v in ag.items():
                agg[k] += float(v)
            stats["both"] += 1
            r["agreement"] = ag
            r["confidence"] = round((ag["product"] + ag["leaf"] + ag["values_jaccard"] + ag["keys"] + ag["tiers"]) / 5, 3)
        r["second_label"] = lab2
        # final label: the policy-calibrated second opinion when present, else Invent's own label
        r["label"] = lab2 or lab1
        r["label_source"] = "second" if lab2 else ("invent" if lab1 else "")
        if r["label"]:
            out.append(r)
        else:
            stats["no_label"] += 1
    with open(a.out, "w", encoding="utf-8") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    n = stats["both"] or 1
    print(json.dumps({"rows": len(out), **dict(stats), **{f"agree_{k}": round(100 * v / n, 1) for k, v in agg.items()}}, indent=1))


def to_row(rid, query, label, source, meta):
    return {"id": rid, "query": query, "prompt": build_prompt(query), "completion": dumps(label), "source": source, **meta}


def cmd_assemble(a):
    rng = random.Random(17)
    inv = [json.loads(l) for l in open(a.invented, encoding="utf-8") if l.strip()]
    inv = [r for r in inv if r.get("confidence", 1.0) >= a.min_conf]
    for r in inv:  # rows from adapt-rows carry the label as a JSON string in "completion"
        r.setdefault("label", json.loads(r["completion"]) if r.get("completion") else None)
    inv = [r for r in inv if r["label"]]
    if a.vote_category:  # one category per product: the labeller names the same product's category several ways
        votes = collections.defaultdict(collections.Counter)
        for r in inv:
            votes[norm_text(r["label"]["product"])][r["label"].get("category", "")] += 1
        changed = 0
        for r in inv:
            c = votes[norm_text(r["label"]["product"])]
            best, n_best = c.most_common(1)[0]
            if n_best >= 2 and r["label"].get("category") != best:
                r["label"] = dict(r["label"], category=best)
                changed += 1
        print(f"category vote: {changed} rows changed to their product's majority category")
    # held-out products: every row of ~10% of products (normalised product name) goes to the unseen test
    prods = sorted({norm_text(r["label"]["product"]) for r in inv})
    rng.shuffle(prods)
    unseen = set(prods[: max(1, int(len(prods) * a.unseen_share))])
    train, test = [], []
    for r in inv:
        meta = {k: r.get(k, "") for k in ("industry", "style", "difficulty", "lang", "batch", "tags")}
        p = norm_text(r["label"]["product"])
        if p in unseen:
            test.append(to_row(r["id"], r["query"], r["label"], "invent", dict(meta, seen="unseen")))
        elif rng.random() < a.seen_test_share:
            test.append(to_row(r["id"], r["query"], r["label"], "invent", dict(meta, seen="seen")))
        else:
            train.append(to_row(r["id"], r["query"], r["label"], "invent", meta))
    # v1 data: real rows as they are, synthetic down-sampled per product type
    v1 = [json.loads(l) for l in open(a.v1_train, encoding="utf-8") if l.strip()]
    syn = [r for r in v1 if r.get("source") == "synthetic-rules"]
    real = [r for r in v1 if r.get("source") != "synthetic-rules"]
    rng.shuffle(syn)
    syn = syn[: a.synthetic_keep]
    test_q = {norm_text(r["query"]) for r in test}
    for path in a.exclude or []:  # other test sets (hard, real): never train on their queries
        test_q |= {norm_text(json.loads(l)["query"]) for l in open(path, encoding="utf-8") if l.strip()}
    n_inv = len(train)
    train = [r for r in train if norm_text(r["query"]) not in test_q]
    v1_rows = [dict(r, industry=r.get("industry", "v1")) for r in real + syn if norm_text(r["query"]) not in test_q]
    extra = []
    for path in a.extra or []:  # e.g. spec-master title rows (run E)
        extra += [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    extra = [r for r in extra if norm_text(r["query"]) not in test_q]
    all_train = train + v1_rows + extra
    rng.shuffle(all_train)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in (("train.jsonl", all_train), ("test_broad.jsonl", test)):
        with open(out / name, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    rep = {"train": len(all_train), "train_invented": len(train), "invented_dropped_as_test_overlap": n_inv - len(train),
           "train_extra": len(extra), "train_v1_real": len(real), "train_v1_synthetic": len(syn),
           "test_broad": len(test), "test_unseen": sum(r["seen"] == "unseen" for r in test),
           "unseen_products": len(unseen), "products": len(prods), "min_conf": a.min_conf}
    (out / "build_report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))


def cmd_adapt_rows(a):
    """Adaptive-Data-labelled rows (id, query, enhanced_completion) -> cleaned training rows; metadata joined by id."""
    meta = {}
    if a.meta:
        for line in open(a.meta, encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                meta[r["id"]] = r
    stats, out = collections.Counter(), []
    for line in open(a.labelled, encoding="utf-8"):
        if not line.strip():
            continue
        r = json.loads(line)
        stats["rows"] += 1
        q = clean_query(r.get("query") or r.get("original_context") or "")
        lab = clean_label(parse_output(r.get("enhanced_completion")), q, stats, "adapt")
        if not lab:
            continue
        m = {k: v for k, v in meta.get(r.get("id"), {}).items() if k in ("industry", "style", "difficulty", "lang", "batch", "tags")}
        out.append(to_row(r["id"], q, lab, a.source, m))
    with open(a.out, "w", encoding="utf-8") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    stats["kept"] = len(out)
    stats["specs"] = sum(len(json.loads(r["completion"])["specs"]) for r in out)
    print(json.dumps(dict(stats), indent=1))


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("parse")
    p.add_argument("files", nargs="+")
    p.add_argument("--out", required=True)
    p.add_argument("--csv", default="", help="also write the labelling CSV (id, prompt, query, source)")
    p.add_argument("--exclude", nargs="*", help="jsonl files whose queries must not appear (test sets)")
    p.add_argument("--near-dup", type=float, default=0.75, help="token-overlap threshold for near-duplicate queries")
    p.add_argument("--long-batches", nargs="*", help="batches allowed up to 45 words / 320 chars (default 30 / 200)")
    p.add_argument("--csv-batches", nargs="*", help="write only these batches to --csv (rows already labelled stay out)")
    p.set_defaults(f=cmd_parse)
    p = sp.add_parser("agree")
    p.add_argument("parsed")
    p.add_argument("labels", nargs="+")
    p.add_argument("--out", required=True)
    p.set_defaults(f=cmd_agree)
    p = sp.add_parser("adapt-rows")
    p.add_argument("labelled")
    p.add_argument("--out", required=True)
    p.add_argument("--source", required=True)
    p.add_argument("--meta", default="")
    p.set_defaults(f=cmd_adapt_rows)
    p = sp.add_parser("assemble")
    p.add_argument("--invented", required=True)
    p.add_argument("--v1-train", default="data/final_all/train.jsonl")
    p.add_argument("--out", required=True)
    p.add_argument("--min-conf", type=float, default=0.0)
    p.add_argument("--unseen-share", type=float, default=0.08)
    p.add_argument("--seen-test-share", type=float, default=0.05)
    p.add_argument("--synthetic-keep", type=int, default=1500)
    p.add_argument("--exclude", nargs="*", help="test files whose queries must not be trained on")
    p.add_argument("--extra", nargs="*", help="extra training rows (prompt/completion jsonl), e.g. spec-master titles")
    p.add_argument("--vote-category", action="store_true", help="majority category per product (train and broad test)")
    p.set_defaults(f=cmd_assemble)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
