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
            amazon="data/v3/test_amazon.jsonl", universe_checked="data/v3/test_universe_checked.jsonl",
            amazon_checked="data/v3/test_amazon_checked.jsonl", universe2="data/v3/test_universe2.jsonl",
            universe2_checked="data/v3/test_universe2_checked.jsonl")
CORE = ("synthetic", "real", "hard", "broad", "hindi")  # the 1,378 rows every run since v2 is compared on
CHECKED = ("synthetic", "real", "hard_checked", "broad_checked", "hindi_checked")
V3ALL = CHECKED + ("universe_checked", "amazon_checked")  # every checked test, v1 to v3 (2,204 rows)
SAME_PRED = {"broad_checked": "broad", "hard_checked": "hard", "hindi_checked": "hindi",
             "universe_checked": "universe", "amazon_checked": "amazon", "universe2_checked": "universe2"}  # same queries, fixed gold
RELEASED, RELEASED_KEY = "SpecSense v3 (run U)", "U"  # switch both to release another run
RUNS = {"A": ("run A", "runs/kaggle_runA/pred_specsense_{t}.jsonl", "v1: synthetic rows only (scored on the v1 tests)"),
        "B": ("run B", "runs/kaggle_runB/pred_specsense_{t}.jsonl", "v1: + real motor queries, LR 1e-5 (v1 tests)")}
RUNS.update(v2.RUNS)
RUNS.update({  # key: (name, prediction file pattern, note)
    "R": ("run R", f"{V3}/R/pred_runR_{{t}}.jsonl", "N's data with critic-found label errors fixed by rule, 8 epochs"),
    "S": ("run S", f"{V3}/S/pred_runS_{{t}}.jsonl", "R at learning rate 2e-4 (learning-rate study)"),
    "T": ("run T", f"{V3}/T/pred_runT_{{t}}.jsonl", "R + 1,618 universe rows (products across all industries), 8 epochs"),
    "U": ("run U", f"{V3}/U/pred_runU_{{t}}.jsonl", "T + Amazon shopping queries (ESCI), 8 epochs"),
    "V": ("run V", f"{V3}/V/pred_runV_{{t}}.jsonl", "U's data at 10 epochs"),
    "W": ("run W", f"{V3}/W/pred_runW_{{t}}.jsonl", "U + universe round 2 (8 more families), 8 epochs"),
    "X": ("run X", f"{V3}/X/pred_runX_{{t}}.jsonl", "W + 400 Devanagari queries (transliterated names), 8 epochs"),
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
    if key == RELEASED_KEY:
        return RELEASED
    return "SpecSense v2 (run N)" if key == "N" else RUNS[key][0]


def by_industry(keys=("base", "C", "N", "T", "U", "W", "X"), tests=("universe_checked", "universe2_checked")) -> str:
    """Value F1 per industry on the universe tests (products held out of training), one column per run."""
    out = []
    for t in tests:
        gp = ROOT / GOLD[t]
        if not gp.exists():
            continue
        rows = [json.loads(l) for l in open(gp, encoding="utf-8") if l.strip()]
        ks = [k for k in keys if k in RUNS and pred_path(k, t).exists()]
        acc = {}
        for k in ks:
            pred = load(str(pred_path(k, t)))
            for r in rows:
                a, b, c = counts(json.loads(r["completion"])["specs"], (pred.get(r["id"]) or {}).get("output", ""))
                x = acc.setdefault((r.get("industry") or "mixed", k), [0, 0])
                x[0], x[1] = x[0] + a, x[1] + b + c
        inds = sorted({r.get("industry") or "mixed" for r in rows})
        n = {i: sum(1 for r in rows if (r.get("industry") or "mixed") == i) for i in inds}
        out += [f"### {t.replace('_checked', '')} test, by industry (value F1, %)", "",
                "| Industry | Rows | " + " | ".join(label(k) for k in ks) + " |", "|---|---|" + "---|" * len(ks)]
        for i in sorted(inds, key=lambda i: -n[i]):
            out.append(f"| {i} | {n[i]} | " + " | ".join(f"{200 * acc[(i, k)][0] / max(1, acc[(i, k)][1]):.1f}"
                                                      for k in ks) + " |")
        out.append("")
    return "\n".join(out)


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
        for name, tests in (("all", CORE), ("all_checked", CHECKED), ("all_v3", V3ALL)):
            v = micro(key, tests)
            if v is not None:
                out.append({"model": label(key), "key": key, "test": name, "value_f1": v,
                            "n": sum(len(load(str(ROOT / GOLD[t]))) for t in tests)})
    res = ROOT / "results/v3"
    (res / "scores.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    tests = ["all", "all_checked", "all_v3"] + [t for t in GOLD if any(r["test"] == t for r in out)]
    lines = ["# SpecSense v3 results", "",
             "Value F1 (%) of every training run on every test, from `python -m specsense.eval.collect_v3`",
             "(scorer: `specsense/eval/score.py`). `all` = micro F1 over the 1,378 rows of the five v2 tests;",
             "`all_checked` = the same queries with the agent-checked gold (1,376 rows); `all_v3` = all seven tests with checked labels where they exist",
             "including the v3 universe and Amazon tests. Full metrics per test are in",
             "`scores.json`; v3 prediction files (with token-probability confidences where measured) are in",
             "`predictions/`, earlier ones in `../v2/predictions/`.", "",
             "| Run | What changed | " + " | ".join(tests) + " |", "|---|---|" + "---|" * len(tests)]
    for key, (_, _, note) in RUNS.items():
        vals = {r["test"]: r["value_f1"] for r in out if r["key"] == key}
        if vals:
            lines.append(f"| {label(key)} | {note} | " + " | ".join("" if vals.get(t) is None else f"{vals[t]:.1f}"
                                                                     for t in tests) + " |")
    ind = by_industry()
    if ind:
        lines += ["", "## Unseen products by industry", "",
                  "The universe tests hold out whole products (every query about them) from training. Rows are "
                  "agent-checked queries; industries with few rows are noisy.", "", ind]
    (res / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[-len(RUNS) - 2:]))


if __name__ == "__main__":
    main()
