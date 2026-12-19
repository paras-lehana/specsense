# SpecSense: a 4B model that knows which specs a buyer will not compromise on

SpecSense reads a short, messy buyer query such as `6w red syska led bulb`, `8gb ram 128gb storage phone`,
`3 phase 5hp motor 1440 rpm` or `5 एचपी सबमर्सिबल पंप सिंगल फेज़`, in English, Hinglish or Hindi. It returns the
product, its category, and every spec in the query **ranked by what the buyer will not compromise on** (`must` >
`near` > `prefer`), each under one canonical name, with a published registry of the other names sellers use. The
scorer adds a **confidence for every part of the answer, read from the model's own token probabilities**.

It is an open-weight LoRA on **Qwen3.5-4B**, built for the *Adaptive Intelligence Challenge* (HackCulture x Adaption
Labs, December 2026): queries invented with **Adaption Invent a Dataset**, labelled with **Adaption Adaptive Data**,
every model trained with **Adaption AutoScientist**.

> **24 training runs, one change each.** Each is a complete LoRA fine-tune with Adaption AutoScientist that changes one thing from its parent and is scored on the same held-out tests (20 on 4B, 2 on 2B, 2 on 9B; v1 = run C, v2 = run N, v3 = run W). [Every run, with its own page, scores and adapter](results/runs/README.md).

