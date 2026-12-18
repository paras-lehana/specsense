# SpecSense v3 results

Value F1 (%) of every training run on every test, from `python -m specsense.eval.collect_v3`
(scorer: `specsense/eval/score.py`). `all` = micro F1 over the 1,378 rows of the five v2 tests;
`all_checked` = the same queries with the agent-checked gold (1,376 rows). Full metrics per test are in
`scores.json`; v3 prediction files (with token-probability confidences where measured) are in
`predictions/`, earlier ones in `../v2/predictions/`.

| Run | What changed | all | all_checked | synthetic | real | hard | broad | hindi | broad_checked | hard_checked | hindi_checked |
|---|---|---|---|---|---|---|---|---|---|---|---|
| run A | v1: synthetic rows only (scored on the v1 tests) | 70.9 | 70.8 | 95.4 | 60.7 | 72.2 | 62.5 | 44.0 | 62.3 | 72.5 | 43.5 |
| run B | v1: + real motor queries, LR 1e-5 (v1 tests) | 70.6 | 70.5 | 72.8 | 73.2 | 75.9 | 70.1 | 54.2 | 70.2 | 75.5 | 53.4 |
| Qwen3.5-4B base (zero-shot) | the model every run starts from | 50.4 | 50.4 | 47.3 | 41.9 | 58.9 | 54.1 | 46.6 | 54.1 | 58.7 | 46.8 |
| SpecSense v1 (run C) | v1 release: 2k real motor queries + 3.9k synthetic | 78.5 | 78.5 | 94.3 | 81.7 | 78.9 | 71.4 | 53.9 | 71.4 | 79.3 | 52.7 |
| run D | invented 3.4k + v1 real + 1.5k synthetic, format v1 | 83.9 | 83.9 | 82.6 | 82.9 | 87.6 | 85.8 | 75.1 | 86.1 | 87.7 | 73.5 |
| run E | D + 2k spec-master titles, format v1 | 83.6 | 83.6 | 81.3 | 85.1 | 87.0 | 85.6 | 74.0 | 85.9 | 86.9 | 72.5 |
| run G | D data, compact format | 85.9 | 85.8 | 86.2 | 85.4 | 87.5 | 87.3 | 75.7 | 87.4 | 87.6 | 74.2 |
| run F | compact; + all 3.9k synthetic + Hindi (natural + translated) | 87.8 | 87.7 | 92.0 | 85.9 | 88.3 | 87.2 | 77.5 | 87.4 | 88.4 | 76.0 |
| run H | F + more invented + long-message rewrites | 87.1 | 87.1 | 91.1 | 84.8 | 87.0 | 86.9 | 78.8 | 87.0 | 87.1 | 77.3 |
| run I | H + 2k spec-master titles | 87.2 | 87.2 | 89.6 | 87.2 | 87.3 | 87.3 | 77.0 | 87.5 | 87.4 | 76.3 |
| run J | H data, 6 epochs instead of 4 | 89.1 | 89.0 | 95.4 | 86.5 | 87.6 | 88.2 | 77.6 | 88.4 | 87.4 | 76.1 |
| run K | F + full-Devanagari rewrites | 87.4 | 87.4 | 91.1 | 85.4 | 87.2 | 87.6 | 77.0 | 87.9 | 87.3 | 75.1 |
| run M | I data (with titles), 6 epochs | 89.0 | 89.0 | 94.9 | 87.1 | 88.0 | 88.3 | 77.1 | 88.4 | 88.2 | 75.2 |
| run N | H data, 8 epochs | 89.8 | 89.7 | 97.0 | 87.8 | 89.3 | 88.1 | 77.2 | 88.2 | 89.2 | 76.0 |
| run L (2B) | J's recipe (H data, 6 epochs) on Qwen3.5-2B (size study) | 85.3 | 85.5 | 92.3 | 84.0 | 86.9 | 83.6 | 69.0 | 83.8 | 87.3 | 68.7 |
| run O (9B) | J's recipe (H data, 6 epochs) on Qwen3.5-9B (size study) | 89.6 | 89.6 | 96.5 | 86.2 | 89.8 | 87.9 | 79.2 | 88.0 | 89.9 | 78.1 |
| run P (9B) | N's recipe (H data, 8 epochs) on Qwen3.5-9B (size study) | 89.8 | 89.7 | 96.8 | 87.8 | 89.8 | 87.6 | 79.3 | 87.7 | 89.7 | 78.2 |
| run Q (2B) | N's recipe (H data, 8 epochs) on Qwen3.5-2B (size study) | 86.0 | 86.0 | 93.3 | 86.0 | 86.9 | 83.6 | 70.7 | 83.5 | 87.3 | 70.4 |
| SpecSense v3 (run R) | N's data with critic-found label errors fixed by rule, 8 epochs | 89.4 | 89.5 | 96.6 | 85.9 | 88.7 | 88.3 | 76.1 | 88.7 | 88.8 | 75.4 |
| run S | R at learning rate 2e-4 (learning-rate study) | 89.5 | 89.5 | 98.0 | 85.3 | 89.1 | 87.6 | 75.6 | 87.8 | 89.2 | 74.5 |
