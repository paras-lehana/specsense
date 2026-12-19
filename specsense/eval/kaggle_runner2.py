# SpecSense evaluation runner v2 (Kaggle, 2x T4). Built into one kernel by specsense/eval/build_kaggle_kernel2.py,
# which prepends schema.py and score.py and fills CONFIG.
# - data parallel: one full model copy per GPU (each T4 holds the 4B model in fp16), rows split between them;
#   about 2x faster than one model split across both GPUs. CONFIG split=true (9B+ bases, which do not fit one
#   T4 in fp16) runs one worker with the model spread over both GPUs instead
# - several models per job: base and any number of LoRA adapters (HF repo ids or folders in an attached dataset)
# - test sets come from an attached Kaggle dataset (tests/*.jsonl) so work-in-progress sets stay private
# - a model with "format": "compact" gets the format-v2 prompt (built from the query); its predictions are expanded
#   to format v1 with the registry (registry*.json in an attached dataset) so the same scorer applies
# - CONFIG confidence=[tests] (or ["all"]) also scores each compact output by teacher forcing (confidence.py):
#   value, key-name, tier and rank probabilities from the model's own logits, saved as "conf" on each prediction
import base64
import glob
import json
import os
import subprocess
import sys
import time

CONFIG = json.loads(r'''__CONFIG__''')
SELF_B64 = "__SELF_B64__"  # this whole script, so the notebook can start one worker process per GPU
OUT = "/kaggle/working" if os.path.isdir("/kaggle/working") else "."
BATCH = 24


