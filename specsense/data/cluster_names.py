"""Group a spec master's most used spec names into concepts with one LLM call (Adaption Responses API).

usage: python -m specsense.data.cluster_names runs/v2/spec_master/names_top.jsonl runs/v2/spec_master/concepts.json [--top 400]
Output: {"concepts": [{"canonical": "...", "role": "fit|cap_i|cap_c|ident|brand_i|grade|nice|other", "names": [...]}]}
The canonical name and the ranking of names are then recomputed from counts (most used first), so the LLM only
decides which names mean the same thing.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

PROMPT = """Below are the most used spec (attribute) names that sellers of electric motors, pumps, starters and related industrial products typed on a large B2B marketplace, with how often each is used and example values. Many names mean the same attribute (e.g. "voltage", "motor voltage", "rated voltage", "operating voltage"). Group names that mean the SAME attribute for a buyer. Do not merge different attributes (power vs current; speed vs frequency; body material vs shaft material stays separate only if a buyer would treat them differently; "type" is generic: leave it alone). Every name must appear in exactly one group.

Also give each group a role for a buyer search: fit (decides physical/electrical fit: voltage, phase, frame, mounting, poles, shaft, size), cap_i (industrial capacity: power, torque, head, flow), ident (model number, series), brand_i (brand/make), grade (efficiency, IP rating, insulation class), nice (warranty, country, packaging, colour, finish), other.

Reply with ONLY minified JSON: {"concepts":[{"canonical":"<a clear name from the group>","role":"<role>","names":["<name>",...]}]}

NAMES (name | count | example values):
"""


def main():
    from adaption import Adaption
    src, out = sys.argv[1], sys.argv[2]
    top = int(sys.argv[sys.argv.index("--top") + 1]) if "--top" in sys.argv else 400
    rows = [json.loads(l) for l in open(src, encoding="utf-8")][:top]
    listing = "\n".join(f"{r['name']} | {r['count']} | {', '.join(r['values'][:3])}" for r in rows)
    c = Adaption()
    resp = c.responses.create(model="gemma-4-31b-it", input=PROMPT + listing, temperature=0, max_output_tokens=16000)
    txt = resp.output_text.strip().strip("`")
    txt = txt[txt.find("{"): txt.rfind("}") + 1]
    obj = json.loads(txt)
    counts = {r["name"]: r["count"] for r in rows}
    for cpt in obj["concepts"]:
        cpt["names"] = sorted({n for n in cpt["names"] if n in counts}, key=lambda n: -counts[n])
        cpt["count"] = sum(counts[n] for n in cpt["names"])
        if cpt["names"]:
            cpt["canonical"] = cpt["names"][0]
    obj["concepts"] = sorted([c for c in obj["concepts"] if c["names"]], key=lambda c: -c["count"])
    seen = {n for c in obj["concepts"] for n in c["names"]}
    obj["unassigned"] = [n for n in counts if n not in seen]
    Path(out).write_text(json.dumps(obj, indent=1, ensure_ascii=False), encoding="utf-8")
    print(len(obj["concepts"]), "concepts;", len(obj["unassigned"]), "unassigned; cost", getattr(resp.usage, "cost", None))


if __name__ == "__main__":
    main()
