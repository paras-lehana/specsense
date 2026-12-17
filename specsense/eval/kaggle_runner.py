# SpecSense evaluation runner (Kaggle GPU). Built into a single kernel by specsense/eval/build_kaggle_kernel.py,
# which prepends schema.py and score.py. Runs the base model and/or the SpecSense LoRA on the held-out test sets
# and writes predictions + scores to /kaggle/working.
import json
import os
import subprocess
import sys
import time

subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "transformers>=4.57", "peft>=0.17", "accelerate",
                "huggingface_hub"], check=False)

import torch  # noqa: E402
from huggingface_hub import hf_hub_download, snapshot_download  # noqa: E402
from transformers import AutoModelForImageTextToText, AutoTokenizer  # noqa: E402

BASE = os.environ.get("SPECSENSE_BASE", "Qwen/Qwen3.5-4B")
ADAPTER = os.environ.get("SPECSENSE_ADAPTER", "__ADAPTER__")      # HF repo of the LoRA, or "" for base only
MODES = os.environ.get("SPECSENSE_MODES", "__MODES__").split(",")  # e.g. "base,specsense"
DATA_REPO = "suleh/specsense-buyer-queries"
TESTS = {"synthetic": "synthetic/test.jsonl", "real": "real/test_real_silver.jsonl"}
LIMIT = int(os.environ.get("SPECSENSE_LIMIT", "__LIMIT__"))
BATCH = 16
OUT = "/kaggle/working" if os.path.isdir("/kaggle/working") else "."


def load_tests():
    sets = {}
    for name, path in TESTS.items():
        try:
            p = hf_hub_download(DATA_REPO, path, repo_type="dataset")
        except Exception as e:  # real split may not be published yet
            print("skip", name, e)
            continue
        rows = [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
        sets[name] = rows[:LIMIT] if LIMIT > 0 else rows
    return sets


def generate(model, tok, rows):
    preds = []
    tok.padding_side = "left"
    for i in range(0, len(rows), BATCH):
        chunk = rows[i:i + BATCH]
        texts = [tok.apply_chat_template([{"role": "user", "content": r["prompt"]}], tokenize=False,
                                         add_generation_prompt=True, enable_thinking=False) for r in chunk]
        enc = tok(texts, return_tensors="pt", padding=True).to(model.device)
        with torch.no_grad():
            out = model.generate(**enc, max_new_tokens=640, do_sample=False, pad_token_id=tok.pad_token_id)
        for r, o in zip(chunk, out):
            preds.append({"id": r["id"], "output": tok.decode(o[enc["input_ids"].shape[1]:], skip_special_tokens=True)})
        print(f"  {i + len(chunk)}/{len(rows)}", flush=True)
    return preds


def main():
    sets = load_tests()
    tok = AutoTokenizer.from_pretrained(BASE)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    dtype = torch.bfloat16 if torch.cuda.is_available() and torch.cuda.is_bf16_supported() else torch.float16
    model = AutoModelForImageTextToText.from_pretrained(BASE, torch_dtype=dtype, device_map="auto")
    model.eval()
    results = []
    for mode in MODES:
        if mode == "specsense":
            from peft import PeftModel
            local = snapshot_download(ADAPTER)
            model = PeftModel.from_pretrained(model, local)
            model.eval()
            lb = [(n, p) for n, p in model.named_parameters() if "lora_B" in n]
            nz = sum(int(p.detach().abs().sum().item() > 0) for _, p in lb)
            print(f"LoRA check: {len(lb)} lora_B tensors, {nz} non-zero", flush=True)
            if not lb or nz == 0:
                raise SystemExit("adapter did not load (all lora_B are zero): key layout mismatch")
        for name, rows in sets.items():
            t0 = time.time()
            preds = generate(model, tok, rows)
            secs = time.time() - t0
            with open(f"{OUT}/pred_{mode}_{name}.jsonl", "w", encoding="utf-8") as f:
                for p in preds:
                    f.write(json.dumps(p, ensure_ascii=False) + "\n")
            gold = {r["id"]: r for r in rows}
            res = {"model": mode, "test": name, "seconds": round(secs, 1), **score(gold, {p["id"]: p for p in preds})}
            print(json.dumps(res), flush=True)
            results.append(res)
    with open(f"{OUT}/scores.json", "w") as f:
        json.dump(results, f, indent=1)


main()
