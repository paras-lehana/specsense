"""Stage the v2 files of the Hugging Face dataset (suleh/specsense-buyer-queries) under release/hf_dataset_v2/.

usage: python -m specsense.release.build_dataset_v2 [--train data/v2_H/train.jsonl] [--registry runs/kaggle_work/registry_N.json]
Writes v2/train.jsonl, v2/test_{broad,hard,hindi}.jsonl, v2/registry.json and a scrubbed final/train.jsonl (v1).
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


def scrub(s: str) -> str:
    s = EMAIL.sub("", PHONE.sub("", s))
    return "\n".join(re.sub(r" {2,}", " ", line).strip() for line in s.split("\n"))


def copy(src: Path, dst: Path) -> tuple[int, int]:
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
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            n += 1
    return n, fixed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", default="data/v2_H/train.jsonl")
    ap.add_argument("--registry", default="runs/kaggle_work/registry_N.json")
    a = ap.parse_args()
    if OUT.exists():
        shutil.rmtree(OUT)
    jobs = [(a.train, "v2/train.jsonl"), ("data/v2/test_broad.jsonl", "v2/test_broad.jsonl"),
            ("data/v2/test_hard.jsonl", "v2/test_hard.jsonl"), ("data/v2/test_hindi.jsonl", "v2/test_hindi.jsonl"),
            ("data/final/train.jsonl", "final/train.jsonl")]
    for src, dst in jobs:
        n, fixed = copy(ROOT / src, OUT / dst)
        print(f"{dst}: {n} rows, {fixed} fields scrubbed")
    shutil.copy2(ROOT / a.registry, OUT / "v2/registry.json")
    print("v2/registry.json from", a.registry)


if __name__ == "__main__":
    main()
