"""Canonical spec names across a labelled dataset (key priority made consistent).

LLM labellers name the same attribute in several ways across rows ("power", "motor power", "power rating";
"colour", "color", "shade"). A model trained on that learns the inconsistency. This module:
  1. counts every key and its also_called names over the labelled rows;
  2. asks one LLM (Adaption Responses API) to group the most used keys into concepts, in chunks;
  3. picks each concept's canonical name by count (the name most labels use) and ranks the rest as also_called;
  4. rewrites labels with that map.

  python -m specsense.invent.keys collect ROWS.jsonl [...] --out runs/v2/keys/keys_top.jsonl
  python -m specsense.invent.keys cluster runs/v2/keys/keys_top.jsonl --out runs/v2/keys/keymap.json
  python -m specsense.invent.keys apply IN.jsonl OUT.jsonl --map runs/v2/keys/keymap.json
Rows may carry the label as a dict in "label" or as a JSON string in "completion".
"""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from dotenv import load_dotenv

from specsense.schema import dumps, norm_key

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

PROMPT = """These are spec (attribute) names that labels use for buyer product-search queries across a whole marketplace (industrial and consumer). Each line: name | times used | other names it was listed with | example values | example categories.
Group names that mean the SAME attribute for a buyer, so one canonical name can replace the others. Rules:
- Merge spelling and wording variants ("color"/"colour"/"shade"; "make"/"brand"/"manufacturer"; "rpm"/"speed"/"motor speed"; "motor power"/"power"/"power rating").
- Do NOT merge different measurable quantities (length vs width vs diameter vs thickness; power vs current vs voltage; capacity in litres vs load capacity in kg only if a buyer would see them as different; storage vs ram).
- A category-specific name stays separate only if merging would confuse a buyer ("sweep size" of a fan is not "size"; "head" of a pump is not "height").
- Every name appears in exactly one group; a name with no synonym is its own group.
Reply with ONLY minified JSON: {"groups":[["name1","name2",...], ...]}

NAMES:
"""


def label_of(r: dict):
    if isinstance(r.get("label"), dict):
        return r["label"]
    try:
        return json.loads(r["completion"])
    except Exception:
        return None


def cmd_collect(a):
    cnt, also, vals, cats = Counter(), defaultdict(Counter), defaultdict(Counter), defaultdict(Counter)
    for p in a.files:
        for line in open(p, encoding="utf-8"):
            if not line.strip():
                continue
            lab = label_of(json.loads(line))
            if not lab:
                continue
            for s in lab.get("specs", []):
                k = norm_key(s.get("key"))
                cnt[k] += 1
                for x in s.get("also_called", []):
                    also[k][norm_key(x)] += 1
                if len(vals[k]) < 30:
                    vals[k][str(s.get("value"))[:30]] += 1
                cats[k][str(lab.get("category", "")).split(">")[-1].strip()[:30]] += 1
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        for k, c in cnt.most_common():
            f.write(json.dumps({"key": k, "count": c, "also": [x for x, _ in also[k].most_common(4)],
                                "values": [x for x, _ in vals[k].most_common(3)],
                                "cats": [x for x, _ in cats[k].most_common(3)]}, ensure_ascii=False) + "\n")
    print(len(cnt), "distinct keys;", sum(cnt.values()), "uses; top:", cnt.most_common(12))


