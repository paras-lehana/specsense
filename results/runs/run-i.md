# Run I: H + 2k spec-master titles

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-i) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b) · [Evaluation log](logs/run-i.log)

| | |
|---|---|
| Phase | v2 |
| Date | 2026-12-18 |
| Question | Titles again, on the compact format? |
| Lesson | Help their own industry only |
| Base model | Qwen3.5-4B |
| Output format | compact (one name per spec, rank by order; other names from the registry) |
| Training rows | 13,416 |
| Epochs | 4 |
| Learning rate | 1e-4 |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `78b98dff-86b5-4f75-b963-cf3ebccb17e0` |
| AutoScientist judge win rate vs base | 0.60 (an LLM judge; see the lesson on run E) |
| Steps | 84 |
| Eval loss (min / last) | 0.0727 / 0.0727 |
| Parent run | [H](run-h.md) |

## Scores

| Metric | Broad | Hard | Hindi | Real | Synth. |
|---|---|---|---|---|---|
| value F1 | 87.3 | 87.3 | 77.0 | 87.2 | 89.6 |
| must F1 | 83.5 | 82.7 | 73.4 | 82.7 | 84.7 |
| tier accuracy | 90.3 | 92.2 | 88.9 | 95.6 | 90.8 |
| top-1 spec | 76.5 | 70.4 | 70.1 | 81.6 | 76.9 |
| category leaf | 71.8 | 66.1 | 70.6 | 66.3 | 96.8 |
| key name (with synonyms) | 92.2 | 91.3 | 89.9 | 93.3 | 97.7 |
| schema valid | 99.8 | 99.5 | 100.0 | 99.0 | 99.2 |
| ungrounded values (lower is better) | 0.7 | 2.7 | 39.6 | 0.2 | 4.3 |
| names per key (lower is better) | 2.08 | 2.43 | 1.38 | 1.75 | 1.30 |

Value F1 over all 1,378 rows: **87.2** (agent-checked gold: 87.2)

Against parent run H (paired bootstrap, 1,378 rows): **+0.01** value F1, 95% CI [-0.53, +0.53] — no measurable difference.

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-i`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-i) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-i")`)
- Predictions: `results/v2/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `I`)
