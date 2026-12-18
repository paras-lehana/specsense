# Run E: D + 2k product titles from a marketplace spec master

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-e) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b) · [Evaluation log](logs/run-e.log)

| | |
|---|---|
| Phase | v2 |
| Date | 2026-12-18 |
| Question | Do catalogue titles help? |
| Lesson | Only their own industry; the judge liked it most (0.90), task metrics did not |
| Base model | Qwen3.5-4B |
| Output format | full (rank, also_called in the output) |
| Training rows | 8,883 |
| Epochs | 4 |
| Learning rate | 1e-4 |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `079320c4-a5e2-4e13-a4e5-c515cf813a87` |
| AutoScientist judge win rate vs base | 0.90 (an LLM judge; see the lesson on run E) |
| Steps | 84 |
| Eval loss (min / last) | 0.1161 / 0.1161 |
| Parent run | [D](run-d.md) |

## Scores

| Metric | Broad | Hard | Real | Synth. |
|---|---|---|---|---|
| value F1 | 85.6 | 87.0 | 85.1 | 81.3 |
| must F1 | 82.4 | 82.5 | 81.9 | 74.5 |
| tier accuracy | 90.0 | 91.2 | 97.1 | 87.1 |
| top-1 spec | 74.9 | 71.0 | 80.4 | 66.5 |
| category leaf | 66.2 | 63.5 | 69.3 | 86.8 |
| key name (with synonyms) | 90.9 | 88.5 | 92.2 | 94.9 |
| schema valid | 98.5 | 100.0 | 99.5 | 99.5 |
| ungrounded values (lower is better) | 0.6 | 2.2 | 0.5 | 3.6 |
| names per key (lower is better) | 2.12 | 2.62 | 1.72 | 1.65 |

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-e`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-e) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-e")`)
- Predictions: `results/v2/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `E`)
