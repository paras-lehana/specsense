"""Stage the v2 files of the Hugging Face dataset (suleh/specsense-buyer-queries) under release/hf_dataset_v2/.

usage: python -m specsense.release.build_dataset_v2 [--train data/v2_H/train.jsonl] [--registry runs/kaggle_work/registry_N.json]
Writes v2/train.jsonl, v2/test_{broad,hard,hindi}.jsonl, v2/registry.json, a scrubbed final/train.jsonl (v1) and
the dataset card (README.md: the v1 card plus the v2 config and section).
Every text field is scrubbed of phone numbers and e-mail addresses; the script fails if one survives.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "release/hf_dataset_v2"
PHONE = re.compile(r"(?<![0-9])(?:\+?91[ -]?)?[6-9][0-9]{9}(?![0-9])")
EMAIL = re.compile(r"[\w.+-]+@[a-z0-9-]+\.[a-z.]+", re.I)
TEXT = ("query", "prompt", "orig_query")
# One column set for every file of config v2: the dataset viewer needs the same columns in all splits of a config.
V2_COLS = ("id", "query", "prompt", "completion", "source", "industry", "lang", "style", "difficulty", "batch", "tags",
           "seen", "orig_query")


def scrub(s: str) -> str:
    s = EMAIL.sub("", PHONE.sub("", s))
    return "\n".join(re.sub(r" {2,}", " ", line).strip() for line in s.split("\n"))


def copy(src: Path, dst: Path, cols: tuple | None = None) -> tuple[int, int]:
    n = fixed = 0
    dst.parent.mkdir(parents=True, exist_ok=True)
    with open(dst, "w", encoding="utf-8") as f:
        for line in open(src, encoding="utf-8"):
            r = json.loads(line)
            for k in TEXT:
                if isinstance(r.get(k), str):
                    new = scrub(r[k])
                    fixed += new != r[k]
                    r[k] = new
            for k in TEXT:
                if isinstance(r.get(k), str) and (PHONE.search(r[k]) or EMAIL.search(r[k])):
                    raise SystemExit(f"{src}: {r['id']} still has a phone number or e-mail")
            if cols:  # same columns everywhere, missing ones as ""
                r = {k: "" if r.get(k) is None else str(r[k]) for k in cols}
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            n += 1
    return n, fixed


V2_CFG = """configs:
- config_name: v2
  data_files:
  - split: train
    path: v2/train.jsonl
  - split: test_broad
    path: v2/test_broad.jsonl
  - split: test_hard
    path: v2/test_hard.jsonl
  - split: test_hindi
    path: v2/test_hindi.jsonl
  - split: test_synthetic
    path: v2/test_synthetic.jsonl
  - split: test_real
    path: v2/test_real.jsonl
- config_name: default"""

V2_SECTION = """## v2 (config `v2`, December 2026)

