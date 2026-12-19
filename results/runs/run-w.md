# Run W: U's data + universe round 2: 623 invented queries for 8 more families (jewellery and eyewear, instruments, garden and pets, baby, fasteners and seals, smart home, health devices, vehicle spares and EV); 16 of their products (492 queries) held out as the universe 2 test

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-w) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b) · [Evaluation log](logs/run-w.log)

| | |
|---|---|
| Phase | v3 (released as SpecSense v3) |
| Date | 2026-12-19 |
| Question | Does a second round of families widen the universe further? |
| Lesson | Yes, for the families it adds: universe 2 +3.9 (CI +2.7 to +5.2; jewellery 78 to 92, fasteners 75 to 82, smart home 81 to 87) and everything else held (the seven core tests +0.3, a tie; synthetic -0.8) |
| Base model | Qwen3.5-4B |
| Output format | compact (one name per spec, rank by order; other names from the registry) |
| Training rows | 16,730 |
| Epochs | 8 |
| Learning rate | 1e-4 |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `f1aa79cf-c488-44c7-9529-e8a89f9fde04` |
| AutoScientist judge win rate vs base | 0.56 (an LLM judge; see the lesson on run E) |
| Steps | 192 |
| Eval loss (min / last) | 0.0694 / 0.0729 |
| Parent run | [U](run-u.md) |

## Scores

| Metric | Broad | Hard | Hindi | Real | Synth. | Universe | Amazon |
|---|---|---|---|---|---|---|---|
| value F1 | 88.0 | 89.2 | 80.5 | 86.4 | 95.3 | 81.5 | 83.9 |
| must F1 | 84.9 | 86.0 | 80.1 | 83.8 | 93.4 | 80.1 | 82.0 |
| tier accuracy | 93.0 | 94.3 | 93.1 | 97.3 | 96.5 | 94.8 | 94.1 |
| top-1 spec | 74.9 | 76.3 | 67.5 | 80.4 | 89.9 | 69.9 | 73.9 |
| category leaf | 75.4 | 62.5 | 74.8 | 68.3 | 97.5 | 84.7 | 60.4 |
| key name (with synonyms) | 92.7 | 91.7 | 89.6 | 93.3 | 98.3 | 93.0 | 86.6 |
| schema valid | 99.6 | 100.0 | 100.0 | 99.5 | 99.5 | 99.1 | 100.0 |
| ungrounded values (lower is better) | 0.6 | 2.0 | 38.4 | 0.5 | 6.3 | 0.4 | 1.2 |
| names per key (lower is better) | 2.15 | 2.39 | 1.54 | 2.00 | 1.28 | 2.12 | 3.14 |

Value F1 over all 1,378 rows: **89.4** (agent-checked gold: 89.5); over the seven core tests including universe and Amazon, checked labels where they exist (2,204 rows): **86.6**

Against parent run U (paired bootstrap, 1,378 rows): **+0.05** value F1, 95% CI [-0.50, +0.57] — no measurable difference.

On the universe test (unseen products, 12 industries): **+0.72** against run U, 95% CI [-0.50, +1.84] — no measurable difference.

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-w`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-w) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-w")`)
- Predictions: `results/v3/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `W`)
