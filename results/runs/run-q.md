# Run Q: N's recipe on Qwen3.5-2B

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-q) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b) · [Evaluation log](logs/run-q.log)

| | |
|---|---|
| Phase | v2 |
| Date | 2026-12-18 |
| Question | Size study |
| Lesson | 86.0: the 2B is a usable cheap tier, not a replacement |
| Base model | Qwen3.5-2B |
| Output format | compact (one name per spec, rank by order; other names from the registry) |
| Training rows | 11,429 |
| Epochs | 8 |
| Learning rate | 1e-4 |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `8a23e929-8d88-46ce-b423-4669338d2283` |
| AutoScientist judge win rate vs base | 0.79 (an LLM judge; see the lesson on run E) |
| Steps | 168 |
| Eval loss (min / last) | 0.0758 / 0.0758 |
| Parent run | [N](run-n.md) |

## Scores

| Metric | Broad | Hard | Hindi | Real | Synth. |
|---|---|---|---|---|---|
| value F1 | 83.6 | 86.9 | 70.7 | 86.0 | 93.3 |
| must F1 | 81.5 | 83.0 | 69.2 | 83.9 | 91.3 |
| tier accuracy | 93.0 | 93.5 | 90.5 | 98.7 | 96.2 |
| top-1 spec | 72.7 | 71.0 | 66.7 | 81.0 | 86.2 |
| category leaf | 70.3 | 61.5 | 63.9 | 63.3 | 97.5 |
| key name (with synonyms) | 90.9 | 91.4 | 87.7 | 93.4 | 98.2 |
| schema valid | 99.6 | 100.0 | 99.2 | 100.0 | 99.5 |
| ungrounded values (lower is better) | 1.1 | 2.3 | 38.2 | 0.5 | 5.7 |
| names per key (lower is better) | 2.21 | 2.55 | 1.57 | 1.90 | 1.24 |

Value F1 over all 1,378 rows: **86.0** (agent-checked gold: 86.0)

Against parent run N (paired bootstrap, 1,378 rows): **-3.83** value F1, 95% CI [-4.87, -2.78].

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-q`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-q) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-q")`)
- Predictions: `results/v2/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `Q`)
