# SpecSense results

All numbers in %, produced by `python -m specsense.eval.collect` (scorer: `specsense/eval/score.py`).
Synthetic test: 400 rule-labelled gold rows. Real test: 199 real queries with silver labels (Adaptive Data +
validator). Hosted references ran on the first N rows only (n column). `ungrounded`: lower is better.
Every prediction file scored here is in `results/predictions/` (one JSON line per test id: `id`, `output`).

## Test: synthetic

| Model | n | strict_json | schema_valid | product_lenient | category_leaf | value_f1 | key_exact | key_synonym | tier_acc | top1_acc | pair_order | must_f1 | ungrounded |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen3.5-4B base (zero-shot) | 400 | 99.8 | 0.0 | 79.5 | 6.0 | 44.6 | 0.6 | 0.6 | 10.6 | 22.6 | 41.2 | 12.0 | 9.4 |
| SpecSense 4B (run C, released) | 400 | 100.0 | 99.2 | 99.5 | 99.0 | 94.4 | 98.1 | 98.2 | 95.3 | 85.2 | 94.4 | 91.7 | 6.2 |
| SpecSense 4B, LR 1e-5 (run B) | 400 | 100.0 | 98.2 | 91.2 | 61.5 | 72.3 | 77.0 | 89.2 | 75.8 | 51.9 | 70.5 | 63.8 | 7.0 |
| SpecSense 4B, synthetic only (run A) | 400 | 100.0 | 97.0 | 99.5 | 99.5 | 95.4 | 98.7 | 98.8 | 96.1 | 86.0 | 94.2 | 93.6 | 7.3 |
| Gemma 4 31B, short instruction | 150 | 0.0 | 1.3 | 78.0 | 7.3 | 2.8 | 0.0 | 0.0 | 60.0 | 1.4 | 25.0 | 4.5 | 0.3 |
| Gemma 4 31B + full Blueprint | 150 | 100.0 | 99.3 | 79.3 | 42.7 | 77.5 | 68.9 | 91.8 | 86.4 | 59.4 | 93.5 | 67.6 | 2.5 |
| Qwen4 35B-A3B, short instruction | 150 | 0.7 | 0.0 | 52.0 | 14.0 | 38.1 | 9.9 | 15.3 | 69.4 | 23.1 | 59.0 | 33.2 | 11.9 |

## Test: real

| Model | n | strict_json | schema_valid | product_lenient | category_leaf | value_f1 | key_exact | key_synonym | tier_acc | top1_acc | pair_order | must_f1 | ungrounded |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen3.5-4B base (zero-shot) | 199 | 100.0 | 0.0 | 92.5 | 15.1 | 41.4 | 8.2 | 13.4 | 7.8 | 41.3 | 60.0 | 9.3 | 25.6 |
| SpecSense 4B (run C, released) | 199 | 100.0 | 98.0 | 96.0 | 60.3 | 81.4 | 88.1 | 92.1 | 94.9 | 75.4 | 96.3 | 76.5 | 1.4 |
| SpecSense 4B, LR 1e-5 (run B) | 199 | 100.0 | 100.0 | 93.0 | 46.7 | 72.9 | 80.8 | 88.6 | 86.1 | 67.6 | 79.4 | 69.2 | 5.7 |
| SpecSense 4B, synthetic only (run A) | 199 | 100.0 | 83.4 | 82.4 | 32.7 | 60.7 | 81.4 | 86.4 | 86.7 | 43.6 | 68.8 | 50.9 | 18.2 |
| Gemma 4 31B + full Blueprint | 100 | 100.0 | 99.0 | 99.0 | 54.0 | 84.0 | 90.4 | 95.2 | 96.3 | 76.1 | 100.0 | 78.8 | 0.5 |

## Test: synthetic_same_rows

| Model | n | strict_json | schema_valid | product_lenient | category_leaf | value_f1 | key_exact | key_synonym | tier_acc | top1_acc | pair_order | must_f1 | ungrounded |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen3.5-4B base (zero-shot) | 150 | 99.3 | 0.0 | 80.0 | 6.0 | 43.3 | 0.6 | 0.6 | 7.6 | 16.8 | 44.6 | 8.0 | 13.0 |
| SpecSense 4B (run C, released) | 150 | 100.0 | 98.7 | 98.7 | 98.0 | 93.5 | 97.8 | 97.8 | 96.0 | 81.8 | 93.4 | 91.0 | 6.4 |
| SpecSense 4B, LR 1e-5 (run B) | 150 | 100.0 | 99.3 | 89.3 | 58.7 | 72.5 | 74.3 | 88.4 | 75.5 | 51.7 | 74.1 | 62.6 | 9.8 |
| SpecSense 4B, synthetic only (run A) | 150 | 100.0 | 95.3 | 99.3 | 99.3 | 94.2 | 98.5 | 98.5 | 96.9 | 82.5 | 93.0 | 93.0 | 8.6 |
| Gemma 4 31B + full Blueprint | 150 | 100.0 | 99.3 | 79.3 | 42.7 | 77.5 | 68.9 | 91.8 | 86.4 | 59.4 | 93.5 | 67.6 | 2.5 |

## Test: real_same_rows

| Model | n | strict_json | schema_valid | product_lenient | category_leaf | value_f1 | key_exact | key_synonym | tier_acc | top1_acc | pair_order | must_f1 | ungrounded |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen3.5-4B base (zero-shot) | 100 | 100.0 | 0.0 | 93.0 | 11.0 | 41.7 | 8.4 | 13.4 | 6.7 | 43.5 | 63.6 | 7.2 | 26.1 |
| SpecSense 4B (run C, released) | 100 | 100.0 | 99.0 | 96.0 | 61.0 | 78.2 | 91.5 | 93.8 | 93.8 | 68.5 | 96.5 | 73.2 | 1.9 |
| SpecSense 4B, LR 1e-5 (run B) | 100 | 100.0 | 100.0 | 94.0 | 51.0 | 71.9 | 83.2 | 88.8 | 86.3 | 65.2 | 85.2 | 66.9 | 5.1 |
| SpecSense 4B, synthetic only (run A) | 100 | 100.0 | 80.0 | 85.0 | 39.0 | 58.3 | 85.6 | 86.3 | 87.1 | 41.3 | 67.9 | 49.3 | 18.9 |
| Gemma 4 31B + full Blueprint | 100 | 100.0 | 99.0 | 99.0 | 54.0 | 84.0 | 90.4 | 95.2 | 96.3 | 76.1 | 100.0 | 78.8 | 0.5 |
