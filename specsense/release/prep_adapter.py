"""Unpack an AutoScientist checkpoint (.tgz) and make the LoRA load on Qwen/Qwen3.5-4B with the public classes.

usage: python -m specsense.release.prep_adapter models/runB.tgz models/runB
- extracts the archive;
- finds adapter_config.json + adapter_model.safetensors (any depth) and copies them, with tokenizer files, to OUT/;
- sets base_model_name_or_path to the Hub id;
- if the LoRA keys use the text-only layout (model.layers.N) it rewrites them to the layout of
  Qwen3_5ForConditionalGeneration (model.language_model.layers.N), which AutoModelForImageTextToText loads;
- prints a key report so a silent no-op adapter can never ship.
"""
from __future__ import annotations

import json
import shutil
import sys
import tarfile
from collections import Counter
from pathlib import Path

import struct


def read_header(path: Path) -> tuple[dict, bytes]:
    """safetensors = 8-byte little-endian header length + JSON header + raw tensor bytes (offsets are data-relative)."""
    b = path.read_bytes()
    n = struct.unpack("<Q", b[:8])[0]
    return json.loads(b[8:8 + n]), b[8 + n:]


def write_header(path: Path, header: dict, data: bytes) -> None:
    h = json.dumps(header, separators=(",", ":")).encode()
    h += b" " * ((8 - len(h) % 8) % 8)
    path.write_bytes(struct.pack("<Q", len(h)) + h + data)

BASE_ID = "Qwen/Qwen3.5-4B"
KEEP = {"adapter_config.json", "adapter_model.safetensors", "tokenizer.json", "tokenizer_config.json", "vocab.json",
        "merges.txt", "special_tokens_map.json", "chat_template.jinja", "added_tokens.json", "trainer_state.json",
        "training_args.json", "README.md"}


def main(tgz: str, out: str, base_id: str = BASE_ID):
    out_p = Path(out)
    raw = out_p.parent / (out_p.name + "_raw")
    raw.mkdir(parents=True, exist_ok=True)
    with tarfile.open(tgz) as t:
        t.extractall(raw, filter="data")
    cfgs = list(raw.rglob("adapter_config.json"))
    if not cfgs:
        sys.exit(f"no adapter_config.json in {tgz}: {[str(p.relative_to(raw)) for p in raw.rglob('*')][:40]}")
    src = cfgs[0].parent
    out_p.mkdir(parents=True, exist_ok=True)
    for f in src.iterdir():
        if f.is_file() and f.name in KEEP:
            shutil.copy2(f, out_p / f.name)
    cfg = json.loads((out_p / "adapter_config.json").read_text())
    print("adapter_config:", {k: cfg.get(k) for k in ("base_model_name_or_path", "r", "lora_alpha", "target_modules",
                                                      "task_type", "peft_version")})
    cfg["base_model_name_or_path"] = base_id
    st = out_p / "adapter_model.safetensors"
    header, data = read_header(st)
    keys = [k for k in header if k != "__metadata__"]
    print("dtypes:", Counter(header[k]["dtype"] for k in keys))
    print("lora tensors:", len(keys), "| sample:", keys[:3])
    print("prefixes:", Counter(".".join(k.split(".")[:5]) for k in keys).most_common(4))
    if any(".language_model.layers." in k for k in keys):
        print("layout: VLM (model.language_model.layers) - loads with AutoModelForImageTextToText as is")
    elif any("base_model.model.model.layers." in k for k in keys):
        print("layout: text-only (model.layers) - rewriting to model.language_model.layers")
        header = {k.replace("base_model.model.model.layers.", "base_model.model.model.language_model.layers.", 1): v
                  for k, v in header.items()}
        write_header(st, header, data)
        cfg.setdefault("specsense_note", "keys remapped from model.layers to model.language_model.layers")
    else:
        print("layout: UNKNOWN - check before release")
    (out_p / "adapter_config.json").write_text(json.dumps(cfg, indent=2))
    print("ready:", sorted(p.name for p in out_p.iterdir()))


if __name__ == "__main__":
    main(*sys.argv[1:4])  # TGZ OUT [BASE_ID], e.g. Qwen/Qwen3.5-2B
