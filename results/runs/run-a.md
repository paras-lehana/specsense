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

| Metric | Real | Synth. |
|---|---|---|
| value F1 | 60.7 | 95.4 |
| must F1 | 50.9 | 93.6 |
| tier accuracy | 86.7 | 96.1 |
| top-1 spec | 43.6 | 86.0 |
| category leaf | 32.7 | 99.5 |
| key name (with synonyms) | 86.4 | 98.8 |
| schema valid | 83.4 | 97.0 |
| ungrounded values (lower is better) | 18.2 | 7.3 |
| names per key (lower is better) | 2.53 | 1.13 |

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-a`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-a) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-a")`)
- Predictions: `results/v2/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `A`)
