"""Write the SpecSense v3 model card (Hugging Face main branch + Kaggle model page) from the run catalogue
(specsense/release/runs.py), results/v3/scores.json, the calibration report and the released run's trainer state.

usage: python -m specsense.release.model_card_v3 [--out release/hf_model_v3/README.md]
The released run is the catalogue entry with release="v3" (falls back to collect_v3.RELEASED_KEY).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from specsense.eval import collect_v3 as c3
from specsense.release import v3_text as T
from specsense.release.model_card_v2 import COLS, recipe
from specsense.release.runs import RUNS

ROOT = c3.ROOT
IMG = "https://huggingface.co/spaces/suleh/specsense-explorer/resolve/main/explained-card.png"
SHOWN = ["base", "C", "N"]  # rows next to the release in the per-test tables; every run is on the run pages
CAL_NAMES = {"value": "Value (P of the exact value string)", "tier": "Tier (P of the predicted must/near/prefer)",
             "first": "First spec (P it is ranked first)", "name": "Spec name (P of the canonical name)"}


def per_test(key: str) -> str:
    sc = T.scores()
    out = []
    for t, name, desc in T.TESTS + [("broad_checked", "Broad, checked gold", "the broad queries with every gold "
                                     "answer re-read by a reviewer agent; 42 fixed, 2 dropped")]:
        rows = [(k, sc.get(k, {}).get(t)) for k in SHOWN + [key]]
        rows = [(k, r) for k, r in rows if r]
        if not any(k == key for k, _ in rows):
            continue
        n = dict(rows)[key]["n"]
        out += [f"### {name} ({n:,} rows): {desc}", "",
                "| Model | " + " | ".join(c for _, c in COLS) + " |", "|---|" + "---|" * len(COLS)]
        for k, r in rows:
            nm = {"base": "Base Qwen3.5-4B", "C": "v1 (run C)", "N": "v2 (run N)"}.get(k, f"**v3 (run {k})**")
            out.append(f"| {nm} | " + " | ".join("–" if r.get(c) is None else f"{r[c]:.1f}" for c, _ in COLS) + " |")
        out.append("")
    return "\n".join(out)


def calibration(key: str) -> str:
    p = ROOT / f"results/v3/calibration_{key}.json"
    if not p.exists():
        return "_Calibration report pending._"
    c = json.loads(p.read_text(encoding="utf-8"))
    out = ["| Confidence of | n | Mean confidence | Accuracy | ECE ↓ | Accuracy when ≥ 0.9 | Accuracy when < 0.9 |",
           "|---|---|---|---|---|---|---|"]
    for k, name in CAL_NAMES.items():
        r = c.get(k) or {}
        if not r:
            continue
        lo = "–" if r.get("acc_conf_lt_0.9") is None else f"{100 * r['acc_conf_lt_0.9']:.1f}% (n={r['n_lt_0.9']})"
        out.append(f"| {name} | {r['n']:,} | {100 * r['mean_conf']:.1f}% | {100 * r['accuracy']:.1f}% | "
                   f"{r['ece']:.3f} | {100 * r['acc_conf_ge_0.9']:.1f}% (n={r['n_ge_0.9']}) | {lo} |")
    return "\n".join(out) + f"\n\nMeasured on {c['tests'].replace(',', ', ')} (run {key})."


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
- calibration
- adaption
- autoscientist
---

# SpecSense v3 (Qwen3.5-4B LoRA)

**Which spec will the buyer not compromise on?** SpecSense reads a short, noisy buyer query (`6w red syska led bulb`,
`8gb ram 128gb storage phone`, `5 एचपी सबमर्सिबल पंप सिंगल फेज़`, Hinglish, long WhatsApp-style messages) and returns
one JSON object: the product, its leaf category, and every spec in the query **in order of what the buyer will not
compromise on** (`must` > `near` > `prefer`), each under one canonical name. With the released scorer, every part of
the answer also gets a **confidence read from the model's own token probabilities**.

A buyer who types `6w red syska led bulb` will take a 9 W red bulb before a 6 W green one. Keyword search scores both
the same. SpecSense says colour is `must`, wattage is `near` and the brand is `prefer`, so a search engine can filter,
widen and boost.

[![SpecSense explained answer: each query word coloured by the spec it became, the spec table with name, tier and rank probabilities, and invented products ranked for this buyer]({img})]({explorer})

Built for the **Adaptive Intelligence Challenge** (HackCulture x Adaption Labs, December 2026). Training data was
invented and labelled with **Adaption Adaptive Data** (Invent a Dataset + Blueprint labelling); every model was
trained with **Adaption AutoScientist**.

| | |
|---|---|
| Try it on a free GPU (Colab or Kaggle notebook) | [notebooks/try_specsense.ipynb]({colab}) |
| Explorer: every test query, explained, every model | [suleh/specsense-explorer]({explorer}) |
| All training runs: one page and one adapter each | [results/runs]({runs}) |
| Code, scorer, reproduce | [github.com/paras-lehana/specsense]({gh}) |
| Dataset (train + all tests + registry) | [suleh/specsense-buyer-queries]({dataset}) |
| Kaggle model | [paraslehana/specsense]({kaggle}) |

## {n} training runs, one change each

{intro}

{table}

Earlier releases stay available as revisions: [`v1-run-c`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/v1-run-c),
[`v2-run-n`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/v2-run-n); every run as a branch `run-<letter>`.

## What is new in v3

{headline}

Value F1 (%). Full metrics for every test are under *Evaluation*.

{whatsnew}

## Output

The model writes compact JSON (one name per spec, ranked by order):

```json
{example_raw}
```

`expand()` adds the rank and the other names sellers use (from `registry.json`); the confidence pass adds, per spec,
the probability of the value, of each name, of each tier, and of the spec being ranked here:

```json
{example_conf}
```

- `must`: a deal-breaker (a non-default colour, phase, voltage, size, motor HP, phone RAM, an "original" brand).
  Filter on it.
- `near`: the buyer accepts a step up or down (bulb wattage, mAh, star rating, "around 40 m head"). Widen on it.
- `prefer`: nice to have (the brand of an industrial part, pack size). Boost on it.
- Cue words override the defaults: *only, original, genuine, exactly* → `must`; *approx, around, or above, min* →
  `near`. `qty` and `city` appear only when the query states them.

## Confidence you can check

The confidences are **not numbers the model writes**. After the model answers, one teacher-forced pass reads the
probability the model gives to each part of its own answer: the value string, each candidate name for the spec
(the canonical key against its registry synonyms), each tier (`must`/`near`/`prefer` in the same slot), and each
remaining spec for the current rank. Code: [`specsense/confidence.py`]({gh}/blob/main/specsense/confidence.py).
On a T4 it adds about 3 s per query; it is optional.

Are they honest? Checked against the gold answers of the tests:

{calib}

ECE is the expected calibration error over 10 bins (0 = confidence equals accuracy). Fine-tuned models are
over-confident, so use the confidence to **rank and triage** (answers under 0.9 are wrong far more often), not as a
literal probability.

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

Use the instruction exactly as written and decode greedily. Needs `transformers>=4.57` and `peft`; fits one 16 GB GPU
in bf16/fp16. For confidences and the explained HTML card, run the
[notebook]({colab}) (it clones the repo and calls `specsense.confidence` and `specsense.explain`).

## Training

**Data: {nrows:,} rows** ([dataset card]({dataset}), config `v3`).

{data_table}

Test rows of every test are excluded from training by id and by normalised query text; the universe test's products
are excluded from training altogether.

**Trainer:** Adaption AutoScientist, instruction tuning, base `Qwen/Qwen3.5-4B`. {recipe} AutoScientist's own judge
win rate: {winrate}.

## Evaluation

All numbers are in %, from [`score.py`]({gh}/blob/main/specsense/eval/score.py), greedy decoding on Kaggle (2× T4,
fp16), the same prompt for every run; compact runs are scored after `expand()` with their own registry.

- `Category`: leaf category matches. `Value F1`: spec values found (unit-aware). `Key right`: for matched values, the
  key is the canonical name or a synonym. `Tier acc.`: must/near/prefer agrees. `Top-1 spec`: the first spec is the
  reference's rank-1 spec. `Must F1`: F1 on the deal-breakers. `Ungrounded`: values not in the query (lower is
  better; not meaningful on Hindi, where the label translates the query). `Synonym P/R`: the `also_called` list
  against the reference's.

{tables}

## Limitations

{limits}

## Lineage

SpecSense continues the ProductGemma work (Gemma 2 9B → Gemma 3 4B → Gemma 4 E4B, LoRA). v1 (run C) learned from
4,893 rows, mostly motors; v2 (run N) from 11,429 rows across 35 industries; v3 (run {key}) {lineage}.

## License

Apache-2.0 (adapter), following the base model. Dataset: CC BY 4.0 (the Amazon ESCI-derived rows keep ESCI's
Apache-2.0).
"""



