# Run F: + all 3.9k v1 synthetic rows + Hindi/Hinglish (natural and translated)

[All training runs](README.md) · [Adapter on Hugging Face](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-f) · [Model card](https://huggingface.co/suleh/specsense-qwen3.5-4b) · [Evaluation log](logs/run-f.log)

| | |
|---|---|
| Phase | v2 |
| Date | 2026-12-18 |
| Question | Can we keep v1's strengths while broadening? |
| Lesson | Keep the old test's data or it regresses (synthetic 86 → 92) |
| Base model | Qwen3.5-4B |
| Output format | compact (one name per spec, rank by order; other names from the registry) |
| Training rows | 10,307 |
| Epochs | 4 |
| Learning rate | 1e-4 |
| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |
| AutoScientist run | `51840781-33a2-44e4-814d-f737ccc9db4f` |
| AutoScientist judge win rate vs base | 0.61 (an LLM judge; see the lesson on run E) |
| Steps | 84 |
| Eval loss (min / last) | 0.0556 / 0.0556 |
| Parent run | [G](run-g.md) |

## Scores

| Metric | Broad | Hard | Hindi | Real | Synth. |
|---|---|---|---|---|---|
| value F1 | 87.2 | 88.3 | 77.5 | 85.9 | 92.0 |
| must F1 | 82.8 | 84.0 | 74.3 | 82.2 | 87.7 |
| tier accuracy | 90.1 | 91.9 | 88.9 | 96.6 | 93.6 |
| top-1 spec | 74.1 | 70.4 | 70.1 | 82.1 | 81.0 |
| category leaf | 70.1 | 63.0 | 69.7 | 67.8 | 97.5 |
| key name (with synonyms) | 92.0 | 91.1 | 90.9 | 91.9 | 98.1 |
| schema valid | 99.4 | 100.0 | 100.0 | 99.5 | 98.8 |
| ungrounded values (lower is better) | 0.7 | 2.0 | 39.0 | 0.7 | 4.5 |
| names per key (lower is better) | 2.02 | 2.57 | 1.29 | 1.95 | 1.23 |

Value F1 over all 1,378 rows: **87.8** (agent-checked gold: 87.7)

Against parent run G (paired bootstrap, 1,378 rows): **+1.88** value F1, 95% CI [+1.21, +2.49].

## Files

- Adapter: [`suleh/specsense-qwen3.5-4b` branch `run-f`](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-f) (`PeftModel.from_pretrained(base, "suleh/specsense-qwen3.5-4b", revision="run-f")`)
- Predictions: `results/v2/predictions/` (one JSONL per test)
- Scores: `results/v3/scores.json` (key `F`)
