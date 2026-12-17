# SpecSense results

All numbers in %, produced by `python -m specsense.eval.collect` (scorer: `specsense/eval/score.py`).
Synthetic test: 400 rule-labelled gold rows. Real test: 199 real queries with silver labels (Adaptive Data +
validator). Hosted references ran on the first N rows only (n column). `ungrounded`: lower is better.

## Test: synthetic

| Model | n | strict_json | schema_valid | product_lenient | category_leaf | value_f1 | key_exact | key_synonym | tier_acc | top1_acc | pair_order | must_f1 | ungrounded |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gemma 4 31B, short instruction | 150 | 0.0 | 1.3 | 78.0 | 7.3 | 2.8 | 0.0 | 0.0 | 60.0 | 1.4 | 25.0 | 4.5 | 0.3 |
| Gemma 4 31B + full Blueprint | 150 | 100.0 | 99.3 | 79.3 | 42.7 | 77.5 | 68.9 | 91.8 | 86.4 | 59.4 | 93.5 | 67.6 | 2.5 |
| Qwen4 35B-A3B, short instruction | 150 | 0.7 | 0.0 | 52.0 | 14.0 | 38.1 | 9.9 | 15.3 | 69.4 | 23.1 | 59.0 | 33.2 | 11.9 |

## Test: real

| Model | n | strict_json | schema_valid | product_lenient | category_leaf | value_f1 | key_exact | key_synonym | tier_acc | top1_acc | pair_order | must_f1 | ungrounded |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gemma 4 31B + full Blueprint | 29 | 100.0 | 100.0 | 96.6 | 58.6 | 81.9 | 86.5 | 92.3 | 98.1 | 76.9 | 100.0 | 75.9 | 1.6 |
