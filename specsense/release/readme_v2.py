"""Fill the v2 block of README.md (between <!-- V2:START --> and <!-- V2:END -->) from results/v2/scores.json.

usage: python -m specsense.release.readme_v2
"""
from __future__ import annotations

import json
import re

from specsense.eval.collect_v2 import RELEASED_KEY
from specsense.release.model_card_v2 import ROOT, STORY, headline, label, micro, showcase, size_table

BLOCK = """<!-- V2:START -->
## SpecSense v2 (December 2026)

v1 learned mostly from motor queries and 26 synthetic product types. v2 keeps the base model (Qwen3.5-4B) and the
trainer (AutoScientist) and changes three things: **data invented by skill across 35 industries** with Adaption
*Invent a Dataset*, a **compact output** whose synonym list comes from a published registry, and **enough epochs**
for the bigger set. Value F1 (%) on five tests, base → v1 → v2:

{headline}

The three new tests measure what the new data claims: `broad` (468 invented queries, 290 on 84 products that never
appear in training), `hard` (192 hand-written hard queries, every label read) and `hindi` (119 natural queries, 90
in Devanagari, every label read). Every run on every test, with the prediction files:
[`results/v2/`](results/v2/).

**How v2 got here.** One change per run, all scored on the same five tests (`All 5 tests` = value F1 over all 1,378
rows):

| Run | Change | Broad | All 5 tests | What we learned |
|---|---|---|---|---|
{story}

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

{size}

{showcase}
<!-- V2:END -->"""


def main():
    scores = json.loads((ROOT / "results/v2/scores.json").read_text(encoding="utf-8"))
    broad = {r["key"]: r["value_f1"] for r in scores if r["test"] == "broad"}
    rows = []
    for k, c, w in STORY:
        if k in broad:
            a = micro(k)
            rows.append(f"| {label(k)} | {c} | {broad[k]:.1f} | {'–' if a is None else f'{a:.1f}'} | {w} |")
    sc = showcase(ROOT / "runs/v2/eval/showcase_rx").replace("The released model's own", "SpecSense v2's own")
    block = BLOCK.format(headline=headline(scores), story="\n".join(rows), showcase="### What v2 returns\n\n" + sc,
                         size=size_table(scores))
    p = ROOT / "README.md"
    s = p.read_text(encoding="utf-8")
    if "<!-- V2:START -->" in s:
        s = re.sub(r"<!-- V2:START -->.*?<!-- V2:END -->", lambda _: block, s, flags=re.S)
    else:
        s = s.replace("## The problem", block + "\n\n## The problem", 1)
    p.write_text(s, encoding="utf-8")
    print("README v2 block:", len(block), "chars; released", RELEASED_KEY)


if __name__ == "__main__":
    main()
