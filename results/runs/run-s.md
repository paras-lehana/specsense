# Run S: R's data and epochs at twice the learning rate (2e-4)

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-s) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b) · [Evaluation log](logs/run-s.log)

| | |
|---|---|
| Phase | v3 |
| Date | 2026-12-18 |
| Question | Learning-rate study: is 1e-4 still right at 8 epochs? |
| Lesson | Tie with R (+0.1, CI -0.6 to +0.7): 2e-4 fits the rule-made synthetic rows harder (+1.5) and over-fits by the end (eval loss 0.041 to 0.052); keep 1e-4 |
| Base model | Qwen3.5-4B |
| Output format | compact (one name per spec, rank by order; other names from the registry) |
| Training rows | 11,429 |
| Epochs | 8 |
| Learning rate | 2e-4 |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `e488bc40-7499-40ec-9944-a80c1b78b537` |
| AutoScientist judge win rate vs base | 0.58 (an LLM judge; see the lesson on run E) |
| Steps | 168 |
| Eval loss (min / last) | 0.0411 / 0.0518 |
| Parent run | [R](run-r.md) |

## Scores

| Metric | Broad | Hard | Hindi | Real | Synth. |
|---|---|---|---|---|---|
| value F1 | 87.6 | 89.1 | 75.6 | 85.3 | 98.0 |
| must F1 | 85.2 | 85.2 | 71.8 | 83.0 | 96.6 |
| tier accuracy | 93.3 | 93.6 | 87.8 | 98.4 | 98.4 |
| top-1 spec | 76.7 | 76.9 | 63.2 | 77.7 | 93.8 |
| category leaf | 77.6 | 65.1 | 70.6 | 71.4 | 98.2 |
| key name (with synonyms) | 92.5 | 90.7 | 89.9 | 95.4 | 99.1 |
| schema valid | 99.8 | 99.5 | 100.0 | 99.5 | 99.2 |
| ungrounded values (lower is better) | 0.7 | 2.3 | 37.1 | 0.7 | 6.7 |
| names per key (lower is better) | 2.34 | 2.50 | 1.58 | 1.68 | 1.17 |

Value F1 over all 1,378 rows: **89.5** (agent-checked gold: 89.5)

Against parent run R (paired bootstrap, 1,378 rows): **+0.07** value F1, 95% CI [-0.60, +0.71] — no measurable difference.

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-s`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-s) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-s")`)
- Predictions: `results/v3/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `S`)
