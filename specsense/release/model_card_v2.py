"""Write the SpecSense v2 model card (Hugging Face + Kaggle) from results/v2/scores.json, the AutoScientist run
record, the trainer state and the showcase notebook's output.

usage: python -m specsense.release.model_card_v2 [--showcase runs/v2/eval/showcase] [--out release/hf_model_v2/README.md]
The released run is RELEASED_KEY in specsense/eval/collect_v2.py.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from specsense.eval.bootstrap import counts
from specsense.eval.collect_v2 import GOLD, RELEASED, RELEASED_KEY, RUNS, pred_path
from specsense.eval.score import load
from specsense.schema import parse_output

ROOT = Path(__file__).resolve().parents[2]
COLS = [("category_leaf", "Category"), ("value_f1", "Value F1"), ("key_synonym", "Key right"), ("tier_acc", "Tier acc."),
        ("top1_acc", "Top-1 spec"), ("must_f1", "Must F1"), ("ungrounded", "Ungrounded ↓"),
        ("syn_precision", "Synonym P"), ("syn_recall", "Synonym R")]
TESTS = [("broad", "Broad: 468 invented queries across 35 industries, 290 of them on 84 products never trained on"),
         ("hard", "Hard: 192 hand-written hard queries (cue words, look-alike numbers, long messages, negations)"),
         ("hindi", "Hindi: 119 natural queries, 90 in Devanagari and 29 in Hinglish"),
         ("real", "Real: 199 real buyer queries from the v1 test (silver labels)"),
         ("synthetic", "Synthetic: 400 rule-labelled queries from the v1 test")]
DATA = {"N": "data/v2_H/train.jsonl", "J": "data/v2_H/train.jsonl", "M": "data/v2_I/train.jsonl",
        "F": "data/v2_F/train.jsonl"}  # training file of each release candidate
SHOWN = ["base", "C", "F", "J", RELEASED_KEY]  # rows in the card tables; the full grid is on GitHub


def label(key: str) -> str:
    return RELEASED if key == RELEASED_KEY else RUNS[key][0]


def table(scores: list, test: str) -> str:
    rows = {r["key"]: r for r in scores if r["test"] == test}
    keys = [k for k in dict.fromkeys(SHOWN) if k in rows]
    out = ["| Model | n | " + " | ".join(c for _, c in COLS) + " |", "|---|---|" + "---|" * len(COLS)]
    for k in keys:
        r = rows[k]
        name = f"**{label(k)}**" if k == RELEASED_KEY else label(k)
        out.append(f"| {name} | {r['n']} | " + " | ".join("–" if r.get(c) is None else f"{r[c]:.1f}" for c, _ in COLS)
                   + " |")
    return "\n".join(out)


def headline(scores: list) -> str:
    get = {(r["key"], r["test"]): r for r in scores}
    out = ["| Test | Base Qwen3.5-4B | SpecSense v1 | **SpecSense v2** |", "|---|---|---|---|"]
    for t, desc in TESTS:
        b, c, v = (get.get((k, t)) for k in ("base", "C", RELEASED_KEY))
        if not v:
            continue
        cell = lambda r: "–" if not r else f"{r['value_f1']:.1f}"  # noqa: E731
        out.append(f"| {desc.split(':')[0]} ({v['n']}) | {cell(b)} | {cell(c)} | **{cell(v)}** |")
    return "\n".join(out)


SIZE_NOTE = ('**What size buys.** With the same data and recipe the 9B scores the same as the released 4B (run P − run N: −0.03 value F1 over all 1,378 rows, paired bootstrap 95% CI −1.0…+0.9) at about 2.5× the GPU time per query, although its eval loss is lower (0.054 vs 0.058). It reads Hindi slightly better (+2.1, within noise) and invents a few specs the 4B does not ("150nb" read as a pressure class). The 2B is 3.8 points behind (CI −4.9…−2.9), most on Devanagari (−6.4), at half the GPU time, and still 7.5 points ahead of v1 on the 4B: the data moved the score more than the base size. We release the 4B.')
SIZE = [  # (base, epochs, run key) for the size study: same data (H), same recipe, three base sizes
    ("Qwen3.5-2B", 6, "L"), ("Qwen3.5-2B", 8, "Q"), ("Qwen3.5-4B", 6, "J"), ("Qwen3.5-4B", 8, "N"),
    ("Qwen3.5-9B", 6, "O"), ("Qwen3.5-9B", 8, "P")]


def gpu_seconds(key: str) -> float | None:
    """GPU-seconds per query on a T4 (fp16, batched greedy decoding) from the Kaggle eval log of a run."""
    import re
    logs = list((ROOT / "runs/v2/eval" / key).glob("*.log"))
    if not logs:
        return None
    hits = re.findall(r"\[gpu\d\] run%s \w+: (\d+) rows in (\d+)s" % key, logs[0].read_text(encoding="utf-8"))
    n, sec = sum(int(a) for a, _ in hits), sum(int(b) for _, b in hits)
    split = any(base.endswith("9B") for base, _, k in SIZE if k == key)  # one model over both GPUs
    return sec * (2 if split else 1) / n if n else None


def size_table(scores: list) -> str:
    get = {(r["key"], r["test"]): r["value_f1"] for r in scores}
    tests = [t for t, _ in TESTS]
    out = ["| Base | Epochs | Run | " + " | ".join(t.capitalize() for t in tests) + " | All 5 tests | GPU-s / query |",
           "|---|---|---|" + "---|" * (len(tests) + 2)]
    for base, ep, k in SIZE:
        if (k, "broad") not in get:
            continue
        a, g = micro(k), gpu_seconds(k)
        name = f"**{label(k)}**" if k == RELEASED_KEY else label(k)
        out.append(f"| {base} | {ep} | {name} | " + " | ".join(f"{get.get((k, t), 0):.1f}" for t in tests)
                   + f" | {'–' if a is None else f'{a:.1f}'} | {'–' if g is None else f'{g:.2f}'} |")
    return "\n".join(out)


def micro(key: str) -> float | None:
    """Value F1 (micro) over the rows of all five tests, or None if a test is missing for this run."""
    m = n = 0
    for t, g in GOLD.items():
        p = pred_path(key, t)
        if not p.exists():
            return None
        pred = load(str(p))
        for gid, row in load(str(ROOT / g)).items():
            a, b, c = counts(json.loads(row["completion"])["specs"], (pred.get(gid) or {}).get("output", ""))
            m, n = m + a, n + b + c
    return 200 * m / max(1, n)


def recipe(run: str) -> str:
    t = (ROOT / f"runs/{run}_status.json").read_text(encoding="utf-8")
    st = json.JSONDecoder().raw_decode(t[t.index("{"):])[0]
    h = st["best_hyperparams"]
    ts = json.loads((ROOT / f"models/{run}/trainer_state.json").read_text(encoding="utf-8"))
    logs = [x for x in ts["log_history"] if "loss" in x]
    ev = [x for x in ts["log_history"] if "eval_loss" in x]
    lr = f"{h['learning_rate']:.0e}".replace("e-0", "e-")
    return (f"LoRA r {h['lora_r']:.0f}, α {h['lora_alpha']:.0f}, dropout {h['lora_dropout']:g} on `q/k/v/o_proj` and "
            f"`gate/up/down_proj`; learning rate {lr}, {h['lr_scheduler_type']} to {h['min_lr_ratio']:g}×, warm-up "
            f"{h['warmup_ratio']:g}, **{h['n_epochs']:.0f} epochs**, weight decay {h['weight_decay']:g}, loss on the "
            f"completion only. {ts['global_step']} optimiser steps; training loss {logs[0]['loss']:.2f} → "
            f"{logs[-1]['loss']:.3f}" + (f"; eval loss {ev[-1]['eval_loss']:.3f}" if ev else "") + "."), st


def pretty(o: dict) -> str:
    head = {k: v for k, v in o.items() if k != "specs"}
    specs = ",\n  ".join(json.dumps(x, ensure_ascii=False) for x in o.get("specs", []))
    return json.dumps(head, ensure_ascii=False)[:-1] + ',\n "specs": [\n  ' + specs + "]}"


def cell(out: str) -> str:
    o = parse_output(out)
    if not isinstance(o, dict):
        return "(not valid JSON)"
    head = f"*{o.get('product', '')}*"
    specs = "<br>".join(f"{i}. {s.get('key')} = {s.get('value')}, **{s.get('match')}**"
                        for i, s in enumerate(o.get("specs") or [], 1) if isinstance(s, dict))
    extra = "".join(f"<br>{k}: {o[k]}" for k in ("qty", "city") if o.get(k))
    return head + ("<br>" + specs if specs else "") + extra


def showcase(d: Path) -> str:
    p = d / f"pred_run{RELEASED_KEY}_showcase.jsonl"
    q = {json.loads(l)["id"]: json.loads(l)["query"] for l in (ROOT / "runs/v2/showcase/test_showcase.jsonl").open(encoding="utf-8")}
    if not p.exists():
        return "_pending_"
    rows = [json.loads(l) for l in p.open(encoding="utf-8") if l.strip()]
    v1 = {}
    pv1 = d / "pred_runC_showcase.jsonl"
    if pv1.exists():
        v1 = {json.loads(l)["id"]: json.loads(l)["output"] for l in pv1.open(encoding="utf-8") if l.strip()}
    first = next(r for r in rows if q[r["id"]] == "6w red syska led bulb")
    raw, full = parse_output(first["raw_output"]), parse_output(first["output"])
    lines = ["The released model's own greedy output for `6w red syska led bulb` (Kaggle notebook, not edited):", "",
             "```json", pretty(raw), "```", "",
             "After `expand()` with `registry.json` (rank from the order, other names from the registry):", "",
             "```json", pretty(full), "```", "",
             "More queries from the same notebook, next to SpecSense v1 (rank. key = value, tier). Unedited, misses "
             "included:", "",
             "| Query | SpecSense v2 | SpecSense v1 |", "|---|---|---|"]
    for r in sorted(rows, key=lambda r: r["id"]):
        if r is first:
            continue
        lines.append(f"| `{q[r['id']][:90]}{'…' if len(q[r['id']]) > 90 else ''}` | {cell(r['raw_output'])} | "
                     f"{cell(v1[r['id']]) if r['id'] in v1 else '–'} |")
    return "\n".join(lines)


CARD = """---
license: apache-2.0
base_model: Qwen/Qwen3.5-4B
library_name: peft
pipeline_tag: text-generation
datasets:
- suleh/specsense-buyer-queries
language:
- en
- hi
tags:
- lora
- peft
- e-commerce
- b2b
- product-attributes
- attribute-value-extraction
- query-understanding
- structured-output
- json
- hindi
- adaption
- autoscientist
---

