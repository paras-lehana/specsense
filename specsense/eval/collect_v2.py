"""SpecSense v2: score every run on every test and write results/v2/{scores.json,README.md,predictions/}.

usage: python -m specsense.eval.collect_v2
Tests (public gold, released with the dataset):
  synthetic  400 rule-labelled rows (v1)            real    199 real buyer queries, silver labels (v1)
  hard       192 hand-written hard queries (v2)     broad   468 invented queries, 290 on 84 products never trained on (v2)
  hindi      119 natural Devanagari/Hinglish queries (v2)
Compact-format runs are scored after re-expanding their raw output with that run's synonym registry
(python -m specsense.eval.reexpand), so every run uses the same registry code.
"""
from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

from specsense.eval.score import load, score

ROOT = Path(__file__).resolve().parents[2]
GOLD = {"synthetic": "data/synthetic/test.jsonl", "real": "data/final/test_real_silver.jsonl",
        "hard": "data/v2/test_hard.jsonl", "broad": "data/v2/test_broad.jsonl", "hindi": "data/v2/test_hindi.jsonl"}
E, X = "runs/v2/eval", "runs/v2/eval_rx"
BASE_DIRS = {"synthetic": f"{E}/baseline", "real": f"{E}/baseline", "hard": f"{E}/baseline",
             "broad": f"{E}/broad_baseline", "hindi": f"{E}/hindi_base"}
# The released v2 model. Switch these two lines to release a different run; every v2 report reads them.
RELEASED = "SpecSense v2 (run N)"
RELEASED_KEY = "N"
RUNS = {  # key: (name, prediction file pattern, note)
    "base": ("Qwen3.5-4B base (zero-shot)", "{base}/pred_base_{t}.jsonl", "the model every run starts from"),
    "C": ("SpecSense v1 (run C)", "{base}/pred_runC_{t}.jsonl", "v1 release: 2k real motor queries + 3.9k synthetic"),
    "D": ("run D", f"{E}/DE/pred_runD_{{t}}.jsonl", "invented 3.4k + v1 real + 1.5k synthetic, format v1"),
    "E": ("run E", f"{E}/DE/pred_runE_{{t}}.jsonl", "D + 2k spec-master titles, format v1"),
    "G": ("run G", f"{X}/G/pred_runG_{{t}}.jsonl", "D data, compact format"),
    "F": ("run F", f"{X}/F/pred_runF_{{t}}.jsonl", "compact; + all 3.9k synthetic + Hindi (natural + translated)"),
    "H": ("run H", f"{X}/H/pred_runH_{{t}}.jsonl", "F + more invented + long-message rewrites"),
    "I": ("run I", f"{X}/I/pred_runI_{{t}}.jsonl", "H + 2k spec-master titles"),
    "J": ("run J", f"{X}/J/pred_runJ_{{t}}.jsonl", "H data, 6 epochs instead of 4"),
    "K": ("run K", f"{X}/K/pred_runK_{{t}}.jsonl", "F + full-Devanagari rewrites"),
    "M": ("run M", f"{X}/M/pred_runM_{{t}}.jsonl", "I data (with titles), 6 epochs"),
    "N": ("run N", f"{X}/N/pred_runN_{{t}}.jsonl", "H data, 8 epochs"),
    "L": ("run L (2B)", f"{X}/L/pred_runL_{{t}}.jsonl", "J's recipe (H data, 6 epochs) on Qwen3.5-2B (size study)"),
    "O": ("run O (9B)", f"{X}/O/pred_runO_{{t}}.jsonl", "J's recipe (H data, 6 epochs) on Qwen3.5-9B (size study)"),
    "P": ("run P (9B)", f"{X}/P/pred_runP_{{t}}.jsonl", "N's recipe (H data, 8 epochs) on Qwen3.5-9B (size study)"),
    "Q": ("run Q (2B)", f"{X}/Q/pred_runQ_{{t}}.jsonl", "N's recipe (H data, 8 epochs) on Qwen3.5-2B (size study)"),
}
SHOW = ["n", "schema_valid", "category_leaf", "value_f1", "key_synonym", "tier_acc", "top1_acc", "must_f1",
        "ungrounded", "names_per_key", "syn_precision", "syn_recall"]


def pred_path(key: str, t: str) -> Path:
    pat = RUNS[key][1]
    if key == "G" and t == "hindi":
        pat = f"{X}/hindi_base/pred_runG_{{t}}.jsonl"
    return ROOT / pat.format(base=BASE_DIRS[t], t=t)


def main():
    out = []
    keep_dir = ROOT / "results/v2/predictions"
    keep_dir.mkdir(parents=True, exist_ok=True)
    for key, (name, _, note) in RUNS.items():
        label = RELEASED if key == RELEASED_KEY else name
        for t, g in GOLD.items():
            p = pred_path(key, t)
            if not p.exists():
                continue
            gold = load(str(ROOT / g))
            pred = load(str(p))
            slug = re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")
            with open(keep_dir / f"{slug}.{t}.jsonl", "w", encoding="utf-8") as f:  # public copy: id + output only
                for gid in gold:
                    if gid in pred:
                        f.write(json.dumps({"id": gid, "output": pred[gid].get("output", "")}, ensure_ascii=False) + "\n")
            out.append({"model": label, "key": key, "test": t, "note": note, **score(gold, pred)})
    res = ROOT / "results/v2"
    (res / "scores.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    lines = ["# SpecSense v2 results", "",
             "All numbers in %, produced by `python -m specsense.eval.collect_v2` (scorer: `specsense/eval/score.py`).",
             "Real test: silver labels (LLM + validator). `ungrounded`: lower is better (not meaningful on Hindi, where",
             "the label translates the query). `names_per_key`: different names used for one gold attribute (lower is",
             "more consistent). Every scored prediction file is in `results/v2/predictions/`.", "",
             "| Run | What changed |", "|---|---|"]
    lines += [f"| {RELEASED if k == RELEASED_KEY else n} | {note} |" for k, (n, _, note) in RUNS.items()
              if any(r["key"] == k for r in out)]
    lines.append("")
    for t in GOLD:
        rows = [r for r in out if r["test"] == t]
        if not rows:
            continue
        lines += [f"## Test: {t}", "", "| Model | " + " | ".join(SHOW) + " |", "|---|" + "---|" * len(SHOW)]
        for r in rows:
            lines.append(f"| {r['model']} | " + " | ".join("" if r.get(k) is None else str(r[k]) for k in SHOW) + " |")
        lines.append("")
    (res / "README.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
