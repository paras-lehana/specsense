"""Label buyer queries with a hosted model on the Adaption Responses API under the SpecSense policy.

usage:
  python -m specsense.invent.label QUERIES.jsonl MODEL OUT.jsonl [--workers 12] [--limit N]
    QUERIES rows need {"id", "query"}; OUT rows are {"id", "query", "model", "output", "cost"}.

Used three ways: (1) to calibrate candidate labellers against our rule-built gold, (2) as the second opinion on
every invented row (Invent's own label vs this label: agreement = confidence), (3) as the committee that labels
the hand-written SpecSense-Hard benchmark before human review.
"""
from __future__ import annotations

import argparse
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from dotenv import load_dotenv

from specsense.invent.spec import SCHEMA_AND_POLICY

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

_META = ', "_meta": {"industry": "<industry>", "style": "<style>", "difficulty": "easy|medium|hard", "lang": "en|hinglish|hi"}'
POLICY = SCHEMA_AND_POLICY.replace(_META, "")

INSTRUCTIONS = ("You are SpecSense, a product-specification analyst for a large Indian B2B and B2C marketplace. "
                "For the buyer search query you receive, reply with ONE minified JSON object and nothing else.\n\n"
                + POLICY + """

Example
Query: havells 3 phase 5hp foot mounted ie3 induction motor 1440 rpm
{"product": "induction motor", "category": "Electric Motors > Induction Motors", "specs": [{"rank": 1, "key": "power", "value": "5 HP", "match": "must", "also_called": ["motor power", "horsepower", "power rating"]}, {"rank": 2, "key": "phase", "value": "Three Phase", "match": "must", "also_called": ["phase type", "number of phase"]}, {"rank": 3, "key": "speed", "value": "1440 RPM", "match": "must", "also_called": ["rpm", "motor speed"]}, {"rank": 4, "key": "mounting type", "value": "Foot Mounted", "match": "must", "also_called": ["mounting", "mounting style"]}, {"rank": 5, "key": "efficiency class", "value": "IE3", "match": "near", "also_called": ["ie class", "efficiency"]}, {"rank": 6, "key": "brand", "value": "Havells", "match": "prefer", "also_called": ["make", "manufacturer"]}]}

Example
Query: 6w red syska led bulb
{"product": "led bulb", "category": "Lighting > LED Bulbs", "specs": [{"rank": 1, "key": "colour", "value": "Red", "match": "must", "also_called": ["color", "light colour"]}, {"rank": 2, "key": "wattage", "value": "6 W", "match": "near", "also_called": ["power", "watt"]}, {"rank": 3, "key": "brand", "value": "Syska", "match": "prefer", "also_called": ["make", "manufacturer"]}]}

Example
Query: need 200 kg turmeric powder salem variety 3% curcumin delhi
{"product": "turmeric powder", "category": "Spices > Turmeric Powder", "specs": [{"rank": 1, "key": "variety", "value": "Salem", "match": "must", "also_called": ["origin", "type"]}, {"rank": 2, "key": "curcumin content", "value": "3%", "match": "near", "also_called": ["curcumin", "purity"]}], "qty": "200 kg", "city": "Delhi"}

Example
Query: refined soyabean oil 15 litre tin fortune 20 pcs
{"product": "soyabean oil", "category": "Edible Oils > Soyabean Oil", "specs": [{"rank": 1, "key": "type", "value": "Refined", "match": "must", "also_called": ["processing type", "grade"]}, {"rank": 2, "key": "pack size", "value": "15 Litre", "match": "prefer", "also_called": ["packaging size", "pack weight"]}, {"rank": 3, "key": "packaging type", "value": "Tin", "match": "prefer", "also_called": ["packaging", "pack type"]}, {"rank": 4, "key": "brand", "value": "Fortune", "match": "prefer", "also_called": ["make", "manufacturer"]}], "qty": "20 pcs"}

Example
Query: 8gb 128gb samsung phone
{"product": "smartphone", "category": "Mobile Phones > Smartphones", "specs": [{"rank": 1, "key": "ram", "value": "8 GB", "match": "must", "also_called": ["memory", "ram size"]}, {"rank": 2, "key": "internal storage", "value": "128 GB", "match": "must", "also_called": ["storage", "rom"]}, {"rank": 3, "key": "brand", "value": "Samsung", "match": "must", "also_called": ["make", "manufacturer"]}]}""")


def main():
    from adaption import Adaption
    ap = argparse.ArgumentParser()
    ap.add_argument("queries")
    ap.add_argument("model")
    ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--resume", action="store_true", help="skip ids already in OUT")
    a = ap.parse_args()
    c = Adaption()
    rows = [json.loads(l) for l in open(a.queries, encoding="utf-8") if l.strip()]
    rows = rows[:a.limit] if a.limit else rows
    done = set()
    if a.resume and Path(a.out).exists():
        done = {json.loads(l)["id"] for l in open(a.out, encoding="utf-8") if l.strip()}
        rows = [r for r in rows if r["id"] not in done]
    cost = [0.0]

    def one(r):
        err = ""
        for attempt in range(5):
            try:
                resp = c.responses.create(model=a.model, instructions=INSTRUCTIONS, input=f"Query: {r['query']}",
                                          temperature=0, max_output_tokens=1200)
                u = getattr(resp, "usage", None)
                k = float(getattr(u, "cost", 0) or 0) if u is not None else 0.0
                cost[0] += k
                return {"id": r["id"], "query": r["query"], "model": a.model, "output": resp.output_text, "cost": k}
            except Exception as e:  # transient errors and rate limits
                err = str(e)[:300]
                time.sleep(3 * (attempt + 1))
        return {"id": r["id"], "query": r["query"], "model": a.model, "output": "", "error": err}

    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with ThreadPoolExecutor(a.workers) as ex, open(a.out, "a" if a.resume else "w", encoding="utf-8") as f:
        for i, fut in enumerate(as_completed([ex.submit(one, r) for r in rows]), 1):
            f.write(json.dumps(fut.result(), ensure_ascii=False) + "\n")
            f.flush()
            if i % 25 == 0:
                print(f"{a.model}: {i}/{len(rows)} {time.time() - t0:.0f}s ${cost[0]:.3f}", flush=True)
    print(f"{a.model}: {len(rows)} rows in {time.time() - t0:.0f}s, cost ${cost[0]:.4f}")


if __name__ == "__main__":
    main()