def cmd_cluster(a):
    from adaption import Adaption
    rows = [json.loads(l) for l in open(a.keys, encoding="utf-8") if l.strip()]
    rows = [r for r in rows if r["count"] >= a.min_count][: a.top]
    counts = {r["key"]: r["count"] for r in rows}
    c = Adaption()
    groups: list[list[str]] = []
    # chunks are formed by first letter blocks of the sorted list mixed with the head, so synonyms usually meet:
    # every chunk carries the 120 most used names plus a slice of the rest
    head, tail = rows[:120], rows[120:]
    step = a.chunk
    slices = [tail[i:i + step] for i in range(0, len(tail), step)] or [[]]
    for sl in slices:
        part = head + sl
        listing = "\n".join(f"{r['key']} | {r['count']} | {', '.join(r['also'][:3])} | {', '.join(r['values'][:2])} | "
                            f"{', '.join(r['cats'][:2])}" for r in part)
        for attempt in range(4):
            try:
                resp = c.responses.create(model="gemma-4-31b-it", input=PROMPT + listing, temperature=0,
                                          max_output_tokens=12000)
                t = resp.output_text
                obj = json.loads(t[t.find("{"): t.rfind("}") + 1])
                groups += [[norm_key(n) for n in g if norm_key(n) in counts] for g in obj["groups"]]
                break
            except Exception as e:  # rate limit or bad JSON: retry
                print("retry", attempt, str(e)[:120], flush=True)
                import time
                time.sleep(30)
    # union the groups from all chunks
    parent = {k: k for k in counts}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for g in groups:
        g = [x for x in g if x in parent]
        for x in g[1:]:
            parent[find(x)] = find(g[0])
    members = defaultdict(list)
    for k in counts:
        members[find(k)].append(k)
    keymap, concepts = {}, []
    for ms in members.values():
        ms.sort(key=lambda k: -counts[k])
        concepts.append({"canonical": ms[0], "names": ms, "count": sum(counts[m] for m in ms)})
        for m in ms:
            keymap[m] = ms[0]
    concepts.sort(key=lambda x: -x["count"])
    Path(a.out).write_text(json.dumps({"keymap": keymap, "concepts": concepts}, indent=1, ensure_ascii=False),
                           encoding="utf-8")
    merged = sum(1 for k, v in keymap.items() if k != v)
    print(f"{len(concepts)} concepts from {len(counts)} keys; {merged} keys mapped to another name")


def top_cat(lab: dict) -> str:
    return str(lab.get("category", "")).split(">")[0].strip().lower()


def canon_label(lab: dict, keymap: dict, concepts_by: dict, cat_choice: dict | None = None) -> dict:
    """Rename each key to its concept's canonical name. With cat_choice, the canonical name is the concept member
    this top category uses most (bulb "wattage" stays wattage even if "power" wins overall)."""
    tc = top_cat(lab)
    for s in lab.get("specs", []):
        k = norm_key(s["key"])
        concept = keymap.get(k, k)
        ck = (cat_choice or {}).get((tc, concept), concept)
        others = [x for x in [k] + [norm_key(y) for y in s.get("also_called", [])] if x and x != ck]
        ranked = [n for n in concepts_by.get(concept, []) if n != ck]  # names the data uses most for this concept
        seen, out = set(), []
        for n in ranked[:3] + others:
            if n not in seen and n != ck:
                seen.add(n)
                out.append(n)
        s["key"] = ck
        s["also_called"] = out[:3]
    return lab


def cmd_apply(a):
    m = json.loads(Path(a.map).read_text(encoding="utf-8"))
    keymap = m["keymap"]
    concepts_by = {c["canonical"]: c["names"] for c in m["concepts"]}
    rows = [json.loads(l) for l in open(a.inp, encoding="utf-8") if l.strip()]
    cat_choice = None
    if not a.global_names:  # pass 1: per (top category, concept), the member name used most in that category
        use = defaultdict(Counter)
        for r in rows:
            lab = label_of(r)
            for s in (lab or {}).get("specs", []):
                k = norm_key(s.get("key"))
                use[(top_cat(lab), keymap.get(k, k))][k] += 1
        cat_choice = {tc_c: c.most_common(1)[0][0] for tc_c, c in use.items()}
    n = changed = 0
    with open(a.out, "w", encoding="utf-8") as f:
        for r in rows:
            lab = label_of(r)
            if lab:
                before = [norm_key(s["key"]) for s in lab.get("specs", [])]
                lab = canon_label(lab, keymap, concepts_by, cat_choice)
                changed += sum(x != norm_key(s["key"]) for x, s in zip(before, lab["specs"]))
                if isinstance(r.get("label"), dict):
                    r["label"] = lab
                else:
                    r["completion"] = dumps(lab)
            n += 1
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{n} rows, {changed} spec keys renamed ({'global' if a.global_names else 'per-category'} canonical names)")


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("collect")
    p.add_argument("files", nargs="+")
    p.add_argument("--out", required=True)
    p.set_defaults(f=cmd_collect)
    p = sp.add_parser("cluster")
    p.add_argument("keys")
    p.add_argument("--out", required=True)
    p.add_argument("--top", type=int, default=700)
    p.add_argument("--min-count", type=int, default=2)
    p.add_argument("--chunk", type=int, default=200)
    p.set_defaults(f=cmd_cluster)
    p = sp.add_parser("apply")
    p.add_argument("inp")
    p.add_argument("out")
    p.add_argument("--map", required=True)
    p.add_argument("--global-names", action="store_true", help="one canonical name per concept everywhere")
    p.set_defaults(f=cmd_apply)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
