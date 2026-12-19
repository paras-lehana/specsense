"""Shared text for the v3 release: the training-run research summary, its comparison table, the headline table and
the links. One source for the README (readme_v3), the model card (model_card_v3), the Kaggle model page and
docs/submission.md, so every page tells the same story with the same numbers.

A *training run* is one complete LoRA fine-tune (its own data, settings and adapter), not an epoch or a step.
Reads specsense/release/runs.py and results/v3/scores.json (python -m specsense.eval.collect_v3).
"""
from __future__ import annotations

import json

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
    ("universe2", "Universe 2", "invented queries on products held out of training, 8 more industry families"),
    ("amazon", "Amazon", "real English shopping queries (Amazon ESCI), labelled under our Blueprint"),
    ("broad", "Broad", "466 invented queries across 35 industries (v2's test of breadth)"),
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


CHECKED_FIRST = {t: f"{t}_checked" for t in ("universe", "universe2", "amazon", "broad", "hard", "hindi")}  # agent-checked gold wins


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
                   "every run since v2 was scored on; *Universe*, *Universe 2* and *Amazon* are the v3 tests of products and "
                   "queries no training row covers; *All 2,204* pools the seven core tests (every v3 run was scored on them), with the "
                   "agent-checked labels where a test has them, and is what v3 runs are chosen on (*Universe 2* came with "
                   "run W and is reported on its own). The best value in each row of the results table is in bold.")


