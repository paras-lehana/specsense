"""Shared text for the v3 release: the training-run research summary, its comparison table, the headline table and
the links. One source for the README (readme_v3), the model card (model_card_v3), the Kaggle model page and
docs/submission.md, so every page tells the same story with the same numbers.

A *training run* is one complete LoRA fine-tune (its own data, settings and adapter), not an epoch or a step.
Reads specsense/release/runs.py and results/v3/scores.json (python -m specsense.eval.collect_v3).
"""
from __future__ import annotations

from specsense.eval import collect_v3 as c3
from specsense.release.runs import GH, HF_MODEL, ORDER, RUNS, hf_url, page_url
from specsense.release.runs_pages import scores, train_stats

RUNS_INDEX = f"{GH}/blob/main/results/runs/README.md"
EXPLORER = "https://huggingface.co/spaces/suleh/specsense-explorer"
EXPLORER_DIRECT = "https://suleh-specsense-explorer.static.hf.space/index.html"
DATASET = "https://huggingface.co/datasets/suleh/specsense-buyer-queries"
KAGGLE = "https://www.kaggle.com/models/paraslehana/specsense"
COLAB = "https://colab.research.google.com/github/paras-lehana/specsense/blob/main/notebooks/try_specsense.ipynb"
VIDEO = "https://huggingface.co/spaces/suleh/specsense-explorer/resolve/main/specsense-explainer.mp4"
TESTS = [  # key, short name, what it measures
    ("universe", "Universe", "invented queries on products held out of training, 12 industries, known confusions"),
    ("amazon", "Amazon", "real English shopping queries (Amazon ESCI), labelled under our Blueprint"),
    ("broad", "Broad", "468 invented queries across 35 industries, 290 on 84 unseen products"),
    ("hard", "Hard", "192 queries written to probe known failures: cue words, look-alike numbers, negations, long messages"),
    ("hindi", "Hindi", "119 natural queries, 90 in Devanagari and 29 in Hinglish"),
    ("real", "Real", "199 real buyer queries from a large Indian B2B marketplace (motors)"),
    ("synthetic", "Synthetic", "400 rule-labelled queries over 26 product types (the v1 test)"),
]
SIZE = {"Qwen3.5-2B": "2B", "Qwen3.5-4B": "4B", "Qwen3.5-9B": "9B"}


def done() -> list:
    """Runs with results (in catalogue order), the base model excluded."""
    sc = scores()
    return [k for k in ORDER if "(running)" not in RUNS[k]["lesson"] and k in sc]


def released() -> dict:
    """{'v1': 'C', 'v2': 'N', 'v3': <key>} from the catalogue."""
    return {r["release"]: k for k, r in RUNS.items() if r.get("release")}


def best_key() -> str:
    return released().get("v3", c3.RELEASED_KEY)


def stats() -> dict:
    ks = done()
    by = lambda f: {v: sum(1 for k in ks if RUNS[k][f] == v) for v in dict.fromkeys(RUNS[k][f] for k in ks)}  # noqa: E731
    return {"n": len(ks), "phase": by("phase"), "base": by("base"), "first": RUNS[ks[0]]["date"] if ks else "",
            "last": RUNS[ks[-1]]["date"] if ks else ""}


CHECKED_FIRST = {"universe": "universe_checked", "amazon": "amazon_checked"}  # v3 tests: agent-checked gold wins


def row(key: str, test: str):
    sc = scores().get(key, {})
    return sc.get(CHECKED_FIRST.get(test, "")) or sc.get(test)


def f1(key: str, test: str):
    r = row(key, test)
    return None if not r else r.get("value_f1")


def cell(v, bold=False) -> str:
    if v is None:
        return "–"
    s = f"{v:.1f}"
    return f"**{s}**" if bold else s


def intro(short: bool = False) -> str:
    s = stats()
    sizes = ", ".join(f"{n} on {SIZE.get(b, b)}" for b, n in s["base"].items())
    rel = released()
    text = (f"**SpecSense is the result of {s['n']} training runs** ({sizes}): each a complete LoRA fine-tune with "
            f"Adaption AutoScientist that changes one thing from its parent (data, output format, epochs, learning "
            f"rate or model size) and is scored with the same code on the same held-out tests. "
            f"v1 = run {rel.get('v1', 'C')}, v2 = run {rel.get('v2', 'N')}"
            + (f", v3 = run {rel['v3']}" if "v3" in rel else "") + ". "
            f"Every run has its own page (data, settings, every metric, a paired bootstrap against its parent, the "
            f"evaluation log) and its own adapter on a Hugging Face branch: [all training runs]({RUNS_INDEX}).")
    if short:  # one line for page headers
        vs = f"v1 = run {rel.get('v1', 'C')}, v2 = run {rel.get('v2', 'N')}" + (f", v3 = run {rel['v3']}" if "v3" in rel else "")
        return (f"Each is a complete LoRA fine-tune with Adaption AutoScientist that changes one thing from its parent "
                f"and is scored on the same held-out tests ({sizes}; {vs}). "
                f"[Every run, with its own page, scores and adapter]({RUNS_INDEX}).")
    return text + ("\n\nValue F1 is the share of spec values found, unit-aware (%). *All 1,378* pools the five tests "
                   "every run since v2 was scored on; *Universe* and *Amazon* are the v3 tests.")


