"""Assemble the v3 data: the universe test (products held out of training), the Amazon test, and the training set.

usage: python -m specsense.invent.build_v3 [--universe runs/v3/label/u_canon.jsonl] [--esci runs/v3/esci/canon.jsonl] \
           [--universe2 runs/v3/label/w_canon.jsonl] [--extra runs/v3/label/d_canon.jsonl] \
           --base data/v3_R_v1/train.jsonl --out data/v3_U_v1 [--per-industry 2] [--no-tests]
- every new row goes through clean_labels (the critic's error patterns, fixed by rule)
- universe test: per industry, the products with the most invented rows among those that appear at most twice in the
  base training set; ALL rows of those products leave training
- amazon test: the ESCI rows from the ESCI test split (ids esci-te-*); training uses only esci-tr-*
- training = base + the rest of universe + Amazon train, deduplicated by normalised query and with every test query
  (all earlier tests too) removed
Writes OUT/train.jsonl, data/v3/test_universe.jsonl, data/v3/test_amazon.jsonl and OUT/build_report.json.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
from pathlib import Path

from specsense.invent.clean_labels import clean
from specsense.schema import dumps

ROOT = Path(__file__).resolve().parents[2]
TESTS = ["runs/kaggle_work/test_hard.jsonl", "runs/kaggle_work/test_real.jsonl", "runs/kaggle_work/test_synthetic.jsonl",
         "runs/kaggle_work/test_broad.jsonl", "runs/kaggle_work/test_hindi.jsonl"]


def rows(p) -> list:
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def qn(q: str) -> str:
    return " ".join(re.findall(r"\w+", str(q).lower()))


def pn(p: str) -> str:
    return " ".join(str(p).lower().split()).rstrip("s")


def cleaned(rs: list, hits: collections.Counter) -> list:
    out = []
    for r in rs:
        r = dict(r)
        r["completion"] = dumps(clean(json.loads(r["completion"]), hits))
        out.append(r)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--universe", default="", help="labelled universe rows; empty = no universe rows")
    ap.add_argument("--esci", default="", help="labelled ESCI rows; empty = no Amazon rows (run T)")
    ap.add_argument("--universe2", default="", help="round-2 universe rows (8 more families); own held-out test")
    ap.add_argument("--extra", default="", help="more training rows (source 'devanagari', run X); rows about a "
                                               "held-out test product are dropped; no test of their own")
    ap.add_argument("--base", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--per-industry", type=int, default=2)
    ap.add_argument("--min-rows", type=int, default=6)
    ap.add_argument("--no-tests", action="store_true", help="do not (re)write data/v3/test_*.jsonl")
    a = ap.parse_args()
    rep, hits = collections.Counter(), collections.Counter()
    base = rows(a.base)
    base_prod = collections.Counter(pn(json.loads(r["completion"])["product"]) for r in base)
    uni = cleaned(rows(a.universe), hits) if a.universe else []
    esci = cleaned(rows(a.esci), hits) if a.esci else []
    # universe test: products (almost) never seen in training, the best-covered ones per industry
    by_ind = collections.defaultdict(collections.Counter)
    for r in uni:
        by_ind[r.get("industry") or "mixed"][pn(json.loads(r["completion"])["product"])] += 1
    held = {}
    for ind, c in sorted(by_ind.items()):
        cands = [(p, n) for p, n in c.most_common() if base_prod.get(p, 0) <= 2 and n >= a.min_rows and p]
        for p, n in cands[:a.per_industry]:
            held[p] = ind
    test_u = [r for r in uni if pn(json.loads(r["completion"])["product"]) in held]
    # round 2: the same rule on its own families; products seen in round 1 count as seen
    uni2 = cleaned(rows(a.universe2), hits) if a.universe2 else []
    seen1 = base_prod + collections.Counter(pn(json.loads(r["completion"])["product"]) for r in uni)
    by_ind2 = collections.defaultdict(collections.Counter)
    for r in uni2:
        by_ind2[r.get("industry") or "mixed"][pn(json.loads(r["completion"])["product"])] += 1
    held2 = {}
    for ind, c in sorted(by_ind2.items()):
        cands = [(p, n) for p, n in c.most_common() if seen1.get(p, 0) <= 2 and n >= a.min_rows and p]
        for p, n in cands[:a.per_industry]:
            held2[p] = ind
    test_u2 = [r for r in uni2 if pn(json.loads(r["completion"])["product"]) in held2]
    train_u2 = [r for r in uni2 if pn(json.loads(r["completion"])["product"]) not in held2]
    for r in test_u2:
        r["seen"] = "unseen"
    train_u = [r for r in uni if pn(json.loads(r["completion"])["product"]) not in held]
    test_a = [r for r in esci if r["id"].startswith("esci-te-")]
    train_a = [r for r in esci if r["id"].startswith("esci-tr-")]
    for r in test_u:
        r["seen"] = "unseen"
    # training set: base + new rows, no test query anywhere, no duplicates
    banned = {qn(r["query"]) for p in TESTS for r in rows(ROOT / p)} | {qn(r["query"]) for r in test_u + test_a + test_u2}
    seen, train = set(), []
    held_all = set(held) | set(held2)
    extra = [r for r in (cleaned(rows(a.extra), hits) if a.extra else [])
             if pn(json.loads(r["completion"])["product"]) not in held_all]
    rep["extra_held_out_dropped"] = (len(rows(a.extra)) - len(extra)) if a.extra else 0
    for src, rs in (("base", base), ("universe", train_u), ("amazon", train_a), ("universe2", train_u2),
                    ("devanagari", extra)):
        for r in rs:
            k = qn(r["query"])
            if not k or k in banned or k in seen:
                rep[f"dropped_{src}"] += 1
                continue
            seen.add(k)
            train.append(r)
            rep[f"train_{src}"] += 1
    out = ROOT / a.out
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "train.jsonl", "w", encoding="utf-8") as f:
        for r in train:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    (ROOT / "data/v3").mkdir(parents=True, exist_ok=True)
    for name, rs, src in (() if a.no_tests else (("test_universe", test_u, a.universe), ("test_amazon", test_a, a.esci),
                                                   ("test_universe2", test_u2, a.universe2))):
        if not src:  # a test is only (re)written from its own source
            continue
        with open(ROOT / f"data/v3/{name}.jsonl", "w", encoding="utf-8") as f:
            for r in rs:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    rep = dict(rep)
    rep.update({"train": len(train), "test_universe": len(test_u), "test_amazon": len(test_a), "test_universe2": len(test_u2),
                "held_out_products": len(held), "clean_hits": dict(hits)})
    report = {**rep, "held_out": held, "held_out2": held2}
    (out / "build_report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k not in ("held_out", "held_out2")}, indent=1))
    print("held out:", ", ".join(f"{p} ({i})" for p, i in {**held, **held2}.items()))


if __name__ == "__main__":
    main()
