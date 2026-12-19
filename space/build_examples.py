"""Build the explorer's data: space/data/<test>.js (every held-out query with the explained answer of the released
model and the raw answers of the earlier models), space/data/index.js (tests, scores, the training-run table) and
space/card.css.

usage: python space/build_examples.py [--main R]
Runs, tests and prediction files come from specsense/eval/collect_v3.py. Confidences come from the prediction files
of the main model when its evaluation measured them (kernel --conf), else from runs/v3/eval/conf_<KEY>/.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from specsense.eval import collect_v3 as c3  # noqa: E402
from specsense.explain import CSS, explain, to_html  # noqa: E402
from specsense.release.runs import RUNS, branch, hf_url  # noqa: E402
from specsense.schema import parse_output  # noqa: E402

REAL = {"buyer_query_motors": "real buyer query · motors", "product_title_motors": "real product title · motors",
        "buyer_query_extruders": "real buyer query · extruders", "product_name_catalog": "real product name · catalogue"}
LANG = {"hi": "Devanagari", "hinglish": "Hinglish"}
SHOWN = ["universe_checked", "universe2_checked", "amazon_checked", "broad_checked", "hard_checked", "hindi_checked", "real", "synthetic"]
TITLE = {"universe_checked": "Universe: held-out products, 12 industries (v3, agent-checked)",
         "universe2_checked": "Universe 2: held-out products, 8 more families (v3, agent-checked)",
         "amazon_checked": "Amazon shopping queries (v3, agent-checked)",
         "broad_checked": "Broad: 35 industries (agent-checked)", "hard_checked": "Hard queries (agent-checked)",
         "hindi_checked": "Hindi: Devanagari + Hinglish (agent-checked)", "real": "Real B2B buyer queries (silver)",
         "synthetic": "Synthetic (rule-built gold)"}


def load(p: Path) -> dict:
    if not p.exists():
        return {}
    return {r["id"]: r for r in (json.loads(l) for l in p.open(encoding="utf-8") if l.strip())}


def src(r: dict, test: str) -> str:
    t = test.replace("_checked", "")
    if r.get("product_type"):
        return "synthetic · " + r["product_type"].replace("_", " ")
    if t == "hindi":
        return "Hindi · " + LANG.get(r.get("lang"), r.get("lang") or "")
    if t in ("broad", "universe", "universe2"):
        return f"invented · {r.get('industry') or 'mixed'}" + (" · unseen product" if r.get("seen") == "unseen" else "")
    if t == "hard":
        return "hard · " + str(r.get("tags") or "").replace(",", ", ")
    if t == "amazon":
        return "Amazon shopping query (ESCI)"
    s = r.get("source", "").replace("real-", "").split("+")[0]
    return REAL.get(s, s.replace("_", " "))


def out_of(p: dict, i: str):
    raw = ((p.get(i) or {}).get("output") or "").strip()
    o = parse_output(raw)
    return o if isinstance(o, dict) else raw[:600]


def conf_of(key: str, t: str) -> dict:
    tt = c3.SAME_PRED.get(t, t)
    for p in (c3.pred_path(key, t), ROOT / f"runs/v3/eval/conf_{key}/pred_run{key}_{tt}.jsonl"):
        d = load(p)
        if any("conf" in r for r in d.values()):
            return {i: r["conf"] for i, r in d.items() if r.get("conf")}
    return {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--main", default=c3.RELEASED_KEY)
    a = ap.parse_args()
    main_key = a.main
    data = ROOT / "space/data"
    data.mkdir(exist_ok=True)
    sc = json.loads((ROOT / "results/v3/scores.json").read_text(encoding="utf-8"))
    f1 = {(r["key"], r["test"]): r["value_f1"] for r in sc}
    models = [("base", "Qwen3.5-4B base"), ("C", "SpecSense v1"), ("N", "SpecSense v2"), (main_key, "SpecSense v3")]
    if main_key == "N":
        models = models[:3]
    index = []
    # featured queries first: no reference label, the released model's explained answer only
    show = load(ROOT / "runs/kaggle_work/test_showcase.jsonl")
    sp = load(c3.pred_path(main_key, "showcase"))
    if not sp:  # an earlier confidence run may hold the showcase answers
        sp = next((load(p) for p in sorted(ROOT.glob(f"runs/v*/eval/*/pred_run{main_key}_showcase.jsonl"), reverse=True)), {})
    if show and sp:
        sc_conf = {i: r["conf"] for i, r in sp.items() if r.get("conf")}
        rows = []
        for i, r in show.items():
            if i not in sp:
                continue
            main = out_of(sp, i)
            card = to_html(explain(r["query"], main, sc_conf.get(i)), css=False) if isinstance(main, dict) else ""
            rows.append({"id": i, "q": r["query"], "s": "featured", "g": None, "card": card, "o": {}})
        (data / "showcase.js").write_text("window.SS_DATA=window.SS_DATA||{};window.SS_DATA[\"showcase\"]="
                                          + json.dumps(rows, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
        index.append({"test": "showcase", "title": f"Featured: {len(rows)} queries across industries", "n": len(rows),
                      "conf": bool(sc_conf), "f1": {}, "featured": True})
        print("showcase", len(rows), "rows, confidence:", len(sc_conf))
    for t in SHOWN:
        gp = ROOT / c3.GOLD[t]
        if not gp.exists():
            continue
        gold = load(gp)
        preds = {k: load(c3.pred_path(k, t)) for k, _ in models}
        conf = conf_of(main_key, t)
        rows = []
        for i, r in gold.items():
            main = out_of(preds[main_key], i)
            card = to_html(explain(r["query"], main, conf.get(i)), css=False) if isinstance(main, dict) else ""
            rows.append({"id": i, "q": r["query"], "s": src(r, t), "g": json.loads(r["completion"]), "card": card,
                         "o": {k: out_of(preds[k], i) for k, _ in models if k != main_key}})
        (data / f"{t}.js").write_text(f"window.SS_DATA=window.SS_DATA||{{}};window.SS_DATA[{json.dumps(t)}]="
                                      + json.dumps(rows, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
        index.append({"test": t, "title": TITLE[t], "n": len(rows), "conf": bool(conf),
                      "f1": {name: f1.get((k, t)) for k, name in models}})
        print(t, len(rows), "rows, confidence:", len(conf))
    runs = [{"key": k, "base": m["base"].replace("Qwen3.5-", ""), "change": m["change"], "lesson": m["lesson"],
             "rows": m["rows"], "epochs": m["epochs"], "release": m.get("release"), "phase": m["phase"],
             "all": f1.get((k, "all")), "page": f"https://github.com/paras-lehana/specsense/blob/main/results/runs/{branch(k)}.md",
             "hf": hf_url(k)} for k, m in RUNS.items()]
    cp = ROOT / f"results/v3/calibration_{main_key}.json"
    calib = json.loads(cp.read_text(encoding="utf-8")) if cp.exists() else None
    (data / "index.js").write_text("window.SS_INDEX=" + json.dumps({"tests": index, "models": [n for _, n in models],
                                   "keys": [k for k, _ in models], "main": main_key, "runs": runs,
                                   "base_all": f1.get(("base", "all")), "calib": calib}, ensure_ascii=False) + ";\n",
                                   encoding="utf-8")
    (ROOT / "space/card.css").write_text(CSS.strip() + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