[![An explained SpecSense answer: query words coloured by the spec they became, the spec table with name, tier and rank probabilities, and invented products ranked for this buyer](https://huggingface.co/spaces/suleh/specsense-explorer/resolve/main/explained-card.png)](https://huggingface.co/spaces/suleh/specsense-explorer)

| | Link |
|---|---|
| Model, v3 (Hugging Face) | [suleh/specsense-qwen3.5-4b](https://huggingface.co/suleh/specsense-qwen3.5-4b) (v1, v2 and every run as revisions) |
| Model (Kaggle) | [paraslehana/specsense](https://www.kaggle.com/models/paraslehana/specsense) |
| Try it on a free GPU | [notebook (Colab / Kaggle)](https://colab.research.google.com/github/paras-lehana/specsense/blob/main/notebooks/try_specsense.ipynb) |
| Explorer: every test query explained, every model | [suleh/specsense-explorer](https://huggingface.co/spaces/suleh/specsense-explorer) |
| **All training runs** (one page, one adapter each) | [results/runs](results/runs/README.md) |
| Dataset (train, every test, registry) | [suleh/specsense-buyer-queries](https://huggingface.co/datasets/suleh/specsense-buyer-queries) |
| Explainer video (78 s, v1) | [watch](https://huggingface.co/spaces/suleh/specsense-explorer/resolve/main/specsense-explainer.mp4) |
| Dataset dashboard (Adaption Visualize) | [specsense.adaptionlabs.app](https://specsense.adaptionlabs.app) |
| Results | v3: [`results/v3/`](results/v3/) · v2: [`results/v2/`](results/v2/) · v1: [`results/`](results/) |

<!-- V3:START -->
## SpecSense v3 (December 2026)

### The research: 24 training runs

**SpecSense is the result of 24 training runs** (20 on 4B, 2 on 2B, 2 on 9B): each a complete LoRA fine-tune with Adaption AutoScientist that changes one thing from its parent (data, output format, epochs, learning rate or model size) and is scored with the same code on the same held-out tests. v1 = run C, v2 = run N, v3 = run W. Every run has its own page (data, settings, every metric, a paired bootstrap against its parent, the evaluation log) and its own adapter on a Hugging Face branch: [all training runs](results/runs/README.md).

Value F1 is the share of spec values found, unit-aware (%). *All 1,378* pools the five tests every run since v2 was scored on; *Universe*, *Universe 2* and *Amazon* are the v3 tests of products and queries no training row covers; *All 2,204* pools the seven core tests (every v3 run was scored on them), with the agent-checked labels where a test has them, and is what v3 runs are chosen on (*Universe 2* came with run W and is reported on its own). The best value in each row of the results table is in bold.

| Run | Base | Rows | Ep. | What changed | All 1,378 | Universe | Universe 2 | Amazon | All 2,204 | Lesson | |
|---|---|---|---|---|---|---|---|---|---|---|---|
| [**A**](results/runs/run-a.md) | 4B | 3,900 | 4 | 3.9k synthetic rows only (26 product types) | 70.9 | – | – | – | – | No: it learns the format but invents values on real queries (18% ungrounded) | [adapter](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-a) |
| [**B**](results/runs/run-b.md) | 4B | 4,893 | 4 | + 993 real motor queries labelled by Adaptive Data | 70.6 | – | – | – | – | 1e-5 cleared the judge's target but almost never used the near tier | [adapter](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-b) |
| [**C**](results/runs/run-c.md) (v1) | 4B | 4,893 | 4 | B's data at the 1e-4 AutoScientist found in run A | 78.5 | 68.0 | 66.5 | 57.6 | 73.1 | Good in its own domain (motors), 71 on queries from other industries | [adapter](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-c) |
| [**D**](results/runs/run-d.md) | 4B | 6,896 | 4 | + 3.4k queries invented across 35 industries (Invent a Dataset) | 83.9 | – | – | – | – | Yes: broad data was the biggest single lever (+14 on broad) | [adapter](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-d) |
| [**E**](results/runs/run-e.md) | 4B | 8,883 | 4 | D + 2k product titles from a marketplace spec master | 83.6 | – | – | – | – | Only their own industry; the judge liked it most (0.90), task metrics did not | [adapter](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-e) |
| [**G**](results/runs/run-g.md) | 4B | 6,896 | 4 | D's data in the compact format (one name per spec; synonyms from a registry) | 85.9 | – | – | – | – | Better: +1.5 on broad and 40% fewer output tokens | [adapter](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-g) |
| [**F**](results/runs/run-f.md) | 4B | 10,307 | 4 | + all 3.9k v1 synthetic rows + Hindi/Hinglish (natural and translated) | 87.8 | – | – | – | – | Keep the old test's data or it regresses (synthetic 86 → 92) | [adapter](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-f) |
| [**H**](results/runs/run-h.md) | 4B | 11,429 | 4 | + more invented batches + long-message rewrites | 87.1 | – | – | – | – | Long queries +4, flat elsewhere: the bigger set was under-trained at 4 epochs | [adapter](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-h) |
| [**I**](results/runs/run-i.md) | 4B | 13,416 | 4 | H + 2k spec-master titles | 87.2 | – | – | – | – | Help their own industry only | [adapter](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-i) |
| [**J**](results/runs/run-j.md) | 4B | 11,429 | 6 | H's data, 6 epochs | 89.1 | – | – | – | – | Yes: +2.0 overall (95% CI +1.2 to +2.7); the trainer keeps steps per epoch fixed | [adapter](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-j) |
| [**K**](results/runs/run-k.md) | 4B | 10,843 | 4 | F + full-Devanagari rewrites | 87.4 | – | – | – | – | No Hindi gain: script was not the bottleneck | [adapter](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-k) |
| [**M**](results/runs/run-m.md) | 4B | 13,416 | 6 | I's data (with titles), 6 epochs | 89.0 | – | – | – | – | No: same as J | [adapter](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-m) |
| [**N**](results/runs/run-n.md) (v2) | 4B | 11,429 | 8 | H's data, 8 epochs | 89.8 | 76.7 | 81.7 | 79.9 | 84.9 | +0.7 more; eval loss turns up at the end: the limit for this data | [adapter](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-n) |
| [**L**](results/runs/run-l.md) | 2B | 11,429 | 6 | J's recipe on Qwen3.5-2B | 85.3 | – | – | – | – | -3.8 overall, -6.4 on Hindi; half the GPU time | [adapter](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-l) |
| [**Q**](results/runs/run-q.md) | 2B | 11,429 | 8 | N's recipe on Qwen3.5-2B | 86.0 | – | – | – | – | 86.0: the 2B is a usable cheap tier, not a replacement | [adapter](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-q) |
| [**O**](results/runs/run-o.md) | 9B | 11,429 | 6 | J's recipe on Qwen3.5-9B | 89.6 | – | – | – | – | +0.5 (CI spans 0) at 2.5x the GPU time | [adapter](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-o) |
| [**P**](results/runs/run-p.md) | 9B | 11,429 | 8 | N's recipe on Qwen3.5-9B | 89.8 | – | – | – | – | 89.8 = N exactly; lower eval loss bought wording, not correct specs | [adapter](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-p) |
| [**R**](results/runs/run-r.md) | 4B | 11,429 | 8 | N's data with the critic's label-error patterns fixed by rule (339 rows) | 89.4 | 76.5 | – | 80.3 | 84.7 | No measurable change (-0.4, CI -1.1 to +0.2): closer to the checked gold, -1.9 on the real test whose silver labels keep the removed patterns | [adapter](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-r) |
| [**S**](results/runs/run-s.md) | 4B | 11,429 | 8 | R's data and epochs at twice the learning rate (2e-4) | 89.5 | – | – | – | – | Tie with R (+0.1, CI -0.6 to +0.7): 2e-4 fits the rule-made synthetic rows harder (+1.5) and over-fits by the end (eval loss 0.041 to 0.052); keep 1e-4 | [adapter](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-s) |
| [**T**](results/runs/run-t.md) | 4B | 13,037 | 8 | R's data + 1,618 invented queries across 12 industries (phones, laptops, shoes, food, home, tools, beauty, scooters, audio, industrial), each industry seeded with its own confusions (RAM vs storage on phones, RAM vs SSD on laptops, UK vs US vs EU shoe sizes) | 89.1 | 81.5 | – | 81.0 | 86.0 | Yes: unseen products 76.5 to 81.5 (+5.0 vs R, CI +3.4 to +6.8), largest on computers, beauty and the industrial long tail; the v2 tests hold (-0.3, noise) | [adapter](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-t) |
| [**U**](results/runs/run-u.md) | 4B | 16,107 | 8 | T's data + 3,070 real English shopping queries (Amazon ESCI train split) labelled under our Blueprint | 89.4 | 80.8 | 82.8 | 83.1 | 86.2 | They help their own kind: Amazon +2.0 (CI -0.1 to +4.3; spec first 66% to 74%), Hindi +4.8 (CI +1.4 to +8.3), universe a tie; the seven core tests pooled +0.2 vs T, +1.4 vs N | [adapter](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-u) |
| [**V**](results/runs/run-v.md) | 4B | 16,107 | 10 | U's data at 10 epochs | 89.0 | 80.6 | – | 84.0 | 86.0 | No: a tie (-0.2, CI -0.7 to +0.4); Amazon +0.9 but Hindi -3.2 (CI -6.0 to -0.4), and eval loss rises to 0.079 by the end: it over-fits, 8 epochs stays | [adapter](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-v) |
| [**W**](results/runs/run-w.md) (v3) | 4B | 16,730 | 8 | U's data + universe round 2: 623 invented queries for 8 more families (jewellery and eyewear, instruments, garden and pets, baby, fasteners and seals, smart home, health devices, vehicle spares and EV); 16 of their products (492 queries) held out as the universe 2 test | 89.4 | 81.5 | 86.8 | 83.9 | **86.6** | Yes, for the families it adds: universe 2 +3.9 (CI +2.7 to +5.2; jewellery 78 to 92, fasteners 75 to 82, smart home 81 to 87) and everything else held (the seven core tests +0.3, a tie; synthetic -0.8) | [adapter](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-w) |
| [**X**](results/runs/run-x.md) | 4B | 17,050 | 8 | W's data + 320 Hindi queries in Devanagari across 115 products of every family, most naming a brand, unit or technical word in Devanagari | 89.4 | 81.7 | 85.6 | 83.8 | 86.6 | No: 320 invented Devanagari queries did not move Hindi (its Devanagari rows 80.5 to 79.9; all Hindi -0.6, CI -3.0 to +1.8) and cost 1.2 on universe 2 (CI -2.1 to -0.4). Devanagari had already risen with breadth (v2 75.3, W 80.5): what it lacks is not rows in its script | [adapter](https://huggingface.co/suleh/specsense-qwen3.5-4b/tree/run-x) |
| base | 4B | – | – | Qwen3.5-4B, no fine-tuning | 50.4 | 51.8 | 51.6 | 45.9 | 50.1 | knows products, ignores the schema | |

### v3 results

| Test | Base Qwen3.5-4B | v1 (run C) | v2 (run N) | **v3 (run W)** |
|---|---|---|---|---|
| Universe (439) | 51.8 | 68.0 | 76.7 | **81.5** |
| Universe 2 (483) | 51.6 | 66.5 | 81.7 | **86.8** |
| Amazon (389) | 45.9 | 57.6 | 79.9 | **83.9** |
| Broad (466) | 54.1 | 71.4 | 88.2 | **88.3** |
| Hard (192) | 58.7 | 79.3 | 89.2 | **89.3** |
| Hindi (119) | 46.8 | 52.7 | 76.0 | **80.1** |
| Real (199) | 41.9 | 81.7 | **87.8** | 86.4 |
| Synthetic (400) | 47.3 | 94.3 | **97.0** | 95.3 |
| **All 2,204** (every test above except Universe 2, checked labels where they exist; v3 is chosen on this) | 50.1 | 73.1 | 84.9 | **86.6** |
| All 1,378 (the five v2 tests, as published for v2) | 50.4 | 78.5 | **89.8** | 89.4 |

### What v3 changed

- **Products from every industry, not one.** Invented queries for 12 industry families (round 1) and 8 more (round 2), each industry seeded with the confusions that trip a model there: RAM vs storage on phones, RAM vs SSD on
  laptops, UK vs US vs EU shoe sizes, tyre and bearing codes, pack size vs unit size. Some products are held out of
  training altogether, so the universe test measures products the model has never seen.
- **Real shopping queries.** 3,070 English queries from Amazon's Shopping Queries Dataset (ESCI, Apache-2.0),
  labelled under the same Blueprint, so the model also sees how people really type: brands, compatible models,
  qualifiers such as gender or vehicle year.
- **Tests re-read by a reviewer agent.** Every new test row was re-read against the labelling rules by a reviewer
  agent that never saw a model output; 217 of 2,110 labels were fixed and 22 dropped. The v3 runs are chosen on the
  2,204 rows of the seven core tests (checked labels where they exist).
- **Confidence you can check.** Every value, tier, rank and spec name now comes with the probability the model gave
  its own tokens (not a number it writes), and the model card shows how often each confidence band is right.
- **An explained card.** The explorer colours each query word, draws an arrow to what it became, ranks the specs by
  importance with confidence bars, and ranks invented products against the query (a 9 W red bulb above a 6 W green
  one for "6w red led bulb").
- **Every training run is public.** Each run has its own page, adapter branch and AutoScientist run id.

### An answer, explained

The explorer and the notebook show every answer as a card: each query word coloured by the spec it became, an arrow
to what it was read as, the spec table (canonical name first, then the other names sellers use, each with the model's
probability), the tier with its must / near / prefer split, a chart of which spec the buyer will not compromise on
first, and products invented on the fly and ranked for this buyer. For `6w red syska led bulb` a red 9 W bulb ranks
above a green 6 W one, because colour is `must` and wattage is `near`.
[Open the explorer](https://huggingface.co/spaces/suleh/specsense-explorer) or [run your own queries](https://colab.research.google.com/github/paras-lehana/specsense/blob/main/notebooks/try_specsense.ipynb).

### Confidence you can check

The confidences are read from the model's token probabilities in one teacher-forced pass over its own answer
([`specsense/confidence.py`](specsense/confidence.py)), not written by the model. Against the gold answers:

| Confidence of | n | Mean confidence | Accuracy | ECE ↓ | Accuracy when ≥ 0.9 | Accuracy when < 0.9 |
|---|---|---|---|---|---|---|
| Value (P of the exact value string) | 4,162 | 92.3% | 85.0% | 0.077 | 90.9% (n=3291) | 62.9% (n=871) |
| Tier (P of the predicted must/near/prefer) | 3,539 | 96.9% | 93.9% | 0.032 | 96.7% (n=3186) | 68.0% (n=353) |
| First spec (P it is ranked first) | 1,561 | 93.5% | 73.2% | 0.203 | 78.5% (n=1244) | 52.4% (n=317) |
| Spec name (P of the canonical name) | 3,539 | 96.5% | 91.5% | 0.074 | 92.4% (n=3153) | 84.5% (n=386) |

Measured on broad_checked, hard_checked, hindi_checked, universe_checked, amazon_checked (run W).

### What generalises (lessons from 24 runs)

1. **Plan synthetic data by skill, not by product.** Industry clusters plus batches for hard cases, Hindi and long messages, with a held-out test for each claim. Broad invented data was the single biggest lever (+14 on broad).
2. **A generator writes queries, not labels.** Invent ignored the JSON contract and length instructions (a 'long' batch came back with a median of 8 words). We used it for queries and labelled with Adaptive Data under a Blueprint; long and Hindi rows came from label-preserving rewrites.
3. **A smaller output format trains better.** One name per spec, rank from order, synonyms in a registry: +1.5 to +3.6 points on the same data and 40% fewer output tokens.
4. **When the data grows and the step count does not, add epochs.** The trainer kept the optimiser steps fixed, so new data looked like noise at 4 epochs; 6 and 8 epochs added 2.0 and 2.7 points (paired bootstrap, CI excludes 0).
5. **Keep the old test's data.** Cutting the v1 synthetic rows cost 8 points on the v1 test.
6. **A domain catalogue helps its own domain, and only a little.** Marketplace spec-master titles raised the motor test and nothing else once trained long enough; their spec names are better used to pick canonical keys.
7. **Test each script separately.** Hinglish scores near English; Devanagari does not (77 vs 88), and full-Devanagari rewrites did not fix it: the misses are unknown transliterations.
8. **Past 4B, size did not help; data did.** Same data and recipe: 2B 86.0, 4B 89.8, 9B 89.8 at 2.5x the GPU time.
9. **Cleaner labels did not move the score.** A reviewer agent re-read the tests against the labelling rules; we fixed the same error patterns in training by rule (run R). The model fitted them (eval loss 0.058 to 0.044) but scored the same (-0.4, CI -1.1 to +0.2), and lost 1.9 on the real test, whose silver labels keep the old patterns.
10. **A higher learning rate fits the easy rows, not the hard ones.** Run S (2e-4) gained 1.5 on rule-made synthetic queries, nothing elsewhere, and over-fitted by the last epoch (eval loss 0.041 to 0.052). 1e-4 stays.
11. **Confidence from token probabilities is worth showing.** On the five checked tests, values the released model gives at least 90% are right 91% of the time; below 90%, 63%. Which spec comes first is the least honest part (expected calibration error 0.20).
12. **Invented breadth reaches products the model never saw.** 12 industry families, each seeded with its own confusions (run T): queries on held-out products 76.5 to 81.5 (+5.0, CI +3.4 to +6.8), about +12 over v2 on computers, beauty and the industrial long tail; the v2 tests held.
13. **Real queries teach real wording.** 3,070 Amazon shopping queries (run U): Amazon +2.0, the right spec first on Amazon 66% to 74%, and Hindi +4.8 (CI +1.4 to +8.3); on all 2,204 checked rows, +1.4 over v2 (CI +0.6 to +2.1).
14. **More epochs stop paying once the data is big enough.** 10 epochs on 16k rows (run V) tied 8 overall, lost 3.2 on Hindi (CI -6.0 to -0.4) and its eval loss rose by the end: 8 epochs stays.
15. **A new family needs only a few hundred rows.** 623 invented queries for 8 more families (run W): queries on their 16 held-out products +3.9 (CI +2.7 to +5.2; jewellery 78 to 92, fasteners 75 to 82). v2 had already reached 81.7 on them with none: breadth carries over, and a few rows per family close most of the rest.
16. **More rows in a weak script did not fix it; breadth did.** 320 invented Hindi queries in Devanagari (run X) left Devanagari queries where they were (80.5 to 79.9) and cost 1.2 on universe 2. Devanagari had already risen from 75.3 (v2) to 80.5 (W) with broader data: the misses are unknown transliterated names, a lexicon problem.

### Limitations

- **The real-buyer and rule-made tests dipped.** v3 scores 86.4 on the real marketplace queries (v2 87.8)
  and 95.3 on the rule-made synthetic test (v2 97.0). The real test's labels are silver and keep the label patterns
  the v3 cleaning rules removed: run R changed only those rules and lost 1.9 there.
- **Devanagari still trails.** Hindi in Devanagari script scores well below English; the misses are
  transliterated brand and product names the model has not seen. A transliteration word list is the next step.
- **Which spec comes first** is the weakest part on real shopping queries (about three in four right on Amazon), and
  its confidence is the least honest (expected calibration error 0.20).
- **The reference answers are machine-made.** Labels come from Adaptive Data under our Blueprint and were re-read by a
  reviewer agent, not by people; the scores are against those labels.
- **Priority is a rule, not a measurement.** must / near / prefer follows the Blueprint's judgement of what a buyer
  will not compromise on; it is not yet learned from clicks or enquiries.
- **Broad's unseen products are partly seen now.** The universe and Amazon rows mention 18 of the 84 products that
  v2's broad test held out (92 of its 289 unseen-product rows), so for v3 the broad test measures breadth, and the
  universe test (products held out of every training row) is the unseen-product check.
- **The universe test is invented.** Its queries are generated (on held-out products); the Amazon and real-buyer
  tests are the real-traffic checks.
- **Confidence is over-confident** in places, as fine-tuned models are: use it to rank and triage, not as a literal
  probability.
<!-- V3:END -->

<!-- V2:START -->
## SpecSense v2 (previous release, run N)

v1 learned mostly from motor queries and 26 synthetic product types. v2 keeps the base model (Qwen3.5-4B) and the
trainer (AutoScientist) and changes three things: **data invented by skill across 35 industries** with Adaption
*Invent a Dataset*, a **compact output** whose synonym list comes from a published registry, and **enough epochs**
for the bigger set. Value F1 (%) on five tests, base → v1 → v2:

| Test | Base Qwen3.5-4B | SpecSense v1 | **SpecSense v2** |
|---|---|---|---|
| Broad (468) | 54.1 | 71.4 | **88.1** |
| Hard (192) | 58.9 | 78.9 | **89.3** |
| Hindi (119) | 46.6 | 53.9 | **77.2** |
| Real (199) | 41.9 | 81.7 | **87.8** |
| Synthetic (400) | 47.3 | 94.3 | **97.0** |

The three new tests measure what the new data claims: `broad` (468 invented queries, 290 on 84 products that never
appear in training), `hard` (192 queries written to probe known failures, every label re-read by a reviewer agent) and `hindi` (119 natural queries, 90
in Devanagari, every label read). Every run on every test, with the prediction files:
[`results/v2/`](results/v2/).

**How v2 got here.** One change per run, all scored on the same five tests (`All 5 tests` = value F1 over all 1,378
rows):

| Run | Change | Broad | All 5 tests | What we learned |
|---|---|---|---|---|
| Qwen3.5-4B base (zero-shot) | Qwen3.5-4B, no fine-tuning | 54.1 | 50.4 | knows products, ignores the schema |
| SpecSense v1 (run C) | v1: motor queries + 26 synthetic product types | 71.4 | 78.5 | good in its domain, 71 on broad |
| run D | + 3.4k invented queries across 35 industries | 85.8 | – | broad data is the big lever (+14) |
| run G | D data, compact output (no also_called) | 87.3 | 85.9 | smaller output is better, not only cheaper |
| run F | + all v1 synthetic + Hindi | 87.2 | 87.8 | keep the old test's data or it regresses |
| run H | + more invented + long-message rewrites | 86.9 | 87.1 | long queries +4, flat elsewhere at 4 epochs |
| run J | H data, 6 epochs | 88.2 | 89.1 | the bigger set was under-trained (+2.0, CI +1.2…+2.7) |
| SpecSense v2 (run N) | H data, 8 epochs | 88.1 | 89.8 | +0.7 more overall; eval loss turns up: the limit |
| run I | H + 2k marketplace spec-master titles | 87.3 | 87.2 | titles help their own industry only |
| run K | F + full-Devanagari rewrites | 87.6 | 87.4 | no Hindi gain: script was not the bottleneck |
| run M | I data, 6 epochs | 88.3 | 89.0 | titles add nothing once trained enough (= J) |

**What generalises beyond this task**

1. **Plan synthetic data by skill, not by product.** Twelve industry clusters plus batches for hard cases, Hindi and
   long messages; a held-out test for each claim. Broad invented data was the single biggest lever (+14 on broad).
2. **A generator is a query writer, not a labeller.** Invent ignored the JSON contract, copied its style examples,
   and ignored length instructions (a "long" batch came back with a median of 8 words). We used it for queries and
   labelled with Adaptive Data under a Blueprint; long and Hindi rows came from label-preserving rewrites.
3. **A smaller output format trains better.** The same data in a compact format (one name per spec, rank from order)
   beat the full format on broad (+1.5), real (+2.5) and synthetic (+3.6) and tied on hard. Synonyms moved to a registry built from the labels: product level first,
   then category, then global, and a synonym must span several products or categories to rise a level.
4. **When the data grows and the step count does not, add epochs.** The trainer kept 84 optimiser steps whatever
   the data size, so each new data source looked like noise at 4 epochs. 6 and 8 epochs on the same data added 2.0
   and 2.7 points over all tests (paired bootstrap, 95% CI excludes 0); eval loss turned up at 8.
5. **Keep the old test's data.** Cutting the v1 synthetic rows cost 8 points on the v1 test; putting them back and
   training longer took v2 past v1 there too.
6. **A domain catalogue helps its own domain, and only a little.** 2,000 listing titles from one marketplace's
   motor spec master raised the real (motor) test and lowered the others at 4 epochs; trained to 6 epochs they
   added nothing overall (−0.05 vs the same data without them). Its spec names are better used to pick canonical keys.
7. **Test each script separately.** Hinglish scores near English; Devanagari does not (77 vs 88). The misses are
   transliterations read as a different word, and full-Devanagari training rewrites did not fix them.

8. **Past 4B, size did not help; data did.** The same data and recipe on Qwen3.5 2B, 4B and 9B gave 86.0, 89.8
   and 89.8 value F1 over all tests. The 9B costs 2.5× the GPU time for no gain (CI −1.0…+0.9) although its eval
   loss is lower; the 2B with v2 data beats v1 on the 4B by 7.5 points and loses most on Devanagari (−6.4).

**Model size.** The same data and recipe on three Qwen3.5 sizes (value F1; GPU-seconds per query on one T4, fp16,
batched greedy decoding; the 9B is split over two T4s and counted as two):

| Base | Epochs | Run | Broad | Hard | Hindi | Real | Synthetic | All 5 tests | GPU-s / query |
|---|---|---|---|---|---|---|---|---|---|
| Qwen3.5-2B | 6 | run L (2B) | 83.6 | 86.9 | 69.0 | 84.0 | 92.3 | 85.3 | 0.46 |
| Qwen3.5-2B | 8 | run Q (2B) | 83.6 | 86.9 | 70.7 | 86.0 | 93.3 | 86.0 | 0.44 |
| Qwen3.5-4B | 6 | run J | 88.2 | 87.6 | 77.6 | 86.5 | 95.4 | 89.1 | 0.81 |
| Qwen3.5-4B | 8 | **SpecSense v2 (run N)** | 88.1 | 89.3 | 77.2 | 87.8 | 97.0 | 89.8 | 0.84 |
| Qwen3.5-9B | 6 | run O (9B) | 87.9 | 89.8 | 79.2 | 86.2 | 96.5 | 89.6 | 2.11 |
| Qwen3.5-9B | 8 | run P (9B) | 87.6 | 89.8 | 79.3 | 87.8 | 96.8 | 89.8 | 2.07 |

### What v2 returns

SpecSense v2's own greedy output for `6w red syska led bulb` (Kaggle notebook, not edited):

```json
{"product": "led bulb", "category": "Lighting > LED Bulbs",
 "specs": [
  {"key": "colour", "value": "Red", "match": "must"},
  {"key": "wattage", "value": "6 W", "match": "near"},
  {"key": "brand", "value": "Syska", "match": "prefer"}]}
```

After `expand()` with `registry.json` (rank from the order, other names from the registry):

```json
{"product": "led bulb", "category": "Lighting > LED Bulbs",
 "specs": [
  {"rank": 1, "key": "colour", "value": "Red", "match": "must", "also_called": ["light color"]},
  {"rank": 2, "key": "wattage", "value": "6 W", "match": "near", "also_called": ["power", "watt", "watts"]},
  {"rank": 3, "key": "brand", "value": "Syska", "match": "prefer", "also_called": ["make", "manufacturer"]}]}
```

More queries from the same notebook, next to SpecSense v1 (rank. key = value, tier). Unedited, misses included:

| Query | SpecSense v2 | SpecSense v1 |
|---|---|---|
| `8gb 128gb samsung phone` | *smartphone*<br>1. ram = 8 GB, **must**<br>2. internal storage = 128 GB, **must**<br>3. brand = Samsung, **must** | *smartphone*<br>1. brand = Samsung, **must**<br>2. ram = 8 GB, **must**<br>3. internal storage = 128 GB, **must** |
| `3 phase 5hp motor 1440 rpm` | *induction motor*<br>1. power = 5 HP, **must**<br>2. phase = Three Phase, **must**<br>3. speed = 1440 RPM, **must** | *induction motor*<br>1. power = 5 HP, **must**<br>2. phase = Three Phase, **must**<br>3. speed = 1440 RPM, **must** |
| `laal rang ka 9 watt bulb chahiye` | *led bulb*<br>1. colour = Red, **must**<br>2. wattage = 9 W, **near** | *led bulb*<br>1. colour = Red, **must**<br>2. wattage = 9 W, **near** |
| `5 एचपी सबमर्सिबल पंप सिंगल फेज़ क्रॉम्पटन` | *submersible pump*<br>1. power = 5 HP, **must**<br>2. phase = Single Phase, **must**<br>3. brand = Croptron, **prefer** | *submersible pump*<br>1. phase = Single Phase, **must**<br>2. power = 5 HP, **must**<br>3. brand = Crompton, **prefer** |
| `need 500 pcs 9w led bulb in surat` | *led bulb*<br>1. wattage = 9 W, **near**<br>qty: 500 pcs<br>city: Surat | *led bulb*<br>1. wattage = 9 W, **near**<br>qty: 500 pcs<br>city: Surat |
| `only original bosch battery for drill machine` | *drill battery*<br>1. brand = Bosch, **must** | *drill battery*<br>1. brand = Bosch, **must** |
| `approx 40m head pump for 3 floor building` | *pump*<br>1. head = 40 m, **near** | *monoblock pump*<br>1. head = 40 m, **near** |
| `skf 6205 2rs` | *bearing*<br>1. model number = 6205, **must**<br>2. seal type = 2RS, **must**<br>3. brand = SKF, **prefer** | *ball bearing*<br>1. bearing number = 6205, **must**<br>2. seal type = 2RS, **must**<br>3. brand = SKF, **prefer** |
| `185/65 r15 tubeless` | *tyre*<br>1. size = 185/65 R15, **must**<br>2. type = Tubeless, **must** | *tyre*<br>1. size = 185/65 R15, **must** |
| `food grade ss 304 water tank 1000 litre` | *water tank*<br>1. material = SS 304, **must**<br>2. grade = Food Grade, **must**<br>3. capacity = 1000 Litre, **must** | *water tank*<br>1. capacity = 1000 L, **must**<br>2. material = SS 304, **must**<br>3. application = Food Grade, **must** |
| `Pls send price for 10 hp three phase induction motor, 1440 rpm reqd, IE3, foot mounted. Ki…` | *induction motor*<br>1. power = 10 HP, **must**<br>2. phase = Three Phase, **must**<br>3. speed = 1440 RPM, **must**<br>4. mounting type = Foot Mounted, **must**<br>5. efficiency class = IE3, **near** | *induction motor*<br>1. power = 10 HP, **must**<br>2. speed = 1440 RPM, **must**<br>3. mounting type = Foot Mounted, **must**<br>4. efficiency class = IE3, **near** |
<!-- V2:END -->

## The problem

A buyer types `6w red syska led bulb`. A seller has a **7 W red** bulb and a **6 W green** one. A keyword engine
scores both the same: each matches three words out of four. But the buyer will happily take the 7 W red bulb and
will not take a green one. The colour is a deal-breaker; the wattage is close enough.

Marketplaces get this wrong in two ways:

1. **They do not know which spec matters.** Search and ranking treat every attribute as equal, so near-misses on a
   deal-breaker rank above near-misses on a detail.
2. **They do not agree on spec names.** Sellers write `wattage`, `watt`, `power`, `W`. One marketplace we studied
   had **15,648 distinct spec names across 462 motor categories**. And `10GB` on a phone is RAM before it is storage.

A large general model can read the query, but it does not know a marketplace's rules for what is a deal-breaker. It
drifts from a fixed JSON format, and it costs too much to call on every search. Gemma 4 31B, asked zero-shot, wrapped
its answer in code fences and invented its own nested format (see [v1 results](#v1-results-run-c-17-december-2026)).

## Output contract

The examples in this section are from v1 (run C); v2's are in the section above. v2 emits the compact form
(`product`, `category`, `specs: [{key, value, match}]` in rank order) and `expand()` adds `rank` and `also_called`
from the registry, giving the fields below.

<!-- SHOWCASE:START -->
The released model's own greedy output for `6w red syska led bulb` (from the Kaggle evaluation notebook, not edited):

```json
{"product": "led bulb", "category": "Lighting > LED Bulbs",
 "specs": [
  {"rank": 1, "key": "colour", "value": "Red", "match": "must", "also_called": ["color", "light colour"]},
  {"rank": 2, "key": "wattage", "value": "6 W", "match": "near", "also_called": ["power", "watt"]},
  {"rank": 3, "key": "brand", "value": "Syska", "match": "prefer", "also_called": ["make", "manufacturer"]}]}
```

More queries, same notebook (rank. key = value, tier):

| Query | SpecSense output |
|---|---|
| `red led bulb around 7w` | 1. colour = Red, **must**<br>2. wattage = 7 W, **near** |
| `3 phase 5hp motor 1440 rpm` | 1. power = 5 HP, **must**<br>2. phase = Three Phase, **must**<br>3. speed = 1440 RPM, **must** |
| `8gb 128gb samsung phone` | 1. brand = Samsung, **must**<br>2. ram = 8 GB, **must**<br>3. internal storage = 128 GB, **must** |
| `laal 9w led bulb chahiye` | 1. colour temperature = Warm White (3000K), **must**<br>2. wattage = 9 W, **near** |
| `3 phase wali 2hp motor chahiye` | 1. power = 2 HP, **must**<br>2. phase = Three Phase, **must** |
| `original bosch 12v 7ah battery` | 1. voltage = 12 V, **must**<br>2. capacity = 7 Ah, **near**<br>3. brand = Bosch, **must** |
| `approx 40 m head 1 hp submersible pump` | 1. power = 1 HP, **must**<br>2. head = 40 m, **near** |
| `polycab 4 core copper wire 45 mtr` | 1. number of cores = 4 Core, **must**<br>2. conductor material = Copper, **must**<br>3. brand = Polycab, **prefer**<br>4. length = 45 m, **prefer** |
| `6202 open nbc bearing` | 1. bearing number = 6202, **must**<br>2. seal type = Open, **must**<br>3. brand = NBC, **prefer** |
<!-- SHOWCASE:END -->

| Field | Meaning |
|---|---|
| `match: must` | a deal-breaker: a product without it is a wrong result (a non-default colour, phase, voltage, size, motor HP, phone RAM, an "original" brand) |
| `match: near` | the buyer will accept a step up or down (bulb or fan wattage, mAh, a star rating, "around 40 m head") |
| `match: prefer` | nice to have (the brand of an industrial part, pack size, finish) |
| `rank` | order of importance: tier first, then the spec's weight in its category |
| `key` / `also_called` | the canonical spec name and the names sellers also use, so `wattage` matches a listing that says `watt` |
| `qty`, `city` | only when the query states them (`500 pcs`, `in pune`) |

Cue words override the defaults: *only, original, genuine, exactly* make a spec `must`; *approx, around, or above,
minimum* make it `near`.

## What it is for

- **Ranking that fails gracefully.** Filter on `must`, widen on `near`, boost on `prefer`. A 7 W red bulb is shown
  and a 6 W green one is not.
- **Search on small hardware.** 4B parameters with a LoRA adapter; it runs on one consumer GPU or a laptop after
  quantisation, so a marketplace can call it on every query.
- **One spec vocabulary.** `key` + `also_called` map seller spec names onto one canonical name per category.
- **Listing help for sellers.** The ranked spec list says which specs a listing must state for buyers to find it.
- **Regulated and industrial catalogues.** On a medical device or a motor, a wrong `must` (size, phase, voltage) is a
  wrong product, not a weaker match.

## How it was built (Adaption platform)

```mermaid
flowchart LR
  R[Rules + 26 product types<br/>specsense/data/taxonomy.py] --> S[3,900 synthetic gold rows<br/>noise, typos, Hinglish, cue words]
  Q[Real buyer queries and titles<br/>B2B marketplace, motors-heavy] --> AD[Adaption Adaptive Data<br/>SpecSense Blueprint = schema + rules + examples]
  AD --> V[Our validator<br/>parse, repair, drop ungrounded specs,<br/>canonicalise keys]
  S --> T[Training set 4,893 rows]
  V --> T
  T --> AS[Adaption AutoScientist<br/>Qwen3.5-4B, LoRA, win rate vs base]
  AS --> M[SpecSense adapter<br/>HF + Kaggle]
  M --> E[Kaggle GPU eval<br/>exact metrics vs base]
```

1. **Synthetic gold (rules).** [`build_synthetic.py`](specsense/data/build_synthetic.py) writes queries for 26
   product types (motors, pumps, cables, MCBs, bearings, phones, laptops, gloves, paint and more). Labels come from
   explicit rules, so they are consistent. The queries carry typos (7%), cue words, quantities, cities, Hinglish
   (16%) and look-alike numbers (RAM vs storage, colour vs colour temperature, speed vs poles).
2. **Real queries labelled by Adaptive Data.** About 2,200 real buyer queries and product titles were sent through
   `datasets.adapt` with the **SpecSense Blueprint** ([`blueprint.md`](specsense/adaption/blueprint.md)) as the
   brand control. The Blueprint holds the schema, seven rules and two worked examples. Prompt rephrasing was off, so
   each query stays as the buyer typed it.
3. **Validation, not trust.** [`build_final.py`](specsense/data/build_final.py) parses every label, repairs order and
   rank, drops any spec whose value is not in the query (no invented values), and maps key variants to one name
   (`color` → `colour`, `rpm` → `speed`). Every drop is counted in `validation_report.json`.
4. **AutoScientist.** AutoScientist trains Qwen3.5-4B with LoRA (r32 / α64, 4 epochs, cosine), judges each
   iteration by **win rate against the base model**, and keeps the best checkpoint. We ran it three times:
   - **Run A**, synthetic rows only. Iteration 1 (learning rate 1e-5) missed the 0.70 target, so AutoScientist moved
     to 1e-4 for iteration 2 and reached a 0.82 win rate.
   - **Run B**, the full 4,893 rows. Iteration 1 at 1e-5 cleared the target (0.74) and the loop stopped there. Exact
     evaluation showed it had learned the format but almost never used the `near` tier.
   - **Run C, released**: the full rows at the 1e-4 that AutoScientist found in run A.
5. **Exact evaluation on Kaggle.** [`kaggle_runner.py`](specsense/eval/kaggle_runner.py) loads the base model with and
   without the adapter on a Kaggle GPU and scores both test sets with [`score.py`](specsense/eval/score.py).

## Data

v2 data (config `v2` of the [dataset](https://huggingface.co/datasets/suleh/specsense-buyer-queries)): 11,429
training rows (4,307 invented in 15 planned batches, 599 Hindi/Hinglish translations, 599 long-message rewrites, the
v1 synthetic and real rows) and the `broad`, `hard` and `hindi` tests. v1 data:

| Split | Rows | Source | Labels |
|---|---|---|---|
| train | 4,893 | 3,900 synthetic (train + val) + 993 real queries and titles | rules (synthetic); Adaptive Data + validator (real) |
| test, synthetic | 400 | held-out templates, all 26 product types, 72 Hinglish | rules (gold) |
| test, real | 199 | real buyer queries and titles, never in training | Adaptive Data + validator (silver) |

The real test set is **silver**: an LLM labelled it under our Blueprint, then our validator checked it. Read its
scores as agreement with a careful labeller, not as human gold. One test query that also appeared in training was
removed (200 → 199).

## v1 results (run C, 17 December 2026)

Every number below is written by [`readme_results.py`](specsense/eval/readme_results.py) from
[`results/scores.json`](results/scores.json). That file comes from [`score.py`](specsense/eval/score.py), run over the
saved predictions in `runs/` and the test files in the HF dataset.

<!-- RESULTS:START -->

On the **400 held-out gold queries**, training moved Qwen3.5-4B from **22.6% → 85.2%** on putting the right spec first and from **12.0% → 91.7%** on deal-breaker F1. Schema-valid output went from 0.0% to 99.2%.

The reference point is **Gemma 4 31B given our full 3.7k-character rulebook and two examples on every call**. On the same 150 gold rows it scores 59.4% top-1 and 67.6% deal-breaker F1; SpecSense scores 81.8% and 91.0% with 4B parameters and a one-paragraph prompt. Without the rulebook, Gemma 4 31B produced schema-valid output for 1.3% of queries.

On the **199 real buyer queries** (silver labels), top-1 went from 41.3% → 75.4% and deal-breaker F1 from 9.3% → 76.5%. Here the 31B reference is still ahead: on the same 100 rows it scores 76.1% top-1 against SpecSense's 68.5%. It reads the same rulebook that produced these silver labels, so treat it as an upper reference.

**What mattered.** Each ablation changes one thing against the released run C:

- **Learning rate** (same 4,893 rows): run B at 1e-5 vs run C at 1e-4. Gold top-1 51.9% → 85.2%, tier accuracy 75.8% → 95.3%. AutoScientist found 1e-4 itself (run A, iteration 2); run B stopped at its first iteration because 1e-5 already cleared the 0.70 win-rate target.
- **Real queries** (same learning rate): run A trained on synthetic rows only vs run C with 993 real rows added. Real-query top-1 43.6% → 75.4%, deal-breaker F1 50.9% → 76.5%, invented values 18.2% → 1.4%.

### Held-out synthetic test (400 rows, rule-labelled gold)

| Model | n | Schema valid | Spec value F1 | Key right | Tier right | Top-1 spec | Pair order | Deal-breaker F1 | Invented ↓ |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| **SpecSense 4B (run C, released)** | 400 | 99.2 | 94.4 | 98.2 | 95.3 | 85.2 | 94.4 | 91.7 | 6.2 |
| SpecSense 4B, LR 1e-5 (run B) | 400 | 98.2 | 72.3 | 89.2 | 75.8 | 51.9 | 70.5 | 63.8 | 7.0 |
| SpecSense 4B, synthetic only (run A) | 400 | 97.0 | 95.4 | 98.8 | 96.1 | 86.0 | 94.2 | 93.6 | 7.3 |
| Qwen3.5-4B base (zero-shot) | 400 | 0.0 | 44.6 | 0.6 | 10.6 | 22.6 | 41.2 | 12.0 | 9.4 |
| Gemma 4 31B + full Blueprint | 150 | 99.3 | 77.5 | 91.8 | 86.4 | 59.4 | 93.5 | 67.6 | 2.5 |
| Gemma 4 31B, short instruction | 150 | 1.3 | 2.8 | 0.0 | 60.0 | 1.4 | 25.0 | 4.5 | 0.3 |
| Qwen4 35B-A3B, short instruction | 150 | 0.0 | 38.1 | 15.3 | 69.4 | 23.1 | 59.0 | 33.2 | 11.9 |

### Real buyer queries (199 rows, silver labels)

| Model | n | Schema valid | Spec value F1 | Key right | Tier right | Top-1 spec | Pair order | Deal-breaker F1 | Invented ↓ |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| **SpecSense 4B (run C, released)** | 199 | 98.0 | 81.4 | 92.1 | 94.9 | 75.4 | 96.3 | 76.5 | 1.4 |
| SpecSense 4B, LR 1e-5 (run B) | 199 | 100.0 | 72.9 | 88.6 | 86.1 | 67.6 | 79.4 | 69.2 | 5.7 |
| SpecSense 4B, synthetic only (run A) | 199 | 83.4 | 60.7 | 86.4 | 86.7 | 43.6 | 68.8 | 50.9 | 18.2 |
| Qwen3.5-4B base (zero-shot) | 199 | 0.0 | 41.4 | 13.4 | 7.8 | 41.3 | 60.0 | 9.3 | 25.6 |
| Gemma 4 31B + full Blueprint | 100 | 99.0 | 84.0 | 95.2 | 96.3 | 76.1 | 100.0 | 78.8 | 0.5 |

### Like-for-like with the 31B reference (only the rows it was run on)

Synthetic gold:

| Model | n | Schema valid | Spec value F1 | Key right | Tier right | Top-1 spec | Pair order | Deal-breaker F1 | Invented ↓ |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| **SpecSense 4B (run C, released)** | 150 | 98.7 | 93.5 | 97.8 | 96.0 | 81.8 | 93.4 | 91.0 | 6.4 |
| SpecSense 4B, LR 1e-5 (run B) | 150 | 99.3 | 72.5 | 88.4 | 75.5 | 51.7 | 74.1 | 62.6 | 9.8 |
| SpecSense 4B, synthetic only (run A) | 150 | 95.3 | 94.2 | 98.5 | 96.9 | 82.5 | 93.0 | 93.0 | 8.6 |
| Qwen3.5-4B base (zero-shot) | 150 | 0.0 | 43.3 | 0.6 | 7.6 | 16.8 | 44.6 | 8.0 | 13.0 |
| Gemma 4 31B + full Blueprint | 150 | 99.3 | 77.5 | 91.8 | 86.4 | 59.4 | 93.5 | 67.6 | 2.5 |

Real, silver:

| Model | n | Schema valid | Spec value F1 | Key right | Tier right | Top-1 spec | Pair order | Deal-breaker F1 | Invented ↓ |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| **SpecSense 4B (run C, released)** | 100 | 99.0 | 78.2 | 93.8 | 93.8 | 68.5 | 96.5 | 73.2 | 1.9 |
| SpecSense 4B, LR 1e-5 (run B) | 100 | 100.0 | 71.9 | 88.8 | 86.3 | 65.2 | 85.2 | 66.9 | 5.1 |
| SpecSense 4B, synthetic only (run A) | 100 | 80.0 | 58.3 | 86.3 | 87.1 | 41.3 | 67.9 | 49.3 | 18.9 |
| Qwen3.5-4B base (zero-shot) | 100 | 0.0 | 41.7 | 13.4 | 6.7 | 43.5 | 63.6 | 7.2 | 26.1 |
| Gemma 4 31B + full Blueprint | 100 | 99.0 | 84.0 | 95.2 | 96.3 | 76.1 | 100.0 | 78.8 | 0.5 |

All values in %. Bold = the released model. `Invented`: predicted values not found in the query (lower is
better). Hosted references ran on the first *n* rows only. Full table with every metric:
[`results/README.md`](results/README.md).

<!-- RESULTS:END -->

How to read these numbers:

- **Same prompt for every model.** The base model and SpecSense get the same one-paragraph instruction and decode
  greedily on Kaggle (2× T4, fp16). The base had 640 new tokens and SpecSense 512, and the base never ran out (99.8%
  of its outputs are complete JSON).
- **The base model writes JSON, but not ours.** It names the key `canonical_name` instead of `key` and gives a tier
  (`match`) for only 13% of its specs and a `rank` for almost none, so `schema_valid` is 0 and key and tier scores
  are near zero. The value and order metrics still read the spec list it returns, so it gets credit for every value
  it finds.
- **The real test is silver.** Adaptive Data labelled it under the same Blueprint that labelled the real training
  rows, and our validator checked it. A model that agrees with that labeller scores high. "Gemma 4 31B + full
  Blueprint" is close to the labeller's own setup, so treat its real-test row as an upper reference, not a rival.
  The synthetic test is rule gold and independent of any LLM.
- **Hosted references are samples.** They ran through the Adaption Responses API at 7–54 s per call, so only the
  first 100–150 rows were scored.
- **One query fewer on the real test.** The base notebook ran before we removed a real test query that also appeared
  in training (200 → 199). `collect.py` re-scores every model on the same 199 rows.

Metrics, all in %:

| Metric | What it checks |
|---|---|
| `parse` / `strict_json` | the output is JSON / is exactly one JSON object with nothing around it |
| `schema_valid` | the SpecSense contract holds: fields present, rank 1..n, tiers in order |
| `product_acc`, `category_leaf` | product name and leaf category match |
| `value_f1` | spec values found vs the reference (unit and case normalised) |
| `key_exact` / `key_synonym` | for matched values, the key is the canonical name / or one of its synonyms |
| `tier_acc` | for matched values, must / near / prefer agrees |
| `top1_acc` | the first-ranked spec is the reference's rank-1 spec |
| `pair_order` | for matched spec pairs in different tiers, the order agrees |
| `must_f1` | F1 on the set of deal-breaker values |
| `ungrounded` | predicted values whose words or numbers are not in the query (lower is better) |

## Quick start

```bash
pip install -U "transformers>=4.57" peft accelerate huggingface_hub
```

```python
import json, re, torch
from huggingface_hub import hf_hub_download
from peft import PeftModel
from transformers import AutoModelForImageTextToText, AutoTokenizer

BASE, ADAPTER = "Qwen/Qwen3.5-4B", "suleh/specsense-qwen3.5-4b"
tok = AutoTokenizer.from_pretrained(BASE)
model = AutoModelForImageTextToText.from_pretrained(BASE, torch_dtype=torch.bfloat16, device_map="auto")
model = PeftModel.from_pretrained(model, ADAPTER).eval()
REGISTRY = json.load(open(hf_hub_download(ADAPTER, "registry.json"), encoding="utf-8"))

INSTRUCTION = ("You are SpecSense. Read the buyer's product search query and return only JSON with: product, category, and specs in order of what the buyer will not compromise on (match: must > near > prefer). Each spec is {key, value, match}: key is the one canonical name sellers use for that attribute, value is normalised. Add qty or city only if the query states them.")

def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", str(s or "").lower().replace("colour", "color")).strip()

def expand(o):
    """Add rank (from the order) and also_called (product, then top category, then global synonyms)."""
    prod = " ".join(str(o.get("product", "")).lower().split()).rstrip("s")
    top = str(o.get("category", "")).split(">")[0].strip().lower()
    for i, s in enumerate(o.get("specs", []), 1):
        k = norm(s.get("key"))
        s["rank"] = i
        s["also_called"] = (REGISTRY["by_product"].get(prod, {}).get(k) or REGISTRY["by_category"].get(top, {}).get(k)
                            or REGISTRY["global"].get(k, []))
    return o

def specsense(query: str) -> dict:
    msgs = [{"role": "user", "content": f"{INSTRUCTION}\nQuery: {query}"}]
    text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    ids = tok(text, return_tensors="pt").to(model.device)
    out = model.generate(**ids, max_new_tokens=384, do_sample=False)
    return expand(json.loads(tok.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True)))

print(specsense("6w red syska led bulb"))
```

Use the prompt exactly as above: the model was trained on it. Decode greedily (temperature 0). For v1, load the
adapter with `revision="v1-run-c"` and use the v1 instruction from that revision's model card (it emits `rank` and
`also_called` itself).

## Reproduce

v1:

```bash
python -m venv .venv && .venv/Scripts/pip install -r requirements.txt     # Windows; use .venv/bin on Linux/macOS
# 1. synthetic gold (deterministic seeds)
python -m specsense.data.build_synthetic
# 2. real queries: sample, label with Adaptive Data + the Blueprint, validate
#    (the raw marketplace exports are not public; the labelled rows are in the HF dataset)
python -m specsense.data.prepare_real
python -m specsense.adaption.run upload-label data/real/to_label_train.csv --estimate   # quote first
python -m specsense.adaption.run upload-label data/real/to_label_train.csv
python -m specsense.adaption.run download <adapted_dataset_id> data/labelled/real_train.jsonl
python -m specsense.data.build_final --labelled data/labelled/real_train.jsonl --test-labelled data/labelled/real_test.jsonl
# 3. train with AutoScientist (runs A and B were launched from the app; run C, released, with this call)
python -m specsense.adaption.run upload-raw data/final/train.jsonl
python -m specsense.adaption.run train <dataset_id> --model Qwen/Qwen3.5-4B --lr 1e-4 --iters 1 --target 0.9
python -m specsense.adaption.run download-model <run_id> models/runC.tgz
# 4. evaluate on a Kaggle GPU (base and SpecSense), then score locally
python -m specsense.eval.build_kaggle_kernel --modes base,specsense --adapter suleh/specsense-qwen3.5-4b
kaggle kernels push -p kaggle/specsense-eval
python -m specsense.eval.score data/synthetic/test.jsonl <pred.jsonl> --name specsense --out results/scores.jsonl
```

v2 (the scripts' docstrings list every option):

```bash
python -m specsense.invent.run_invent plan                            # the 15 batches and their prompts
python -m specsense.invent.run_invent estimate c01                    # quote first: 10 credits per 100 rows
python -m specsense.invent.run_invent launch c01                      # 12 industry clusters + hard, f_hindi, f_long
python -m specsense.invent.run_invent download <dataset_id> runs/v2/invent/c01.jsonl
python -m specsense.invent.build_v2 parse runs/v2/invent/*.jsonl --out runs/v2/invent_parsed.jsonl \
  --csv runs/v2/to_label.csv --exclude data/v2/test_*.jsonl            # dedupe, off-topic filter, labelling CSV
python -m specsense.adaption.run upload-label runs/v2/to_label.csv     # Adaptive Data + Blueprint v2 labels
python -m specsense.invent.keys apply labelled.jsonl canon.jsonl --map keymap.json  # keymap: keys collect + keys cluster
python -m specsense.invent.translate_aug canon.jsonl runs/v2/hindi/aug.jsonl --n 600 --exclude data/v2/test_*.jsonl
python -m specsense.invent.translate_aug canon.jsonl runs/v2/long/aug.jsonl --mode long --n 600 --avoid runs/v2/hindi/aug.jsonl
python -m specsense.invent.build_v2 assemble --invented canon.jsonl --extra runs/v2/hindi/aug.jsonl runs/v2/long/aug.jsonl \
  --synthetic-keep 99999 --vote-category --exclude data/v2/test_*.jsonl --out data/v2_H_v1
python -m specsense.invent.compact registry data/v2_H_v1/train.jsonl --out registry.json
python -m specsense.invent.compact to-compact data/v2_H_v1/train.jsonl data/v2_H/train.jsonl
python -m specsense.adaption.run train <dataset_id> --model Qwen/Qwen3.5-4B --lr 1e-4 --iters 1 --epochs 8
python -m specsense.eval.build_kaggle_kernel2 --slug specsense-v2-eval --models "v2=<adapter>:compact:registry.json" \
  --tests hard,broad,real,synthetic,hindi
python -m specsense.eval.reexpand <kernel output dir> <dir> --registry registry.json
python -m specsense.eval.collect_v2                                    # results/v2/{scores.json,README.md,predictions}
python -m specsense.eval.bootstrap N J                                 # paired bootstrap of value F1 between two runs
```

`ADAPTION_API_KEY` (and `HF_TOKEN`, `KAGGLE_API_TOKEN` for releases) are read from a git-ignored `.env`.

## Where this comes from

SpecSense continues our earlier ProductGemma work on Gemma models (Gemma 2 9B → Gemma 3 4B → Gemma 4 E4B, LoRA on
two T4 GPUs). On a held-out set of real motor queries, our best earlier Gemma 4 E4B run reached a key+value F1 of
20.3% against 6.0% for the marketplace's production rule-based extractor, which is 3.4 times better.
Those runs also taught us three lessons that shaped SpecSense:

- **A nested priority format broke training and scoring**, so SpecSense uses a flat ranked list with explicit `rank`
  and `match`.
- **Aggressive, clean-only training collapsed recall**, while a balanced mix helped. So SpecSense mixes rule-built
  gold with real queries.
- **Ranking needs its own metrics.** SpecSense's scorer adds `top1_acc`, `pair_order`, `tier_acc`, `must_f1`, strict
  JSON and schema validity.

## Limitations

- **Devanagari is the weakest input** (value F1 about 77 against 88–89 on English tests). Most misses are
  transliterations read as a different word: फ्लोर मिल (flour mill) as "floor mill", एमरी (emery) as "Emerald",
  क्रॉम्पटन as "Croptron". Hinglish is close to English (v1 read `laal 9w led bulb b22` as warm white; v2 reads red).
- The `broad` and `real` test labels are silver (Adaptive Data + validator); `hard` and `hindi` were read row by row.
  About half of the broad "errors" we read were granularity disagreements (`2 ton` vs `2 ton/hr`), not mistakes.
- True errors we saw: a model number altered by one character, a quantity read as a grade, a dealer phrase read as
  the brand, a dropped negation. Check values against the query before filtering on them, as our validator does.
- The registry is built from training labels, and categories follow those labels, not UNSPSC or eCl@ss. Map both to
  your own spec master.
- Adaption lists a commercial licence for checkpoints under its Enterprise plan; check Adaption's terms before
  commercial use of the weights.

## License

Code: Apache-2.0 ([LICENSE](LICENSE)). The model adapter follows the base model's license (Qwen3.5-4B, Apache-2.0).
Dataset: CC BY 4.0. Real queries are released with the data owner's permission; no buyer or seller identity is
included (one phone number typed into a real query was removed in the v2 upload).

Built for the Adaptive Intelligence Challenge by HackCulture and Adaption Labs, using Adaptive Data and
AutoScientist.