# SpecSense v2 (Qwen3.5-4B LoRA)

**Which spec will the buyer not compromise on?** SpecSense reads a short, noisy buyer query (`6w red syska led bulb`,
`3 phase 5hp motor 1440 rpm`, `5 एचपी सबमर्सिबल पंप सिंगल फेज़`, Hinglish, long WhatsApp-style messages) and returns
one JSON object: the product, its leaf category, and every spec in the query **in order of what the buyer will not
compromise on** (`must` > `near` > `prefer`), each under one canonical name.

A buyer who types `6w red syska led bulb` will take a 7 W red bulb but not a 6 W green one. Keyword search scores
both the same. SpecSense says colour is `must`, wattage is `near`, and the brand is `prefer`.

Built for the **Adaptive Intelligence Challenge** (HackCulture x Adaption Labs, December 2026). The training data
was invented and labelled with **Adaption Adaptive Data** (Invent a Dataset + Blueprint labelling), and the model was
trained with **Adaption AutoScientist**.

## What is new in v2

{headline}

Value F1 (%) on each test; full tables below. v1 is still here as revision
[`v1-run-c`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/v1-run-c).

- **Data across industries, not one.** v1 learned from 4,893 rows, mostly motor queries and 26 synthetic product
  types. v2 learned from {nrows:,} rows over 35 industries and about 1,600 products: 4,307 queries invented by skill
  (12 industry clusters, hard cases, Hindi and Hinglish, long messages) plus label-preserving rewrites.
