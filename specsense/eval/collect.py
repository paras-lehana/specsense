"""Score every prediction file we have and write results/scores.json + results/README.md.

usage: python -m specsense.eval.collect
Prediction files it looks for (missing ones are skipped):
  runs/kaggle_base/pred_base_{synthetic,real}.jsonl            Qwen3.5-4B zero-shot (Kaggle T4)
  runs/kaggle_runC/pred_specsense_{synthetic,real}.jsonl       run C adapter, released (Kaggle T4)
  runs/kaggle_runB/pred_specsense_{synthetic,real}.jsonl       run B adapter (LR 1e-5 ablation)
  runs/kaggle_runA/pred_specsense_{synthetic,real}.jsonl       run A adapter (synthetic-only ablation)
  runs/pred/<hosted>.{synthetic,real}.jsonl                    hosted references (first N rows, --subset)
"""
from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

from specsense.eval.score import load, score

ROOT = Path(__file__).resolve().parents[2]
GOLD = {"synthetic": ROOT / "data/synthetic/test.jsonl", "real": ROOT / "data/final/test_real_silver.jsonl"}
# The released model. Switch these two lines to release a different run; every report reads them.
RELEASED = "SpecSense 4B (run C, released)"
RELEASED_DIR = "runs/kaggle_runC"
RUNS = [  # (name shown, file pattern, subset?, note)
    ("Qwen3.5-4B base (zero-shot)", "runs/kaggle_base/pred_base_{t}.jsonl", False, "the model SpecSense starts from"),
    (RELEASED, RELEASED_DIR + "/pred_specsense_{t}.jsonl", False, "Qwen3.5-4B + SpecSense LoRA"),
    ("SpecSense 4B, LR 1e-5 (run B)", "runs/kaggle_runB/pred_specsense_{t}.jsonl", False, "ablation: same data, 10x lower LR"),
    ("SpecSense 4B, synthetic only (run A)", "runs/kaggle_runA/pred_specsense_{t}.jsonl", False, "ablation: no real data"),
    ("Gemma 4 31B, short instruction", "runs/pred/gemma-4-31b-it.zeroshot.{t}.jsonl", True, "hosted, same prompt as SpecSense"),
    ("Gemma 4 31B + full Blueprint", "runs/pred/gemma-4-31b-it.blueprint.{t}.jsonl", True, "hosted, 3.7k-char rules + examples per call"),
    ("Qwen4 35B-A3B, short instruction", "runs/pred/qwen4-35b-a3b.zeroshot.{t}.jsonl", True, "hosted, same prompt as SpecSense"),
]
SHOW = ["n", "strict_json", "schema_valid", "product_lenient", "category_leaf", "value_f1", "key_exact", "key_synonym",
        "tier_acc", "top1_acc", "pair_order", "must_f1", "ungrounded"]


def main():
    out = []
    for name, pat, subset, note in RUNS:
        for t, gpath in GOLD.items():
            p = ROOT / pat.format(t=t)
            if not p.exists():
                continue
            gold, pred = load(str(gpath)), load(str(p))
            keep = ROOT / "results/predictions" / (re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") + f".{t}.jsonl")
            keep.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, keep)  # public copy, so anyone can re-run score.py on exactly what we scored
            if subset:
                gold = {k: v for k, v in gold.items() if k in pred}
            out.append({"model": name, "test": t, "note": note, "sampled": subset, **score(gold, pred)})
    # like-for-like: our Kaggle runs scored on exactly the rows the hosted 31B + Blueprint reference saw
    ref = "runs/pred/gemma-4-31b-it.blueprint.{t}.jsonl"
    for t, gpath in GOLD.items():
        rp = ROOT / ref.format(t=t)
        if not rp.exists():
            continue
        ids = set(load(str(rp)))
        gold = {k: v for k, v in load(str(gpath)).items() if k in ids}
        for name, pat, subset, note in RUNS:
            p = ROOT / pat.format(t=t)
            if subset or not p.exists():
                continue
            out.append({"model": name, "test": f"{t}_same_rows", "note": "rows the hosted references saw", "sampled": True,
                        **score(gold, load(str(p)))})
        out.append({"model": "Gemma 4 31B + full Blueprint", "test": f"{t}_same_rows", "note": "hosted reference",
                    "sampled": True, **score(gold, load(str(rp)))})
    res = ROOT / "results"
    res.mkdir(exist_ok=True)
    (res / "scores.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    lines = ["# SpecSense results", "",
             "All numbers in %, produced by `python -m specsense.eval.collect` (scorer: `specsense/eval/score.py`).",
             "Synthetic test: 400 rule-labelled gold rows. Real test: 199 real queries with silver labels (Adaptive Data +",
             "validator). Hosted references ran on the first N rows only (n column). `ungrounded`: lower is better.",
             "Every prediction file scored here is in `results/predictions/` (one JSON line per test id: `id`, `output`).", ""]
    for t in [*GOLD, *(f"{g}_same_rows" for g in GOLD)]:
        rows = [r for r in out if r["test"] == t]
        if not rows:
            continue
        lines += [f"## Test: {t}", "", "| Model | " + " | ".join(SHOW) + " |", "|---|" + "---|" * len(SHOW)]
        for r in rows:
            lines.append(f"| {r['model']} | " + " | ".join("" if r[k] is None else str(r[k]) for k in SHOW) + " |")
        lines.append("")
    (res / "README.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