[SpecSense v2](https://huggingface.co/suleh/specsense-qwen3.5-4b) was trained on a much broader set: queries
invented by skill with Adaption **Invent a Dataset**, labelled with Adaptive Data under the SpecSense Blueprint, then
checked by our validator, key canonicalisation and a category vote per product.

| Split | Rows | What it is | Labels |
|---|---|---|---|
| `train` | {n_train:,} | 4,307 invented queries in 15 planned batches (12 industry clusters covering 35 industries, hard cases, Hindi and Hinglish, long messages); 599 Hindi/Hinglish translations and 599 long-message rewrites of invented rows (labels kept); the 3,899 v1 synthetic rows; the 2,025 v1 real rows | Adaptive Data + validator (invented, real); rules (synthetic) |
| `test_broad` | 468 | invented queries across 35 industries, held out by product: 290 rows on 84 products that never appear in `train` | Adaptive Data + validator (**silver**) |
| `test_hard` | 192 | hand-written hard queries: cue words, look-alike numbers, long messages, negations, part numbers | model labels, every row read and corrected by hand |
| `test_hindi` | 119 | natural queries: 90 in Devanagari, 29 in Hinglish | Adaptive Data labels, every row read and corrected by hand |
| `test_synthetic`, `test_real` | 400, 199 | the v1 tests, unchanged (copies with the v2 columns) | as in v1 |

- **Format.** `train` uses the compact v2 label: `{{product, category, specs: [{{key, value, match}}], qty?, city?}}`,
  with specs in rank order. The other names of each key are in `v2/registry.json` (by product, then by top
  category, then global); `expand()` in the [model card](https://huggingface.co/suleh/specsense-qwen3.5-4b) adds
  `rank` and `also_called`. The test splits keep the full v1 label (with `rank` and `also_called`), so both formats
  can be scored with the same [scorer](https://github.com/paras-lehana/specsense/blob/main/specsense/eval/score.py).
- **Columns** (every v2 split has the same set; empty when not applicable): `id`, `query`, `prompt`, `completion`,
  `source`, `industry`, `lang` (`en`, `hi`, `hinglish`), `style`, `difficulty`, `batch`, `tags`, `seen` (`test_broad`:
  seen or unseen product), `orig_query` (rewrites: the invented query it came from).
- **No leakage.** Test rows are excluded from `train` by id and by normalised query text; rewrites of a test query
  are excluded too.
- **Privacy.** One real query contained a phone number; it was removed from `train` (v1 and v2) in this upload.
- v1 as released on 17 Dec is revision [`v1-run-c`](https://huggingface.co/datasets/suleh/specsense-buyer-queries/tree/v1-run-c)
  (with the phone number removed).

"""


def card(n_train: int) -> str:
    """The v1 dataset card (release/hf_dataset/README.md) with the v2 config and section added."""
    s = (ROOT / "release/hf_dataset/README.md").read_text(encoding="utf-8")
    reps = [("configs:\n- config_name: default", V2_CFG),
            ("size_categories:\n- 1K<n<10K", "size_categories:\n- 10K<n<100K"),
            ("## The task", V2_SECTION.format(n_train=n_train) + "## The task"),
            ("## Splits (config `default`)", "## v1 splits (config `default`)"),
            ("- English and Hinglish only.", "- v1 is English and Hinglish only; v2 adds Devanagari Hindi (`test_hindi` is the hardest test)."),
            ("- `test_real` labels are **silver**", "- `test_real` and `test_broad` labels are **silver**"),
            ("They\n  were not checked by hand.", "They\n  were not all checked by hand.")]
    for a, b in reps:
        if a not in s:
            raise SystemExit(f"dataset card: anchor not found: {a[:40]!r}")
        s = s.replace(a, b, 1)
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", default="data/v2_H/train.jsonl")
    ap.add_argument("--registry", default="runs/kaggle_work/registry_N.json")
    a = ap.parse_args()
    if OUT.exists():
        shutil.rmtree(OUT)
    jobs = [(a.train, "v2/train.jsonl"), ("data/v2/test_broad.jsonl", "v2/test_broad.jsonl"),
            ("data/v2/test_hard.jsonl", "v2/test_hard.jsonl"), ("data/v2/test_hindi.jsonl", "v2/test_hindi.jsonl"),
            ("release/hf_dataset/test_synthetic.jsonl", "v2/test_synthetic.jsonl"),
            ("data/final/test_real_silver.jsonl", "v2/test_real.jsonl"), ("data/final/train.jsonl", "final/train.jsonl")]
    for src, dst in jobs:
        n, fixed = copy(ROOT / src, OUT / dst, V2_COLS if dst.startswith("v2/") else None)
        print(f"{dst}: {n} rows, {fixed} fields scrubbed")
    shutil.copy2(ROOT / a.registry, OUT / "v2/registry.json")
    print("v2/registry.json from", a.registry)
    n_train = sum(1 for _ in open(OUT / "v2/train.jsonl", encoding="utf-8"))
    (OUT / "README.md").write_text(card(n_train), encoding="utf-8")
    print("README.md (dataset card)")


if __name__ == "__main__":
    main()
