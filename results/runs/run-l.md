# Run L: J's recipe on Qwen3.5-2B

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-l) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b) · [Evaluation log](logs/run-l.log)

| | |
|---|---|
| Phase | v2 |
| Date | 2026-12-18 |
| Question | Size study: how small can it go? |
| Lesson | -3.8 overall, -6.4 on Hindi; half the GPU time |
| Base model | Qwen3.5-2B |
| Output format | compact (one name per spec, rank by order; other names from the registry) |
| Training rows | 11,429 |
| Epochs | 6 |
| Learning rate | 1e-4 |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `aae0dd1a-d9b3-406e-8f3c-f415a9b698da` |
| AutoScientist judge win rate vs base | 0.81 (an LLM judge; see the lesson on run E) |
| Steps | 126 |
| Eval loss (min / last) | 0.0796 / 0.0796 |
| Parent run | [J](run-j.md) |

## Scores

| Metric | Broad | Hard | Hindi | Real | Synth. |
|---|---|---|---|---|---|
| value F1 | 83.6 | 86.9 | 69.0 | 84.0 | 92.3 |
| must F1 | 80.8 | 82.9 | 68.1 | 81.5 | 89.5 |
| tier accuracy | 92.3 | 92.6 | 91.4 | 98.4 | 93.8 |
| top-1 spec | 71.2 | 71.5 | 62.4 | 80.4 | 83.6 |
| category leaf | 70.7 | 63.0 | 60.5 | 62.8 | 97.5 |
| key name (with synonyms) | 90.0 | 89.1 | 87.9 | 92.2 | 97.8 |
| schema valid | 99.4 | 100.0 | 100.0 | 100.0 | 99.5 |
| ungrounded values (lower is better) | 1.5 | 2.3 | 39.3 | 0.7 | 5.7 |
| names per key (lower is better) | 2.20 | 2.71 | 1.46 | 1.80 | 1.27 |

Value F1 over all 1,378 rows: **85.3** (agent-checked gold: 85.5)

Against parent run J (paired bootstrap, 1,378 rows): **-3.78** value F1, 95% CI [-4.79, -2.68].

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-l`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-l) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-l")`)
- Predictions: `results/v2/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `L`)
