"""Write the top of README.md for v3: a new header (what SpecSense is, the training-run summary, the links) and the
v3 block (between <!-- V3:START --> and <!-- V3:END -->). The v2 block and the v1 sections below stay as they are.

usage: python -m specsense.release.readme_v3
Numbers come from results/v3/scores.json; prose from specsense/release/v3_text.py.
"""
from __future__ import annotations

import json
import re

from specsense.release import v3_text as T
from specsense.release.model_card_v3 import IMG, calibration
from specsense.release.runs import RUNS

ROOT = T.c3.ROOT

HEADER = """# SpecSense: a 4B model that knows which specs a buyer will not compromise on

SpecSense reads a short, messy buyer query such as `6w red syska led bulb`, `8gb ram 128gb storage phone`,
`3 phase 5hp motor 1440 rpm` or `5 एचपी सबमर्सिबल पंप सिंगल फेज़`, in English, Hinglish or Hindi. It returns the
product, its category, and every spec in the query **ranked by what the buyer will not compromise on** (`must` >
`near` > `prefer`), each under one canonical name, with a published registry of the other names sellers use. The
scorer adds a **confidence for every part of the answer, read from the model's own token probabilities**.

It is an open-weight LoRA on **Qwen3.5-4B**, built for the *Adaptive Intelligence Challenge* (HackCulture x Adaption
Labs, December 2026): queries invented with **Adaption Invent a Dataset**, labelled with **Adaption Adaptive Data**,
every model trained with **Adaption AutoScientist**.

> **{n} training runs, one change each.** {intro_short}

[![An explained SpecSense answer: query words coloured by the spec they became, the spec table with name, tier and rank probabilities, and invented products ranked for this buyer]({img})]({explorer})

| | Link |
|---|---|
| Model, v3 (Hugging Face) | [suleh/specsense-qwen3.5-4b](https://huggingface.co/suleh/specsense-qwen3.5-4b) (v1, v2 and every run as revisions) |
| Model (Kaggle) | [paraslehana/specsense]({kaggle}) |
| Try it on a free GPU | [notebook (Colab / Kaggle)]({colab}) |
| Explorer: every test query explained, every model | [suleh/specsense-explorer]({explorer}) |
| **All training runs** (one page, one adapter each) | [results/runs](results/runs/README.md) |
| Dataset (train, every test, registry) | [suleh/specsense-buyer-queries]({dataset}) |
| Explainer video (78 s, v1) | [watch]({video}) |
| Dataset dashboard (Adaption Visualize) | [specsense.adaptionlabs.app](https://specsense.adaptionlabs.app) |
| Results | v3: [`results/v3/`](results/v3/) · v2: [`results/v2/`](results/v2/) · v1: [`results/`](results/) |
"""

BLOCK = """<!-- V3:START -->
## SpecSense v3 (December 2026)

### The research: {n} training runs

{intro}

{table}

### v3 results

{headline}

### What v3 changed

{whatsnew}

### An answer, explained

The explorer and the notebook show every answer as a card: each query word coloured by the spec it became, an arrow
to what it was read as, the spec table (canonical name first, then the other names sellers use, each with the model's
probability), the tier with its must / near / prefer split, a chart of which spec the buyer will not compromise on
first, and products invented on the fly and ranked for this buyer. For `6w red syska led bulb` a red 9 W bulb ranks
above a green 6 W one, because colour is `must` and wattage is `near`.
[Open the explorer]({explorer}) or [run your own queries]({colab}).

### Confidence you can check

The confidences are read from the model's token probabilities in one teacher-forced pass over its own answer
([`specsense/confidence.py`](specsense/confidence.py)), not written by the model. Against the gold answers:

{calib}

### What generalises (lessons from {n} runs)

{lessons}

### Limitations

{limits}
<!-- V3:END -->"""


def main():
    s = T.stats()
    lessons = "\n".join(f"{i}. {x}" for i, x in enumerate(T.LESSONS_V2 + T.LESSONS_V3, 1))
    head = HEADER.format(n=s["n"], intro_short=T.intro(short=True).replace(T.RUNS_INDEX, "results/runs/README.md"), img=IMG,
                         explorer=T.EXPLORER, kaggle=T.KAGGLE, colab=T.COLAB, dataset=T.DATASET, video=T.VIDEO)
    block = BLOCK.format(n=s["n"], intro=T.intro().replace(T.RUNS_INDEX, "results/runs/README.md"),
                         table=T.table().replace(T.GH + "/blob/main/", ""), headline=T.headline(),
                         whatsnew=T.WHATSNEW, explorer=T.EXPLORER, colab=T.COLAB, calib=calibration(T.best_key()),
                         lessons=lessons, limits=T.LIMITS)
    p = ROOT / "README.md"
    txt = p.read_text(encoding="utf-8")
    rest = txt[txt.index("<!-- V2:START -->"):]
    rest = rest.replace("## SpecSense v2 (December 2026)", "## SpecSense v2 (previous release, run N)", 1)
    # honesty fix carried into the v2 text: the hard test was written and its labels read by an agent, not by hand
    rest = rest.replace("192 hand-written hard queries, every label read", "192 queries written to probe known failures, "
                        "every label re-read by a reviewer agent")
    p.write_text(head + "\n" + block + "\n\n" + rest, encoding="utf-8")
    print("README:", s["n"], "runs; released", T.best_key(), RUNS[T.best_key()]["change"][:60])


if __name__ == "__main__":
    main()
