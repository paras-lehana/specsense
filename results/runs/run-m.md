# Run M: I's data (with titles), 6 epochs

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-m) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b) · [Evaluation log](logs/run-m.log)

| | |
|---|---|
| Phase | v2 |
| Date | 2026-12-18 |
| Question | Do titles help once trained enough? |
| Lesson | No: same as J |
| Base model | Qwen3.5-4B |
| Output format | compact (one name per spec, rank by order; other names from the registry) |
| Training rows | 13,416 |
| Epochs | 6 |
| Learning rate | 1e-4 |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `d2640614-ae54-41a4-a282-c29ed5536214` |
| AutoScientist judge win rate vs base | 0.57 (an LLM judge; see the lesson on run E) |
| Steps | 126 |
| Eval loss (min / last) | 0.0621 / 0.0621 |
| Parent run | [J](run-j.md) |

## Scores

| Metric | Broad | Hard | Hindi | Real | Synth. |
|---|---|---|---|---|---|
| value F1 | 88.3 | 88.0 | 77.1 | 87.1 | 94.9 |
| must F1 | 85.1 | 84.4 | 74.2 | 84.3 | 92.3 |
| tier accuracy | 91.9 | 93.6 | 90.9 | 97.9 | 95.1 |
| top-1 spec | 77.4 | 73.1 | 68.4 | 83.2 | 87.3 |
| category leaf | 75.6 | 63.5 | 71.4 | 68.3 | 97.2 |
| key name (with synonyms) | 92.9 | 90.8 | 93.4 | 93.5 | 98.6 |
| schema valid | 99.8 | 99.5 | 100.0 | 100.0 | 98.8 |
| ungrounded values (lower is better) | 0.8 | 2.5 | 39.7 | 0.5 | 5.9 |
| names per key (lower is better) | 2.29 | 2.41 | 1.29 | 1.89 | 1.21 |

Value F1 over all 1,378 rows: **89.0** (agent-checked gold: 89.0)

Against parent run J (paired bootstrap, 1,378 rows): **-0.05** value F1, 95% CI [-0.55, +0.49] — no measurable difference.

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-m`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-m) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-m")`)
- Predictions: `results/v2/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `M`)
