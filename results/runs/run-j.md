# Run J: H's data, 6 epochs

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-j) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b) · [Evaluation log](logs/run-j.log)

| | |
|---|---|
| Phase | v2 |
| Date | 2026-12-18 |
| Question | Was the bigger set under-trained? |
| Lesson | Yes: +2.0 overall (95% CI +1.2 to +2.7); the trainer keeps steps per epoch fixed |
| Base model | Qwen3.5-4B |
| Output format | compact (one name per spec, rank by order; other names from the registry) |
| Training rows | 11,429 |
| Epochs | 6 |
| Learning rate | 1e-4 |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `d7399b6e-82aa-490c-9325-aac190495cec` |
| AutoScientist judge win rate vs base | 0.63 (an LLM judge; see the lesson on run E) |
| Steps | 126 |
| Eval loss (min / last) | 0.0596 / 0.0596 |
| Parent run | [H](run-h.md) |

## Scores

| Metric | Broad | Hard | Hindi | Real | Synth. |
|---|---|---|---|---|---|
| value F1 | 88.2 | 87.6 | 77.6 | 86.5 | 95.4 |
| must F1 | 84.6 | 83.8 | 73.8 | 83.9 | 92.9 |
| tier accuracy | 91.9 | 92.7 | 88.4 | 97.9 | 96.3 |
| top-1 spec | 77.1 | 72.6 | 70.1 | 81.6 | 88.3 |
| category leaf | 81.4 | 63.5 | 72.3 | 68.3 | 98.0 |
| key name (with synonyms) | 93.4 | 90.6 | 91.9 | 92.6 | 99.0 |
| schema valid | 99.8 | 99.5 | 100.0 | 100.0 | 98.8 |
| ungrounded values (lower is better) | 0.8 | 2.2 | 38.8 | 0.5 | 6.2 |
| names per key (lower is better) | 2.23 | 2.45 | 1.29 | 1.95 | 1.15 |

Value F1 over all 1,378 rows: **89.1** (agent-checked gold: 89.0)

Against parent run H (paired bootstrap, 1,378 rows): **+1.96** value F1, 95% CI [+1.14, +2.73].

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-j`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-j) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-j")`)
- Predictions: `results/v2/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `J`)
