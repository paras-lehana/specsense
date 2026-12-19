"""Are SpecSense's token-probability confidences honest? Reliability of value, tier and first-spec confidences.

usage: python -m specsense.eval.calibration KEY [--tests broad_checked,hard_checked,...] [--out results/v3/calibration_<KEY>.json]
For every predicted spec with a confidence (specsense/confidence.py, measured on Kaggle):
  value : p_value            vs  the value matches a gold value (the scorer's value match)
  tier  : P(predicted tier)  vs  the matched gold spec has the same tier
  first : p_rank of spec 1   vs  spec 1's value is gold spec 1's value
  name  : P(predicted name)  vs  the predicted key is the gold key or one of its gold also_called names
Reports accuracy per confidence bin, expected calibration error (ECE, 10 equal-width bins) and the accuracy above and
below 0.9, which is what a search system would use the confidence for.
"""
from __future__ import annotations

import argparse
import json

from specsense.eval import collect_v3 as c3
from specsense.eval.score import load, parse_output, vnorm
from specsense.schema import norm_key

BINS = [0, .5, .7, .8, .9, .95, .99, 1.0001]


def conf_preds(key: str, t: str) -> dict:
    tt = c3.SAME_PRED.get(t, t)
    for p in (c3.pred_path(key, t), c3.ROOT / f"runs/v3/eval/conf_{key}/pred_run{key}_{tt}.jsonl"):
        d = load(str(p)) if p.exists() else {}
        if any("conf" in r for r in d.values()):
            return d
    return {}


def pairs(key: str, tests) -> dict:
    out = {"value": [], "tier": [], "first": [], "name": []}
    for t in tests:
        pred, gold = conf_preds(key, t), load(str(c3.ROOT / c3.GOLD[t]))
        for gid, g in gold.items():
            r = pred.get(gid) or {}
            cf = r.get("conf")
            po = parse_output(r.get("raw_output") or r.get("output") or "")
            if not cf or not isinstance(po, dict):
                continue
            gs = json.loads(g["completion"])["specs"]
            ps = [s for s in po.get("specs") or [] if isinstance(s, dict)]
            used = set()
            for i, (s, c) in enumerate(zip(ps, cf["specs"])):
                v = vnorm(s.get("value"))
                j = next((j for j, x in enumerate(gs) if j not in used and vnorm(x["value"]) == v), None)
                if c.get("p_value") is not None:
                    out["value"].append((c["p_value"], j is not None))
                if j is not None:
                    used.add(j)
                    pm = (c.get("p_match") or {}).get(s.get("match"))
                    if pm is not None:
                        out["tier"].append((pm, gs[j]["match"] == s.get("match")))
                    names = {norm_key(gs[j]["key"])} | {norm_key(n) for n in gs[j].get("also_called") or []}
                    if c.get("names"):
                        out["name"].append((c["names"][0][1], norm_key(s.get("key", "")) in names))
                if i == 0 and gs and c.get("p_rank") is not None:
                    out["first"].append((c["p_rank"], v == vnorm(gs[0]["value"])))
    return out


def report(ps: list) -> dict:
    if not ps:
        return {}
    n = len(ps)
    acc = sum(ok for _, ok in ps) / n
    conf = sum(p for p, _ in ps) / n
    ece, bins = 0.0, []
    for lo, hi in zip(BINS, BINS[1:]):
        b = [(p, ok) for p, ok in ps if lo <= p < hi]
        if b:
            a, c = sum(ok for _, ok in b) / len(b), sum(p for p, _ in b) / len(b)
            ece += len(b) / n * abs(a - c)
            bins.append({"bin": f"{lo:.2f}-{min(hi, 1):.2f}", "n": len(b), "mean_conf": round(c, 3), "accuracy": round(a, 3)})
    hi_ = [ok for p, ok in ps if p >= .9]
    lo_ = [ok for p, ok in ps if p < .9]
    return {"n": n, "accuracy": round(acc, 3), "mean_conf": round(conf, 3), "ece": round(ece, 3), "bins": bins,
            "acc_conf_ge_0.9": round(sum(hi_) / len(hi_), 3) if hi_ else None, "n_ge_0.9": len(hi_),
            "acc_conf_lt_0.9": round(sum(lo_) / len(lo_), 3) if lo_ else None, "n_lt_0.9": len(lo_)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("key")
    ap.add_argument("--tests", default="broad_checked,hard_checked,hindi_checked,real,synthetic")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    res = {k: report(v) for k, v in pairs(a.key, a.tests.split(",")).items()}
    out = a.out or str(c3.ROOT / f"results/v3/calibration_{a.key}.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"run": a.key, "tests": a.tests, **res}, f, indent=1)
    for k, r in res.items():
        if r:
            print(f"{k:6} n={r['n']:5} acc={r['accuracy']:.3f} conf={r['mean_conf']:.3f} ECE={r['ece']:.3f} | "
                  f">=0.9: {r['acc_conf_ge_0.9']} (n={r['n_ge_0.9']})  <0.9: {r['acc_conf_lt_0.9']} (n={r['n_lt_0.9']})")


if __name__ == "__main__":
    main()
