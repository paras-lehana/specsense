# Run T: R's data + 1,618 invented queries across 12 industries (phones, laptops, shoes, food, home, tools, beauty, scooters, audio, industrial), each industry seeded with its own confusions (RAM vs storage on phones, RAM vs SSD on laptops, UK vs US vs EU shoe sizes)

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-t) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b) · [Evaluation log](logs/run-t.log)

| | |
|---|---|
| Phase | v3 |
| Date | 2026-12-19 |
| Question | Does the model reach the full product universe, beyond the marketplace's industries? |
| Lesson | Yes: unseen products 76.5 to 81.5 (+5.0 vs R, CI +3.4 to +6.8), largest on computers, beauty and the industrial long tail; the v2 tests hold (-0.3, noise) |
| Base model | Qwen3.5-4B |
| Output format | compact (one name per spec, rank by order; other names from the registry) |
| Training rows | 13,037 |
| Epochs | 8 |
| Learning rate | 1e-4 |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `e5c9c844-4e45-4563-9619-a3b8b0b066cd` |
| AutoScientist judge win rate vs base | 0.62 (an LLM judge; see the lesson on run E) |
| Steps | 168 |
| Eval loss (min / last) | 0.0549 / 0.0564 |
| Parent run | [R](run-r.md) |

## Scores

| Metric | Broad | Hard | Hindi | Real | Synth. | Universe | Amazon |
|---|---|---|---|---|---|---|---|
| value F1 | 88.1 | 88.3 | 75.0 | 85.7 | 96.3 | 81.5 | 81.0 |
| must F1 | 84.9 | 84.8 | 72.7 | 83.1 | 94.7 | 79.5 | 76.4 |
| tier accuracy | 93.0 | 93.9 | 90.5 | 98.1 | 97.3 | 93.5 | 88.4 |
| top-1 spec | 74.5 | 75.3 | 63.2 | 81.0 | 89.1 | 68.1 | 65.9 |
| category leaf | 77.4 | 65.6 | 71.4 | 67.8 | 98.8 | 83.4 | 54.5 |
| key name (with synonyms) | 92.2 | 89.5 | 89.4 | 93.3 | 98.4 | 92.1 | 82.5 |
| schema valid | 99.8 | 100.0 | 100.0 | 100.0 | 99.0 | 98.9 | 100.0 |
| ungrounded values (lower is better) | 1.0 | 2.5 | 38.1 | 0.5 | 6.5 | 0.4 | 2.0 |
| names per key (lower is better) | 2.18 | 2.57 | 1.62 | 1.84 | 1.21 | 2.14 | 3.48 |

Value F1 over all 1,378 rows: **89.1** (agent-checked gold: 89.1); over the seven core tests including universe and Amazon, checked labels where they exist (2,204 rows): **86.0**

Against parent run R (paired bootstrap, 1,378 rows): **-0.27** value F1, 95% CI [-0.93, +0.37] — no measurable difference.

On the universe test (unseen products, 12 industries): **+5.01** against run R, 95% CI [+3.37, +6.78].

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-t`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-t) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-t")`)
- Predictions: `results/v3/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `T`)
