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
| AutoScientist judge win rate vs base | 0.62 (an LLM judge; see the lesson on run E) |
| Steps | 168 |
| Eval loss (min / last) | 0.0444 / 0.0444 |
| Parent run | [N](run-n.md) |

## Scores

| Metric | Broad | Hard | Hindi | Real | Synth. | Universe | Amazon |
|---|---|---|---|---|---|---|---|
| value F1 | 88.3 | 88.7 | 76.1 | 85.9 | 96.6 | 76.5 | 80.3 |
| must F1 | 85.6 | 85.3 | 75.2 | 83.3 | 94.6 | 73.7 | 76.8 |
| tier accuracy | 93.2 | 93.9 | 90.5 | 97.3 | 97.0 | 92.4 | 90.9 |
| top-1 spec | 75.4 | 75.3 | 65.0 | 81.0 | 90.9 | 56.0 | 63.7 |
| category leaf | 76.7 | 64.6 | 70.6 | 67.3 | 98.5 | 82.5 | 53.7 |
| key name (with synonyms) | 92.7 | 89.5 | 90.0 | 94.6 | 98.6 | 88.5 | 81.6 |
| schema valid | 99.6 | 99.5 | 100.0 | 99.5 | 99.2 | 98.6 | 100.0 |
| ungrounded values (lower is better) | 0.8 | 2.5 | 38.1 | 0.7 | 6.4 | 1.4 | 1.7 |
| names per key (lower is better) | 2.29 | 2.68 | 1.54 | 1.79 | 1.20 | 2.18 | 3.59 |

Value F1 over all 1,378 rows: **89.4** (agent-checked gold: 89.5); over the seven core tests including universe and Amazon, checked labels where they exist (2,204 rows): **84.7**

Against parent run N (paired bootstrap, 1,378 rows): **-0.43** value F1, 95% CI [-1.06, +0.18] — no measurable difference.

On the universe test (unseen products, 12 industries): **-0.17** against run N, 95% CI [-1.31, +0.97] — no measurable difference.

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-r`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-r) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-r")`)
- Predictions: `results/v3/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `R`)
