# Run G: D's data in the compact format (one name per spec; synonyms from a registry)

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-g) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b) · [Evaluation log](logs/run-g.log)

| | |
|---|---|
| Phase | v2 |
| Date | 2026-12-18 |
| Question | Is a smaller output better, or only cheaper? |
| Lesson | Better: +1.5 on broad and 40% fewer output tokens |
| Base model | Qwen3.5-4B |
| Output format | compact (one name per spec, rank by order; other names from the registry) |
| Training rows | 6,896 |
| Epochs | 4 |
| Learning rate | 1e-4 |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `c0f62218-774d-4cfd-9d1f-69e87e53f333` |
| AutoScientist judge win rate vs base | 0.56 (an LLM judge; see the lesson on run E) |
| Steps | 84 |
| Eval loss (min / last) | 0.0656 / 0.0656 |
| Parent run | [D](run-d.md) |

## Scores

| Metric | Broad | Hard | Hindi | Real | Synth. |
|---|---|---|---|---|---|
| value F1 | 87.3 | 87.5 | 75.7 | 85.4 | 86.2 |
| must F1 | 84.0 | 83.7 | 73.7 | 82.4 | 79.6 |
| tier accuracy | 91.7 | 93.3 | 91.1 | 96.8 | 89.1 |
| top-1 spec | 74.9 | 74.2 | 70.9 | 81.0 | 71.4 |
| category leaf | 68.6 | 62.5 | 67.2 | 67.8 | 93.2 |
| key name (with synonyms) | 91.6 | 89.8 | 89.1 | 93.1 | 96.8 |
| schema valid | 99.6 | 100.0 | 100.0 | 98.5 | 99.2 |
| ungrounded values (lower is better) | 0.9 | 2.2 | 39.2 | 0.9 | 3.9 |
| names per key (lower is better) | 2.03 | 2.55 | 1.46 | 1.89 | 1.39 |

Value F1 over all 1,378 rows: **85.9** (agent-checked gold: 85.8)

Against parent run D (paired bootstrap, 1,378 rows): **+1.96** value F1, 95% CI [+1.16, +2.82].

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-g`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-g) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-g")`)
- Predictions: `results/v2/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `G`)
