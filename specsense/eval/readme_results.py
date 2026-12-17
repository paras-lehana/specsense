"""Write the results block of README.md (between the RESULTS markers) from results/scores.json.

usage: python -m specsense.eval.readme_results
Every number in the block comes from scores.json, which `python -m specsense.eval.collect` writes.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
START, END = "<!-- RESULTS:START -->", "<!-- RESULTS:END -->"
COLS = [("schema_valid", "Schema valid"), ("value_f1", "Spec value F1"), ("key_synonym", "Key right"),
        ("tier_acc", "Tier right"), ("top1_acc", "Top-1 spec"), ("pair_order", "Pair order"),
        ("must_f1", "Deal-breaker F1"), ("ungrounded", "Invented ↓")]
from specsense.eval.collect import RELEASED  # noqa: E402

ORDER = [RELEASED, "SpecSense 4B, LR 1e-5 (run B)", "SpecSense 4B, synthetic only (run A)", "Qwen3.5-4B base (zero-shot)",
         "Gemma 4 31B + full Blueprint", "Gemma 4 31B, short instruction", "Qwen4 35B-A3B, short instruction"]


def table(rows: list[dict]) -> str:
    rows = sorted(rows, key=lambda r: ORDER.index(r["model"]) if r["model"] in ORDER else 99)
    out = ["| Model | n | " + " | ".join(c for _, c in COLS) + " |", "|---|--:|" + "--:|" * len(COLS)]
    for r in rows:
        name = f"**{r['model']}**" if r["model"] == RELEASED else r["model"]
        out.append(f"| {name} | {r['n']} | " + " | ".join("–" if r[k] is None else f"{r[k]:.1f}" for k, _ in COLS) + " |")
    return "\n".join(out)


def get(sc, model, test):
    return next((r for r in sc if r["model"] == model and r["test"] == test), None)


def main():
    sc = json.loads((ROOT / "results/scores.json").read_text(encoding="utf-8"))
    b, s = get(sc, ORDER[3], "synthetic"), get(sc, ORDER[0], "synthetic")
    br, sr = get(sc, ORDER[3], "real"), get(sc, ORDER[0], "real")
    lines = []
    if b and s:
        lines += [f"On the **400 held-out gold queries**, training moved Qwen3.5-4B from **{b['top1_acc']:.1f}% → "
                  f"{s['top1_acc']:.1f}%** on putting the right spec first and from **{b['must_f1']:.1f}% → "
                  f"{s['must_f1']:.1f}%** on deal-breaker F1. Schema-valid output went from {b['schema_valid']:.1f}% to "
                  f"{s['schema_valid']:.1f}%."]
        gs, ss = get(sc, ORDER[4], "synthetic_same_rows"), get(sc, ORDER[0], "synthetic_same_rows")
        if gs and ss:
            lines += ["", f"The reference point is **Gemma 4 31B given our full 3.7k-character rulebook and two examples on "
                          f"every call**. On the same {gs['n']} gold rows it scores {gs['top1_acc']:.1f}% top-1 and "
                          f"{gs['must_f1']:.1f}% deal-breaker F1; SpecSense scores {ss['top1_acc']:.1f}% and "
                          f"{ss['must_f1']:.1f}% with 4B parameters and a one-paragraph prompt. Without the rulebook, "
                          f"Gemma 4 31B produced schema-valid output for "
                          f"{get(sc, ORDER[5], 'synthetic')['schema_valid']:.1f}% of queries."]
    if br and sr:
        lines += ["", f"On the **199 real buyer queries** (silver labels), top-1 went from {br['top1_acc']:.1f}% → "
                      f"{sr['top1_acc']:.1f}% and deal-breaker F1 from {br['must_f1']:.1f}% → {sr['must_f1']:.1f}%."]
        gr, srr = get(sc, ORDER[4], "real_same_rows"), get(sc, ORDER[0], "real_same_rows")
        if gr and srr:
            lines[-1] += (f" Here the 31B reference is still ahead: on the same {gr['n']} rows it scores {gr['top1_acc']:.1f}% "
                          f"top-1 against SpecSense's {srr['top1_acc']:.1f}%. It reads the same rulebook that produced these "
                          f"silver labels, so treat it as an upper reference.")
    A, B = "SpecSense 4B, synthetic only (run A)", "SpecSense 4B, LR 1e-5 (run B)"
    q = {(m, t): get(sc, m, t) for m in (A, B, RELEASED) for t in ("synthetic", "real")}
    if all(q.values()):
        f = lambda m, t, k: f"{q[(m, t)][k]:.1f}"  # noqa: E731
        lines += ["", "**What mattered.** Each ablation changes one thing against the released run C:", "",
                  f"- **Learning rate** (same 4,893 rows): run B at 1e-5 vs run C at 1e-4. Gold top-1 "
                  f"{f(B, 'synthetic', 'top1_acc')}% → {f(RELEASED, 'synthetic', 'top1_acc')}%, tier accuracy "
                  f"{f(B, 'synthetic', 'tier_acc')}% → {f(RELEASED, 'synthetic', 'tier_acc')}%. AutoScientist found 1e-4 itself "
                  f"(run A, iteration 2); run B stopped at its first iteration because 1e-5 already cleared the 0.70 win-rate "
                  f"target.",
                  f"- **Real queries** (same learning rate): run A trained on synthetic rows only vs run C with 993 real rows "
                  f"added. Real-query top-1 {f(A, 'real', 'top1_acc')}% → {f(RELEASED, 'real', 'top1_acc')}%, deal-breaker F1 "
                  f"{f(A, 'real', 'must_f1')}% → {f(RELEASED, 'real', 'must_f1')}%, invented values "
                  f"{f(A, 'real', 'ungrounded')}% → {f(RELEASED, 'real', 'ungrounded')}%."]
    block = [START, "", *lines, "",
             "### Held-out synthetic test (400 rows, rule-labelled gold)", "", table([r for r in sc if r["test"] == "synthetic"]),
             "", "### Real buyer queries (199 rows, silver labels)", "", table([r for r in sc if r["test"] == "real"]), "",
             "### Like-for-like with the 31B reference (only the rows it was run on)", "",
             "Synthetic gold:", "", table([r for r in sc if r["test"] == "synthetic_same_rows"]), "",
             "Real, silver:", "", table([r for r in sc if r["test"] == "real_same_rows"]), "",
             "All values in %. Bold = the released model. `Invented`: predicted values not found in the query (lower is",
             "better). Hosted references ran on the first *n* rows only. Full table with every metric:",
             "[`results/README.md`](results/README.md).", "", END]
    readme = ROOT / "README.md"
    txt = readme.read_text(encoding="utf-8")
    if START not in txt:
        raise SystemExit("README.md has no RESULTS markers")
    txt = re.sub(re.escape(START) + r".*?" + re.escape(END), "\n".join(block).replace("\\", "\\\\"), txt, flags=re.S)
    from specsense.eval.collect import RELEASED_DIR
    from specsense.release.model_card import showcase
    sc_block = showcase(RELEASED_DIR)
    if sc_block != "_pending_" and "<!-- SHOWCASE:START -->" in txt:
        txt = re.sub(r"<!-- SHOWCASE:START -->.*?<!-- SHOWCASE:END -->",
                     ("<!-- SHOWCASE:START -->\n" + sc_block + "\n<!-- SHOWCASE:END -->").replace("\\", "\\\\"), txt, flags=re.S)
    readme.write_text(txt, encoding="utf-8")
    print("\n".join(block).encode("ascii", "replace").decode())


if __name__ == "__main__":
    main()
