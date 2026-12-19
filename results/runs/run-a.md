# Run A: 3.9k synthetic rows only (26 product types)

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-a) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b) · [Evaluation log](logs/run-a.log)

| | |
|---|---|
| Phase | v1 |
| Date | 2026-12-17 |
| Question | Is rule-built synthetic data enough? |
| Lesson | No: it learns the format but invents values on real queries (18% ungrounded) |
| Base model | Qwen3.5-4B |
| Output format | full (rank, also_called in the output) |
| Training rows | 3,900 |
| Epochs | 4 |
| Learning rate | 1e-5, then 1e-4 (AutoScientist iteration 2) |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `c8287332-91ad-4e43-b22c-ec725d4693ee` |
| AutoScientist judge win rate vs base | 0.82 (an LLM judge; see the lesson on run E) |
| Steps | 84 |
| Eval loss (min / last) | 0.0087 / 0.0087 |

## Scores

| Metric | Broad | Hard | Hindi | Real | Synth. |
|---|---|---|---|---|---|
| value F1 | 62.5 | 72.2 | 44.0 | 60.7 | 95.4 |
| must F1 | 57.7 | 60.7 | 42.3 | 50.9 | 93.6 |
| tier accuracy | 79.7 | 75.0 | 76.7 | 86.7 | 96.1 |
| top-1 spec | 51.0 | 51.1 | 39.3 | 43.6 | 86.0 |
| category leaf | 28.6 | 42.7 | 44.5 | 32.7 | 99.5 |
| key name (with synonyms) | 80.7 | 78.6 | 75.0 | 86.4 | 98.8 |
| schema valid | 87.0 | 94.8 | 89.9 | 83.4 | 97.0 |
| ungrounded values (lower is better) | 10.5 | 8.1 | 47.6 | 18.2 | 7.3 |
| names per key (lower is better) | 2.83 | 3.28 | 2.12 | 2.53 | 1.13 |

Value F1 over all 1,378 rows: **70.9** (agent-checked gold: 70.8)

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-a`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-a) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-a")`)
- Predictions: `results/v2/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `A`)
