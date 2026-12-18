"""Re-expand saved compact-format predictions with another synonym registry (no GPU needed).

Compact runs keep the model's own output in raw_output; also_called is added from a registry after generation.
This rewrites `output` from `raw_output` with the given registry so runs evaluated at different times compare on
the same registry code.

  python -m specsense.eval.reexpand runs/v2/eval/F runs/v2/eval_rx/F --registry runs/kaggle_work/registry_F.json
"""
from __future__ import annotations

import argparse
import glob
import json
import os

from specsense.schema import dumps, expand_label, parse_output


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--registry", required=True)
    a = ap.parse_args()
    reg = json.load(open(a.registry, encoding="utf-8"))
    os.makedirs(a.dst, exist_ok=True)
    for p in sorted(glob.glob(os.path.join(a.src, "pred_*.jsonl"))):
        n = 0
        with open(os.path.join(a.dst, os.path.basename(p)), "w", encoding="utf-8") as f:
            for line in open(p, encoding="utf-8"):
                r = json.loads(line)
                if "raw_output" in r:
                    obj = parse_output(r["raw_output"])
                    r["output"] = dumps(expand_label(obj, reg)) if isinstance(obj, dict) else r["raw_output"]
                    n += 1
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(os.path.basename(p), "re-expanded", n)


if __name__ == "__main__":
    main()
