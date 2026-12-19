"""Stage the v3 files of the Hugging Face dataset (suleh/specsense-buyer-queries) under release/hf_dataset_v3/.

usage: python -m specsense.release.build_dataset_v3 --train data/v3_T/train.jsonl --registry runs/kaggle_work/registry_T.json
Writes v3/train.jsonl, v3/test_{universe,universe2,amazon,broad,hard,hindi,synthetic,real}.jsonl (the checked gold for
every test a reviewer agent re-read), v3/registry.json and the dataset card: the staged v2 card (release/hf_dataset_v2/README.md) plus the
v3 config and section. Every text field is scrubbed of phone numbers and e-mail addresses (the build fails if one
survives).
"""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from specsense.release.build_dataset_v2 import V2_COLS, copy

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "release/hf_dataset_v3"
V3_COLS = V2_COLS
SPLITS = [("universe", "data/v3/test_universe_checked.jsonl"), ("universe2", "data/v3/test_universe2_checked.jsonl"),
          ("amazon", "data/v3/test_amazon_checked.jsonl"),
          ("broad", "data/v3/test_broad_checked.jsonl"), ("hard", "data/v3/test_hard_checked.jsonl"),
          ("hindi", "data/v3/test_hindi_checked.jsonl"), ("synthetic", "release/hf_dataset/test_synthetic.jsonl"),
          ("real", "data/final/test_real_silver.jsonl")]

V3_CFG = "configs:\n- config_name: v3\n  data_files:\n  - split: train\n    path: v3/train.jsonl\n" + "".join(
    f"  - split: test_{n}\n    path: v3/test_{n}.jsonl\n" for n, _ in SPLITS) + "- config_name: v2"

V3_SECTION = """## v3 (config `v3`, December 2026)

[SpecSense v3](https://huggingface.co/suleh/specsense-qwen3.5-4b) adds products from the whole catalogue universe and
real shopping queries, and every v3 test label was re-checked.

| Split | Rows | What it is | Labels |
|---|---|---|---|
| `train` | {n_train:,} | the v2 training set with labelling errors fixed by rule (patterns found by a reviewer agent); {n_universe:,} queries invented with Adaption Invent a Dataset in 12 industry batches aimed at known confusions (phone RAM vs storage, laptop RAM vs SSD, TV inch vs resolution, AC ton vs star rating, tyre size codes, clothing size systems …); {n_amazon:,} real English shopping queries from Amazon ESCI (train split){extra} | Adaptive Data + Blueprint + validator + rule fixes |
| `test_universe` | {n_tu:,} | invented queries on {n_held} products held out of `train` (2 per industry), 12 industries | Adaptive Data + Blueprint, every row re-read by a reviewer agent |
| `test_universe2` | {n_tu2:,} | invented queries on 16 more products held out of `train` (2 per family) from 8 families neither industry list covers (jewellery and eyewear, instruments, garden and pets, baby, fasteners and seals, smart home, health devices, vehicle spares and EV) | Adaptive Data + Blueprint, every row re-read by a reviewer agent |
| `test_amazon` | {n_ta:,} | real English shopping queries from the ESCI test split | Adaptive Data + Blueprint, every row re-read by a reviewer agent |
| `test_broad`, `test_hard`, `test_hindi` | {n_tb}, {n_th}, {n_thi} | the v2 tests with the checked gold: every row re-read by a reviewer agent against the labelling rules, without seeing any model output; clear errors fixed, 2 non-searches dropped | as v2, then checked |
| `test_synthetic`, `test_real` | 400, 199 | the v1 tests, unchanged | as in v1 |

- **Reviewer agent.** An LLM agent read every test row with the labelling rules ([Blueprint](https://github.com/paras-lehana/specsense/blob/main/specsense/adaption/blueprint_v2.md)) and returned keep / fix / drop with a reason; it never saw a model's answer. Its recurring
  error patterns (a spec that only repeats the product word, GSM or a bound such as "above 5 hp" marked must, a pack
  size repeated as quantity) became rules applied to `train`.
- **Amazon ESCI** (Reddy et al., 2022, Apache-2.0): only the query text is used; labels are ours.
- **Format**, **columns**, **no leakage**: as in v2 (compact label in `train`, full label in the tests; queries of every
  test are excluded from `train` by id and normalised text; both universe tests' products are excluded altogether).

"""


def card(stats: dict) -> str:
    s = (ROOT / "release/hf_dataset_v2/README.md").read_text(encoding="utf-8")
    reps = [("configs:\n- config_name: v2", V3_CFG),
            ("## v2 (config `v2`, December 2026)", V3_SECTION.format(**stats) + "## v2 (config `v2`, December 2026)"),
            ("model labels, every row read and corrected by hand", "model labels, every row re-read and corrected by a reviewer agent"),
            ("Adaptive Data labels, every row read and corrected by hand", "Adaptive Data labels, every row re-read and corrected by a reviewer agent"),
            ("hand-written hard queries", "hard queries written to probe known failures"),
            ("They\n  were not all checked by hand.", "No person\n  checked them; in v3 a reviewer agent re-read the "
             "broad, hard, Hindi, both universe and Amazon test labels against the rules (the `v3` config has the checked "
             "labels).")]
    for a, b in reps:
        if a not in s:
            raise SystemExit(f"dataset card: anchor not found: {a[:50]!r}")
        s = s.replace(a, b, 1)
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", required=True)
    ap.add_argument("--registry", required=True)
    ap.add_argument("--report", default="data/v3_T_v1/build_report.json")
    a = ap.parse_args()
    if not (ROOT / "release/hf_dataset_v2/README.md").exists():
        raise SystemExit("stage v2 first: python -m specsense.release.build_dataset_v2")
    if OUT.exists():
        shutil.rmtree(OUT)
    n = {}
    for name, src in [("train", a.train)] + [(f"test_{k}", p) for k, p in SPLITS]:
        n[name], fixed = copy(ROOT / src, OUT / f"v3/{name}.jsonl", V3_COLS)
        print(f"v3/{name}.jsonl: {n[name]} rows, {fixed} fields scrubbed")
    shutil.copy2(ROOT / a.registry, OUT / "v3/registry.json")
    rep = json.loads((ROOT / a.report).read_text(encoding="utf-8"))
    stats = {"n_train": n["train"], "n_universe": rep.get("train_universe", 0), "n_amazon": rep.get("train_amazon", 0),
             "n_tu": n["test_universe"], "n_ta": n["test_amazon"], "n_held": rep.get("held_out_products", 0),
             "n_tb": n["test_broad"], "n_th": n["test_hard"], "n_thi": n["test_hindi"], "n_tu2": n["test_universe2"]}
    extra = ""
    if rep.get("train_universe2"):
        extra += (f"; {rep['train_universe2']:,} invented queries for 8 more families (round 2; their 16 held-out "
                  "products form `test_universe2`)")
    if rep.get("train_devanagari"):
        extra += f"; {rep['train_devanagari']:,} invented Hindi queries in Devanagari (transliterated brands, units, technical words)"
    stats["extra"] = extra
    (OUT / "README.md").write_text(card(stats), encoding="utf-8")
    print("README.md (dataset card)", stats)


if __name__ == "__main__":
    main()
