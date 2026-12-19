"""Write the training-run record: results/runs/README.md (all runs, one table), results/runs/run-<x>.md (one page per
run), results/runs/logs/run-<x>.log (its evaluation log), and the Hugging Face branch cards (release/run_branches/).

usage: python -m specsense.release.runs_pages
Reads specsense/release/runs.py (what each run was) and results/v3/scores.json (python -m specsense.eval.collect_v3).
"""
from __future__ import annotations

import glob
import json
import random
import re
from pathlib import Path

from specsense.eval import collect_v3 as c3
from specsense.eval.bootstrap import counts
from specsense.eval.score import load
from specsense.release.runs import GH, HF_MODEL, ORDER, RUNS, branch, hf_url, page_url

ROOT = c3.ROOT
OUT = ROOT / "results/runs"
TESTS = ["all", "broad", "hard", "hindi", "real", "synthetic", "all_checked", "universe_checked", "amazon_checked", "all_v3"]
TNAME = {"all": "All 1,378", "broad": "Broad", "hard": "Hard", "hindi": "Hindi", "real": "Real", "synthetic": "Synth.",
         "all_checked": "Checked", "universe_checked": "Universe", "amazon_checked": "Amazon", "all_v3": "All 2,204"}
METRICS = [("value_f1", "value F1"), ("must_f1", "must F1"), ("tier_acc", "tier accuracy"), ("top1_acc", "top-1 spec"),
           ("category_leaf", "category leaf"), ("key_synonym", "key name (with synonyms)"), ("schema_valid", "schema valid"),
           ("ungrounded", "ungrounded values (lower is better)"), ("names_per_key", "names per key (lower is better)")]


def scores() -> dict:
    p = ROOT / "results/v3/scores.json"
    out = {}
    for r in json.loads(p.read_text(encoding="utf-8")):
        out.setdefault(r["key"], {})[r["test"]] = r
    return out


def train_stats(key: str) -> dict:
    p = ROOT / f"models/run{key}/trainer_state.json"
    if not p.exists():
        return {}
    st = json.loads(p.read_text(encoding="utf-8"))
    ev = [h["eval_loss"] for h in st.get("log_history", []) if "eval_loss" in h]
    return {"steps": st.get("global_step"), "eval_loss": min(ev) if ev else None, "eval_last": ev[-1] if ev else None}


def paired(a: str, b: str, tests=c3.CORE, n: int = 1000):
    rows = []
    for t in tests:
        pa, pb = c3.pred_path(a, t), c3.pred_path(b, t)
        if not (pa.exists() and pb.exists()):
            return None
        da, db = load(str(pa)), load(str(pb))
        for gid, g in load(str(ROOT / c3.GOLD[t])).items():
            gs = json.loads(g["completion"])["specs"]
            rows.append((counts(gs, (da.get(gid) or {}).get("output", "")), counts(gs, (db.get(gid) or {}).get("output", ""))))
    f1 = lambda rs, i: 200 * sum(r[i][0] for r in rs) / max(1, sum(r[i][1] + r[i][2] for r in rs))  # noqa: E731
    rng = random.Random(0)
    d = sorted(f1(s, 0) - f1(s, 1) for s in ([rng.choice(rows) for _ in rows] for _ in range(n)))
    return round(f1(rows, 0) - f1(rows, 1), 2), round(d[int(.025 * n)], 2), round(d[int(.975 * n)], 2)


def clean_log(key: str) -> str | None:
    pats = glob.glob(str(ROOT / f"runs/v2/eval/{key}/*.log")) + glob.glob(str(ROOT / f"runs/v3/eval/{key}/*.log"))
    pats += glob.glob(str(ROOT / "runs/v2/eval/DE/*.log")) if key in "DE" else []
    pats += {"A": glob.glob(str(ROOT / "runs/kaggle_runA/*.log")), "C": glob.glob(str(ROOT / "runs/kaggle_runC/*.log"))}.get(key, [])
    lines = []
    for p in pats:
        try:
            for ev in json.loads(Path(p).read_text(encoding="utf-8")):
                d = ev.get("data", "")
                for ln in d.splitlines():
                    if re.match(r"\[gpu|workers exited|\{\"model\"|\{\"mode|loaded|rows in", ln.strip()):
                        lines.append(ln.rstrip())
        except Exception:
            continue
    return "\n".join(lines) if lines else None


