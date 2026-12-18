# Run H: + more invented batches + long-message rewrites

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-h) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b) · [Evaluation log](logs/run-h.log)

| | |
|---|---|
| Phase | v2 |
| Date | 2026-12-18 |
| Question | Do long messages need their own data? |
| Lesson | Long queries +4, flat elsewhere: the bigger set was under-trained at 4 epochs |
| Base model | Qwen3.5-4B |
| Output format | compact (one name per spec, rank by order; other names from the registry) |
| Training rows | 11,429 |
| Epochs | 4 |
| Learning rate | 1e-4 |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `78489d25-04bf-4374-b28d-9a76aac6d6b5` |
| AutoScientist judge win rate vs base | 0.62 (an LLM judge; see the lesson on run E) |
| Steps | 84 |
| Eval loss (min / last) | 0.0680 / 0.0680 |
| Parent run | [F](run-f.md) |

## Scores

| Metric | Broad | Hard | Hindi | Real | Synth. |
|---|---|---|---|---|---|
| value F1 | 86.9 | 87.0 | 78.8 | 84.8 | 91.1 |
| must F1 | 82.4 | 81.3 | 76.4 | 81.5 | 85.6 |
| tier accuracy | 89.3 | 90.7 | 90.1 | 96.2 | 92.0 |
| top-1 spec | 74.7 | 69.9 | 70.1 | 79.3 | 78.2 |
| category leaf | 72.6 | 64.1 | 72.3 | 66.8 | 97.2 |
| key name (with synonyms) | 92.2 | 91.3 | 87.6 | 92.0 | 97.9 |
| schema valid | 98.9 | 99.5 | 100.0 | 98.5 | 98.8 |
| ungrounded values (lower is better) | 0.7 | 2.5 | 39.5 | 0.5 | 4.8 |
| names per key (lower is better) | 2.00 | 2.55 | 1.50 | 2.00 | 1.24 |

Value F1 over all 1,378 rows: **87.1** (agent-checked gold: 87.1)

Against parent run F (paired bootstrap, 1,378 rows): **-0.62** value F1, 95% CI [-1.13, -0.13].

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-h`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-h) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-h")`)
- Predictions: `results/v2/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `H`)