def find_tests():
    tests = {}
    for pat in CONFIG["test_globs"]:
        for p in sorted(glob.glob(pat, recursive=True)):
            name = os.path.basename(p).replace(".jsonl", "").replace("test_", "", 1)
            if CONFIG.get("tests") and name not in CONFIG["tests"]:
                continue
            rows = [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
            lim = int(CONFIG.get("limit", 0))
            tests[name] = rows[:lim] if lim > 0 else rows
    return tests


def prompt_for(m, r):
    return build_prompt_v2(r["query"]) if m.get("format") == "compact" else r["prompt"]


def load_registry(m):
    name = m.get("registry", "registry.json")
    hits = glob.glob(f"/kaggle/input/**/{name}", recursive=True) or glob.glob(name)
    return json.load(open(hits[0], encoding="utf-8")) if hits else {"global": {}, "by_category": {}}


def resolve_adapter(spec):
    if not spec:
        return ""
    hits = glob.glob(f"/kaggle/input/**/{spec}/adapter_config.json", recursive=True)
    if hits:
        return os.path.dirname(hits[0])
    from huggingface_hub import snapshot_download
    repo, _, rev = spec.partition("@")  # "user/repo@run-c" loads a Hugging Face branch
    return snapshot_download(repo, revision=rev or None)


def worker(gpu: int, nworkers: int):
    import torch
    from transformers import AutoModelForImageTextToText, AutoTokenizer
    base = CONFIG["base"]
    tests = find_tests()
    time.sleep(60 * gpu)  # stagger start-up: parallel first loads race on shared caches
    tok = AutoTokenizer.from_pretrained(base)
    tok.padding_side = "left"
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    dmap = "auto" if CONFIG.get("split") else {"": 0}
    for m in CONFIG["models"]:
        t_load = time.time()
        try:  # hub kernels verify signatures in a shared cache; two workers at once collide (seen 2026-12-18)
            model = AutoModelForImageTextToText.from_pretrained(base, torch_dtype=torch.float16, device_map=dmap,
                                                                use_kernels=False)
        except TypeError:
            model = AutoModelForImageTextToText.from_pretrained(base, torch_dtype=torch.float16, device_map=dmap)
        if m["adapter"]:
            from peft import PeftModel
            model = PeftModel.from_pretrained(model, resolve_adapter(m["adapter"]))
            lb = [p for n, p in model.named_parameters() if "lora_B" in n]
            nz = sum(int(p.detach().abs().sum().item() > 0) for p in lb)
            print(f"[gpu{gpu}] {m['name']}: {len(lb)} lora_B, {nz} non-zero", flush=True)
            if not lb or nz == 0:
                raise SystemExit("adapter did not load")
        model.eval()
        print(f"[gpu{gpu}] {m['name']} loaded in {time.time() - t_load:.0f}s", flush=True)
        reg = load_registry(m)
        for tname, rows in tests.items():
            conf = CONFIG.get("confidence") or []
            do_conf = m.get("format") == "compact" and ("all" in conf or tname in conf)
            mine = rows[gpu::nworkers]
            mine = sorted(mine, key=lambda r: len(prompt_for(m, r)))  # less padding per batch
            t0 = time.time()
            out_path = f"{OUT}/part_{m['name']}_{tname}_{gpu}.jsonl"
            with open(out_path, "w", encoding="utf-8") as f:
                for i in range(0, len(mine), BATCH):
                    chunk = mine[i:i + BATCH]
                    texts = [tok.apply_chat_template([{"role": "user", "content": prompt_for(m, r)}], tokenize=False,
                                                     add_generation_prompt=True, enable_thinking=False) for r in chunk]
                    enc = tok(texts, return_tensors="pt", padding=True).to(model.device)
                    with torch.no_grad():
                        out = model.generate(**enc, max_new_tokens=int(CONFIG.get("max_new", 640)), do_sample=False,
                                             pad_token_id=tok.pad_token_id)
                    for r, o, text in zip(chunk, out, texts):
                        rec = {"id": r["id"], "output": tok.decode(o[enc["input_ids"].shape[1]:],
                                                                   skip_special_tokens=True)}
                        if do_conf:
                            try:
                                obj = parse_output(rec["output"])
                                if isinstance(obj, dict):
                                    js = jobs(rec["output"], names_from_registry(obj, reg))
                                    pids = tok(text, add_special_tokens=False)["input_ids"]
                                    rec["conf"] = assemble(rec["output"], js, score_jobs(
                                        model, tok, pids, js, batch=int(CONFIG.get("conf_batch", 4))))
                            except Exception as e:  # never lose a prediction to a confidence failure
                                rec["conf_error"] = repr(e)[:300]
                        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    f.flush()
            print(f"[gpu{gpu}] {m['name']} {tname}: {len(mine)} rows in {time.time() - t0:.0f}s", flush=True)
        del model
        torch.cuda.empty_cache()


def main():
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "transformers>=4.57", "peft>=0.17",
                    "accelerate", "huggingface_hub"], check=False)
    import torch
    for root, dirs, files in list(os.walk("/kaggle/input"))[:40]:
        print("INPUT", root, files[:8], flush=True)
    ngpu = max(1, torch.cuda.device_count())
    n = 1 if CONFIG.get("split") else ngpu
    t0 = time.time()
    from huggingface_hub import snapshot_download  # warm the cache once, before the workers start
    snapshot_download(CONFIG["base"])
    for m in CONFIG["models"]:
        if m["adapter"] and "/" in m["adapter"]:
            repo, _, rev = m["adapter"].partition("@")
            snapshot_download(repo, revision=rev or None)
    wpath = f"{OUT}/worker.py"
    with open(wpath, "w", encoding="utf-8") as f:
        f.write(base64.b64decode(SELF_B64).decode("utf-8"))
    procs = []
    for g in range(n):
        vis = ",".join(map(str, range(ngpu))) if CONFIG.get("split") else str(g)
        env = dict(os.environ, CUDA_VISIBLE_DEVICES=vis, SPECSENSE_WORKER=str(g), SPECSENSE_NWORKERS=str(n))
        procs.append(subprocess.Popen([sys.executable, wpath], env=env))
    codes = [p.wait() for p in procs]
    print("workers exited", codes, f"{time.time() - t0:.0f}s", flush=True)
    tests = find_tests()
    results = []
    for m in CONFIG["models"]:
        for tname, rows in tests.items():
            preds = []
            for p in glob.glob(f"{OUT}/part_{m['name']}_{tname}_*.jsonl"):
                preds += [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
            with open(f"{OUT}/pred_{m['name']}_{tname}.jsonl", "w", encoding="utf-8") as f:
                for p in preds:
                    f.write(json.dumps(p, ensure_ascii=False) + "\n")
            if m.get("format") == "compact":
                reg = load_registry(m)
                for p in preds:
                    obj = parse_output(p["output"])
                    p["raw_output"] = p["output"]
                    if isinstance(obj, dict):
                        p["output"] = dumps(expand_label(obj, reg))
                with open(f"{OUT}/pred_{m['name']}_{tname}.jsonl", "w", encoding="utf-8") as f:
                    for p in preds:
                        f.write(json.dumps(p, ensure_ascii=False) + "\n")
            gold = {r["id"]: r for r in rows}
            res = {"model": m["name"], "test": tname, **score(gold, {p["id"]: p for p in preds})}
            print(json.dumps(res), flush=True)
            results.append(res)
    for p in glob.glob(f"{OUT}/part_*.jsonl"):
        os.remove(p)
    with open(f"{OUT}/scores.json", "w") as f:
        json.dump(results, f, indent=1)


if os.environ.get("SPECSENSE_WORKER"):
    worker(int(os.environ["SPECSENSE_WORKER"]), int(os.environ.get("SPECSENSE_NWORKERS", "1")))
else:
    main()
