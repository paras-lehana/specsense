# Run R: N's data with the critic's label-error patterns fixed by rule (339 rows)

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-r) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b) · [Evaluation log](logs/run-r.log)

| | |
|---|---|
| Phase | v3 |
| Date | 2026-12-18 |
| Question | Do the labeller's systematic errors cost accuracy? |
| Lesson | No measurable change (-0.4, CI -1.1 to +0.2): closer to the checked gold, -1.9 on the real test whose silver labels keep the removed patterns |
| Base model | Qwen3.5-4B |
| Output format | compact (one name per spec, rank by order; other names from the registry) |
| Training rows | 11,429 |
| Epochs | 8 |
| Learning rate | 1e-4 |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `9232e3a9-ccb1-4f02-b3fc-ff1bbe6872d0` |
| Steps | 168 |
| Eval loss (min / last) | 0.0444 / 0.0444 |
| Parent run | [N](run-n.md) |

## Scores

| Metric | Broad | Hard | Hindi | Real | Synth. |
|---|---|---|---|---|---|
| value F1 | 88.3 | 88.7 | 76.1 | 85.9 | 96.6 |
| must F1 | 85.6 | 85.3 | 75.2 | 83.3 | 94.6 |
| tier accuracy | 93.2 | 93.9 | 90.5 | 97.3 | 97.0 |
| top-1 spec | 75.4 | 75.3 | 65.0 | 81.0 | 90.9 |
| category leaf | 76.7 | 64.6 | 70.6 | 67.3 | 98.5 |
| key name (with synonyms) | 92.7 | 89.5 | 90.0 | 94.6 | 98.6 |
| schema valid | 99.6 | 99.5 | 100.0 | 99.5 | 99.2 |
| ungrounded values (lower is better) | 0.8 | 2.5 | 38.1 | 0.7 | 6.4 |
| names per key (lower is better) | 2.29 | 2.68 | 1.54 | 1.79 | 1.20 |

Value F1 over all 1,378 rows: **89.4** (agent-checked gold: 89.5)

Against parent run N (paired bootstrap, 1,378 rows): **-0.43** value F1, 95% CI [-1.06, +0.18] — no measurable difference.

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-r`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-r) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-r")`)
- Predictions: `results/v3/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `R`)
