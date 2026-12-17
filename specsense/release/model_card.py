"""Write the Hugging Face / Kaggle model card from results/scores.json and the AutoScientist run record.

usage: python -m specsense.release.model_card --win-rate 0.69 --run-id <id> --out release/hf_model/README.md
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COLS = [("strict_json", "Strict JSON"), ("schema_valid", "Schema valid"), ("value_f1", "Value F1"),
        ("key_synonym", "Key right (canonical or synonym)"), ("tier_acc", "Tier acc."), ("top1_acc", "Top-1 spec"),
        ("pair_order", "Pair order"), ("must_f1", "Must F1"), ("ungrounded", "Ungrounded ↓")]


def table(scores, test):
    rows = [r for r in scores if r["test"] == test]
    if not rows:
        return "_pending_"
    out = ["| Model | n | " + " | ".join(c for _, c in COLS) + " |", "|---|---|" + "---|" * len(COLS)]
    for r in rows:
        name = f"**{r['model']}**" if r["model"].startswith("SpecSense 4B (run B") else r["model"]
        out.append(f"| {name} | {r['n']} | " + " | ".join("–" if r[k] is None else f"{r[k]:.1f}" for k, _ in COLS) + " |")
    return "\n".join(out)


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
- adaption
- autoscientist
---

# SpecSense (Qwen3.5-4B LoRA)

**Which spec will the buyer not compromise on?** SpecSense reads a short, noisy buyer query (`6w red syska led bulb`,
`3 phase 5hp motor 1440 rpm`, `8gb 128gb samsung phone`, Hinglish too) and returns one JSON object: the product, its
leaf category, and every spec in the query **ranked by what the buyer will not compromise on** (`must` > `near` >
`prefer`). Each spec gets one canonical name (`key`) and the other names sellers use (`also_called`).

A buyer who types `6w red syska led bulb` will take a 7 W red bulb but not a 6 W green one. Keyword search scores
both the same. SpecSense says colour is `must`, wattage is `near`, and the brand is `prefer`.

Built for the **Adaptive Intelligence Challenge** (HackCulture x Adaption Labs, December 2026). The training data
was built with **Adaption Adaptive Data**, and the model was trained with **Adaption AutoScientist**.

| | |
|---|---|
| Code, scorer, reproduce | [github.com/paras-lehana/specsense](https://github.com/paras-lehana/specsense) |
| Dataset | [suleh/specsense-buyer-queries](https://huggingface.co/datasets/suleh/specsense-buyer-queries) |
| Kaggle model | [paraslehana/specsense](https://www.kaggle.com/models/paraslehana/specsense) |
| Evaluation notebooks (Kaggle GPU) | {notebooks} |
| Dataset dashboard (Adaption Visualize) | [specsense.adaptionlabs.app](https://specsense.adaptionlabs.app) |

## Output

```json
{{"product": "led bulb", "category": "Lighting > LED Bulbs",
 "specs": [
  {{"rank": 1, "key": "colour",  "value": "Red",   "match": "must",   "also_called": ["color", "light colour"]}},
  {{"rank": 2, "key": "wattage", "value": "6 W",   "match": "near",   "also_called": ["watt", "power"]}},
  {{"rank": 3, "key": "brand",   "value": "Syska", "match": "prefer", "also_called": ["make", "manufacturer"]}}]}}
```

- `must`: a deal-breaker (a non-default colour, phase, voltage, size, motor HP, phone RAM, an "original" brand).
  Filter on it.
- `near`: the buyer accepts a step up or down (bulb wattage, mAh, star rating, "around 40 m head"). Widen on it.
- `prefer`: nice to have (the brand of an industrial part, pack size). Boost on it.
- Cue words override the defaults: *only, original, genuine, exactly* → `must`; *approx, around, or above, min* →
  `near`.
- `qty` and `city` appear only when the query states them.

## Use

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

def specsense(query):
    msgs = [{{"role": "user", "content": f"{{INSTRUCTION}}\\nQuery: {{query}}"}}]
    text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    ids = tok(text, return_tensors="pt").to(model.device)
    out = model.generate(**ids, max_new_tokens=512, do_sample=False)
    return json.loads(tok.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True))

print(specsense("6w red syska led bulb"))
```

Use the instruction exactly as written: the model was trained on it. Decode greedily. Needs `transformers>=4.57` and
`peft`. Fits on one 16 GB GPU in bf16/fp16.

## Training

- **Data:** 4,893 rows ([dataset card](https://huggingface.co/datasets/suleh/specsense-buyer-queries)).
  - 3,900 are rule-labelled synthetic queries over 26 product types, with typos, Hinglish, cue words, quantities,
    cities and look-alike numbers (RAM vs storage, colour vs colour temperature).
  - 993 are real buyer queries and product titles from a large Indian B2B marketplace. Adaption Adaptive Data
    labelled them under the SpecSense Blueprint (schema + 7 rules + 2 examples, no prompt rephrasing), and our
    validator checked them: it drops invented values, repairs ranks and canonicalises keys.
- **Trainer:** Adaption AutoScientist, instruction tuning, base `Qwen/Qwen3.5-4B`. Starting recipe: LoRA r 32,
  α 64, dropout 0, all attention and MLP projections, LR 1e-5, cosine (min ratio 0.1), warm-up 0.06, 4 epochs,
  weight decay 0.01, loss on completions only. AutoScientist searched from that start and kept the checkpoint with
  the best win rate.
- **AutoScientist result:** {winrate}
- **Compute:** 1× NVIDIA H100 80GB (Adaption), training and evaluation.

## Evaluation

All numbers are in %, from [`score.py`](https://github.com/paras-lehana/specsense/blob/main/specsense/eval/score.py).
Base and SpecSense ran greedy on a Kaggle T4 with the same prompt. The hosted references ran on the first *n* rows
through the Adaption Responses API.

- `Key right`: for matched values, the key is the canonical name or one of its synonyms.
- `Tier acc.`: must/near/prefer agrees with the reference.
- `Top-1 spec`: the first-ranked spec is the reference's rank-1 spec.
- `Pair order`: specs from different tiers come in the right order.
- `Must F1`: F1 on the deal-breaker values.
- `Ungrounded`: values not found in the query (lower is better).

### Held-out synthetic test (400 rows, rule-labelled gold)

{t_syn}

### Real buyer queries (199 rows, silver labels: Adaptive Data + validator, not human-checked)

{t_real}

## Limitations

- Real data leans towards industrial motors and extrusion machinery; the synthetic set covers 26 product types.
- The real test labels are silver, and `also_called` names are generated. Map them against your own spec master.
- English and Hinglish only.
- Category names follow the training labels, not a standard taxonomy such as UNSPSC or eCl@ss.

## Lineage

SpecSense continues the ProductGemma work (Gemma 2 9B → Gemma 3 4B → Gemma 4 E4B, LoRA). On real motor queries, the
best earlier Gemma 4 E4B run reached 20.3% key+value F1 against 6.0% for a production rule-based extractor. Those
runs showed that a nested priority format broke scoring and that clean-only training collapsed recall. SpecSense
therefore uses a flat ranked list, a mixed dataset, and ranking metrics.

## License

Apache-2.0 (adapter), following the base model. Dataset: CC BY 4.0.
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--win-rate", default="")
    ap.add_argument("--notebooks", default="see the GitHub README")
    ap.add_argument("--out", default="release/hf_model/README.md")
    a = ap.parse_args()
    p = ROOT / "results/scores.json"
    scores = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
    card = CARD.format(notebooks=a.notebooks, winrate=a.win_rate or "pending",
                       t_syn=table(scores, "synthetic"), t_real=table(scores, "real"))
    out = ROOT / a.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(card, encoding="utf-8")
    print("wrote", out)


if __name__ == "__main__":
    main()