def example(key: str):
    """The released model's own output and confidence for the bulb query (showcase test), if measured."""
    from specsense.release.model_card_v2 import pretty
    from specsense.schema import parse_output
    for p in sorted((ROOT / "runs/v3/eval").glob(f"*{key}*/pred_run{key}_showcase.jsonl")):
        for line in p.open(encoding="utf-8"):
            r = json.loads(line)
            if r.get("id", "").endswith("bulb") or "syska" in (r.get("raw_output") or "").lower():
                conf = r.get("conf") or {}
                return pretty(parse_output(r["raw_output"])), json.dumps(conf, ensure_ascii=False, indent=1)
    return "(pending)", "(pending)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="release/hf_model_v3/README.md")
    a = ap.parse_args()
    from specsense.schema import INSTRUCTION_V2
    key = T.best_key()
    rec, st = recipe(f"run{key}")
    raw, conf = example(key)
    card = CARD.format(
        img=IMG, explorer=T.EXPLORER, colab=T.COLAB, runs=T.RUNS_INDEX, gh=T.GH, dataset=T.DATASET, kaggle=T.KAGGLE,
        n=T.stats()["n"], intro=T.intro(), table=T.table(), headline=T.headline(), whatsnew=T.WHATSNEW,
        example_raw=raw, example_conf=conf, calib=calibration(key), instruction=INSTRUCTION_V2,
        nrows=RUNS[key]["rows"], data_table=T.DATA_TABLE, recipe=rec, winrate=f"{st.get('best_win_rate', 0):.2f}",
        tables=per_test(key), limits=T.LIMITS, key=key, lineage=T.LINEAGE)
    out = ROOT / a.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(card, encoding="utf-8")
    print("wrote", out, len(card), "chars; released run", key)


if __name__ == "__main__":
    main()
