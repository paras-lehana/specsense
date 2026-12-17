# SpecSense: a 4B model that knows which specs a buyer will not compromise on

SpecSense reads a short, messy buyer query such as `6w red syska led bulb`, `3 phase 5hp motor 1440 rpm` or
`8gb 128gb samsung phone`, including Hinglish. It returns the product, its category, and every spec in the query
**ranked by what the buyer will not compromise on**. Each spec gets one canonical name and a list of its other
names.

It is an open-weight LoRA on **Qwen3.5-4B**. We built the training data with **Adaption Adaptive Data** and
trained the model with **Adaption AutoScientist** for the *Adaptive Intelligence Challenge* (HackCulture x Adaption
Labs, December 2026).

[![SpecSense in 78 seconds: watch the explainer](https://huggingface.co/spaces/suleh/specsense-explorer/resolve/main/specsense-explainer.jpg)](https://huggingface.co/spaces/suleh/specsense-explorer/resolve/main/specsense-explainer.mp4)

*SpecSense in 78 seconds* · [watch](https://huggingface.co/spaces/suleh/specsense-explorer/resolve/main/specsense-explainer.mp4) · [Google Drive](https://drive.google.com/file/d/18sKjZvICVofxJVZMSmDZkza7ZiEJMaUg/view)

| | Link |
|---|---|
| Model (Hugging Face) | [suleh/specsense-qwen3.5-4b](https://huggingface.co/suleh/specsense-qwen3.5-4b) |
| Model (Kaggle) | [paraslehana/specsense](https://www.kaggle.com/models/paraslehana/specsense/Transformers/qwen3-5-4b-lora) |
| Dataset (Hugging Face) | [suleh/specsense-buyer-queries](https://huggingface.co/datasets/suleh/specsense-buyer-queries) |
| Evaluation notebooks (Kaggle, GPU) | [base model](https://www.kaggle.com/code/paraslehana/specsense-baseline-eval-qwen3-5-4b-zero-shot) · [SpecSense, released](https://www.kaggle.com/code/paraslehana/specsense-eval-run-c-released) · ablations: [LR 1e-5](https://www.kaggle.com/code/paraslehana/specsense-eval-qwen3-5-4b-lora), [synthetic only](https://www.kaggle.com/code/paraslehana/specsense-eval-synthetic-only-ablation) |
| Ablation adapters (Hugging Face) | [learning rate 1e-5](https://huggingface.co/suleh/specsense-qwen3.5-4b-lr1e-5) · [synthetic data only](https://huggingface.co/suleh/specsense-qwen3.5-4b-synthetic-only) |
| Explorer (browse test outputs) | [suleh/specsense-explorer](https://huggingface.co/spaces/suleh/specsense-explorer) |
| Dataset dashboard (Adaption Visualize) | [specsense.adaptionlabs.app](https://specsense.adaptionlabs.app) |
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

<!-- SHOWCASE:START -->
The released model's own greedy output for `6w red syska led bulb` (from the Kaggle evaluation notebook, not edited):

```json
{"product": "led bulb", "category": "Lighting > LED Bulbs",
 "specs": [
  {"rank": 1, "key": "colour", "value": "Red", "match": "must", "also_called": ["color", "light colour"]},
  {"rank": 2, "key": "wattage", "value": "6 W", "match": "near", "also_called": ["power", "watt"]},
  {"rank": 3, "key": "brand", "value": "Syska", "match": "prefer", "also_called": ["make", "manufacturer"]}]}
```

More queries, same notebook (rank. key = value, tier):

| Query | SpecSense output |
|---|---|
| `red led bulb around 7w` | 1. colour = Red, **must**<br>2. wattage = 7 W, **near** |
| `3 phase 5hp motor 1440 rpm` | 1. power = 5 HP, **must**<br>2. phase = Three Phase, **must**<br>3. speed = 1440 RPM, **must** |
| `8gb 128gb samsung phone` | 1. brand = Samsung, **must**<br>2. ram = 8 GB, **must**<br>3. internal storage = 128 GB, **must** |
| `laal 9w led bulb chahiye` | 1. colour temperature = Warm White (3000K), **must**<br>2. wattage = 9 W, **near** |
| `3 phase wali 2hp motor chahiye` | 1. power = 2 HP, **must**<br>2. phase = Three Phase, **must** |
| `original bosch 12v 7ah battery` | 1. voltage = 12 V, **must**<br>2. capacity = 7 Ah, **near**<br>3. brand = Bosch, **must** |
| `approx 40 m head 1 hp submersible pump` | 1. power = 1 HP, **must**<br>2. head = 40 m, **near** |
| `polycab 4 core copper wire 45 mtr` | 1. number of cores = 4 Core, **must**<br>2. conductor material = Copper, **must**<br>3. brand = Polycab, **prefer**<br>4. length = 45 m, **prefer** |
| `6202 open nbc bearing` | 1. bearing number = 6202, **must**<br>2. seal type = Open, **must**<br>3. brand = NBC, **prefer** |
<!-- SHOWCASE:END -->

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
4. **AutoScientist.** AutoScientist trains Qwen3.5-4B with LoRA (r32 / α64, 4 epochs, cosine), judges each
   iteration by **win rate against the base model**, and keeps the best checkpoint. We ran it three times:
   - **Run A**, synthetic rows only. Iteration 1 (learning rate 1e-5) missed the 0.70 target, so AutoScientist moved
     to 1e-4 for iteration 2 and reached a 0.82 win rate.
   - **Run B**, the full 4,893 rows. Iteration 1 at 1e-5 cleared the target (0.74) and the loop stopped there. Exact
     evaluation showed it had learned the format but almost never used the `near` tier.
   - **Run C, released**: the full rows at the 1e-4 that AutoScientist found in run A.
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

Every number below is written by [`readme_results.py`](specsense/eval/readme_results.py) from
[`results/scores.json`](results/scores.json). That file comes from [`score.py`](specsense/eval/score.py), run over the
saved predictions in `runs/` and the test files in the HF dataset.

<!-- RESULTS:START -->

On the **400 held-out gold queries**, training moved Qwen3.5-4B from **22.6% → 85.2%** on putting the right spec first and from **12.0% → 91.7%** on deal-breaker F1. Schema-valid output went from 0.0% to 99.2%.

The reference point is **Gemma 4 31B given our full 3.7k-character rulebook and two examples on every call**. On the same 150 gold rows it scores 59.4% top-1 and 67.6% deal-breaker F1; SpecSense scores 81.8% and 91.0% with 4B parameters and a one-paragraph prompt. Without the rulebook, Gemma 4 31B produced schema-valid output for 1.3% of queries.

On the **199 real buyer queries** (silver labels), top-1 went from 41.3% → 75.4% and deal-breaker F1 from 9.3% → 76.5%. Here the 31B reference is still ahead: on the same 100 rows it scores 76.1% top-1 against SpecSense's 68.5%. It reads the same rulebook that produced these silver labels, so treat it as an upper reference.

**What mattered.** Each ablation changes one thing against the released run C:

- **Learning rate** (same 4,893 rows): run B at 1e-5 vs run C at 1e-4. Gold top-1 51.9% → 85.2%, tier accuracy 75.8% → 95.3%. AutoScientist found 1e-4 itself (run A, iteration 2); run B stopped at its first iteration because 1e-5 already cleared the 0.70 win-rate target.
- **Real queries** (same learning rate): run A trained on synthetic rows only vs run C with 993 real rows added. Real-query top-1 43.6% → 75.4%, deal-breaker F1 50.9% → 76.5%, invented values 18.2% → 1.4%.

### Held-out synthetic test (400 rows, rule-labelled gold)

| Model | n | Schema valid | Spec value F1 | Key right | Tier right | Top-1 spec | Pair order | Deal-breaker F1 | Invented ↓ |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| **SpecSense 4B (run C, released)** | 400 | 99.2 | 94.4 | 98.2 | 95.3 | 85.2 | 94.4 | 91.7 | 6.2 |
| SpecSense 4B, LR 1e-5 (run B) | 400 | 98.2 | 72.3 | 89.2 | 75.8 | 51.9 | 70.5 | 63.8 | 7.0 |
| SpecSense 4B, synthetic only (run A) | 400 | 97.0 | 95.4 | 98.8 | 96.1 | 86.0 | 94.2 | 93.6 | 7.3 |
| Qwen3.5-4B base (zero-shot) | 400 | 0.0 | 44.6 | 0.6 | 10.6 | 22.6 | 41.2 | 12.0 | 9.4 |
| Gemma 4 31B + full Blueprint | 150 | 99.3 | 77.5 | 91.8 | 86.4 | 59.4 | 93.5 | 67.6 | 2.5 |
| Gemma 4 31B, short instruction | 150 | 1.3 | 2.8 | 0.0 | 60.0 | 1.4 | 25.0 | 4.5 | 0.3 |
| Qwen4 35B-A3B, short instruction | 150 | 0.0 | 38.1 | 15.3 | 69.4 | 23.1 | 59.0 | 33.2 | 11.9 |

### Real buyer queries (199 rows, silver labels)

| Model | n | Schema valid | Spec value F1 | Key right | Tier right | Top-1 spec | Pair order | Deal-breaker F1 | Invented ↓ |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| **SpecSense 4B (run C, released)** | 199 | 98.0 | 81.4 | 92.1 | 94.9 | 75.4 | 96.3 | 76.5 | 1.4 |
| SpecSense 4B, LR 1e-5 (run B) | 199 | 100.0 | 72.9 | 88.6 | 86.1 | 67.6 | 79.4 | 69.2 | 5.7 |
| SpecSense 4B, synthetic only (run A) | 199 | 83.4 | 60.7 | 86.4 | 86.7 | 43.6 | 68.8 | 50.9 | 18.2 |
| Qwen3.5-4B base (zero-shot) | 199 | 0.0 | 41.4 | 13.4 | 7.8 | 41.3 | 60.0 | 9.3 | 25.6 |
| Gemma 4 31B + full Blueprint | 100 | 99.0 | 84.0 | 95.2 | 96.3 | 76.1 | 100.0 | 78.8 | 0.5 |

### Like-for-like with the 31B reference (only the rows it was run on)

Synthetic gold:

| Model | n | Schema valid | Spec value F1 | Key right | Tier right | Top-1 spec | Pair order | Deal-breaker F1 | Invented ↓ |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| **SpecSense 4B (run C, released)** | 150 | 98.7 | 93.5 | 97.8 | 96.0 | 81.8 | 93.4 | 91.0 | 6.4 |
| SpecSense 4B, LR 1e-5 (run B) | 150 | 99.3 | 72.5 | 88.4 | 75.5 | 51.7 | 74.1 | 62.6 | 9.8 |
| SpecSense 4B, synthetic only (run A) | 150 | 95.3 | 94.2 | 98.5 | 96.9 | 82.5 | 93.0 | 93.0 | 8.6 |
| Qwen3.5-4B base (zero-shot) | 150 | 0.0 | 43.3 | 0.6 | 7.6 | 16.8 | 44.6 | 8.0 | 13.0 |
| Gemma 4 31B + full Blueprint | 150 | 99.3 | 77.5 | 91.8 | 86.4 | 59.4 | 93.5 | 67.6 | 2.5 |

Real, silver:

| Model | n | Schema valid | Spec value F1 | Key right | Tier right | Top-1 spec | Pair order | Deal-breaker F1 | Invented ↓ |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| **SpecSense 4B (run C, released)** | 100 | 99.0 | 78.2 | 93.8 | 93.8 | 68.5 | 96.5 | 73.2 | 1.9 |
| SpecSense 4B, LR 1e-5 (run B) | 100 | 100.0 | 71.9 | 88.8 | 86.3 | 65.2 | 85.2 | 66.9 | 5.1 |
| SpecSense 4B, synthetic only (run A) | 100 | 80.0 | 58.3 | 86.3 | 87.1 | 41.3 | 67.9 | 49.3 | 18.9 |
| Qwen3.5-4B base (zero-shot) | 100 | 0.0 | 41.7 | 13.4 | 6.7 | 43.5 | 63.6 | 7.2 | 26.1 |
| Gemma 4 31B + full Blueprint | 100 | 99.0 | 84.0 | 95.2 | 96.3 | 76.1 | 100.0 | 78.8 | 0.5 |

All values in %. Bold = the released model. `Invented`: predicted values not found in the query (lower is
better). Hosted references ran on the first *n* rows only. Full table with every metric:
[`results/README.md`](results/README.md).

<!-- RESULTS:END -->

How to read these numbers:

- **Same prompt for every model.** The base model and SpecSense get the same one-paragraph instruction and decode
  greedily on Kaggle (2× T4, fp16). The base had 640 new tokens and SpecSense 512, and the base never ran out (99.8%
  of its outputs are complete JSON).
- **The base model writes JSON, but not ours.** It names the key `canonical_name` instead of `key` and gives a tier
  (`match`) for only 13% of its specs and a `rank` for almost none, so `schema_valid` is 0 and key and tier scores
  are near zero. The value and order metrics still read the spec list it returns, so it gets credit for every value
  it finds.
- **The real test is silver.** Adaptive Data labelled it under the same Blueprint that labelled the real training
  rows, and our validator checked it. A model that agrees with that labeller scores high. "Gemma 4 31B + full
  Blueprint" is close to the labeller's own setup, so treat its real-test row as an upper reference, not a rival.
  The synthetic test is rule gold and independent of any LLM.
- **Hosted references are samples.** They ran through the Adaption Responses API at 7–54 s per call, so only the
  first 100–150 rows were scored.
- **One query fewer on the real test.** The base notebook ran before we removed a real test query that also appeared
  in training (200 → 199). `collect.py` re-scores every model on the same 199 rows.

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
# 3. train with AutoScientist (runs A and B were launched from the app; run C, released, with this call)
python -m specsense.adaption.run upload-raw data/final/train.jsonl
python -m specsense.adaption.run train <dataset_id> --model Qwen/Qwen3.5-4B --lr 1e-4 --iters 1 --target 0.9
python -m specsense.adaption.run download-model <run_id> models/runC.tgz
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
  route). Hinglish colour words are a known weak spot: in the showcase above, `laal` (red) came back as a colour
  temperature.
- 1.4% of predicted values on real queries are not in the query (invented). Check values against the query before
  filtering on them, as our validator does.
- Adaption lists a commercial licence for checkpoints under its Enterprise plan; check Adaption's terms before
  commercial use of the weights.

## License

Code: Apache-2.0 ([LICENSE](LICENSE)). The model adapter follows the base model's license (Qwen3.5-4B, Apache-2.0).
Dataset: CC BY 4.0. Real queries are released with the data owner's permission; no buyer or seller identity is
included.

Built for the Adaptive Intelligence Challenge by HackCulture and Adaption Labs, using Adaptive Data and
AutoScientist.
