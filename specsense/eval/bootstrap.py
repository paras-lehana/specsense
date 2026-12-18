"""Paired bootstrap of value F1 (micro) between two runs over the rows of one or more tests.

  python -m specsense.eval.bootstrap J F --tests broad,hard,real,synthetic,hindi [--n 1000]
Run keys and prediction files come from collect_v2.RUNS.
"""
from __future__ import annotations

import argparse
import json
import random

from specsense.eval.collect_v2 import GOLD, ROOT, pred_path
from specsense.eval.score import load, parse_output, vnorm


def counts(gs, out):
    ps = [s for s in ((parse_output(out) or {}).get("specs") or []) if isinstance(s, dict)]
    pv, used, m = [vnorm(s.get("value")) for s in ps], set(), 0
    for g in gs:
        v = vnorm(g["value"])
        for i, x in enumerate(pv):
            if i not in used and x == v:
                used.add(i)
                m += 1
                break
    return m, len(pv), len(gs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--tests", default="broad,hard,real,synthetic,hindi")
    ap.add_argument("--n", type=int, default=1000)
    a = ap.parse_args()
    rows = []
    for t in a.tests.split(","):
        gold = load(str(ROOT / GOLD[t]))
        pa, pb = load(str(pred_path(a.a, t))), load(str(pred_path(a.b, t)))
        for gid, g in gold.items():
            gs = json.loads(g["completion"])["specs"]
            rows.append((counts(gs, (pa.get(gid) or {}).get("output", "")), counts(gs, (pb.get(gid) or {}).get("output", ""))))
    f1 = lambda rs, i: 200 * sum(r[i][0] for r in rs) / max(1, sum(r[i][1] + r[i][2] for r in rs))  # noqa: E731
    rng = random.Random(0)
    d = sorted(f1(s, 0) - f1(s, 1) for s in ([rng.choice(rows) for _ in rows] for _ in range(a.n)))
    print(f"{a.a} - {a.b} on {a.tests}: {f1(rows, 0) - f1(rows, 1):+.2f} value F1, 95% CI "
          f"[{d[int(.025 * a.n)]:+.2f}, {d[int(.975 * a.n)]:+.2f}] ({len(rows)} rows)")


if __name__ == "__main__":
    main()
