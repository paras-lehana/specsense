# Run U: T's data + 3,070 real English shopping queries (Amazon ESCI train split) labelled under our Blueprint

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-u) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b) · [Evaluation log](logs/run-u.log)

| | |
|---|---|
| Phase | v3 (released as SpecSense v3) |
| Date | 2026-12-19 |
| Question | Do real web-shop queries from another market add to the invented ones? |
| Lesson | They help their own kind: Amazon +2.0 (CI -0.1 to +4.3; spec first 66% to 74%), Hindi +4.8 (CI +1.4 to +8.3), universe a tie; all seven tests pooled +0.2 vs T, +1.4 vs N |
| Base model | Qwen3.5-4B |
| Output format | compact (one name per spec, rank by order; other names from the registry) |
| Training rows | 16,107 |
| Epochs | 8 |
| Learning rate | 1e-4 |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `50d333cc-7ab7-497c-8fa3-493f836d52c4` |
| AutoScientist judge win rate vs base | 0.53 (an LLM judge; see the lesson on run E) |
| Steps | 184 |
| Eval loss (min / last) | 0.0641 / 0.0674 |
| Parent run | [T](run-t.md) |

## Scores

| Metric | Broad | Hard | Hindi | Real | Synth. | Universe | Amazon |
|---|---|---|---|---|---|---|---|
| value F1 | 88.0 | 89.0 | 79.4 | 85.4 | 96.1 | 80.8 | 83.1 |
| must F1 | 84.5 | 85.5 | 75.3 | 82.8 | 94.7 | 78.9 | 81.0 |
| tier accuracy | 92.6 | 93.7 | 88.1 | 97.8 | 97.1 | 93.5 | 93.7 |
| top-1 spec | 74.1 | 75.8 | 64.1 | 78.8 | 89.6 | 68.8 | 73.9 |
| category leaf | 77.8 | 65.1 | 73.1 | 70.4 | 98.0 | 86.1 | 58.9 |
| key name (with synonyms) | 92.8 | 91.4 | 89.7 | 94.6 | 98.2 | 93.1 | 87.0 |
| schema valid | 99.6 | 100.0 | 100.0 | 99.5 | 99.8 | 98.6 | 100.0 |
| ungrounded values (lower is better) | 1.0 | 2.2 | 36.7 | 0.7 | 6.4 | 0.5 | 1.2 |
| names per key (lower is better) | 2.20 | 2.48 | 1.58 | 1.84 | 1.26 | 2.14 | 3.00 |

Value F1 over all 1,378 rows: **89.4** (agent-checked gold: 89.4); over all seven tests including universe and Amazon, checked labels where they exist (2,204 rows): **86.2**

Against parent run T (paired bootstrap, 1,378 rows): **+0.26** value F1, 95% CI [-0.38, +0.90] — no measurable difference.

On the universe test (unseen products, 12 industries): **-0.71** against run T, 95% CI [-2.05, +0.50] — no measurable difference.

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-u`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-u) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-u")`)
- Predictions: `results/v3/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `U`)
