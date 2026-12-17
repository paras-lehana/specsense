# data/

Generated and local-only. Nothing here is committed except this file.

- `synthetic/`: written by `python -m specsense.data.build_synthetic` (deterministic seeds).
- `real_raw/`: raw marketplace exports (private, never published).
- `real/`, `labelled/`, `final/`: sampling, Adaptive Data labels and the validated training/test sets.

The released data is on Hugging Face: [suleh/specsense-buyer-queries](https://huggingface.co/datasets/suleh/specsense-buyer-queries).
