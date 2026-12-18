"""SpecSense v3: score every training run on every test and write results/v3/{scores.json,README.md,predictions/}.

usage: python -m specsense.eval.collect_v3
Tests (gold released with the dataset):
  the five v2 tests (1,378 rows): synthetic 400, real 199, hard 192, broad 468, hindi 119
  agent-checked copies (v3): hard_checked, broad_checked, hindi_checked - every gold answer re-read by a critic agent
    against the labelling rules, blind to model outputs (runs/v3/critic/); clear errors fixed, 2 non-searches dropped
  universe (v3): invented queries on products held out of training, across 12 industries, aimed at known confusions
  amazon (v3): real English shopping queries (Amazon ESCI, Apache-2.0), labelled by Adaptive Data with our Blueprint
Runs A-Q are the v1 and v2 runs (collect_v2); R onwards are v3. Earlier runs are scored on the new tests when
their predictions exist.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from specsense.eval import collect_v2 as v2
from specsense.eval.bootstrap import counts
from specsense.eval.score import load, score

ROOT = v2.ROOT
V3 = "runs/v3/eval"
GOLD = dict(v2.GOLD, broad_checked="data/v3/test_broad_checked.jsonl", hard_checked="data/v3/test_hard_checked.jsonl",
            hindi_checked="data/v3/test_hindi_checked.jsonl", universe="data/v3/test_universe.jsonl",
            amazon="data/v3/test_amazon.jsonl")
CORE = ("synthetic", "real", "hard", "broad", "hindi")  # the 1,378 rows every run since v2 is compared on
CHECKED = ("synthetic", "real", "hard_checked", "broad_checked", "hindi_checked")
SAME_PRED = {"broad_checked": "broad", "hard_checked": "hard", "hindi_checked": "hindi"}  # same queries, fixed gold
RELEASED, RELEASED_KEY = "SpecSense v3 (run R)", "R"  # switch both to release another run
RUNS = {"A": ("run A", "runs/kaggle_runA/pred_specsense_{t}.jsonl", "v1: synthetic rows only (scored on the v1 tests)"),
        "B": ("run B", "runs/kaggle_runB/pred_specsense_{t}.jsonl", "v1: + real motor queries, LR 1e-5 (v1 tests)")}
RUNS.update(v2.RUNS)
RUNS.update({  # key: (name, prediction file pattern, note)
    "R": ("run R", f"{V3}/R/pred_runR_{{t}}.jsonl", "N's data with critic-found label errors fixed by rule, 8 epochs"),
    "S": ("run S", f"{V3}/S/pred_runS_{{t}}.jsonl", "R at learning rate 2e-4 (learning-rate study)"),
})


def pred_path(key: str, t: str) -> Path:
    tt = SAME_PRED.get(t, t)  # a checked test reuses the predictions on its original queries
    if key in v2.RUNS and tt in CORE:
        return v2.pred_path(key, tt)
    if key in v2.RUNS:  # earlier runs scored later on the new tests
        return ROOT / f"{V3}/{key}/pred_{'base' if key == 'base' else 'run' + key}_{tt}.jsonl"
    return ROOT / RUNS[key][1].format(t=tt)


def micro(key: str, tests=CORE) -> float | None:
    """Value F1 (micro) over the rows of several tests, or None if one is missing for this run."""
    m = n = 0
    for t in tests:
        p = pred_path(key, t)
        if not p.exists() or not (ROOT / GOLD[t]).exists():
            return None
        pred = load(str(p))
        for gid, row in load(str(ROOT / GOLD[t])).items():
            a, b, c = counts(json.loads(row["completion"])["specs"], (pred.get(gid) or {}).get("output", ""))
            m, n = m + a, n + b + c
    return round(200 * m / max(1, n), 1)


def label(key: str) -> str:
    return RELEASED if key == RELEASED_KEY else RUNS[key][0]


def main():
    out = []
    keep = ROOT / "results/v3/predictions"
    keep.mkdir(parents=True, exist_ok=True)
    for key, (_, _, note) in RUNS.items():
        for t, g in GOLD.items():
            p = pred_path(key, t)
            if not p.exists() or not (ROOT / g).exists():
                continue
            gold, pred = load(str(ROOT / g)), load(str(p))
            if key not in v2.RUNS or t not in CORE + tuple(SAME_PRED):  # v2 copies already published in results/v2
                slug = re.sub(r"[^a-z0-9]+", "-", label(key).lower()).strip("-")
                with open(keep / f"{slug}.{t}.jsonl", "w", encoding="utf-8") as f:
                    for gid in gold:
                        if gid in pred:
                            r = {"id": gid, "output": pred[gid].get("output", "")}
                            if pred[gid].get("conf"):
                                r["conf"] = pred[gid]["conf"]
                            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            out.append({"model": label(key), "key": key, "test": t, "note": note, **score(gold, pred)})
    for key in RUNS:
        for name, tests in (("all", CORE), ("all_checked", CHECKED)):
            v = micro(key, tests)
            if v is not None:
                out.append({"model": label(key), "key": key, "test": name, "value_f1": v,
                            "n": sum(len(load(str(ROOT / GOLD[t]))) for t in tests)})
    res = ROOT / "results/v3"
    (res / "scores.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    tests = ["all", "all_checked"] + [t for t in GOLD if any(r["test"] == t for r in out)]
    lines = ["# SpecSense v3 results", "",
             "Value F1 (%) of every training run on every test, from `python -m specsense.eval.collect_v3`",
             "(scorer: `specsense/eval/score.py`). `all` = micro F1 over the 1,378 rows of the five v2 tests;",
             "`all_checked` = the same queries with the agent-checked gold (1,376 rows). Full metrics per test are in",
             "`scores.json`; v3 prediction files (with token-probability confidences where measured) are in",
             "`predictions/`, earlier ones in `../v2/predictions/`.", "",
             "| Run | What changed | " + " | ".join(tests) + " |", "|---|---|" + "---|" * len(tests)]
    for key, (_, _, note) in RUNS.items():
        vals = {r["test"]: r["value_f1"] for r in out if r["key"] == key}
        if vals:
            lines.append(f"| {label(key)} | {note} | " + " | ".join("" if vals.get(t) is None else f"{vals[t]:.1f}"
                                                                     for t in tests) + " |")
    (res / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[-len(RUNS) - 2:]))


if __name__ == "__main__":
    main()
