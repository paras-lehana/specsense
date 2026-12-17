"""Sample real buyer queries and product titles (industrial motors and related categories) for labelling
with Adaption Adaptive Data under the SpecSense Blueprint.

Sources: exports from a large Indian B2B marketplace, used with the data owner's permission. The raw exports are
not published; the labelled, validated rows are (Hugging Face dataset suleh/specsense-buyer-queries). Each file in
data/real_raw/ is a CSV with one column, "query":
  buyer_query_motors.csv      real buyer search queries, motors & drives category
  product_title_motors.csv    real product titles from the same category
  buyer_query_extruders.csv   real buyer queries, extrusion machinery
  product_name_catalog.csv    product names across the catalogue

usage: python -m specsense.data.prepare_real --n 2400 --test 200
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import re
from pathlib import Path

from specsense.schema import build_prompt

RAW = Path("data/real_raw")


def load_col(path: Path, col: str) -> list[str]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [r[col].strip() for r in csv.DictReader(f) if r.get(col, "").strip()]


def clean(q: str) -> str:
    q = re.sub(r"\s+", " ", q).strip().strip('"').strip()
    return q


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=2400)
    ap.add_argument("--test", type=int, default=200)
    ap.add_argument("--out", default="data/real")
    a = ap.parse_args()
    rng = random.Random(42)
    share = {"buyer_query_motors": 0.5, "product_title_motors": 0.2, "buyer_query_extruders": 0.12, "product_name_catalog": 0.18}
    pools = {src: load_col(RAW / f"{src}.csv", "query") for src in share}
    seen, rows = set(), []
    total = a.n + a.test
    for src, qs in pools.items():
        qs = [c for c in (clean(q) for q in qs) if 2 <= len(c.split()) <= 18 and len(c) <= 140]
        rng.shuffle(qs)
        # prefer queries that carry specs (a digit or a spec word) for 70% of each pool
        pat = re.compile(r"\d|phase|volt|hp|kw|rpm|inch|mm|ss|brass|automatic", re.I)
        spec_like = [q for q in qs if pat.search(q)]
        plain = [q for q in qs if not pat.search(q)]
        want = int(total * share[src])
        picked = spec_like[: int(want * 0.7)] + plain[: want - int(want * 0.7)]
        for q in picked:
            k = q.lower()
            if k in seen:
                continue
            seen.add(k)
            rows.append({"query": q, "source": src})
    rng.shuffle(rows)
    test, train = rows[: a.test], rows[a.test:]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, part in (("to_label_train", train), ("to_label_test", test)):
        with open(out / f"{name}.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["id", "prompt", "query", "source"])
            w.writeheader()
            for i, r in enumerate(part):
                w.writerow({"id": f"real-{name[9:]}-{i:05d}", "prompt": build_prompt(r["query"]), "query": r["query"], "source": r["source"]})
        print(name, len(part))
    print(json.dumps({s: sum(r["source"] == s for r in rows) for s in pools}))


if __name__ == "__main__":
    main()
