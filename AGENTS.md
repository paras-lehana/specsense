# AGENTS.md — SpecSense (Adaptive Intelligence Challenge)

## Scope
SpecSense is a LoRA on Qwen3.5-4B that reads a noisy buyer query and returns the product, its category, and the
specs ranked by what the buyer will not compromise on (`must` > `near` > `prefer`), each under one canonical name
with `also_called` synonyms. It was built for the HackCulture x Adaption Labs "Adaptive Intelligence Challenge"
(deadline 17 Dec 2026, 23:59 IST). It continues the earlier ProductGemma research (Gemma 2/3/4 + LoRA).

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
- Releases: HF `suleh/specsense-qwen3.5-4b` (model), `suleh/specsense-buyer-queries` (dataset); Kaggle
  `paraslehana/specsense` (model) and the eval notebooks.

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

## Required Validation
- `python -m specsense.eval.score data/synthetic/test.jsonl data/synthetic/test.jsonl` style self-check still gives
  100 on every metric except `strict_json`/`ungrounded` floors (scorer sanity).
- Every number in README / cards / deck comes from `results/scores.json`.
- Grep public files for the marketplace's name and internal terms before every push.

## Known Operational Notes
- Python 3.14 venv in `.venv`; `kaggle` CLI needs `six`. Load `.env` with `set -a; . ./.env; set +a` in Git Bash.
- Responses API latency swings from 7 s to 54 s per call under parallel load; `predict_hosted.py` streams results
  and takes `--limit`.
- `kaggle kernels push` derives the slug from the title; keep them aligned.
- No PDF renderer on this PC; read PDFs with PyMuPDF in a scratch venv.
