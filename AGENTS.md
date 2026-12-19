# AGENTS.md — SpecSense (Adaptive Intelligence Challenge)

## Scope
SpecSense is a LoRA on Qwen3.5-4B that reads a noisy buyer query and returns the product, its category, and the
specs ranked by what the buyer will not compromise on (`must` > `near` > `prefer`), each under one canonical name
(v1 also returned `also_called` synonyms; v2 onward use a compact format plus a published registry of synonyms). It was
built for the HackCulture x Adaption Labs "Adaptive Intelligence Challenge" (deadline extended to 19 Dec 2026, 23:59
IST). It continues the earlier ProductGemma research (Gemma 2/3/4 + LoRA). Releases: v1 = run C, v2 = run N,
**v3 = run W** (24 AutoScientist training runs, A–X, each with its own page in `results/runs/` and HF branch `run-<x>`).

## Start here
1. `README.md`: the public story, data, metrics, quick start, reproduce commands.
2. `specsense/schema.py`: the output contract (`INSTRUCTION`, `build_prompt`, `validate`, `repair`, `grounded`).
3. Private context (not in git, local only): `docs/plan.md` (decisions, budget, timeline), `docs/general/`
   (research and the approach), `docs/prompts.md`, `docs/tasks.md`.

## Architecture
- `specsense/data/taxonomy.py` + `build_synthetic.py`: 26 product types → rule-labelled synthetic gold
  (train 3,600 / val 300 / test 400; seeds 1/2/7).
- `specsense/data/prepare_real.py`: samples real queries from `data/real_raw/*.csv` (local only, never in git).
- `specsense/adaption/run.py` + `blueprint.md`: Adaption SDK CLI (upload-label with the Blueprint, status,
  download, upload-raw, train, run-status, download-model). Every call is logged to `runs/adaption_log.jsonl`.
- `specsense/data/build_final.py`: validates labelled rows → `data/final/{train.jsonl,test_real_silver.jsonl}`.
- `specsense/eval/score.py`: metrics. `predict_hosted.py`: hosted reference models (Responses API).
  `kaggle_runner.py` + `build_kaggle_kernel.py`: one self-contained Kaggle GPU kernel for base vs adapter.
- Releases: HF `suleh/specsense-qwen3.5-4b` (model, **run C**, LR 1e-4; run B is its first commit `ceaafb8`),
  ablations `suleh/specsense-qwen3.5-4b-lr1e-5` (run B) and `suleh/specsense-qwen3.5-4b-synthetic-only` (run A),
  `suleh/specsense-buyer-queries` (dataset), Space `suleh/specsense-explorer` (static page built by
  `space/build_examples.py`); Kaggle `paraslehana/specsense` (instance `qwen3-5-4b-lora`: v1 = run B, v2 = run C) and
  eval notebooks `specsense-baseline-eval-qwen3-5-4b-zero-shot`, `specsense-eval-run-c-released`, ablations
  `specsense-eval-qwen3-5-4b-lora` (run B) and `specsense-eval-synthetic-only-ablation` (run A); showcase notebooks
  `specsense-showcase-run-a/-b`; Visualize dashboard `specsense.adaptionlabs.app`.
- Which run is "released" is one constant: `RELEASED` / `RELEASED_DIR` in `specsense/eval/collect.py`. README results
  (`readme_results.py`), model card (`model_card.py`), deck and Space all read it.
