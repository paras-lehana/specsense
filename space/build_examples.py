"""Write space/examples.js from the scored predictions (base, SpecSense v1, SpecSense v2) and the test labels.

usage: python space/build_examples.py
Runs and prediction files come from specsense/eval/collect_v2.py (the released v2 run is RELEASED_KEY there).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from specsense.eval.collect_v2 import GOLD, RELEASED_KEY, pred_path  # noqa: E402
from specsense.schema import parse_output  # noqa: E402

REAL = {"buyer_query_motors": "real buyer query · motors", "product_title_motors": "real product title · motors",
        "buyer_query_extruders": "real buyer query · extruders", "product_name_catalog": "real product name · catalogue"}
LANG = {"hi": "Devanagari", "hinglish": "Hinglish"}


def load(p: Path) -> dict:
    if not p.exists():
        return {}
    return {r["id"]: r for r in (json.loads(l) for l in p.open(encoding="utf-8") if l.strip())}


def src(r: dict, test: str) -> str:
    if r.get("product_type"):
        return "synthetic · " + r["product_type"].replace("_", " ")
    if test == "hindi":
        return "Hindi · " + LANG.get(r.get("lang"), r.get("lang") or "")
    if test == "broad":
        return f"invented · {r.get('industry') or 'mixed'} · {'unseen product' if r.get('seen') == 'unseen' else 'seen product'}"
    if test == "hard":
        return "hard · " + str(r.get("tags") or "").replace(",", ", ")
    s = r.get("source", "").replace("real-", "").split("+")[0]
    return REAL.get(s, s.replace("_", " "))


def out_of(p: dict, i: str) -> dict | str:
    """The scored output as an object when it parses; otherwise its first 600 characters (shown as not valid)."""
    raw = ((p.get(i) or {}).get("output") or "").strip()
    o = parse_output(raw)
    return o if isinstance(o, dict) else raw[:600]


out = {}
for t, g in GOLD.items():
    gold = load(ROOT / g)
    base, v1, v2 = (load(pred_path(k, t)) for k in ("base", "C", RELEASED_KEY))
    out[t] = [{"id": i, "query": r["query"], "source": src(r, t), "gold": json.loads(r["completion"]),
               "base": out_of(base, i), "v1": out_of(v1, i), "v2": out_of(v2, i)} for i, r in gold.items()]
sc = json.loads((ROOT / "results/v2/scores.json").read_text(encoding="utf-8"))
scores = {t: {name: next((r["value_f1"] for r in sc if r["key"] == k and r["test"] == t), None)
              for name, k in (("base", "base"), ("v1", "C"), ("v2", RELEASED_KEY))} for t in GOLD}
(ROOT / "space/examples.js").write_text("window.SPECSENSE_EXAMPLES = " + json.dumps(out, ensure_ascii=False) + ";\n"
                                        + "window.SPECSENSE_SCORES = " + json.dumps(scores) + ";\n", encoding="utf-8")
print({t: len(v) for t, v in out.items()}, RELEASED_KEY)
