"""Score every prediction file we have and write results/scores.json + results/README.md.

usage: python -m specsense.eval.collect
Prediction files it looks for (missing ones are skipped):
  runs/kaggle_base/pred_base_{synthetic,real}.jsonl            Qwen3.5-4B zero-shot (Kaggle T4)
  runs/kaggle_specsense/pred_specsense_{synthetic,real}.jsonl  SpecSense adapter (Kaggle T4)
  runs/kaggle_runA/pred_specsense_{synthetic,real}.jsonl       run A adapter (synthetic-only ablation)
  runs/pred/<hosted>.{synthetic,real}.jsonl                    hosted references (first N rows, --subset)
"""
from __future__ import annotations

import json
from pathlib import Path

from specsense.eval.score import load, score

ROOT = Path(__file__).resolve().parents[2]
GOLD = {"synthetic": ROOT / "data/synthetic/test.jsonl", "real": ROOT / "data/final/test_real_silver.jsonl"}
RUNS = [  # (name shown, file pattern, subset?, note)
    ("Qwen3.5-4B base (zero-shot)", "runs/kaggle_base/pred_base_{t}.jsonl", False, "the model SpecSense starts from"),
    ("SpecSense 4B (run B, released)", "runs/kaggle_specsense/pred_specsense_{t}.jsonl", False, "Qwen3.5-4B + SpecSense LoRA"),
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
            if subset:
                gold = {k: v for k, v in gold.items() if k in pred}
            out.append({"model": name, "test": t, "note": note, "sampled": subset, **score(gold, pred)})
    res = ROOT / "results"
    res.mkdir(exist_ok=True)
    (res / "scores.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    lines = ["# SpecSense results", "",
             "All numbers in %, produced by `python -m specsense.eval.collect` (scorer: `specsense/eval/score.py`).",
             "Synthetic test: 400 rule-labelled gold rows. Real test: 199 real queries with silver labels (Adaptive Data +",
             "validator). Hosted references ran on the first N rows only (n column). `ungrounded`: lower is better.", ""]
    for t in GOLD:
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
