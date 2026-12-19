# SpecSense v3 results

Value F1 (%) of every training run on every test, from `python -m specsense.eval.collect_v3`
(scorer: `specsense/eval/score.py`). `all` = micro F1 over the 1,378 rows of the five v2 tests;
`all_checked` = the same queries with the agent-checked gold (1,376 rows); `all_v3` = the seven core tests with checked labels where they exist
including the v3 universe and Amazon tests. Full metrics per test are in
`scores.json`; v3 prediction files (with token-probability confidences where measured) are in
`predictions/`, earlier ones in `../v2/predictions/`.

| Run | What changed | all | all_checked | all_v3 | synthetic | real | hard | broad | hindi | broad_checked | hard_checked | hindi_checked | universe | amazon | universe_checked | amazon_checked | universe2 | universe2_checked |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| run A | v1: synthetic rows only (scored on the v1 tests) | 70.9 | 70.8 |  | 95.4 | 60.7 | 72.2 | 62.5 | 44.0 | 62.3 | 72.5 | 43.5 |  |  |  |  |  |  |
| run B | v1: + real motor queries, LR 1e-5 (v1 tests) | 70.6 | 70.5 |  | 72.8 | 73.2 | 75.9 | 70.1 | 54.2 | 70.2 | 75.5 | 53.4 |  |  |  |  |  |  |
| Qwen3.5-4B base (zero-shot) | the model every run starts from | 50.4 | 50.4 | 50.1 | 47.3 | 41.9 | 58.9 | 54.1 | 46.6 | 54.1 | 58.7 | 46.8 | 52.2 | 45.9 | 51.8 | 45.9 | 51.9 | 51.6 |
| SpecSense v1 (run C) | v1 release: 2k real motor queries + 3.9k synthetic | 78.5 | 78.5 | 73.1 | 94.3 | 81.7 | 78.9 | 71.4 | 53.9 | 71.4 | 79.3 | 52.7 | 68.2 | 57.7 | 68.0 | 57.6 | 66.4 | 66.5 |
| run D | invented 3.4k + v1 real + 1.5k synthetic, format v1 | 83.9 | 83.9 |  | 82.6 | 82.9 | 87.6 | 85.8 | 75.1 | 86.1 | 87.7 | 73.5 |  |  |  |  |  |  |
| run E | D + 2k spec-master titles, format v1 | 83.6 | 83.6 |  | 81.3 | 85.1 | 87.0 | 85.6 | 74.0 | 85.9 | 86.9 | 72.5 |  |  |  |  |  |  |
| run G | D data, compact format | 85.9 | 85.8 |  | 86.2 | 85.4 | 87.5 | 87.3 | 75.7 | 87.4 | 87.6 | 74.2 |  |  |  |  |  |  |
| run F | compact; + all 3.9k synthetic + Hindi (natural + translated) | 87.8 | 87.7 |  | 92.0 | 85.9 | 88.3 | 87.2 | 77.5 | 87.4 | 88.4 | 76.0 |  |  |  |  |  |  |
| run H | F + more invented + long-message rewrites | 87.1 | 87.1 |  | 91.1 | 84.8 | 87.0 | 86.9 | 78.8 | 87.0 | 87.1 | 77.3 |  |  |  |  |  |  |
| run I | H + 2k spec-master titles | 87.2 | 87.2 |  | 89.6 | 87.2 | 87.3 | 87.3 | 77.0 | 87.5 | 87.4 | 76.3 |  |  |  |  |  |  |
| run J | H data, 6 epochs instead of 4 | 89.1 | 89.0 |  | 95.4 | 86.5 | 87.6 | 88.2 | 77.6 | 88.4 | 87.4 | 76.1 |  |  |  |  |  |  |
| run K | F + full-Devanagari rewrites | 87.4 | 87.4 |  | 91.1 | 85.4 | 87.2 | 87.6 | 77.0 | 87.9 | 87.3 | 75.1 |  |  |  |  |  |  |
| run M | I data (with titles), 6 epochs | 89.0 | 89.0 |  | 94.9 | 87.1 | 88.0 | 88.3 | 77.1 | 88.4 | 88.2 | 75.2 |  |  |  |  |  |  |
| SpecSense v2 (run N) | H data, 8 epochs | 89.8 | 89.7 | 84.9 | 97.0 | 87.8 | 89.3 | 88.1 | 77.2 | 88.2 | 89.2 | 76.0 | 77.0 | 79.9 | 76.7 | 79.9 | 81.2 | 81.7 |
| run L (2B) | J's recipe (H data, 6 epochs) on Qwen3.5-2B (size study) | 85.3 | 85.5 |  | 92.3 | 84.0 | 86.9 | 83.6 | 69.0 | 83.8 | 87.3 | 68.7 |  |  |  |  |  |  |
| run O (9B) | J's recipe (H data, 6 epochs) on Qwen3.5-9B (size study) | 89.6 | 89.6 |  | 96.5 | 86.2 | 89.8 | 87.9 | 79.2 | 88.0 | 89.9 | 78.1 |  |  |  |  |  |  |
| run P (9B) | N's recipe (H data, 8 epochs) on Qwen3.5-9B (size study) | 89.8 | 89.7 |  | 96.8 | 87.8 | 89.8 | 87.6 | 79.3 | 87.7 | 89.7 | 78.2 |  |  |  |  |  |  |
| run Q (2B) | N's recipe (H data, 8 epochs) on Qwen3.5-2B (size study) | 86.0 | 86.0 |  | 93.3 | 86.0 | 86.9 | 83.6 | 70.7 | 83.5 | 87.3 | 70.4 |  |  |  |  |  |  |
| run R | N's data with critic-found label errors fixed by rule, 8 epochs | 89.4 | 89.5 | 84.7 | 96.6 | 85.9 | 88.7 | 88.3 | 76.1 | 88.7 | 88.8 | 75.4 | 77.0 | 80.4 | 76.5 | 80.3 |  |  |
| run S | R at learning rate 2e-4 (learning-rate study) | 89.5 | 89.5 |  | 98.0 | 85.3 | 89.1 | 87.6 | 75.6 | 87.8 | 89.2 | 74.5 |  |  |  |  |  |  |
| run T | R + 1,618 universe rows (products across all industries), 8 epochs | 89.1 | 89.1 | 86.0 | 96.3 | 85.7 | 88.3 | 88.1 | 75.0 | 88.2 | 88.4 | 74.2 | 81.6 | 81.1 | 81.5 | 81.0 |  |  |
| run U | T + Amazon shopping queries (ESCI), 8 epochs | 89.4 | 89.4 | 86.2 | 96.1 | 85.4 | 89.0 | 88.0 | 79.4 | 88.1 | 89.1 | 79.0 | 80.9 | 83.0 | 80.8 | 83.1 | 82.8 | 82.8 |
| run V | U's data at 10 epochs | 89.0 | 89.1 | 86.0 | 96.4 | 86.1 | 89.0 | 87.2 | 76.1 | 87.5 | 89.1 | 75.8 | 80.7 | 84.4 | 80.6 | 84.0 |  |  |
| SpecSense v3 (run W) | U + universe round 2 (8 more families), 8 epochs | 89.4 | 89.5 | 86.6 | 95.3 | 86.4 | 89.2 | 88.0 | 80.5 | 88.3 | 89.3 | 80.1 | 81.6 | 83.9 | 81.5 | 83.9 | 86.6 | 86.8 |
| run X | W + 400 Devanagari queries (transliterated names), 8 epochs | 89.4 | 89.5 | 86.6 | 95.3 | 86.8 | 88.6 | 88.2 | 79.9 | 88.4 | 88.5 | 79.6 | 81.8 | 83.8 | 81.7 | 83.8 | 85.4 | 85.6 |

