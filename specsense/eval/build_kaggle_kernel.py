"""Assemble the Kaggle evaluation kernel (one self-contained script) and its metadata.

usage: python -m specsense.eval.build_kaggle_kernel --modes base,specsense --adapter suleh/specsense-qwen3.5-4b --limit 0
then:  kaggle kernels push -p kaggle/specsense-eval
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def strip_imports(src: str) -> str:
    src = re.sub(r"^from specsense\..*$", "", src, flags=re.M)
    src = re.sub(r"^from __future__ import annotations$", "", src, flags=re.M)
    src = re.sub(r'if __name__ == "__main__":\n    main\(\)\n?', "", src)
    return src.replace("def main():", "def _cli_main():")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modes", default="base,specsense")
    ap.add_argument("--adapter", default="suleh/specsense-qwen3.5-4b")
    ap.add_argument("--limit", default="0")
    ap.add_argument("--slug", default="specsense-eval")
    ap.add_argument("--title", default="SpecSense eval")
    a = ap.parse_args()
    out = ROOT / "kaggle" / a.slug
    out.mkdir(parents=True, exist_ok=True)
    parts = ["from __future__ import annotations\n",
             strip_imports((ROOT / "specsense/schema.py").read_text(encoding="utf-8")),
             strip_imports((ROOT / "specsense/eval/score.py").read_text(encoding="utf-8")),
             (ROOT / "specsense/eval/kaggle_runner.py").read_text(encoding="utf-8")
             .replace("__ADAPTER__", a.adapter).replace("__MODES__", a.modes).replace("__LIMIT__", a.limit)]
    (out / "specsense_eval.py").write_text("\n".join(parts), encoding="utf-8")
    meta = {"id": f"paraslehana/{a.slug}", "title": a.title, "code_file": "specsense_eval.py", "language": "python",
            "kernel_type": "script", "is_private": False, "enable_gpu": True, "enable_internet": True,
            "dataset_sources": [], "competition_sources": [], "kernel_sources": [], "model_sources": []}
    (out / "kernel-metadata.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print("built", out)


if __name__ == "__main__":
    main()
