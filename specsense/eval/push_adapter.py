"""AutoScientist run -> ready LoRA folder -> private Kaggle dataset the v2 eval kernel can attach.

  python -m specsense.eval.push_adapter RUN_ID runD [BASE_ID]
    1. downloads the checkpoint (models/runD.tgz) when the run has succeeded;
    2. prep_adapter: extract, base id Qwen/Qwen3.5-4B, LoRA key layout fix, key report (never ship a no-op adapter);
    3. creates/versions the private dataset paraslehana/specsense-adapter-rund with adapter_config.json +
       adapter_model.safetensors at its top level.
  Then evaluate with: build_kaggle_kernel2 --models runD=specsense-adapter-rund
                      --datasets paraslehana/specsense-work,paraslehana/specsense-adapter-rund
"""
from __future__ import annotations

import json
import os
import shutil
import time
import tarfile
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PY = sys.executable


def sh(args, cwd=ROOT):
    print("+", " ".join(map(str, args)), flush=True)
    r = subprocess.run(args, cwd=cwd, text=True, capture_output=True, encoding="utf-8", errors="replace")
    print((r.stdout or "")[-1500:], (r.stderr or "")[-1500:], flush=True)
    return r


def tgz_ok(tgz: Path) -> bool:
    """True when the archive opens and reads to its end-of-stream marker."""
    try:
        with tarfile.open(tgz) as t:
            return any(m.name.endswith("adapter_model.safetensors") for m in t.getmembers())
    except (OSError, EOFError, tarfile.TarError):
        return False


def main():
    run_id, name = sys.argv[1], sys.argv[2]
    base = sys.argv[3] if len(sys.argv) > 3 else "Qwen/Qwen3.5-4B"
    tgz, out = ROOT / "models" / f"{name}.tgz", ROOT / "models" / name
    if not tgz.exists():
        if sh([PY, "-m", "specsense.adaption.run", "download-model", run_id, str(tgz)]).returncode:
            sys.exit("download failed (run not finished?)")
    # the file can still be growing when the download command returns (run W, 19 Dec): wait until it reads to the end
    for attempt in range(40):
        if tgz_ok(tgz):
            break
        if attempt == 20:  # still broken after ~10 min: download again once
            tgz.unlink(missing_ok=True)
            sh([PY, "-m", "specsense.adaption.run", "download-model", run_id, str(tgz)])
        time.sleep(30)
    else:
        sys.exit(f"{tgz.name} never became a complete archive")
    if not (out / "adapter_model.safetensors").exists():
        if sh([PY, "-m", "specsense.release.prep_adapter", str(tgz), str(out), base]).returncode:
            sys.exit("prep_adapter failed")
    slug = f"specsense-adapter-{name.lower()}"
    ds = ROOT / "runs" / "kaggle_adapters" / slug
    ds.mkdir(parents=True, exist_ok=True)
    for f in ("adapter_config.json", "adapter_model.safetensors"):
        shutil.copy2(out / f, ds / f)
    meta = {"title": slug, "id": f"paraslehana/{slug}", "licenses": [{"name": "other"}]}
    (ds / "dataset-metadata.json").write_text(json.dumps(meta), encoding="utf-8")
    kaggle = str(Path(PY).with_name("kaggle.exe" if os.name == "nt" else "kaggle"))
    r = sh([kaggle, "datasets", "create", "-p", "."], cwd=ds)  # private by default
    if "already exists" in (r.stdout + r.stderr).lower() or r.returncode:
        sh([kaggle, "datasets", "version", "-p", ".", "-m", f"{name} adapter"], cwd=ds)
    print(f"adapter dataset: paraslehana/{slug}  (models arg: {name}={slug})")


if __name__ == "__main__":
    main()
