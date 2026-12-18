"""Assemble a v2 Kaggle evaluation kernel (several models, data-parallel on 2x T4, private test sets).

usage:
  python -m specsense.eval.build_kaggle_kernel2 --slug specsense-v2-eval-d \
      --models base=,runC=suleh/specsense-qwen3.5-4b,runD=runD --tests hard,broad,synthetic,real \
      --datasets paraslehana/specsense-work [--private] [--limit 0]
  then: PYTHONUTF8=1 kaggle kernels push -p kaggle/<slug>

Append ":compact" to an adapter (runG=runG:compact) for a format-v2 model, and ":<file>" to choose its synonym
registry (runF=runF:compact:registry_F.json; default registry.json).
An adapter given as a bare name (runD) is looked up as a folder in the attached datasets
(/kaggle/input/**/runD/adapter_config.json); anything else is treated as a Hugging Face repo id.
"""
from __future__ import annotations

import argparse
import base64
import json
from pathlib import Path

from specsense.eval.build_kaggle_kernel import ROOT, strip_imports


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--title", default="")
    ap.add_argument("--models", required=True, help="name=adapter,... (empty adapter = base model)")
    ap.add_argument("--tests", default="", help="comma list of test names (file stems); empty = all found")
    ap.add_argument("--datasets", default="paraslehana/specsense-work")
    ap.add_argument("--limit", default="0")
    ap.add_argument("--base", default="Qwen/Qwen3.5-4B", help="base model of every adapter in this kernel")
    ap.add_argument("--max-new", default="640")
    ap.add_argument("--private", action="store_true")
    ap.add_argument("--split", action="store_true", help="one model copy across both GPUs (automatic for 9B+ bases)")
    ap.add_argument("--conf", default="", help="tests to score confidence on (comma list, or all); compact models only")
    a = ap.parse_args()
    models = []
    for m in a.models.split(","):  # name=adapter or name=adapter:compact (format v2 prompt + registry expansion)
        k, v = m.split("=", 1)
        adapter, _, fmt = v.partition(":")
        fmt, _, reg = fmt.partition(":")  # runF=runF:compact:registry_F.json picks that run's synonym registry
        models.append({"name": k, "adapter": adapter, **({"format": fmt} if fmt else {}), **({"registry": reg} if reg else {})})
    cfg = {"base": a.base, "models": models, "tests": [t for t in a.tests.split(",") if t],
           "test_globs": ["/kaggle/input/**/test_*.jsonl"], "limit": a.limit, "max_new": a.max_new,
           "split": a.split or any(s in a.base for s in ("9B", "27B", "31B")),
           "confidence": [c for c in a.conf.split(",") if c]}
    out = ROOT / "kaggle" / a.slug
    out.mkdir(parents=True, exist_ok=True)
    runner = (ROOT / "specsense/eval/kaggle_runner2.py").read_text(encoding="utf-8").replace("__CONFIG__", json.dumps(cfg))
    parts = ["from __future__ import annotations\n",
             strip_imports((ROOT / "specsense/schema.py").read_text(encoding="utf-8")),
             strip_imports((ROOT / "specsense/eval/score.py").read_text(encoding="utf-8")),
             strip_imports((ROOT / "specsense/confidence.py").read_text(encoding="utf-8")), runner]
    full = "\n".join(parts)
    full = full.replace('"__SELF_B64__"', '"' + base64.b64encode(full.encode("utf-8")).decode() + '"', 1)
    (out / "specsense_eval.py").write_text(full, encoding="utf-8")
    title = a.title or a.slug.replace("-", " ")
    meta = {"id": f"paraslehana/{a.slug}", "title": title, "code_file": "specsense_eval.py", "language": "python",
            "kernel_type": "script", "is_private": a.private, "enable_gpu": True, "enable_internet": True,
            "dataset_sources": [d for d in a.datasets.split(",") if d], "competition_sources": [],
            "kernel_sources": [], "model_sources": []}
    (out / "kernel-metadata.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print("built", out, json.dumps(cfg)[:300])


if __name__ == "__main__":
    main()