- **Compact output, one name per spec.** The model names each spec once (`key`); the other names sellers use come
  from a published synonym registry (`registry.json`: {reg}). Every row gets
  the same auditable list, and you can edit it without retraining.
- **Trained long enough.** The trainer kept the optimiser step count fixed as the data grew, so the same data at 4,
  6 and 8 epochs scored 86.9, 88.2 and 88.1 on the broad test. The release is the {epochs}-epoch run.
- **Three new tests** (hard, broad, Hindi) that measure what the training claims: unseen products, long messages,
  Devanagari.

| | |
|---|---|
| Code, scorer, reproduce | [github.com/paras-lehana/specsense](https://github.com/paras-lehana/specsense) |
| Every run on every test | [results/v2](https://github.com/paras-lehana/specsense/tree/main/results/v2) |
| Dataset (train + tests + registry) | [suleh/specsense-buyer-queries](https://huggingface.co/datasets/suleh/specsense-buyer-queries) |
| Kaggle model | [paraslehana/specsense](https://www.kaggle.com/models/paraslehana/specsense) |
| Explainer video (v1, 78 s) | [watch](https://huggingface.co/spaces/suleh/specsense-explorer/resolve/main/specsense-explainer.mp4) |
| Explorer (every test row, every model) | [suleh/specsense-explorer](https://huggingface.co/spaces/suleh/specsense-explorer) |

## Output

{showcase}

- `must`: a deal-breaker (a non-default colour, phase, voltage, size, motor HP, phone RAM, an "original" brand).
  Filter on it.
- `near`: the buyer accepts a step up or down (bulb wattage, mAh, star rating, "around 40 m head"). Widen on it.
- `prefer`: nice to have (the brand of an industrial part, pack size). Boost on it.
- Cue words override the defaults: *only, original, genuine, exactly* → `must`; *approx, around, or above, min* →
  `near`.
- `qty` and `city` appear only when the query states them.

## Use

```python
import json, re, torch
from huggingface_hub import hf_hub_download
from peft import PeftModel
from transformers import AutoModelForImageTextToText, AutoTokenizer

BASE, ADAPTER = "Qwen/Qwen3.5-4B", "suleh/specsense-qwen3.5-4b"
tok = AutoTokenizer.from_pretrained(BASE)
model = AutoModelForImageTextToText.from_pretrained(BASE, torch_dtype=torch.bfloat16, device_map="auto")
model = PeftModel.from_pretrained(model, ADAPTER).eval()
REGISTRY = json.load(open(hf_hub_download(ADAPTER, "registry.json"), encoding="utf-8"))

INSTRUCTION = ("{instruction}")

def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", str(s or "").lower().replace("colour", "color")).strip()

def expand(o):
    \"\"\"Add rank (from the order) and also_called (product, then top category, then global synonyms).\"\"\"
    prod = " ".join(str(o.get("product", "")).lower().split()).rstrip("s")
    top = str(o.get("category", "")).split(">")[0].strip().lower()
    for i, s in enumerate(o.get("specs", []), 1):
        k = norm(s.get("key"))
        s["rank"] = i
        s["also_called"] = (REGISTRY["by_product"].get(prod, {{}}).get(k) or REGISTRY["by_category"].get(top, {{}}).get(k)
                            or REGISTRY["global"].get(k, []))
    return o

def specsense(query):
    msgs = [{{"role": "user", "content": f"{{INSTRUCTION}}\\nQuery: {{query}}"}}]
    text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    ids = tok(text, return_tensors="pt").to(model.device)
    out = model.generate(**ids, max_new_tokens=384, do_sample=False)
    return expand(json.loads(tok.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True)))

print(specsense("6w red syska led bulb"))
```

Use the instruction exactly as written: the model was trained on it. Decode greedily. Needs `transformers>=4.57` and
`peft`. Fits on one 16 GB GPU in bf16/fp16. `expand()` is optional: without it you get the compact output.

## Training

**Data: {nrows:,} rows** ([dataset card](https://huggingface.co/datasets/suleh/specsense-buyer-queries)).

| Rows | Source |
|---|---|
| 4,307 | Invented with Adaption *Invent a Dataset* in 15 planned batches: 12 industry clusters (35 industries), hard cases, Hindi/Hinglish, long messages. Labelled with Adaptive Data under the SpecSense Blueprint, then our validator, key canonicalisation and a category vote per product |
| 599 | Hindi and Hinglish translations of invented rows (labels kept; numbers and codes unchanged) |
| 599 | Long-message rewrites of invented rows (8 styles, filler sampled per row, labels kept) |
| 3,899 | v1 rule-labelled synthetic queries over 26 product types |
| 2,025 | v1 real buyer queries and product titles from a large Indian B2B marketplace (Adaptive Data labels) |

Products in the broad test's unseen half were never in training. Test rows of every test are excluded by id and by
normalised query text.

**Trainer:** Adaption AutoScientist, instruction tuning, base `Qwen/Qwen3.5-4B`. {recipe} AutoScientist's own judge
win rate: {winrate}.

**How v2 got here** (every run on every test is in [results/v2](https://github.com/paras-lehana/specsense/tree/main/results/v2)):

| Run | Change | Broad | All 5 tests | What we learned |
|---|---|---|---|---|
{story}

**Model size.** The same data and recipe on three Qwen3.5 sizes (value F1; GPU-seconds per query measured in our
Kaggle eval: one T4, fp16, batched greedy decoding; the 9B is split over two T4s and counted as two):

{size}

{size_note}

## Evaluation

All numbers are in %, from [`score.py`](https://github.com/paras-lehana/specsense/blob/main/specsense/eval/score.py),
greedy decoding on Kaggle (2× T4, fp16), same prompt for every run. Compact runs are scored after `expand()` with
their own registry.

- `Category`: leaf category matches. `Value F1`: spec values found (unit-aware). `Key right`: for matched values, the
  key is the canonical name or a synonym. `Tier acc.`: must/near/prefer agrees. `Top-1 spec`: the first spec is the
  reference's rank-1 spec. `Must F1`: F1 on the deal-breakers. `Ungrounded`: values not in the query (lower is
  better; not meaningful on Hindi, where the label translates the query). `Synonym P/R`: the `also_called` list
  against the reference's.

{tables}

## Limitations

- **Devanagari is the weakest input.** Hindi value F1 is about 77 against 88–89 on English tests. Most misses are
  transliterations read as a different word: फ्लोर मिल (flour mill) as "floor mill", एमरी (emery) as "Emerald",
  धान (paddy) as "Wheat". Hinglish is close to English.
- **Labels are from a model, checked by rules.** The broad and real tests use Adaptive Data labels plus our validator;
  the hard and Hindi tests were read row by row. About half of the remaining broad "errors" we read were
  granularity disagreements (`2 ton` vs `2 ton/hr`), not mistakes.
- **True errors we saw:** a model number altered by one character, a quantity read as a grade, a dealer phrase read as
  the brand, a negation ("not Chinese") dropped. Check values against the query before filtering on them.
- Category names follow the training labels, not a standard taxonomy such as UNSPSC or eCl@ss. The registry is built
  from training labels: map it to your own spec master.
- AutoScientist's judge preferred other runs (its win rate does not track our metrics), so this release was picked on
  our five tests.

## Lineage

SpecSense continues the ProductGemma work (Gemma 2 9B → Gemma 3 4B → Gemma 4 E4B, LoRA). v1 (run C, Qwen3.5-4B)
was trained on 4,893 rows; v2 keeps the base and the trainer and changes the data, the output format and the epochs.

## License

Apache-2.0 (adapter), following the base model. Dataset: CC BY 4.0.
"""

STORY = [  # run key, change, lesson
    ("base", "Qwen3.5-4B, no fine-tuning", "knows products, ignores the schema"),
    ("C", "v1: motor queries + 26 synthetic product types", "good in its domain, 71 on broad"),
    ("D", "+ 3.4k invented queries across 35 industries", "broad data is the big lever (+14)"),
    ("G", "D data, compact output (no also_called)", "smaller output is better, not only cheaper"),
    ("F", "+ all v1 synthetic + Hindi", "keep the old test's data or it regresses"),
    ("H", "+ more invented + long-message rewrites", "long queries +4, flat elsewhere at 4 epochs"),
    ("J", "H data, 6 epochs", "the bigger set was under-trained (+2.0, CI +1.2…+2.7)"),
    ("N", "H data, 8 epochs", "+0.7 more overall; eval loss turns up: the limit"),
    ("I", "H + 2k marketplace spec-master titles", "titles help their own industry only"),
    ("K", "F + full-Devanagari rewrites", "no Hindi gain: script was not the bottleneck"),
    ("M", "I data, 6 epochs", "titles add nothing once trained enough (= J)"),
]  # base-size runs (L, O, P, Q) are in SIZE


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--showcase", default="runs/v2/eval/showcase_rx")
    ap.add_argument("--out", default="release/hf_model_v2/README.md")
    a = ap.parse_args()
    from specsense.schema import INSTRUCTION_V2
    scores = json.loads((ROOT / "results/v2/scores.json").read_text(encoding="utf-8"))
    rec, st = recipe(f"run{RELEASED_KEY}")
    broad = {r["key"]: r["value_f1"] for r in scores if r["test"] == "broad"}
    allf = {k: micro(k) for k, _, _ in STORY if k in broad}
    story = [f"| {label(k)} | {c} | {broad[k]:.1f} | {'–' if allf[k] is None else f'{allf[k]:.1f}'} | {w} |"
             for k, c, w in STORY if k in broad]
    tables = "\n\n".join(f"### {d}\n\n{table(scores, t)}" for t, d in TESTS)
    reg = json.loads((ROOT / f"runs/kaggle_work/registry_{RELEASED_KEY}.json").read_text(encoding="utf-8"))
    reg_s = (f"{len(reg['by_product'])} products, {len(reg['by_category'])} categories, {len(reg['global'])} global keys")
    nrows = sum(1 for _ in open(ROOT / DATA[RELEASED_KEY], encoding="utf-8"))
    card = CARD.format(headline=headline(scores), reg=reg_s, nrows=nrows, epochs=f"{st['best_hyperparams']['n_epochs']:.0f}",
                       showcase=showcase(ROOT / a.showcase), instruction=INSTRUCTION_V2, recipe=rec,
                       winrate=f"{st.get('best_win_rate', 0):.2f}", story="\n".join(story), tables=tables,
                       size=size_table(scores), size_note=SIZE_NOTE)
    out = ROOT / a.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(card, encoding="utf-8")
    print("wrote", out, len(card), "chars")


if __name__ == "__main__":
    main()
