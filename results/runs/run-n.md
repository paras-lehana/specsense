# Run N: H's data, 8 epochs

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-n) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b) · [Evaluation log](logs/run-n.log)

| | |
|---|---|
| Phase | v2 (released as SpecSense v2) |
| Date | 2026-12-18 |
| Question | More epochs? |
| Lesson | +0.7 more; eval loss turns up at the end: the limit for this data |
| Base model | Qwen3.5-4B |
| Output format | compact (one name per spec, rank by order; other names from the registry) |
| Training rows | 11,429 |
| Epochs | 8 |
| Learning rate | 1e-4 |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `98f01aaf-6202-47d8-971f-4cb2b0da8179` |
| AutoScientist judge win rate vs base | 0.58 (an LLM judge; see the lesson on run E) |
| Steps | 168 |
| Eval loss (min / last) | 0.0576 / 0.0589 |
| Parent run | [J](run-j.md) |

## Scores

| Metric | Broad | Hard | Hindi | Real | Synth. | Universe | Amazon |
|---|---|---|---|---|---|---|---|
| value F1 | 88.1 | 89.3 | 77.2 | 87.8 | 97.0 | 76.7 | 79.9 |
| must F1 | 85.3 | 85.8 | 76.0 | 85.5 | 95.2 | 74.0 | 75.4 |
| tier accuracy | 93.2 | 93.6 | 91.3 | 97.7 | 97.5 | 92.6 | 89.6 |
| top-1 spec | 77.6 | 74.7 | 65.8 | 82.7 | 88.8 | 58.1 | 63.2 |
| category leaf | 78.2 | 65.1 | 73.9 | 69.3 | 98.5 | 82.9 | 54.2 |
| key name (with synonyms) | 93.0 | 90.2 | 90.8 | 93.3 | 98.4 | 88.1 | 80.0 |
| schema valid | 99.8 | 100.0 | 99.2 | 100.0 | 98.8 | 97.7 | 99.7 |
| ungrounded values (lower is better) | 0.8 | 2.0 | 39.8 | 0.2 | 6.1 | 1.4 | 2.2 |
| names per key (lower is better) | 2.31 | 2.50 | 1.50 | 1.63 | 1.17 | 2.42 | 3.70 |

Value F1 over all 1,378 rows: **89.8** (agent-checked gold: 89.7); over the seven core tests including universe and Amazon, checked labels where they exist (2,204 rows): **84.9**

Against parent run J (paired bootstrap, 1,378 rows): **+0.72** value F1, 95% CI [+0.09, +1.37].

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-n`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-n) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-n")`)
- Predictions: `results/v2/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `N`)
