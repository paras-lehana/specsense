# SpecSense: a 4B model that knows which specs a buyer will not compromise on

SpecSense reads a short, messy buyer query such as `6w red syska led bulb`, `3 phase 5hp motor 1440 rpm` or
`8gb 128gb samsung phone`, including Hinglish. It returns the product, its category, and every spec in the query
**ranked by what the buyer will not compromise on**. Each spec gets one canonical name and a list of its other
names.

It is an open-weight LoRA on **Qwen3.5-4B**. We built the training data with **Adaption Adaptive Data** and
trained the model with **Adaption AutoScientist** for the *Adaptive Intelligence Challenge* (HackCulture x Adaption
Labs, December 2026).

| | Link |
|---|---|
| Model (Hugging Face) | [suleh/specsense-qwen3.5-4b](https://huggingface.co/suleh/specsense-qwen3.5-4b) |
| Model (Kaggle) | [paraslehana/specsense](https://www.kaggle.com/models/paraslehana/specsense) |
| Dataset (Hugging Face) | [suleh/specsense-buyer-queries](https://huggingface.co/datasets/suleh/specsense-buyer-queries) |
| Evaluation notebooks (Kaggle, GPU) | [baseline](https://www.kaggle.com/code/paraslehana/specsense-baseline-eval-qwen3-5-4b-zero-shot) |
| Results | [`results/`](results/) |

## The problem

A buyer types `6w red syska led bulb`. A seller has a **7 W red** bulb and a **6 W green** one. A keyword engine
scores both the same: each matches three words out of four. But the buyer will happily take the 7 W red bulb and
will not take a green one. The colour is a deal-breaker; the wattage is close enough.

Marketplaces get this wrong in two ways:

1. **They do not know which spec matters.** Search and ranking treat every attribute as equal, so near-misses on a
   deal-breaker rank above near-misses on a detail.
2. **They do not agree on spec names.** Sellers write `wattage`, `watt`, `power`, `W`. One marketplace we studied
   had **15,648 distinct spec names across 462 motor categories**. And `10GB` on a phone is RAM before it is storage.

A large general model can read the query, but it does not know a marketplace's rules for what is a deal-breaker. It
drifts from a fixed JSON format, and it costs too much to call on every search. Gemma 4 31B, asked zero-shot, wrapped
its answer in code fences and invented its own nested format (see [Results](#results)).

## What SpecSense returns

```text
Query: 6w red syska led bulb
```

```json
{"product": "led bulb", "category": "Lighting > LED Bulbs",
 "specs": [
  {"rank": 1, "key": "colour",  "value": "Red",   "match": "must",   "also_called": ["color", "light colour"]},
  {"rank": 2, "key": "wattage", "value": "6 W",   "match": "near",   "also_called": ["watt", "power", "power consumption"]},
  {"rank": 3, "key": "brand",   "value": "Syska", "match": "prefer", "also_called": ["make", "manufacturer"]}]}
```

| Field | Meaning |
|---|---|
| `match: must` | a deal-breaker: a product without it is a wrong result (a non-default colour, phase, voltage, size, motor HP, phone RAM, an "original" brand) |
| `match: near` | the buyer will accept a step up or down (bulb or fan wattage, mAh, a star rating, "around 40 m head") |
| `match: prefer` | nice to have (the brand of an industrial part, pack size, finish) |
| `rank` | order of importance: tier first, then the spec's weight in its category |
| `key` / `also_called` | the canonical spec name and the names sellers also use, so `wattage` matches a listing that says `watt` |
| `qty`, `city` | only when the query states them (`500 pcs`, `in pune`) |

Cue words override the defaults: *only, original, genuine, exactly* make a spec `must`; *approx, around, or above,
minimum* make it `near`.

## What it is for

- **Ranking that fails gracefully.** Filter on `must`, widen on `near`, boost on `prefer`. A 7 W red bulb is shown
  and a 6 W green one is not.
- **Search on small hardware.** 4B parameters with a LoRA adapter; it runs on one consumer GPU or a laptop after
  quantisation, so a marketplace can call it on every query.
- **One spec vocabulary.** `key` + `also_called` map seller spec names onto one canonical name per category.
- **Listing help for sellers.** The ranked spec list says which specs a listing must state for buyers to find it.
- **Regulated and industrial catalogues.** On a medical device or a motor, a wrong `must` (size, phase, voltage) is a
  wrong product, not a weaker match.

## How it was built (Adaption platform)

```mermaid
flowchart LR
  R[Rules + 26 product types<br/>specsense/data/taxonomy.py] --> S[3,900 synthetic gold rows<br/>noise, typos, Hinglish, cue words]
  Q[Real buyer queries and titles<br/>B2B marketplace, motors-heavy] --> AD[Adaption Adaptive Data<br/>SpecSense Blueprint = schema + rules + examples]
  AD --> V[Our validator<br/>parse, repair, drop ungrounded specs,<br/>canonicalise keys]
  S --> T[Training set 4,893 rows]
  V --> T
  T --> AS[Adaption AutoScientist<br/>Qwen3.5-4B, LoRA, win rate vs base]
  AS --> M[SpecSense adapter<br/>HF + Kaggle]
  M --> E[Kaggle GPU eval<br/>exact metrics vs base]
```

1. **Synthetic gold (rules).** [`build_synthetic.py`](specsense/data/build_synthetic.py) writes queries for 26
   product types (motors, pumps, cables, MCBs, bearings, phones, laptops, gloves, paint and more). Labels come from
   explicit rules, so they are consistent. The queries carry typos (7%), cue words, quantities, cities, Hinglish
   (16%) and look-alike numbers (RAM vs storage, colour vs colour temperature, speed vs poles).
2. **Real queries labelled by Adaptive Data.** About 2,200 real buyer queries and product titles were sent through
   `datasets.adapt` with the **SpecSense Blueprint** ([`blueprint.md`](specsense/adaption/blueprint.md)) as the
   brand control. The Blueprint holds the schema, seven rules and two worked examples. Prompt rephrasing was off, so
   each query stays as the buyer typed it.
3. **Validation, not trust.** [`build_final.py`](specsense/data/build_final.py) parses every label, repairs order and
   rank, drops any spec whose value is not in the query (no invented values), and maps key variants to one name
   (`color` → `colour`, `rpm` → `speed`). Every drop is counted in `validation_report.json`.
4. **AutoScientist.** The training set was uploaded raw and trained with AutoScientist's own recipe for Qwen3.5-4B
   (LoRA r32 / α64, 4 epochs, cosine). AutoScientist judges each iteration by **win rate against the base model** and
   keeps the best checkpoint.
5. **Exact evaluation on Kaggle.** [`kaggle_runner.py`](specsense/eval/kaggle_runner.py) loads the base model with and
   without the adapter on a Kaggle GPU and scores both test sets with [`score.py`](specsense/eval/score.py).

## Data

| Split | Rows | Source | Labels |
|---|---|---|---|
| train | 4,893 | 3,900 synthetic (train + val) + 993 real queries and titles | rules (synthetic); Adaptive Data + validator (real) |
| test, synthetic | 400 | held-out templates, all 26 product types, 72 Hinglish | rules (gold) |
| test, real | 199 | real buyer queries and titles, never in training | Adaptive Data + validator (silver) |

The real test set is **silver**: an LLM labelled it under our Blueprint, then our validator checked it. Read its
scores as agreement with a careful labeller, not as human gold. One test query that also appeared in training was
removed (200 → 199).

## Results

> Filled in from [`results/scores.json`](results/scores.json) as each run finishes. Every number here is produced by
> [`score.py`](specsense/eval/score.py) on the files in the HF dataset.

**Pending: the base-model, SpecSense and hosted-reference runs are in progress.**

Metrics, all in %:

| Metric | What it checks |
|---|---|
| `parse` / `strict_json` | the output is JSON / is exactly one JSON object with nothing around it |
| `schema_valid` | the SpecSense contract holds: fields present, rank 1..n, tiers in order |
| `product_acc`, `category_leaf` | product name and leaf category match |
| `value_f1` | spec values found vs the reference (unit and case normalised) |
| `key_exact` / `key_synonym` | for matched values, the key is the canonical name / or one of its synonyms |
| `tier_acc` | for matched values, must / near / prefer agrees |
| `top1_acc` | the first-ranked spec is the reference's rank-1 spec |
| `pair_order` | for matched spec pairs in different tiers, the order agrees |
| `must_f1` | F1 on the set of deal-breaker values |
| `ungrounded` | predicted values whose words or numbers are not in the query (lower is better) |

## Quick start

```bash
pip install -U "transformers>=4.57" peft accelerate
```

```python
import json, torch
from peft import PeftModel
from transformers import AutoModelForImageTextToText, AutoTokenizer

BASE, ADAPTER = "Qwen/Qwen3.5-4B", "suleh/specsense-qwen3.5-4b"
tok = AutoTokenizer.from_pretrained(BASE)
model = AutoModelForImageTextToText.from_pretrained(BASE, torch_dtype=torch.bfloat16, device_map="auto")
model = PeftModel.from_pretrained(model, ADAPTER).eval()

INSTRUCTION = ("You are SpecSense. Read the buyer's product search query and return only JSON with: product, category, "
               "and specs ranked by what the buyer will not compromise on (match: must > near > prefer). Give each spec "
               "its canonical name as key, other names in also_called, and a normalised value. Add qty or city only if "
               "the query states them.")

def specsense(query: str) -> dict:
    msgs = [{"role": "user", "content": f"{INSTRUCTION}\nQuery: {query}"}]
    text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    ids = tok(text, return_tensors="pt").to(model.device)
    out = model.generate(**ids, max_new_tokens=512, do_sample=False)
    return json.loads(tok.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True))

print(specsense("6w red syska led bulb"))
```

Use the prompt exactly as above: the model was trained on it. Decode greedily (temperature 0).

## Reproduce

```bash
python -m venv .venv && .venv/Scripts/pip install -r requirements.txt     # Windows; use .venv/bin on Linux/macOS
# 1. synthetic gold (deterministic seeds)
python -m specsense.data.build_synthetic
# 2. real queries: sample, label with Adaptive Data + the Blueprint, validate
#    (the raw marketplace exports are not public; the labelled rows are in the HF dataset)
python -m specsense.data.prepare_real
python -m specsense.adaption.run upload-label data/real/to_label_train.csv --estimate   # quote first
python -m specsense.adaption.run upload-label data/real/to_label_train.csv
python -m specsense.adaption.run download <adapted_dataset_id> data/labelled/real_train.jsonl
python -m specsense.data.build_final --labelled data/labelled/real_train.jsonl --test-labelled data/labelled/real_test.jsonl
# 3. train with AutoScientist (we launched from the app to see the order summary; the API call is the same)
python -m specsense.adaption.run upload-raw data/final/train.jsonl
python -m specsense.adaption.run train <dataset_id> --model Qwen/Qwen3.5-4B
# 4. evaluate on a Kaggle GPU (base and SpecSense), then score locally
python -m specsense.eval.build_kaggle_kernel --modes base,specsense --adapter suleh/specsense-qwen3.5-4b
kaggle kernels push -p kaggle/specsense-eval
python -m specsense.eval.score data/synthetic/test.jsonl <pred.jsonl> --name specsense --out results/scores.jsonl
```

`ADAPTION_API_KEY` (and `HF_TOKEN`, `KAGGLE_API_TOKEN` for releases) are read from a git-ignored `.env`.

## Where this comes from

SpecSense continues our earlier ProductGemma work on Gemma models (Gemma 2 9B → Gemma 3 4B → Gemma 4 E4B, LoRA on
two T4 GPUs). On a held-out set of real motor queries, our best earlier Gemma 4 E4B run reached a key+value F1 of
20.3% against 6.0% for the marketplace's production rule-based extractor, which is 3.4 times better.
Those runs also taught us three lessons that shaped SpecSense:

- **A nested priority format broke training and scoring**, so SpecSense uses a flat ranked list with explicit `rank`
  and `match`.
- **Aggressive, clean-only training collapsed recall**, while a balanced mix helped. So SpecSense mixes rule-built
  gold with real queries.
- **Ranking needs its own metrics.** SpecSense's scorer adds `top1_acc`, `pair_order`, `tier_acc`, `must_f1`, strict
  JSON and schema validity.

## Limitations

- The real data leans towards industrial motors and extrusion machinery. The synthetic set covers 26 product types,
  not a whole catalogue.
- The real test labels are silver (LLM + validator), not human-checked.
- `also_called` lists are learned, not looked up. Treat them as candidates to map against your own spec master.
- English and Hinglish only. Other Indian languages are future work (Adaptive Data's translate step is the planned
  route).

## License

Code: Apache-2.0 ([LICENSE](LICENSE)). The model adapter follows the base model's license (Qwen3.5-4B, Apache-2.0).
Dataset: CC BY 4.0. Real queries are released with the data owner's permission; no buyer or seller identity is
included.

Built for the Adaptive Intelligence Challenge by HackCulture and Adaption Labs, using Adaptive Data and
AutoScientist.
