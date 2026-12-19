# Run C: B's data at the 1e-4 AutoScientist found in run A

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-c) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b) · [Evaluation log](logs/run-c.log)

| | |
|---|---|
| Phase | v1 (released as SpecSense v1) |
| Date | 2026-12-17 |
| Question | v1 release |
| Lesson | Good in its own domain (motors), 71 on queries from other industries |
| Base model | Qwen3.5-4B |
| Output format | full (rank, also_called in the output) |
| Training rows | 4,893 |
| Epochs | 4 |
| Learning rate | 1e-4 |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `538656fc-c186-4616-ae5f-26cf930b2f2d` |
| AutoScientist judge win rate vs base | 0.84 (an LLM judge; see the lesson on run E) |
| Steps | 84 |
| Eval loss (min / last) | 0.0342 / 0.0342 |
| Parent run | [B](run-b.md) |

## Scores

| Metric | Broad | Hard | Hindi | Real | Synth. | Universe | Amazon |
|---|---|---|---|---|---|---|---|
| value F1 | 71.4 | 78.9 | 53.9 | 81.7 | 94.3 | 68.0 | 57.6 |
| must F1 | 67.9 | 70.0 | 52.0 | 76.8 | 91.4 | 59.2 | 48.4 |
| tier accuracy | 83.7 | 78.9 | 84.6 | 95.2 | 95.0 | 77.8 | 77.2 |
| top-1 spec | 63.1 | 59.1 | 50.4 | 76.5 | 85.5 | 47.2 | 41.9 |
| category leaf | 47.9 | 53.1 | 57.1 | 59.3 | 99.0 | 75.9 | 49.4 |
| key name (with synonyms) | 86.1 | 81.8 | 82.5 | 91.8 | 98.2 | 88.2 | 75.5 |
| schema valid | 94.7 | 96.4 | 95.0 | 98.5 | 99.0 | 87.7 | 98.2 |
| ungrounded values (lower is better) | 5.8 | 6.2 | 43.2 | 1.7 | 6.4 | 7.8 | 11.3 |
| names per key (lower is better) | 2.67 | 3.37 | 2.22 | 1.95 | 1.19 | 2.34 | 3.91 |

Value F1 over all 1,378 rows: **78.5** (agent-checked gold: 78.5); over the seven core tests including universe and Amazon, checked labels where they exist (2,204 rows): **73.1**

Against parent run B (paired bootstrap, 1,378 rows): **+7.89** value F1, 95% CI [+6.63, +9.37].

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-c`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-c) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-c")`)
- Predictions: `results/v2/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `C`)
