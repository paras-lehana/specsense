"""Print labels compactly for human review: query -> product | category | key=value(tier) ...

usage: python -m specsense.invent.show FILE.jsonl [--field output|label|completion] [--from N] [--n 60]
"""
from __future__ import annotations

import argparse
import json
import sys

from specsense.schema import parse_output

T = {"must": "M", "near": "N", "prefer": "P"}


def fmt(lab) -> str:
    if not isinstance(lab, dict):
        return "<<unparseable>>"
    sp = " ; ".join(f"{s.get('key')}={s.get('value')}({T.get(s.get('match'), '?')})" for s in lab.get("specs", []))
    extra = "".join(f" [{k}:{lab[k]}]" for k in ("qty", "city") if lab.get(k))
    return f"{lab.get('product')} | {lab.get('category')} | {sp}{extra}"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--field", default="output")
    ap.add_argument("--from", dest="start", type=int, default=0)
    ap.add_argument("--n", type=int, default=60)
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(a.file, encoding="utf-8") if l.strip()]
    rows.sort(key=lambda r: r.get("id", ""))
    for r in rows[a.start:a.start + a.n]:
        v = r.get(a.field)
        lab = v if isinstance(v, dict) else parse_output(v)
        print(f"{r.get('id')}: {r.get('query')}\n    {fmt(lab)}")


if __name__ == "__main__":
    main()
