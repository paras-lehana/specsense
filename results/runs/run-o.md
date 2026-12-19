# Run O: J's recipe on Qwen3.5-9B

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-o) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b) · [Evaluation log](logs/run-o.log)

| | |
|---|---|
| Phase | v2 |
| Date | 2026-12-18 |
| Question | Size study: does a bigger model help? |
| Lesson | +0.5 (CI spans 0) at 2.5x the GPU time |
| Base model | Qwen3.5-9B |
| Output format | compact (one name per spec, rank by order; other names from the registry) |
| Training rows | 11,429 |
| Epochs | 6 |
| Learning rate | 1e-4 |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `296a1806-8557-44d5-84ed-f77029c5ec20` |
| AutoScientist judge win rate vs base | 0.54 (an LLM judge; see the lesson on run E) |
| Steps | 126 |
| Eval loss (min / last) | 0.0565 / 0.0565 |
| Parent run | [J](run-j.md) |

## Scores

| Metric | Broad | Hard | Hindi | Real | Synth. |
|---|---|---|---|---|---|
| value F1 | 87.9 | 89.8 | 79.2 | 86.2 | 96.5 |
| must F1 | 85.3 | 85.2 | 76.8 | 84.6 | 93.8 |
| tier accuracy | 91.8 | 92.0 | 91.5 | 98.7 | 95.4 |
| top-1 spec | 78.7 | 72.0 | 68.4 | 82.7 | 89.1 |
| category leaf | 77.8 | 65.6 | 70.6 | 66.8 | 98.2 |
| key name (with synonyms) | 92.8 | 91.2 | 92.5 | 93.7 | 98.6 |
| schema valid | 99.8 | 99.5 | 100.0 | 99.5 | 99.2 |
| ungrounded values (lower is better) | 0.8 | 2.0 | 38.7 | 0.9 | 6.3 |
| names per key (lower is better) | 2.13 | 2.73 | 1.36 | 1.80 | 1.18 |

Value F1 over all 1,378 rows: **89.6** (agent-checked gold: 89.6)

Against parent run J (paired bootstrap, 1,378 rows): **+0.52** value F1, 95% CI [-0.44, +1.54] — no measurable difference.

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-o`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-o) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-o")`)
- Predictions: `results/v2/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `O`)
