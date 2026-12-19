"""Write the Kaggle model page (release/kaggle_model/model-metadata.json) for the v3 release and push it.

usage: python -m specsense.release.kaggle_desc_v3 [--push]
Same story and numbers as the HF card (v3_text + results/v3/scores.json), shortened for Kaggle's four sections plus
the training-run table. --push runs `kaggle models update` from inside the folder with UTF-8 mode on (Windows).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

from specsense.eval import collect_v3 as c3
from specsense.release import v3_text as T
from specsense.release.model_card_v3 import IMG, calibration, recipe
from specsense.release.runs import HF_MODEL, RUNS, hf_url, page_url
from specsense.release.runs_pages import paired

ROOT = c3.ROOT


def runs_table() -> str:
    rel = {v: k for k, v in T.released().items()}
    out = ["| Run | Model | Rows | Ep. | What changed | All 1,378 | All 2,204 | Lesson | Links |",
           "|---|---|---|---|---|---|---|---|---|"]
    for k in T.done():
        r = RUNS[k]
        tag = f" ({rel[k]})" if k in rel else ""
        out.append(f"| **{k}**{tag} | {T.SIZE.get(r['base'], r['base'])} | {r['rows']:,} | {r['epochs']} | {r['change']} | "
                   f"{T.cell(T.f1(k, 'all'))} | {T.cell(T.f1(k, 'all_v3'))} | {r['lesson']} | "
                   f"[page]({page_url(k)}) · [adapter]({hf_url(k)}) |")
    return "\n".join(out)


def description() -> str:
    k = T.best_key()
    st = T.stats()
    sizes = ", ".join(f"{n} on {T.SIZE.get(b, b)}" for b, n in st["base"].items())
    rec, s = recipe(f"run{k}")
    p = paired(k, "N", tests=c3.V3ALL) or (0, 0, 0)
    return f"""# Model Summary
SpecSense reads a short, noisy buyer query (`6w red syska led bulb`, `8gb ram 128gb storage phone`,
`5 एचपी सबमर्सिबल पंप सिंगल फेज़`, Hinglish too) and returns JSON: the product, its leaf category and every spec
**ranked by what the buyer will not compromise on** (`must` > `near` > `prefer`), each under one canonical name, with
a registry of the other names sellers use. A scorer adds a **confidence for every part of the answer, read from the
model's own token probabilities**.

It is a LoRA adapter on Qwen3.5-4B for the Adaptive Intelligence Challenge (HackCulture x Adaption Labs, December
2026): queries invented with Adaption **Invent a Dataset**, labelled with Adaption **Adaptive Data**, every model
trained with Adaption **AutoScientist**. This page holds v3 (run {k}); v1 and v2 are earlier versions of the same
instance.

**{st['n']} training runs, one change each** ({sizes}): every run is a complete fine-tune that changes one thing from
its parent (data, output format, epochs, learning rate or model size), scored with the same code on the same held-out
tests. v3 − v2 over the seven core tests (2,204 rows): **{p[0]:+.1f}** value F1 (paired bootstrap 95% CI {p[1]:+.1f} to
{p[2]:+.1f}). [All training runs, one page and one adapter each]({T.RUNS_INDEX}).

![An explained SpecSense answer]({IMG})

- Hugging Face model (card, usage code, every run as a branch): https://huggingface.co/{HF_MODEL}
- Explorer (every test query explained, every model): {T.EXPLORER}
- Notebook (run it, with confidence and the explained card): {T.COLAB}
- Dataset: {T.DATASET} · Code and results: {T.GH}
- Explainer video (78 s, v1): {T.VIDEO}

# Model Characteristics
Base `Qwen/Qwen3.5-4B`, PEFT LoRA. {rec} Output: compact JSON, one name per spec in priority order; `expand()` (in the
usage code) adds the rank and the other names from `registry.json`. Greedy decoding with the instruction from the
model card. Fits one 16 GB GPU in bf16/fp16.

# Data Overview
{T.DATA_TABLE}

Test queries are removed from training by id and normalised text; the universe test's products never appear in
training. Labels come from Adaptive Data under our JSON Blueprint, then our validator and key canonicaliser; the tests
were re-read against the labelling rules by a reviewer agent that never saw a model output.

# Evaluation Results
Spec value F1 (%), Kaggle GPU (2x T4), greedy, the same prompt for every model:

{T.headline()}

Confidence (read from token probabilities, checked against the gold answers):

{calibration(k)}

## Training runs

{runs_table()}

## Limitations

{T.LIMITS}
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--push", action="store_true")
    a = ap.parse_args()
    p = ROOT / "release/kaggle_model/model-metadata.json"
    m = json.loads(p.read_text(encoding="utf-8"))
    m["subtitle"] = "Buyer-query specs ranked by what the buyer will not compromise on (Qwen3.5-4B LoRA)"
    m["description"] = description()
    p.write_text(json.dumps(m, indent=1, ensure_ascii=False), encoding="utf-8")
    print("wrote", p, len(m["description"]), "chars; v3 = run", T.best_key())
    if a.push:
        kaggle = str(Path(sys.executable).parent / "kaggle")
        env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
        r = subprocess.run([kaggle, "models", "update", "-p", "."], capture_output=True, text=True, cwd=p.parent,
                           env=env, encoding="utf-8")
        print("Kaggle:", (r.stdout + r.stderr).strip()[-400:])


if __name__ == "__main__":
    main()
