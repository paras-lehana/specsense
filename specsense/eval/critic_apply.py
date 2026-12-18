"""Apply a critic review (keep / fix / drop per row) to a gold test set and report what changed.

usage: python -m specsense.eval.critic_apply data/v2/test_broad.jsonl "runs/v3/critic/broad_fixes_part*.jsonl" \
           data/v3/test_broad_checked.jsonl
The critic (an agent reviewing every gold answer against the labelling rules, blind to model outputs) writes one line
per row: {"id", "action": "keep"|"fix"|"drop", "reason", "gold": <corrected gold, full format> for fixes}.
"""
from __future__ import annotations

import glob
import json
import sys
from collections import Counter

from specsense.schema import dumps


def main():
    src, pat, dst = sys.argv[1:4]
    rows = [json.loads(l) for l in open(src, encoding="utf-8") if l.strip()]
    rev = {}
    for p in sorted(glob.glob(pat)):
        for l in open(p, encoding="utf-8"):
            if l.strip():
                d = json.loads(l)
                rev[d["id"]] = d
    missing = [r["id"] for r in rows if r["id"] not in rev]
    if missing:
        raise SystemExit(f"{len(missing)} rows not reviewed, e.g. {missing[:3]}")
    acts, out = Counter(), []
    for r in rows:
        d = rev[r["id"]]
        acts[d["action"]] += 1
        if d["action"] == "drop":
            continue
        r = dict(r)
        if d["action"] == "fix":
            r["completion"] = dumps(d["gold"])
            r["critic"] = d.get("reason", "")
        out.append(r)
    with open(dst, "w", encoding="utf-8") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(json.dumps({"rows": len(rows), **acts, "written": len(out), "out": dst}))


if __name__ == "__main__":
    main()
