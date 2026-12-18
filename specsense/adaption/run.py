"""SpecSense on Adaption Labs: every platform step as one reproducible command.

  python -m specsense.adaption.run models                       # list AutoScientist base models
  python -m specsense.adaption.run upload-label FILE [--max-rows N] [--estimate]
                                                                # upload real queries, adapt with the SpecSense Blueprint
  python -m specsense.adaption.run status DATASET_ID            # status + evaluation
  python -m specsense.adaption.run download DATASET_ID OUT.jsonl
  python -m specsense.adaption.run upload-raw FILE              # training-ready prompt/completion rows (raw mode)
  python -m specsense.adaption.run train DATASET_ID [--model google/gemma-3-4b-it] [--iters 3]
  python -m specsense.adaption.run run-status RUN_ID
  python -m specsense.adaption.run download-model RUN_ID OUT.tgz

Reads ADAPTION_API_KEY from .env (git-ignored). Every launch is logged to runs/adaption_log.jsonl.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")
LOG = ROOT / "runs" / "adaption_log.jsonl"
BLUEPRINT = (Path(__file__).parent / "blueprint.md").read_text(encoding="utf-8")


def client():
    from adaption import Adaption
    if not os.environ.get("ADAPTION_API_KEY", "").startswith("pt_"):
        sys.exit("ADAPTION_API_KEY missing: add it to .env")
    return Adaption()


def log(event: str, **kw) -> None:
    LOG.parent.mkdir(exist_ok=True)
    rec = {"at": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "event": event, **kw}
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, default=str) + "\n")
    print(json.dumps(rec, default=str, indent=1))


def dump(obj) -> dict:
    return obj.model_dump(exclude_none=True) if hasattr(obj, "model_dump") else dict(obj)


def wait_rows(c, dataset_id: str) -> int:
    while True:
        st = c.datasets.get_status(dataset_id)
        if st.status == "failed":
            sys.exit(f"ingestion failed: {st.error_data}")
        if st.row_count is not None:
            return st.row_count
        time.sleep(5)


def cmd_models(a):
    c = client()
    for m in c.autoscientist.list_models().models:
        print(json.dumps(dump(m), default=str))


def cmd_upload_label(a):
    c = client()
    if a.dataset_id:
        did = a.dataset_id
    else:
        ds = c.datasets.upload_file(a.file, name=a.name) if a.name else c.datasets.upload_file(a.file)
        did = ds.dataset_id
        rows = wait_rows(c, did)
        log("uploaded", dataset_id=did, file=a.file, rows=rows)
    kw = dict(
        column_mapping={"prompt": "prompt"},
        recipe_specification={"recipes": {"deduplication": True, "prompt_rephrase": False, "reasoning_traces": False}},
        brand_controls={"blueprint": (Path(__file__).parent / a.blueprint).read_text(encoding="utf-8")
                        if a.blueprint else BLUEPRINT},
    )
    if a.max_rows:
        kw["job_specification"] = {"max_rows": a.max_rows}
    est = c.datasets.adapt(did, estimate=True, **kw)
    log("adapt-estimate", dataset_id=did, estimate=dump(est))
    if a.estimate:
        return
    run = c.datasets.adapt(did, **kw)
    log("adapt-launched", dataset_id=did, run=dump(run))


def cmd_status(a):
    c = client()
    st = c.datasets.get_status(a.dataset_id)
    print(json.dumps(dump(st), default=str, indent=1))
    try:
        ev = c.datasets.get_evaluation(a.dataset_id)
        print(json.dumps(dump(ev), default=str, indent=1))
    except Exception as e:  # evaluation may not exist yet
        print("evaluation:", e)


def cmd_download(a):
    c = client()
    c.datasets.download(a.dataset_id, file_format="jsonl").write_to_file(a.out)
    log("dataset-downloaded", dataset_id=a.dataset_id, out=a.out)


def cmd_upload_raw(a):
    c = client()
    ds = c.datasets.upload_file(a.file, processing_mode="raw",
                                column_mapping={"prompt": "prompt", "completion": "completion"})
    rows = wait_rows(c, ds.dataset_id)
    log("uploaded-raw", dataset_id=ds.dataset_id, file=a.file, rows=rows)


def cmd_train(a):
    c = client()
    kw = {"dataset_id": a.dataset_id, "model": a.model, "training_method": "instruction",
          "column_mapping": {"prompt": "original_prompt", "completion": "original_completion"},
          "augmentation_domain_rows": 0, "augmentation_general_rows": 0,
          "max_iterations": a.iters,
          # the model belongs in the key: without it a 2B run on the same data returned the existing 4B run
          "idempotency_key": f"specsense-{a.dataset_id}-{a.iters}-{a.lr or 'auto'}" + (f"-e{a.epochs}" if a.epochs != 4 else "")
          + ("" if a.model == "Qwen/Qwen3.5-4B" else "-" + a.model.split("/")[-1])}
    if a.target:
        kw["target_win_rate"] = a.target
    if a.voucher:
        kw["voucher"] = a.voucher
    if a.lr:
        # Released run C: AutoScientist's own recipe from run A, with the learning rate it found (1e-4) fixed.
        # Without --lr, AutoScientist picks the hyperparameters and may stop at the first iteration that clears
        # its target (run B stopped at 1e-5 and under-fit).
        kw["hyperparams"] = {
            "training_type": "lora", "n_epochs": a.epochs, "learning_rate": a.lr, "batch_size": "max",
            "lora_r": 32, "lora_alpha": 64, "lora_dropout": 0.0,
            "lora_trainable_modules": "k_proj,up_proj,o_proj,q_proj,down_proj,v_proj,gate_proj",
            "lr_scheduler_type": "cosine", "min_lr_ratio": 0.1, "scheduler_num_cycles": 0.5,
            "warmup_ratio": 0.06, "max_grad_norm": 1.0, "weight_decay": 0.01, "train_on_inputs": False}
    run = c.autoscientist.create(**kw)
    log("autoscientist-launched", run=dump(run))


def cmd_run_status(a):
    c = client()
    r = c.autoscientist.get(a.run_id)
    print(json.dumps(dump(r), default=str, indent=1))


def cmd_download_model(a):
    c = client()
    r = c.autoscientist.get(a.run_id)
    if not r.download_available:
        sys.exit(f"not downloadable yet: {r.status}")
    with c.autoscientist.with_streaming_response.download(a.run_id) as resp:
        resp.stream_to_file(a.out)
    log("model-downloaded", run_id=a.run_id, out=a.out, best_win_rate=r.best_win_rate)


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("models").set_defaults(f=cmd_models)
    p = sp.add_parser("upload-label"); p.add_argument("file"); p.add_argument("--name"); p.add_argument("--max-rows", type=int)
    p.add_argument("--estimate", action="store_true"); p.add_argument("--dataset-id")
    p.add_argument("--blueprint", help="blueprint file next to run.py (v2 broad data: blueprint_v2.md)")
    p.set_defaults(f=cmd_upload_label)
    p = sp.add_parser("status"); p.add_argument("dataset_id"); p.set_defaults(f=cmd_status)
    p = sp.add_parser("download"); p.add_argument("dataset_id"); p.add_argument("out"); p.set_defaults(f=cmd_download)
    p = sp.add_parser("upload-raw"); p.add_argument("file"); p.set_defaults(f=cmd_upload_raw)
    p = sp.add_parser("train"); p.add_argument("dataset_id"); p.add_argument("--model", default="Qwen/Qwen3.5-4B")
    p.add_argument("--iters", type=int, default=3); p.add_argument("--target", type=float)
    p.add_argument("--lr", type=float, help="fix the learning rate (run C: 1e-4) instead of letting AutoScientist pick")
    p.add_argument("--epochs", type=int, default=4, help="epochs with --lr (batch 'max' keeps steps per epoch fixed)")
    p.add_argument("--voucher", help="Adaption voucher code, if you have one"); p.set_defaults(f=cmd_train)
    p = sp.add_parser("run-status"); p.add_argument("run_id"); p.set_defaults(f=cmd_run_status)
    p = sp.add_parser("download-model"); p.add_argument("run_id"); p.add_argument("out"); p.set_defaults(f=cmd_download_model)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