def fmt(v, nd=1) -> str:
    return "–" if v is None else f"{v:.{nd}f}"


def main():
    sc = scores()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "logs").mkdir(exist_ok=True)
    keys = [k for k in ORDER if k in sc or k in RUNS]
    done = [k for k in keys if sc.get(k, {}).get("all") or sc.get(k, {}).get("synthetic")]
    best = max((k for k in done if sc[k].get("all")), key=lambda k: sc[k]["all"]["value_f1"])
    best3 = max((k for k in done if sc[k].get("all_v3")), key=lambda k: sc[k]["all_v3"]["value_f1"], default=None)
    n4 = sum(1 for k in done if RUNS[k]["base"] == "Qwen3.5-4B")
    # ------------------------------------------------------------------ index page
    L = [f"# Training runs: {len(done)} fine-tuning runs, one page each", "",
         f"SpecSense was built as a sequence of controlled experiments. Each run below is one complete LoRA "
         f"fine-tune (Adaption AutoScientist) of a Qwen3.5 model, changing one thing from its parent run: the "
         f"data, the output format, the number of epochs or the model size. {n4} runs are on Qwen3.5-4B, "
         f"{len(done) - n4} on 2B and 9B (size study). Every run was scored with the same code on the same held-out "
         "tests on Kaggle (2x T4, greedy decoding). Each run has its own page (data, settings, every metric, the "
         "paired comparison with its parent, the evaluation log) and its own adapter on a Hugging Face branch.", "",
         "Value F1 in %. **All 1,378** = micro F1 over the five tests (broad, hard, hindi, real, synthetic). "
         "**Checked** = the same queries with the agent-checked gold. **Universe** and **Amazon** are the v3 tests "
         "(invented queries on products held out of training across 12 industries; real Amazon shopping queries), "
         "scored on labels re-read by a reviewer agent against the labelling rules. **All 2,204** = micro F1 over every "
         "checked test (the five v2 tests, universe and Amazon): the number v3 runs are chosen on.", "",
         "| Run | Phase | Model | Rows | Ep. | What changed | " + " | ".join(TNAME[t] for t in TESTS) +
         " | Lesson | Links |", "|---|---|---|---|---|---|" + "---|" * len(TESTS) + "---|---|"]
    for k in keys:
        m, s = RUNS[k], sc.get(k, {})
        if k not in done and m.get("lesson") == "(running)":
            continue
        name = f"**{k}**" + (f" ({m['release']} release)" if m.get("release") else "")
        cells = [fmt((s.get(t) or {}).get("value_f1")) for t in TESTS]
        if k == best:
            cells[0] = f"**{cells[0]}**"
        if k == best3:
            cells[-1] = f"**{cells[-1]}**"
        links = f"[page]({branch(k)}.md) · [adapter]({hf_url(k)})"
        L.append(f"| {name} | {m['phase']} | {m['base'].replace('Qwen3.5-', '')} | {m['rows']:,} | {m['epochs']} | "
                 f"{m['change']} | " + " | ".join(cells) + f" | {m['lesson']} | {links} |")
    b = sc.get("base", {})
    L.append("| base | – | 4B | – | – | Qwen3.5-4B, no fine-tuning | " +
             " | ".join(fmt((b.get(t) or {}).get("value_f1")) for t in TESTS) + " | knows products, ignores the schema | – |")
    L += ["", "Runs A and B predate the v2 tests; they were scored on the v1 tests only (synthetic and real). D and E "
          "use the full output format and predate the Hindi test.", "",
          "How to read a run page: *Parent* is the run it changes one thing from; the paired bootstrap (1,000 "
          "resamples of the 1,378 queries) gives the 95% interval of the difference, so an interval that spans 0 means "
          "the change made no measurable difference.", ""]
    (OUT / "README.md").write_text("\n".join(L), encoding="utf-8")
    # ------------------------------------------------------------------ one page per run
    for k in keys:
        m, s, ts = RUNS[k], sc.get(k, {}), train_stats(k)
        log = clean_log(k)
        if log:
            (OUT / "logs" / f"{branch(k)}.log").write_text(log + "\n", encoding="utf-8")
        P = [f"# Run {k}: {m['change']}", "",
             f"[All training runs](README.md) · [Adapter on Hugging Face]({hf_url(k)}) · "
             f"[Model card](https://huggingface.co/{HF_MODEL})" + (f" · [Evaluation log](logs/{branch(k)}.log)" if log else ""),
             "", "| | |", "|---|---|",
             f"| Phase | {m['phase']}" + (f" (released as SpecSense {m['release']})" if m.get("release") else "") + " |",
             f"| Date | {m['date']} |", f"| Question | {m['question']} |", f"| Lesson | {m['lesson']} |",
             f"| Base model | {m['base']} |",
             f"| Output format | {'compact (one name per spec, rank by order; other names from the registry)' if m['fmt'] == 'compact' else 'full (rank, also_called in the output)'} |",
             f"| Training rows | {m['rows']:,} |", f"| Epochs | {m['epochs']} |", f"| Learning rate | {m['lr']} |",
             "| Method | LoRA r32 / alpha 64, cosine schedule, Adaption AutoScientist (1 iteration unless noted) |",
             f"| AutoScientist run | `{m['run_id']}` |"]
        if m.get("win") is not None:
            P.append(f"| AutoScientist judge win rate vs base | {m['win']:.2f} (an LLM judge; see the lesson on run E) |")
        if ts:
            P.append(f"| Steps | {ts['steps']} |")
            if ts.get("eval_loss") is not None:
                P.append(f"| Eval loss (min / last) | {ts['eval_loss']:.4f} / {ts['eval_last']:.4f} |")
        if m.get("parent"):
            P.append(f"| Parent run | [{m['parent']}]({branch(m['parent'])}.md) |")
        cols = [t for t in TESTS if t in s and not t.startswith("all")]
        P += ["", "## Scores", "", "| Metric | " + " | ".join(TNAME[t] for t in cols) + " |", "|---|" + "---|" * len(cols)]
        for key, lbl in METRICS:
            P.append(f"| {lbl} | " + " | ".join(fmt(s[t].get(key), 2 if key == "names_per_key" else 1) for t in cols) + " |")
        if "all" in s:
            P += ["", f"Value F1 over all 1,378 rows: **{s['all']['value_f1']:.1f}**"
                  + (f" (agent-checked gold: {s['all_checked']['value_f1']:.1f})" if "all_checked" in s else "")
                  + (f"; over the seven core tests including universe and Amazon, checked labels where they exist (2,204 rows): "
                     f"**{s['all_v3']['value_f1']:.1f}**" if "all_v3" in s else "")]
        if m.get("parent") and "all" in s and "all" in sc.get(m["parent"], {}):
            pb = paired(k, m["parent"])
            if pb:
                P += ["", f"Against parent run {m['parent']} (paired bootstrap, 1,378 rows): **{pb[0]:+.2f}** value F1, "
                      f"95% CI [{pb[1]:+.2f}, {pb[2]:+.2f}]" + (" — no measurable difference." if pb[1] <= 0 <= pb[2] else ".")]
        if m.get("parent") and "universe_checked" in s and "universe_checked" in sc.get(m["parent"], {}):
            pu = paired(k, m["parent"], tests=("universe_checked",))
            if pu:
                P += ["", f"On the universe test (unseen products, 12 industries): **{pu[0]:+.2f}** against run "
                      f"{m['parent']}, 95% CI [{pu[1]:+.2f}, {pu[2]:+.2f}]"
                      + (" — no measurable difference." if pu[1] <= 0 <= pu[2] else ".")]
        P += ["", "## Files", "",
              f"- Adapter: [`{HF_MODEL}` branch `{branch(k)}`]({hf_url(k)}) "
              f"(`PeftModel.from_pretrained(base, \"{HF_MODEL}\", revision=\"{branch(k)}\")`)",
              f"- Predictions: `results/{'v3' if m['phase'] == 'v3' else 'v2'}/predictions/` (one JSONL per test)",
              f"- Scores: `results/v3/scores.json` (key `{k}`)", ""]
        (OUT / f"{branch(k)}.md").write_text("\n".join(P), encoding="utf-8")
    print(f"{len(keys)} run pages, best on all 1,378: {best} {sc[best]['all']['value_f1']}; on all 2,204: {best3}")
    return sc


if __name__ == "__main__":
    main()
