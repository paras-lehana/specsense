"""Publish a prepared adapter folder to Hugging Face and Kaggle Models.

usage: python -m specsense.release.publish models/runB --hf suleh/specsense-qwen3.5-4b --card release/hf_model/README.md
         [--kaggle-instance qwen3-5-4b-lora] [--kaggle-notes "..."] [--extra runs/kaggle_work/registry_N.json=registry.json]
Needs HF_TOKEN and KAGGLE_API_TOKEN/KAGGLE_USERNAME in the environment (.env).
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("adapter_dir")
    ap.add_argument("--hf", required=True)
    ap.add_argument("--card", required=True)
    ap.add_argument("--kaggle-instance", default="")
    ap.add_argument("--kaggle-notes", default="SpecSense LoRA adapter")
    ap.add_argument("--message", default="Upload SpecSense adapter")
    ap.add_argument("--extra", nargs="*", default=[], help="more files for the repo root (e.g. registry.json)")
    a = ap.parse_args()
    from huggingface_hub import HfApi
    src = Path(a.adapter_dir)
    stage = ROOT / "release" / f"stage_{src.name}"
    if stage.exists():
        shutil.rmtree(stage)
    shutil.copytree(src, stage)
    shutil.copy2(ROOT / a.card, stage / "README.md")
    for x in a.extra:  # src[=name]
        src, _, name = x.partition("=")
        shutil.copy2(ROOT / src, stage / (name or Path(src).name))
    api = HfApi()
    api.create_repo(a.hf, repo_type="model", exist_ok=True)
    c = api.upload_folder(repo_id=a.hf, folder_path=str(stage), commit_message=a.message)
    print("HF:", c.commit_url if hasattr(c, "commit_url") else c)
    if not a.kaggle_instance:
        return
    meta = {"ownerSlug": os.environ.get("KAGGLE_USERNAME", "paraslehana"), "modelSlug": "specsense",
            "instanceSlug": a.kaggle_instance, "framework": "transformers",
            "overview": "LoRA adapter for Qwen/Qwen3.5-4B (PEFT). Same files as huggingface.co/" + a.hf,
            "usage": (stage / "README.md").read_text(encoding="utf-8").split("---", 2)[-1],
            "licenseName": "Apache 2.0", "fineTunable": True, "trainingData": ["suleh/specsense-buyer-queries"],
            "modelInstanceType": "ExternalVariant", "baseModelInstanceId": 0,
            "externalBaseModelUrl": "https://huggingface.co/Qwen/Qwen3.5-4B"}
    (stage / "model-instance-metadata.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    kaggle = str(Path(sys.executable).parent / "kaggle")
    # UTF-8 mode: on Windows the Kaggle CLI otherwise reads the metadata as cp1252 and the page shows "â†’" for "→"
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    # run inside the folder with -p . : the Kaggle CLI mangles relative paths with "/" on Windows
    r = subprocess.run([kaggle, "models", "instances", "create", "-p", "."], capture_output=True, text=True, cwd=stage,
                       env=env, encoding="utf-8")
    print("Kaggle:", (r.stdout + r.stderr).strip()[-600:])
    # the instance usually exists already: add a version unless the CLI says it created the instance (19 Dec: the
    # "already exists" text was hidden by the upload progress output, so check for success instead of failure)
    if "instance was created" not in (r.stdout + r.stderr).lower():
        r = subprocess.run([kaggle, "models", "instances", "versions", "create",
                            f"{meta['ownerSlug']}/specsense/transformers/{a.kaggle_instance}", "-p", ".",
                            "-n", a.kaggle_notes], capture_output=True, text=True, cwd=stage,
                           env=env, encoding="utf-8")
        print("Kaggle new version:", (r.stdout + r.stderr).strip()[-600:])


if __name__ == "__main__":
    main()
