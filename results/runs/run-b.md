# Run B: + 993 real motor queries labelled by Adaptive Data

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-b) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b)

| | |
|---|---|
| Phase | v1 |
| Date | 2026-12-17 |
| Question | Does a low learning rate suffice? |
| Lesson | 1e-5 cleared the judge's target but almost never used the near tier |
| Base model | Qwen3.5-4B |
| Output format | full (rank, also_called in the output) |
| Training rows | 4,893 |
| Epochs | 4 |
| Learning rate | 1e-5 |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `6e2f1b74-7ff4-421a-a227-3693c3e4d86c` |
| AutoScientist judge win rate vs base | 0.74 (an LLM judge; see the lesson on run E) |
| Steps | 84 |
| Eval loss (min / last) | 0.1771 / 0.1771 |
| Parent run | [A](run-a.md) |

## Scores

| Metric | Broad | Hard | Hindi | Real | Synth. |
|---|---|---|---|---|---|
| value F1 | 70.1 | 75.9 | 54.2 | 73.2 | 72.8 |
| must F1 | 68.4 | 67.8 | 53.3 | 69.5 | 63.8 |
| tier accuracy | 82.2 | 78.4 | 77.3 | 86.2 | 75.3 |
| top-1 spec | 55.6 | 55.4 | 44.4 | 68.2 | 51.9 |
| category leaf | 48.1 | 51.6 | 46.2 | 46.7 | 61.5 |
| key name (with synonyms) | 84.8 | 81.1 | 82.7 | 88.7 | 89.3 |
| schema valid | 97.6 | 96.9 | 98.3 | 100.0 | 98.2 |
| ungrounded values (lower is better) | 7.0 | 5.5 | 45.5 | 5.7 | 7.0 |
| names per key (lower is better) | 3.21 | 4.05 | 2.50 | 2.35 | 2.16 |

Value F1 over all 1,378 rows: **70.6** (agent-checked gold: 70.5)

Against parent run A (paired bootstrap, 1,378 rows): **-0.29** value F1, 95% CI [-2.00, +1.32] — no measurable difference.

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-b`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-b) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-b")`)
- Predictions: `results/v2/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `B`)