- **v3 pipeline (current).** Released run = `RELEASED, RELEASED_KEY` in `specsense/eval/collect_v3.py` (scores →
  `results/v3/scores.json`, predictions → `results/v3/predictions/`). Run catalogue `specsense/release/runs.py` (one
  entry per training run: data, recipe, win rate, lesson, kernel, HF branch) → `runs_pages.py` writes
  `results/runs/run-<x>.md` + index. Shared wording and tables: `specsense/release/v3_text.py` (headline, data table,
  lineage, limits, lessons). Generators: `readme_v3.py` (README top + runs table), `model_card_v3.py` (HF card),
  `kaggle_desc_v3.py --push` (Kaggle description), `build_dataset_v3.py` (HF dataset v3 config), `publish.py`
  (HF main + tag `v3-run-<x>`, Kaggle version), `docs/deck/v3_slides.py` (deck), `docs/fill_submission_v3.py`
  (`docs/submission.md`). Confidence = teacher-forced token probabilities (`specsense/confidence.py`); the explained card
  (coloured words → arrows → specs, ranked table, confidence bars, invented product matching) is `specsense/explain.py`.
- v3 data: `specsense/invent/` (Invent a Dataset batches `run_invent.py`, prompts `spec.py`, build `build_v3.py`);
  runner scripts in `runs/v3/` (`build_launch2.sh`, `train_eval.sh`, `kernel_run2.sh`, chains). Test labels re-read by a
  reviewer agent are the `*_checked.jsonl` files; v3 is chosen on *All 2,204* (all seven tests, checked labels).

## Critical Project Rules
- **Never name the marketplace that supplied the real queries, or its internal systems, hosts or category ids,
  in anything public** (README, cards, deck, video, form, posts, file names, code comments). Use "a large Indian
  B2B marketplace" and "the production rule-based extractor". Raw exports stay in `data/real_raw/` (git-ignored);
  the owner approved releasing the labelled rows (17 Dec 2026).
- Never print or commit keys: `ADAPTION_API_KEY`, `HF_TOKEN`, `KAGGLE_API_TOKEN` live only in `.env`.
- Estimate before any paid Adaption call (`--estimate`); AutoScientist runs are launched from the app so the order
  summary (credits, voucher) is visible.
- The real test set is silver (LLM + validator). Say so wherever its numbers appear.
- Train/test hygiene: `build_final.py` output is checked for query overlap; overlapping test rows are removed.
- Do not download base-model weights locally (owner decision); GPU evaluation runs on Kaggle.
- Shared skill for the platform: `adaption-labs` (`~/.claude/skills/adaption-labs/SKILL.md`, §5a live findings).

## Browser Test Cases
1. HF model page `https://huggingface.co/suleh/specsense-qwen3.5-4b` opens, shows the model card with the results
   table and the quick-start code, and lists `adapter_config.json` + `adapter_model.safetensors` (desktop + 390×844).
2. HF dataset page `https://huggingface.co/datasets/suleh/specsense-buyer-queries` shows the card and the dataset
   viewer for `train`, `test_synthetic`, `test_real`.
3. Kaggle model page `https://www.kaggle.com/models/paraslehana/specsense` opens and lists the adapter files.
4. Kaggle eval notebook shows a completed run with `scores.json` in its output.
5. GitHub `https://github.com/paras-lehana/specsense` README renders: links resolve, Mermaid diagram renders, results
   table filled.
6. Explorer Space `https://huggingface.co/spaces/suleh/specsense-explorer`: the test selector switches between real
   and synthetic, the filter box narrows the list (try `hp`), each card shows reference, base and SpecSense columns
   with must/near/prefer chips; at 390×844 the three columns stack and nothing overflows sideways.
7. Visualize dashboard `https://specsense.adaptionlabs.app` opens without sign-in.
8. The Kaggle model description and instance usage show `→` arrows, not `â†’` (encoding regression).
9. The Explorer's "Pitch deck (PDF)" link opens the PDF (`space/SpecSense-deck.pdf`, uploaded to the Space, not git).
10. The 78-s explainer plays on the Explorer (`#video`, also at 390 px), on the HF model card and from the README poster;
    Kaggle's description links it. Video + poster live on the Space and Drive `gdrive:SpecSense/assets/video/` (never git);
    the kit is in `docs/brag-output/work` (private) and Drive `…/video/kit/`.
11. (v3) GitHub README top says "22 training runs" (or the current count) and links every run page
    `results/runs/run-<x>.md`; each run page opens and links its HF branch `tree/run-<x>`.
