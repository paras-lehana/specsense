"""Write space/examples.js from the evaluation predictions (base + SpecSense) and the gold/silver test labels.

usage: python space/build_examples.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from specsense.eval.collect import RELEASED_DIR  # noqa: E402
GOLD = {"synthetic": ROOT / "data/synthetic/test.jsonl", "real": ROOT / "data/final/test_real_silver.jsonl"}


def load(p: Path) -> dict:
    if not p.exists():
        return {}
    return {r["id"]: r for r in (json.loads(l) for l in p.open(encoding="utf-8") if l.strip())}


REAL = {"buyer_query_motors": "real buyer query · motors", "product_title_motors": "real product title · motors",
        "buyer_query_extruders": "real buyer query · extruders", "product_name_catalog": "real product name · catalogue"}


def src(r: dict) -> str:
    if r.get("product_type"):
        return "synthetic · " + r["product_type"].replace("_", " ")
    s = r.get("source", "").replace("real-", "").split("+")[0]
    return REAL.get(s, s.replace("_", " "))


out = {}
for t, g in GOLD.items():
    gold = load(g)
    base = load(ROOT / f"runs/kaggle_base/pred_base_{t}.jsonl")
    ours = load(ROOT / RELEASED_DIR / f"pred_specsense_{t}.jsonl")
    rows = []
    for i, r in gold.items():
        rows.append({"id": i, "query": r["query"], "source": src(r),
                     "gold": json.loads(r["completion"]), "base": (base.get(i) or {}).get("output", ""),
                     "specsense": (ours.get(i) or {}).get("output", "")})
    out[t] = rows
(ROOT / "space/examples.js").write_text("window.SPECSENSE_EXAMPLES = " + json.dumps(out, ensure_ascii=False) + ";\n",
                                        encoding="utf-8")
print({t: len(v) for t, v in out.items()})
