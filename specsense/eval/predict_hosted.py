"""Run a hosted model (Adaption Responses API) zero-shot over a test file with the SpecSense prompt.

usage: python -m specsense.eval.predict_hosted data/synthetic/test.jsonl gemma-4-31b-it runs/pred/gemma-4-31b-it.synthetic.jsonl
         [--blueprint]   # also give the model the full SpecSense Blueprint (rules + examples) as instructions

Reference baselines only: these are large hosted models, not the model we release.
"""
from __future__ import annotations

import argparse
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")


def main():
    from adaption import Adaption
    ap = argparse.ArgumentParser()
    ap.add_argument("gold")
    ap.add_argument("model")
    ap.add_argument("out")
    ap.add_argument("--blueprint", action="store_true")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--limit", type=int, default=0, help="first N rows only (hosted calls are slow)")
    a = ap.parse_args()
    c = Adaption()
    rows = [json.loads(l) for l in open(a.gold, encoding="utf-8") if l.strip()]
    rows = rows[:a.limit] if a.limit else rows
    instr = (ROOT / "specsense/adaption/blueprint.md").read_text(encoding="utf-8") if a.blueprint else None
    cost = [0.0]

    def one(r):
        for attempt in range(4):
            try:
                kw = dict(model=a.model, input=r["prompt"], temperature=0, max_output_tokens=900)
                if instr:
                    kw["instructions"] = instr
                resp = c.responses.create(**kw)
                u = getattr(resp, "usage", None)
                if u is not None and getattr(u, "cost", None):
                    cost[0] += u.cost
                return {"id": r["id"], "output": resp.output_text}
            except Exception as e:  # retry transient errors
                err = str(e)
                time.sleep(2 * (attempt + 1))
        return {"id": r["id"], "output": "", "error": err}

    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with ThreadPoolExecutor(a.workers) as ex, open(a.out, "w", encoding="utf-8") as f:
        for i, fut in enumerate(as_completed([ex.submit(one, r) for r in rows]), 1):
            f.write(json.dumps(fut.result(), ensure_ascii=False) + "\n")
            f.flush()
            if i % 20 == 0:
                print(f"{a.model}: {i}/{len(rows)} {time.time()-t0:.0f}s", flush=True)
    print(f"{a.model}: {len(rows)} rows in {time.time()-t0:.0f}s, cost ${cost[0]:.4f}")


if __name__ == "__main__":
    main()
