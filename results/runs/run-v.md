# Run V: U's data at 10 epochs

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-v) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b) · [Evaluation log](logs/run-v.log)

| | |
|---|---|
| Phase | v3 |
| Date | 2026-12-19 |
| Question | With 41% more rows than N, is 8 epochs still enough? |
| Lesson | No: a tie (-0.2, CI -0.7 to +0.4); Amazon +0.9 but Hindi -3.2 (CI -6.0 to -0.4), and eval loss rises to 0.079 by the end: it over-fits, 8 epochs stays |
| Base model | Qwen3.5-4B |
| Output format | compact (one name per spec, rank by order; other names from the registry) |
| Training rows | 16,107 |
| Epochs | 10 |
| Learning rate | 1e-4 |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `94de0104-91a6-4f36-8149-6f04fba0c68a` |
| AutoScientist judge win rate vs base | 0.55 (an LLM judge; see the lesson on run E) |
| Steps | 230 |
| Eval loss (min / last) | 0.0658 / 0.0795 |
| Parent run | [U](run-u.md) |

## Scores

| Metric | Broad | Hard | Hindi | Real | Synth. | Universe | Amazon |
|---|---|---|---|---|---|---|---|
| value F1 | 87.2 | 89.0 | 76.1 | 86.1 | 96.4 | 80.6 | 84.0 |
| must F1 | 84.5 | 85.6 | 74.2 | 83.4 | 95.2 | 78.3 | 80.7 |
| tier accuracy | 93.3 | 94.2 | 92.0 | 97.6 | 98.2 | 93.1 | 92.0 |
| top-1 spec | 75.8 | 75.3 | 63.2 | 78.2 | 90.6 | 67.9 | 73.3 |
| category leaf | 77.4 | 64.1 | 74.8 | 71.4 | 97.8 | 86.1 | 59.4 |
| key name (with synonyms) | 92.2 | 92.2 | 90.9 | 94.9 | 99.1 | 90.5 | 86.8 |
| schema valid | 99.4 | 100.0 | 100.0 | 99.5 | 99.0 | 99.5 | 100.0 |
| ungrounded values (lower is better) | 0.8 | 2.3 | 36.8 | 1.0 | 6.6 | 0.6 | 1.7 |
| names per key (lower is better) | 2.26 | 2.39 | 1.42 | 1.65 | 1.16 | 2.36 | 3.22 |

Value F1 over all 1,378 rows: **89.0** (agent-checked gold: 89.1); over the seven core tests including universe and Amazon, checked labels where they exist (2,204 rows): **86.0**

Against parent run U (paired bootstrap, 1,378 rows): **-0.38** value F1, 95% CI [-0.97, +0.17] — no measurable difference.

On the universe test (unseen products, 12 industries): **-0.24** against run U, 95% CI [-1.44, +1.04] — no measurable difference.

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-v`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-v) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-v")`)
- Predictions: `results/v3/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `V`)
