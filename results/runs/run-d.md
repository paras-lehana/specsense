# Run D: + 3.4k queries invented across 35 industries (Invent a Dataset)

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-d) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b) · [Evaluation log](logs/run-d.log)

| | |
|---|---|
| Phase | v2 |
| Date | 2026-12-18 |
| Question | Does broad invented data fix the narrow domain? |
| Lesson | Yes: broad data was the biggest single lever (+14 on broad) |
| Base model | Qwen3.5-4B |
| Output format | full (rank, also_called in the output) |
| Training rows | 6,896 |
| Epochs | 4 |
| Learning rate | 1e-4 |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `a1f947fb-70f8-4f17-bba2-483c2f14db06` |
| AutoScientist judge win rate vs base | 0.87 (an LLM judge; see the lesson on run E) |
| Steps | 84 |
| Eval loss (min / last) | 0.1195 / 0.1195 |
| Parent run | [C](run-c.md) |

## Scores

| Metric | Broad | Hard | Hindi | Real | Synth. |
|---|---|---|---|---|---|
| value F1 | 85.8 | 87.6 | 75.1 | 82.9 | 82.6 |
| must F1 | 83.6 | 83.0 | 74.1 | 78.7 | 76.2 |
| tier accuracy | 92.3 | 91.5 | 91.2 | 95.9 | 88.0 |
| top-1 spec | 74.1 | 71.5 | 65.0 | 76.5 | 67.8 |
| category leaf | 68.4 | 64.6 | 70.6 | 66.8 | 90.8 |
| key name (with synonyms) | 91.6 | 89.2 | 90.2 | 92.3 | 95.7 |
| schema valid | 98.7 | 100.0 | 100.0 | 99.5 | 99.2 |
| ungrounded values (lower is better) | 0.9 | 2.5 | 38.5 | 0.5 | 4.0 |
| names per key (lower is better) | 2.15 | 2.83 | 1.92 | 1.89 | 1.57 |

Value F1 over all 1,378 rows: **83.9** (agent-checked gold: 83.9)

Against parent run C (paired bootstrap, 1,378 rows): **+5.42** value F1, 95% CI [+3.95, +6.78].

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-d`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-d) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-d")`)
- Predictions: `results/v2/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `D`)
