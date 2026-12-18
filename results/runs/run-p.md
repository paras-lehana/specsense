# Run P: N's recipe on Qwen3.5-9B

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-p) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b) · [Evaluation log](logs/run-p.log)

| | |
|---|---|
| Phase | v2 |
| Date | 2026-12-18 |
| Question | Size study |
| Lesson | 89.8 = N exactly; lower eval loss bought wording, not correct specs |
| Base model | Qwen3.5-9B |
| Output format | compact (one name per spec, rank by order; other names from the registry) |
| Training rows | 11,429 |
| Epochs | 8 |
| Learning rate | 1e-4 |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `4c03284c-0d78-43d0-8814-0b4d7389498b` |
| AutoScientist judge win rate vs base | 0.57 (an LLM judge; see the lesson on run E) |
| Steps | 168 |
| Eval loss (min / last) | 0.0541 / 0.0548 |
| Parent run | [N](run-n.md) |

## Scores

| Metric | Broad | Hard | Hindi | Real | Synth. |
|---|---|---|---|---|---|
| value F1 | 87.6 | 89.8 | 79.3 | 87.8 | 96.8 |
| must F1 | 84.6 | 86.2 | 77.1 | 85.9 | 95.0 |
| tier accuracy | 92.7 | 93.5 | 92.0 | 98.2 | 97.7 |
| top-1 spec | 77.4 | 72.6 | 69.2 | 84.9 | 90.4 |
| category leaf | 75.9 | 65.1 | 71.4 | 67.8 | 98.2 |
| key name (with synonyms) | 93.1 | 92.0 | 95.5 | 93.8 | 99.1 |
| schema valid | 99.4 | 99.5 | 100.0 | 100.0 | 98.8 |
| ungrounded values (lower is better) | 0.8 | 2.2 | 38.8 | 0.7 | 6.2 |
| names per key (lower is better) | 2.27 | 2.71 | 1.36 | 1.75 | 1.17 |

Value F1 over all 1,378 rows: **89.8** (agent-checked gold: 89.7)

Against parent run N (paired bootstrap, 1,378 rows): **-0.03** value F1, 95% CI [-0.90, +0.93] — no measurable difference.

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-p`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-p) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-p")`)
- Predictions: `results/v2/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `P`)