def table(keys=None, compact: bool = True) -> str:
    """The training-run comparison table, every cell linked to its page and adapter."""
    keys = keys or done()
    rel = {v: k for k, v in released().items()}
    if compact:
        head = "| Run | Base | Rows | Ep. | What changed | All 1,378 | Universe | Universe 2 | Amazon | All 2,204 | Lesson | |"
        out = [head, "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    best = max((k for k in keys), key=lambda k: f1(k, "all_v3") or 0)
    for k in keys:
        r = RUNS[k]
        name = f"[**{k}**]({page_url(k)})" + (f" ({rel[k]})" if k in rel else "")
        out.append(f"| {name} | {SIZE.get(r['base'], r['base'])} | {r['rows']:,} | {r['epochs']} | {r['change']} | "
                   f"{cell(f1(k, 'all'))} | {cell(f1(k, 'universe'))} | {cell(f1(k, 'universe2'))} | {cell(f1(k, 'amazon'))} | "
                   f"{cell(f1(k, 'all_v3'), k == best)} | "
                   f"{r['lesson']} | [adapter]({hf_url(k)}) |")
    out.append(f"| base | 4B | – | – | Qwen3.5-4B, no fine-tuning | {cell(f1('base', 'all'))} | "
               f"{cell(f1('base', 'universe'))} | {cell(f1('base', 'universe2'))} | {cell(f1('base', 'amazon'))} | "
               f"{cell(f1('base', 'all_v3'))} | "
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
        top = max(v for v in vals if v is not None)
        out.append(f"| {name} ({n:,}) | " + " | ".join(cell(v, v == top) for k, v in zip(keys, vals)) + " |")
    for t, name in (("all_v3", "**All 2,204** (every test above except Universe 2, checked labels where they exist; v3 is chosen on this)"),
                    ("all", "All 1,378 (the five v2 tests, as published for v2)")):
        vals = [f1(k, t) for k in keys]
        top = max(v for v in vals if v is not None)
        out.append(f"| {name} | " + " | ".join(cell(v, v == top) for k, v in zip(keys, vals)) + " |")
    return "\n".join(out)


def eval_loss(key: str):
    return train_stats(key).get("eval_loss")


if __name__ == "__main__":
    print(intro(), "\n")
    print(table(), "\n")
    print(headline())


# ---- prose shared by the README, the model card, the Kaggle page and the submission (filled from the v3 results)
def _report(key: str) -> dict:
    import json
    from specsense.eval.collect_v3 import ROOT
    f = ROOT / f"data/v3_{key}_v1/build_report.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def data_table(key: str | None = None) -> str:
    """The training data of the released v3 run, by source (from its build report)."""
    rep = _report(key or best_key())
    rows = [("v2 data: 35 industries, hard cases, Hindi and Hinglish, long messages, rule-made queries over 26 "
             "product types, real marketplace queries and titles (motors, extruders, catalogue)", rep.get("train_base"),
             "everything v2 learned (10 rows dropped: a duplicate or a test query)"),
            ("Universe, round 1: 12 industry families, phones to the industrial long tail, each seeded with its own "
             "confusions (Adaption Invent a Dataset)", rep.get("train_universe"),
             "RAM vs storage on phones, RAM vs SSD on laptops, UK/US/EU sizes, tyre and bearing codes, pack vs unit"),
            ("Universe, round 2: 8 more families (jewellery, instruments, garden and pets, baby, fasteners, smart home, "
             "health devices, vehicle spares and EV)", rep.get("train_universe2"),
             "gold purity vs weight, M10 x 50 vs thread pitch, H4 vs H7 bulbs, age vs max kg"),
            ("Devanagari across the universe: Hindi queries in Devanagari script for 115 products from every family, "
             "most naming a brand, unit or technical word in Devanagari (Adaption Invent a Dataset)",
             rep.get("train_devanagari"), "transliterated names: क्रॉम्पटन = Crompton, एचपी = hp, सिंगल फेज़ = single phase"),
            ("Amazon Shopping Queries (ESCI, Apache-2.0): real English shopping queries, labelled under our Blueprint "
             "with Adaptive Data", rep.get("train_amazon"), "real wording: brands, compatible models, qualifiers"),
            ]
    out = ["| Source | Rows | What it teaches |", "|---|---:|---|"]
    out += [f"| {a} | {n:,} | {c} |" for a, n, c in rows if n]
    out.append(f"| **Total** | **{rep.get('train', 0):,}** | |")
    return "\n".join(out)


_WHATSNEW = """- **Products from every industry, not one.** Invented queries for {fams}, each industry seeded with the confusions that trip a model there: RAM vs storage on phones, RAM vs SSD on
  laptops, UK vs US vs EU shoe sizes, tyre and bearing codes, pack size vs unit size. Some products are held out of
  training altogether, so the universe test measures products the model has never seen.
- **Real shopping queries.** 3,070 English queries from Amazon's Shopping Queries Dataset (ESCI, Apache-2.0),
  labelled under the same Blueprint, so the model also sees how people really type: brands, compatible models,
  qualifiers such as gender or vehicle year.
- **Tests re-read by a reviewer agent.** Every new test row was re-read against the labelling rules by a reviewer
  agent that never saw a model output; 217 of 2,110 labels were fixed and 22 dropped. The v3 runs are chosen on the
  2,204 rows of the seven core tests (checked labels where they exist).
- **Confidence you can check.** Every value, tier, rank and spec name now comes with the probability the model gave
  its own tokens (not a number it writes), and the model card shows how often each confidence band is right.
- **An explained card.** The explorer colours each query word, draws an arrow to what it became, ranks the specs by
  importance with confidence bars, and ranks invented products against the query (a 9 W red bulb above a 6 W green
  one for "6w red led bulb").
- **Every training run is public.** Each run has its own page, adapter branch and AutoScientist run id."""


def lineage(key: str | None = None) -> str:
    rep = _report(key or best_key())
    extra = f", {rep['train_universe2']:,} more from 8 further industry families" if rep.get("train_universe2") else ""
    return (f"learned from {rep.get('train', 0):,} rows: v2's data, {rep.get('train_universe', 0):,} invented queries "
            f"across 12 industry families{extra} and {rep.get('train_amazon', 0):,} real Amazon shopping queries")


_LIMITS = """- **The real-buyer and rule-made tests dipped.** v3 scores {real} on the real marketplace queries (v2 {real2})
  and {syn} on the rule-made synthetic test (v2 {syn2}). The real test's labels are silver and keep the label patterns
  the v3 cleaning rules removed: run R changed only those rules and lost 1.9 there.
- **Devanagari still trails.** Hindi in Devanagari script scores well below English; the misses are
  transliterated brand and product names the model has not seen. A transliteration word list is the next step.
- **Which spec comes first** is the weakest part on real shopping queries (about three in four right on Amazon), and
  its confidence is the least honest (expected calibration error {first_ece}).
- **The reference answers are machine-made.** Labels come from Adaptive Data under our Blueprint and were re-read by a
  reviewer agent, not by people; the scores are against those labels.
- **Priority is a rule, not a measurement.** must / near / prefer follows the Blueprint's judgement of what a buyer
  will not compromise on; it is not yet learned from clicks or enquiries.
- **Broad's unseen products are partly seen now.** The universe and Amazon rows mention 18 of the 84 products that
  v2's broad test held out (92 of its 289 unseen-product rows), so for v3 the broad test measures breadth, and the
  universe test (products held out of every training row) is the unseen-product check.
- **The universe test is invented.** Its queries are generated (on held-out products); the Amazon and real-buyer
  tests are the real-traffic checks.
- **Confidence is over-confident** in places, as fine-tuned models are: use it to rank and triage, not as a literal
  probability."""

DECK_NEXT = ["Learn what buyers will not compromise on from clicks and enquiries",
             "A Devanagari word list for brands and product names", "People check a sample of every test's labels",
             "A 2B CPU build with measured latency"]


def deck_changes(key: str | None = None) -> list:
    """3-4 short bullets for the deck's v3 results slide."""
    rep = _report(key or best_key())
    fam = "12 + 8" if rep.get("train_universe2") else "12"
    out = [f"Invented queries for {fam} industry families, each seeded with its own confusions (RAM vs storage, sizes, codes)",
           f"{rep.get('train_amazon', 0):,} real Amazon shopping queries labelled under our Blueprint"]
    if rep.get("train_devanagari"):
        out.append(f"{rep['train_devanagari']:,} Hindi queries in Devanagari with transliterated brands and units")
    out.append("Confidence from token probabilities on every part of the answer")
    return out


def _cal(key: str) -> dict:
    """Calibration of a run's token-probability confidence (python -m specsense.eval.calibration KEY)."""
    return json.loads((c3.ROOT / f"results/v3/calibration_{key}.json").read_text(encoding="utf-8"))


def __getattr__(name):  # computed for the released run (PEP 562)
    if name == "DATA_TABLE":
        return data_table()
    if name == "LINEAGE":
        return lineage()
    if name == "LIMITS":
        k = best_key()
        return _LIMITS.format(real=cell(f1(k, "real")), real2=cell(f1("N", "real")), syn=cell(f1(k, "synthetic")),
                              syn2=cell(f1("N", "synthetic")), first_ece=f"{_cal(k)['first']['ece']:.2f}")
    if name == "LESSONS_V3":
        c = _cal(best_key())
        return [x.format(hi=round(100 * c["value"]["acc_conf_ge_0.9"]), lo=round(100 * c["value"]["acc_conf_lt_0.9"]),
                         first_ece=f"{c['first']['ece']:.2f}") for x in _LESSONS_V3]
    if name == "DECK_CHANGES":
        return deck_changes()
    if name == "WHATSNEW":
        two = _report(best_key()).get("train_universe2")
        return _WHATSNEW.format(fams="12 industry families (round 1) and 8 more (round 2)" if two else
                                "12 industry families")
    raise AttributeError(name)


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
_LESSONS_V3 = [  # str.format fields: {hi} {lo} {first_ece} (the released run's calibration)
    "**Cleaner labels did not move the score.** A reviewer agent re-read the tests against the labelling rules; we "
    "fixed the same error patterns in training by rule (run R). The model fitted them (eval loss 0.058 to 0.044) but "
    "scored the same (-0.4, CI -1.1 to +0.2), and lost 1.9 on the real test, whose silver labels keep the old patterns.",
    "**A higher learning rate fits the easy rows, not the hard ones.** Run S (2e-4) gained 1.5 on rule-made synthetic "
    "queries, nothing elsewhere, and over-fitted by the last epoch (eval loss 0.041 to 0.052). 1e-4 stays.",
    "**Confidence from token probabilities is worth showing.** On the five checked tests, values the released model "
    "gives at least 90% are right {hi}% of the time; below 90%, {lo}%. Which spec comes first is the least honest part "
    "(expected calibration error {first_ece}).",
    "**Invented breadth reaches products the model never saw.** 12 industry families, each seeded with its own "
    "confusions (run T): queries on held-out products 76.5 to 81.5 (+5.0, CI +3.4 to +6.8), about +12 over v2 on "
    "computers, beauty and the industrial long tail; the v2 tests held.",
    "**Real queries teach real wording.** 3,070 Amazon shopping queries (run U): Amazon +2.0, the right spec first on "
    "Amazon 66% to 74%, and Hindi +4.8 (CI +1.4 to +8.3); on all 2,204 checked rows, +1.4 over v2 (CI +0.6 to +2.1).",
    "**More epochs stop paying once the data is big enough.** 10 epochs on 16k rows (run V) tied 8 overall, lost 3.2 "
    "on Hindi (CI -6.0 to -0.4) and its eval loss rose by the end: 8 epochs stays.",
    "**A new family needs only a few hundred rows.** 623 invented queries for 8 more families (run W): queries on "
    "their 16 held-out products +3.9 (CI +2.7 to +5.2; jewellery 78 to 92, fasteners 75 to 82). v2 had already reached "
    "81.7 on them with none: breadth carries over, and a few rows per family close most of the rest.",
    "**More rows in a weak script did not fix it; breadth did.** 320 invented Hindi queries in Devanagari (run X) left "
    "Devanagari queries where they were (80.5 to 79.9) and cost 1.2 on universe 2. Devanagari had already risen from 75.3 "
    "(v2) to 80.5 (W) with broader data: the misses are unknown transliterated names, a lexicon problem.",
]
