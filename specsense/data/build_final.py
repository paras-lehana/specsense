"""Validate Adaptive-Data-labelled real queries and build the final SpecSense training set.

For every labelled row:
  1. parse the generated completion (code fences tolerated);
  2. repair: renumber ranks, sort by tier, lower-case keys, colour spelling;
  3. drop specs whose value is not grounded in the query (numbers / words must appear) - a hallucination guard;
  4. drop the row if the product is missing or the object still fails the contract.
Every decision is counted in data/final/validation_report.json.

usage: python -m specsense.data.build_final --labelled data/labelled/real_train.jsonl --test-labelled data/labelled/real_test.jsonl
"""
from __future__ import annotations

import argparse
import collections
import json
import random
from pathlib import Path

from specsense.schema import build_prompt, dumps, grounded, parse_output, repair, validate

KEY_FIX = {"color": "colour", "make": "brand", "manufacturer": "brand", "company": "brand", "rpm": "speed",
           "hp": "power", "horsepower": "power", "motor power": "power", "model": "model number", "model no": "model number"}


def clean_row(r: dict, stats: collections.Counter) -> dict | None:
    q = r.get("query") or r["prompt"].split("Query:", 1)[-1].strip()
    obj = parse_output(r.get("enhanced_completion") or r.get("completion"))
    if obj is None:
        stats["drop_unparseable"] += 1
        return None
    obj = repair(obj)
    if not obj["product"]:
        stats["drop_no_product"] += 1
        return None
    kept = []
    for s in obj["specs"]:
        if not grounded(s["value"], q):
            stats["spec_dropped_ungrounded"] += 1
            continue
        k = KEY_FIX.get(s["key"], s["key"])
        if k != s["key"]:
            stats["key_canonicalised"] += 1
            s["also_called"] = [a for a in [s["key"]] + s["also_called"] if a != k][:3]
            s["key"] = k
        kept.append(s)
    for i, s in enumerate(kept, 1):
        s["rank"] = i
    obj["specs"] = kept
    errs = validate(obj)
    if errs:
        stats["drop_invalid"] += 1
        return None
    stats["kept"] += 1
    stats["kept_with_specs"] += bool(kept)
    return {"id": r.get("id"), "query": q, "prompt": build_prompt(q), "completion": dumps(obj),
            "source": "real-" + str(r.get("source", "query")) + "+adaptive-data-label"}


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--labelled", required=True)
    ap.add_argument("--test-labelled")
    ap.add_argument("--synthetic", default="data/synthetic")
    ap.add_argument("--out", default="data/final")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    report = {}
    st = collections.Counter()
    real = [x for x in (clean_row(r, st) for r in load_jsonl(a.labelled)) if x]
    report["real_train"] = dict(st, input=len(load_jsonl(a.labelled)))
    if a.test_labelled:
        st2 = collections.Counter()
        real_test = [x for x in (clean_row(r, st2) for r in load_jsonl(a.test_labelled)) if x]
        report["real_test"] = dict(st2, input=len(load_jsonl(a.test_labelled)))
        with open(out / "test_real_silver.jsonl", "w", encoding="utf-8") as f:
            for r in real_test:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    syn = load_jsonl(Path(a.synthetic) / "train.jsonl") + load_jsonl(Path(a.synthetic) / "val.jsonl")
    rows = [{"id": r["id"], "query": r["query"], "prompt": r["prompt"], "completion": r["completion"], "source": r["source"]} for r in syn] + real
    random.Random(5).shuffle(rows)
    with open(out / "train.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    report["final_train_rows"] = len(rows)
    report["final_mix"] = dict(collections.Counter(r["source"].split("+")[0] for r in rows))
    (out / "validation_report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