## Unseen products by industry

The universe tests hold out whole products (every query about them) from training. Rows are agent-checked queries; industries with few rows are noisy.

### universe test, by industry (value F1, %)

| Industry | Rows | Qwen3.5-4B base (zero-shot) | SpecSense v1 (run C) | SpecSense v2 (run N) | run T | run U | SpecSense v3 (run W) | run X |
|---|---|---|---|---|---|---|---|---|
| tv, audio & cameras | 92 | 39.9 | 73.2 | 74.3 | 80.4 | 79.8 | 81.6 | 82.5 |
| home, kitchen & furniture | 88 | 53.0 | 65.7 | 74.4 | 77.4 | 77.2 | 76.9 | 78.4 |
| tools, hardware & diy | 56 | 58.5 | 79.9 | 86.3 | 88.0 | 86.3 | 85.3 | 87.2 |
| industrial long tail | 50 | 49.7 | 63.0 | 70.4 | 82.0 | 80.9 | 81.4 | 77.4 |
| fashion & footwear | 48 | 58.4 | 64.6 | 78.2 | 77.7 | 76.8 | 82.2 | 81.9 |
| computers & accessories | 34 | 51.3 | 58.5 | 68.7 | 81.0 | 80.1 | 79.9 | 78.8 |
| phones & tablets | 23 | 57.1 | 63.3 | 84.5 | 83.8 | 82.7 | 81.0 | 82.4 |
| beauty, health & baby | 21 | 38.7 | 58.3 | 74.0 | 86.5 | 86.3 | 84.4 | 83.9 |
| grocery & food | 16 | 57.9 | 68.4 | 76.0 | 83.1 | 81.4 | 84.2 | 80.0 |
| auto & mobility | 10 | 70.1 | 77.5 | 90.9 | 92.3 | 94.9 | 92.3 | 92.3 |
| sports, toys, books, pets & office | 1 | 90.9 | 80.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |

### universe2 test, by industry (value F1, %)

| Industry | Rows | Qwen3.5-4B base (zero-shot) | SpecSense v1 (run C) | SpecSense v2 (run N) | run U | SpecSense v3 (run W) | run X |
|---|---|---|---|---|---|---|---|
| garden, outdoor & pets | 89 | 59.3 | 77.8 | 87.7 | 89.2 | 90.6 | 89.4 |
| smart home & consumer electricals | 70 | 49.6 | 56.1 | 80.9 | 80.7 | 87.1 | 87.1 |
| vehicle spares & ev | 68 | 44.1 | 73.0 | 87.1 | 90.7 | 90.2 | 89.1 |
| musical instruments & pro audio | 64 | 61.5 | 65.4 | 77.1 | 81.9 | 82.0 | 79.9 |
| baby, kids & maternity | 53 | 56.2 | 66.5 | 79.8 | 77.3 | 81.7 | 80.4 |
| health & wellness devices | 50 | 51.0 | 60.4 | 80.7 | 79.0 | 83.6 | 82.4 |
| jewellery, watches & eyewear | 45 | 44.5 | 68.6 | 77.1 | 78.0 | 92.2 | 87.6 |
| fasteners, seals & power transmission | 44 | 41.5 | 57.1 | 73.5 | 75.1 | 82.2 | 83.2 |

