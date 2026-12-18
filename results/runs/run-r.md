# Run R: N's data with the critic's label-error patterns fixed by rule (339 rows)

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-r) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b)

| | |
|---|---|
| Phase | v3 |
| Date | 2026-12-18 |
| Question | Do the labeller's systematic errors cost accuracy? |
| Lesson | (running) |
| Base model | Qwen3.5-4B |
| Output format | compact (one name per spec, rank by order; other names from the registry) |
| Training rows | 11,429 |
| Epochs | 8 |
| Learning rate | 1e-4 |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `9232e3a9-ccb1-4f02-b3fc-ff1bbe6872d0` |
| Parent run | [N](run-n.md) |

## Scores

| Metric |  |
|---|
| value F1 |  |
| must F1 |  |
| tier accuracy |  |
| top-1 spec |  |
| category leaf |  |
| key name (with synonyms) |  |
| schema valid |  |
| ungrounded values (lower is better) |  |
| names per key (lower is better) |  |

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-r`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-r) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-r")`)
- Predictions: `results/v3/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `R`)
