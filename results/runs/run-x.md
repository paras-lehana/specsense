# Run X: W's data + 320 Hindi queries in Devanagari across 115 products of every family, most naming a brand, unit or technical word in Devanagari

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-x) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b) · [Evaluation log](logs/run-x.log)

| | |
|---|---|
| Phase | v3 |
| Date | 2026-12-19 |
| Question | Do transliterated names fix the Devanagari gap? |
| Lesson | No: 320 invented Devanagari queries did not move Hindi (its Devanagari rows 80.5 to 79.9; all Hindi -0.6, CI -3.0 to +1.8) and cost 1.2 on universe 2 (CI -2.1 to -0.4). Devanagari had already risen with breadth (v2 75.3, W 80.5): what it lacks is not rows in its script |
| Base model | Qwen3.5-4B |
| Output format | compact (one name per spec, rank by order; other names from the registry) |
| Training rows | 17,050 |
| Epochs | 8 |
| Learning rate | 1e-4 |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `49fe7311-8a1c-47af-b417-62c3d59a1724` |
| AutoScientist judge win rate vs base | 0.58 (an LLM judge; see the lesson on run E) |
| Steps | 192 |
| Eval loss (min / last) | 0.0573 / 0.0592 |
| Parent run | [W](run-w.md) |

## Scores

| Metric | Broad | Hard | Hindi | Real | Synth. | Universe | Amazon |
|---|---|---|---|---|---|---|---|
| value F1 | 88.2 | 88.6 | 79.9 | 86.8 | 95.3 | 81.7 | 83.8 |
| must F1 | 85.0 | 85.6 | 78.9 | 84.8 | 93.8 | 79.9 | 80.8 |
| tier accuracy | 93.4 | 94.5 | 90.5 | 97.9 | 96.9 | 93.7 | 92.2 |
| top-1 spec | 76.0 | 75.8 | 70.1 | 81.6 | 88.8 | 68.1 | 72.8 |
| category leaf | 77.4 | 65.6 | 73.9 | 68.3 | 98.2 | 83.8 | 58.6 |
| key name (with synonyms) | 93.0 | 92.2 | 90.5 | 93.2 | 98.0 | 92.4 | 86.3 |
| schema valid | 99.8 | 100.0 | 100.0 | 100.0 | 99.5 | 99.8 | 100.0 |
| ungrounded values (lower is better) | 0.9 | 2.5 | 38.2 | 0.7 | 6.6 | 0.3 | 1.5 |
| names per key (lower is better) | 2.30 | 2.35 | 1.77 | 2.10 | 1.24 | 2.13 | 3.24 |

Value F1 over all 1,378 rows: **89.4** (agent-checked gold: 89.5); over the seven core tests including universe and Amazon, checked labels where they exist (2,204 rows): **86.6**

Against parent run W (paired bootstrap, 1,378 rows): **-0.01** value F1, 95% CI [-0.55, +0.53] — no measurable difference.

On the universe test (unseen products, 12 industries): **+0.14** against run W, 95% CI [-0.99, +1.27] — no measurable difference.

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-x`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-x) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-x")`)
- Predictions: `results/v3/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `X`)
