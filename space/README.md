---
title: SpecSense explorer
emoji: 🔎
colorFrom: blue
colorTo: gray
sdk: static
app_file: index.html
pinned: false
license: apache-2.0
short_description: Buyer-query specs ranked must, near, prefer, explained
---

# SpecSense explorer

Every held-out test query of the SpecSense evaluation, explained:

- **word by word**: each query word coloured by the spec it became, with an arrow to the detected `key = value`;
- **specs ranked** by what the buyer will not compromise on (must, near, prefer), with the other names sellers use
  and the model's **own token probabilities** (measured by teacher forcing on its answer, not numbers it writes);
- **which spec first**: the probability that the top spec is the most important one;
- **products ranked for this buyer**: invented on the fly from the answer (a 9 W red bulb above a 6 W green one for
  "6w red led bulb");
- the reference label and the earlier models side by side;
- **every training run** as one dot, linked to its page.

The answers are the real greedy outputs from the Kaggle evaluation, not re-generated or edited. To run the model on
your own query, open the notebook (free T4 GPU):
[Colab](https://colab.research.google.com/github/paras-lehana/specsense/blob/main/notebooks/try_specsense.ipynb).

- Model: [suleh/specsense-qwen3.5-4b](https://huggingface.co/suleh/specsense-qwen3.5-4b) (each training run is a branch)
- Dataset: [suleh/specsense-buyer-queries](https://huggingface.co/datasets/suleh/specsense-buyer-queries)
- Code, results and run pages: [github.com/paras-lehana/specsense](https://github.com/paras-lehana/specsense)