def table(keys=None, compact: bool = True) -> str:
    """The training-run comparison table, every cell linked to its page and adapter."""
    keys = keys or done()
    rel = {v: k for k, v in released().items()}
    if compact:
        head = "| Run | Base | Rows | Ep. | What changed | All 1,378 | Universe | Amazon | Lesson | |"
        out = [head, "|---|---|---|---|---|---|---|---|---|---|"]
    best = max((k for k in keys), key=lambda k: f1(k, "all") or 0)
    for k in keys:
        r = RUNS[k]
        name = f"[**{k}**]({page_url(k)})" + (f" ({rel[k]})" if k in rel else "")
        out.append(f"| {name} | {SIZE.get(r['base'], r['base'])} | {r['rows']:,} | {r['epochs']} | {r['change']} | "
                   f"{cell(f1(k, 'all'), k == best)} | {cell(f1(k, 'universe'))} | {cell(f1(k, 'amazon'))} | "
                   f"{r['lesson']} | [adapter]({hf_url(k)}) |")
    out.append(f"| base | 4B | – | – | Qwen3.5-4B, no fine-tuning | {cell(f1('base', 'all'))} | "
               f"{cell(f1('base', 'universe'))} | {cell(f1('base', 'amazon'))} | "
               f"knows products, ignores the schema | |")
    return "\n".join(out)


def headline(cols=("base", "C", "N", None)) -> str:
    """Per-test value F1: base → v1 → v2 → v3."""
    v3 = best_key()
    keys = [k or v3 for k in cols]
    names = {"base": "Base Qwen3.5-4B", "C": "v1 (run C)", "N": "v2 (run N)", v3: f"**v3 (run {v3})**"}
    out = ["| Test | " + " | ".join(names.get(k, f"run {k}") for k in keys) + " |", "|---|" + "---|" * len(keys)]
    for t, name, _ in TESTS:
        vals = [f1(k, t) for k in keys]
        if vals[-1] is None:
            continue
        n = row(v3, t)["n"]
        out.append(f"| {name} ({n:,}) | " + " | ".join(cell(v, k == v3) for k, v in zip(keys, vals)) + " |")
    allv = [f1(k, "all") for k in keys]
    out.append("| **All 1,378** (five v2 tests pooled) | " + " | ".join(cell(v, k == v3) for k, v in zip(keys, allv)) + " |")
    return "\n".join(out)


def eval_loss(key: str):
    return train_stats(key).get("eval_loss")


if __name__ == "__main__":
    print(intro(), "\n")
    print(table(), "\n")
    print(headline())


# ---- prose shared by the README, the model card, the Kaggle page and the submission (filled from the v3 results)
WHATSNEW = "_pending_"
DATA_TABLE = "_pending_"
LIMITS = "_pending_"
LINEAGE = "_pending_"
DECK_CHANGES = ["_pending_"]  # 3-4 short bullets for the deck's v3 results slide
DECK_NEXT = ["_pending_"]  # 3 short "next" bullets
LESSONS_V2 = [
    "**Plan synthetic data by skill, not by product.** Industry clusters plus batches for hard cases, Hindi and long "
    "messages, with a held-out test for each claim. Broad invented data was the single biggest lever (+14 on broad).",
    "**A generator writes queries, not labels.** Invent ignored the JSON contract and length instructions (a 'long' "
    "batch came back with a median of 8 words). We used it for queries and labelled with Adaptive Data under a "
    "Blueprint; long and Hindi rows came from label-preserving rewrites.",
    "**A smaller output format trains better.** One name per spec, rank from order, synonyms in a registry: +1.5 to "
    "+3.6 points on the same data and 40% fewer output tokens.",
    "**When the data grows and the step count does not, add epochs.** The trainer kept the optimiser steps fixed, so "
    "new data looked like noise at 4 epochs; 6 and 8 epochs added 2.0 and 2.7 points (paired bootstrap, CI excludes 0).",
    "**Keep the old test's data.** Cutting the v1 synthetic rows cost 8 points on the v1 test.",
    "**A domain catalogue helps its own domain, and only a little.** Marketplace spec-master titles raised the motor "
    "test and nothing else once trained long enough; their spec names are better used to pick canonical keys.",
    "**Test each script separately.** Hinglish scores near English; Devanagari does not (77 vs 88), and full-Devanagari "
    "rewrites did not fix it: the misses are unknown transliterations.",
    "**Past 4B, size did not help; data did.** Same data and recipe: 2B 86.0, 4B 89.8, 9B 89.8 at 2.5x the GPU time.",
]
LESSONS_V3 = [
    "**Cleaner labels did not move the score.** A reviewer agent re-read the tests against the labelling rules; we "
    "fixed the same error patterns in training by rule (run R). The model fitted them (eval loss 0.058 to 0.044) but "
    "scored the same (-0.4, CI -1.1 to +0.2), and lost 1.9 on the real test, whose silver labels keep the old patterns.",
    "**A higher learning rate fits the easy rows, not the hard ones.** Run S (2e-4) gained 1.5 on rule-made synthetic "
    "queries, nothing elsewhere, and over-fitted by the last epoch (eval loss 0.041 to 0.052). 1e-4 stays.",
    "**Confidence from token probabilities is worth showing.** Values the model gives at least 90% are right 94% of "
    "the time; below 90%, 68%. Which spec comes first is the least honest part (expected calibration error 0.15).",
]  # T/U lessons appended when they are scored