12. (v3) HF model card shows SpecSense v3, the explained-card image (it lazy-loads: scroll to it), the per-test table
    and the training-runs table with 44 run links; the Kaggle description shows the same and no `â†’`.
13. (v3) HF dataset viewer `.../viewer/v3` lists train (16.1k) and the seven test splits (universe, amazon, broad, hard,
    hindi, synthetic, real; + universe2 if run W/X is released).
14. (v3) Explorer: the "Unseen products" and "Real shopping queries" tests load (439 / 389 queries); each card shows the
    coloured query words with arrows to the detected specs, the ranked table with confidence bars, and the invented
    product-matching block (for `6w red syska led bulb` a red 9 W bulb ranks above a green 6 W bulb).
15. (v3) Explorer at 390×844: the spec table stacks (Value / Tier / Rank sure labels), no sideways overflow.

## Required Validation
- `python -m specsense.eval.score data/synthetic/test.jsonl data/synthetic/test.jsonl` style self-check still gives
  100 on every metric except `strict_json`/`ungrounded` floors (scorer sanity).
- Every number in README / cards / deck comes from `results/scores.json` (v1/v2) or `results/v3/scores.json` (v3),
  and every paired comparison from `runs_pages.paired` (paired bootstrap, 95% CI).
- Grep public files for the marketplace's name and internal terms before every push.

## Known Operational Notes
- Python 3.14 venv in `.venv`; `kaggle` CLI needs `six`. Load `.env` with `set -a; . ./.env; set +a` in Git Bash.
- Responses API latency swings from 7 s to 54 s per call under parallel load; `predict_hosted.py` streams results
  and takes `--limit`.
- `kaggle kernels push` derives the slug from the title; keep them aligned.
- Run the Kaggle CLI with `PYTHONUTF8=1` on Windows. Without it the CLI reads metadata JSON as cp1252 and the model
  page shows `â†’` for `→` (happened on 2026-12-17; `publish.py` now sets it).
- No PDF renderer on this PC; read PDFs with PyMuPDF in a scratch venv.
- Kaggle allows 2 batch GPU sessions at once ("Maximum batch GPU session count of 2 reached"); queue the third.
  Batch kernels show no live log; the output (preds + `scores.json`) appears only when the run completes.
- HF Space `short_description` must be at most 60 characters or the upload is rejected.
- The Chrome extension's browser cannot reach this PC's localhost; test pages on the real Space.
- AutoScientist stops at the first iteration that clears `target_win_rate` (0.70 default for small models). Run B
  stopped at LR 1e-5 and under-fit (`near` tier 2/67); run A missed at 1e-5 and its iteration 2 at 1e-4 won. Check
  exact metrics, not only the win rate, and raise the target or set the learning rate when the first iteration is
  "good enough".
- Never hand-write model outputs in docs: the README/card example comes from the notebook's showcase step
  (`showcase_specsense.jsonl`).
- Adaption queues are slow at night: an Adapt labelling job of 1,117 rows sat at 0 processed for over an hour
  (19 Dec, 04:49 →); Invent batches ran one at a time (~30 min each). Chain scripts in `runs/v3/` wait and retry.
- Honesty wording: never write "hand-checked" / "by hand" for agent work; say the labels were "re-read by a reviewer
  agent against the labelling rules, without seeing model outputs".
- The broad test's unseen products are partly seen since v3 (18 of 84 products, 92 of 289 rows appear in the universe
  or Amazon training data). LIMITS in `v3_text.py` says so; keep it.
- `runs/v3/launch_one.sh` already runs `train_eval.sh` for the run it launches (download → Kaggle adapter dataset →
  eval notebook). Never start `train_eval.sh` by hand for a run launched that way: on 19 Dec two copies for run W
  downloaded into the same `models/runW.tgz` (one saw a truncated archive) and pushed the eval notebook twice.
  `push_adapter.py` now waits until the archive reads to its end before unpacking.
