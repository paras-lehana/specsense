# Run K: F + full-Devanagari rewrites

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-k) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b) · [Evaluation log](logs/run-k.log)

| | |
|---|---|
| Phase | v2 |
| Date | 2026-12-18 |
| Question | Is the script the Hindi bottleneck? |
| Lesson | No Hindi gain: script was not the bottleneck |
| Base model | Qwen3.5-4B |
| Output format | compact (one name per spec, rank by order; other names from the registry) |
| Training rows | 10,843 |
| Epochs | 4 |
| Learning rate | 1e-4 |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `d51da97b-001d-4300-a026-a8f663134e22` |
| AutoScientist judge win rate vs base | 0.57 (an LLM judge; see the lesson on run E) |
| Steps | 84 |
| Eval loss (min / last) | 0.0598 / 0.0598 |
| Parent run | [F](run-f.md) |

## Scores

| Metric | Broad | Hard | Hindi | Real | Synth. |
|---|---|---|---|---|---|
| value F1 | 87.6 | 87.2 | 77.0 | 85.4 | 91.1 |
| must F1 | 84.1 | 83.4 | 74.6 | 81.2 | 87.0 |
| tier accuracy | 91.6 | 93.6 | 90.3 | 95.5 | 92.6 |
| top-1 spec | 74.9 | 71.0 | 69.2 | 78.8 | 80.5 |
| category leaf | 72.0 | 61.5 | 70.6 | 65.8 | 97.5 |
| key name (with synonyms) | 92.6 | 90.4 | 89.3 | 91.3 | 98.2 |
| schema valid | 99.6 | 100.0 | 99.2 | 98.0 | 99.0 |
| ungrounded values (lower is better) | 0.8 | 2.0 | 39.3 | 0.9 | 4.9 |
| names per key (lower is better) | 2.07 | 2.55 | 1.38 | 2.11 | 1.24 |

Value F1 over all 1,378 rows: **87.4** (agent-checked gold: 87.4)

Against parent run F (paired bootstrap, 1,378 rows): **-0.35** value F1, 95% CI [-0.86, +0.21] — no measurable difference.

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-k`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-k) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-k")`)
- Predictions: `results/v2/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `K`)
