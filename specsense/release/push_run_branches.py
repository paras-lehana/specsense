"""Put every training run's adapter on its own branch of the Hugging Face model repo (run-a, run-b, ...).

usage: python -m specsense.release.push_run_branches [A,B,...]     (default: every run with a local adapter)
Each branch starts from the repo's first commit (so it holds only that run's files) and gets: the adapter, its
tokenizer files and trainer_state.json, the run's synonym registry (compact-format runs) and a run card built from
results/runs/run-<x>.md. main keeps the released model. Needs HF_TOKEN.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from huggingface_hub import CommitOperationAdd, HfApi

from specsense.release.runs import GH, HF_MODEL, RUNS, branch

ROOT = Path(__file__).resolve().parents[2]
FILES = ("adapter_config.json", "adapter_model.safetensors", "chat_template.jinja", "special_tokens_map.json",
         "tokenizer.json", "tokenizer_config.json", "trainer_state.json")
BASES = {"Qwen3.5-4B": "Qwen/Qwen3.5-4B", "Qwen3.5-2B": "Qwen/Qwen3.5-2B", "Qwen3.5-9B": "Qwen/Qwen3.5-9B"}


def card(key: str) -> str:
    m = RUNS[key]
    page = (ROOT / f"results/runs/{branch(key)}.md").read_text(encoding="utf-8")
    page = page.replace("(README.md)", f"({GH}/blob/main/results/runs/README.md)")
    page = page.replace(f"(logs/{branch(key)}.log)", f"({GH}/blob/main/results/runs/logs/{branch(key)}.log)")
    for k in RUNS:
        page = page.replace(f"({branch(k)}.md)", f"({GH}/blob/main/results/runs/{branch(k)}.md)")
    head = ("---\nlicense: apache-2.0\nlibrary_name: peft\n"
            f"base_model: {BASES[m['base']]}\npipeline_tag: text-generation\n"
            "tags:\n- specsense\n- lora\n- product-search\n- attribute-extraction\n- experiment\n---\n\n")
    note = (f"> **This branch holds training run {key}, one of the SpecSense experiments.** The released model is on "
            f"[`main`](https://huggingface.co/{HF_MODEL}); every run is compared in the "
            f"[training-run table]({GH}/blob/main/results/runs/README.md).\n\n")
    use = ("\n## Load this run\n\n```python\nfrom peft import PeftModel\nfrom transformers import AutoModelForImageTextToText\n"
           f"base = AutoModelForImageTextToText.from_pretrained(\"{BASES[m['base']]}\", torch_dtype=\"auto\", device_map=\"auto\")\n"
           f"model = PeftModel.from_pretrained(base, \"{HF_MODEL}\", revision=\"{branch(key)}\")\n```\n")
    if m["fmt"] == "compact":
        use += ("\nThis run writes the compact format (one name per spec, ranked by order). `registry.json` on this "
                "branch adds the other names sellers use (`specsense.schema.expand_label`).\n")
    return head + note + page + use


def main():
    api, tok = HfApi(), os.environ["HF_TOKEN"]
    keys = sys.argv[1].split(",") if len(sys.argv) > 1 else [k for k in RUNS if (ROOT / f"models/run{k}/adapter_model.safetensors").exists()]
    first = list(api.list_repo_commits(HF_MODEL, token=tok))[-1].commit_id
    have = {b.name for b in api.list_repo_refs(HF_MODEL, token=tok).branches}
    for k in keys:
        src = ROOT / f"models/run{k}"
        if not (src / "adapter_model.safetensors").exists():
            print(k, "no adapter", flush=True)
            continue
        if branch(k) not in have:
            api.create_branch(HF_MODEL, branch=branch(k), revision=first, token=tok)
        ops = [CommitOperationAdd(f, str(src / f)) for f in FILES if (src / f).exists()]
        reg = ROOT / f"runs/kaggle_work/registry_{k}.json"
        if RUNS[k]["fmt"] == "compact" and reg.exists():
            ops.append(CommitOperationAdd("registry.json", str(reg)))
        ops.append(CommitOperationAdd("README.md", card(k).encode("utf-8")))
        info = api.create_commit(HF_MODEL, operations=ops, revision=branch(k), token=tok,
                                 commit_message=f"Run {k}: {RUNS[k]['change']}"[:200])
        print(k, branch(k), info.oid[:8], flush=True)


if __name__ == "__main__":
    main()
