"""Format v2 ("compact"): the model names each spec once; the synonym list comes from a registry built from data.

Why: in format v1 the model writes key + also_called for every spec, so it spends tokens on synonyms and can name
the same attribute differently from row to row (run C on real queries: 1.95 names per gold key). In format v2 the
model emits only {key, value, match} in rank order; also_called is looked up from a registry (canonical key ->
ranked other names, per top category with a global fallback) that is built once from the labelled training data.

  python -m specsense.invent.compact registry TRAIN.jsonl [...] --out runs/v2/keys/registry.json
  python -m specsense.invent.compact to-compact IN.jsonl OUT.jsonl          # training rows -> v2 prompt + completion
  python -m specsense.invent.compact expand PRED.jsonl OUT.jsonl --registry runs/v2/keys/registry.json
"""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict

from specsense.schema import build_prompt_v2, compact_label, dumps, expand_label, norm_key, parse_output, top_cat

def label_of(r: dict) -> dict | None:
    if isinstance(r.get("label"), dict):
        return r["label"]
    return parse_output(r.get("completion") or r.get("output") or "")


def _prod(lab: dict) -> str:
    return " ".join(str(lab.get("product", "")).lower().split()).rstrip("s")


def cmd_registry(a):
    """Synonym lists at three levels: product (most specific), top category, global.

    A global synonym must be used in at least --min-cats top categories (or in every category the key appears in),
    so a generic key does not inherit one industry's names (capacity -> tonnage, weight -> gsm, type -> grade).
    A category synonym must likewise be used for at least --cat-prods products of that category (or every product
    the key appears in there), so one product does not speak for its category (electronics: type -> smart tv)."""
    glob, per_cat, per_prod = defaultdict(Counter), defaultdict(lambda: defaultdict(Counter)), defaultdict(lambda: defaultdict(Counter))
    uses, key_cats, name_cats = Counter(), defaultdict(set), defaultdict(lambda: defaultdict(set))
    key_prods, name_prods = defaultdict(lambda: defaultdict(set)), defaultdict(lambda: defaultdict(lambda: defaultdict(set)))
    for path in a.files:
        for line in open(path, encoding="utf-8"):
            lab = label_of(json.loads(line)) if line.strip() else None
            if not lab:
                continue
            tc, pr = top_cat(lab), _prod(lab)
            for s in lab.get("specs", []):
                k = norm_key(s.get("key", ""))
                uses[k] += 1
                key_cats[k].add(tc)
                key_prods[tc][k].add(pr)
                for n in s.get("also_called", []) or []:
                    n = norm_key(n)
                    if n and n != k:
                        glob[k][n] += 1
                        per_cat[tc][k][n] += 1
                        per_prod[pr][k][n] += 1
                        name_cats[k][n].add(tc)
                        name_prods[tc][k][n].add(pr)
    reg = {"global": {}, "by_category": {}, "by_product": {}}
    for k, c in glob.items():
        if uses[k] < a.min_uses:
            continue
        need = min(a.min_cats, len(key_cats[k]))
        reg["global"][k] = [n for n, _ in c.most_common() if len(name_cats[k][n]) >= need][:a.top]
    for tc, keys in per_cat.items():
        for k, c in keys.items():
            need = min(a.cat_prods, len(key_prods[tc][k]))
            names = [n for n, cnt in c.most_common() if cnt >= 2 and len(name_prods[tc][k][n]) >= need][:a.top]
            if names and names != reg["global"].get(k, [])[:len(names)]:
                reg["by_category"].setdefault(tc, {})[k] = names
    for pr, keys in per_prod.items():
        for k, c in keys.items():
            names = [n for n, cnt in c.most_common(a.top) if cnt >= a.min_prod]
            if len(names) >= 2 and names != reg["by_category"].get(pr, {}).get(k):
                reg["by_product"].setdefault(pr, {})[k] = names
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(reg, f, ensure_ascii=False, indent=1)
    print(json.dumps({"keys": len(reg["global"]), "category_overrides": sum(map(len, reg["by_category"].values())),
                      "product_overrides": sum(map(len, reg["by_product"].values()))}))


def cmd_to_compact(a):
    n = 0
    with open(a.out, "w", encoding="utf-8") as f:
        for line in open(a.inp, encoding="utf-8"):
            if not line.strip():
                continue
            r = json.loads(line)
            lab = label_of(r)
            r["prompt"] = build_prompt_v2(r["query"])
            r["completion"] = dumps(compact_label(lab))
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            n += 1
    print(json.dumps({"rows": n}))


def cmd_expand(a):
    reg = json.load(open(a.registry, encoding="utf-8"))
    n = bad = 0
    with open(a.out, "w", encoding="utf-8") as f:
        for line in open(a.inp, encoding="utf-8"):
            if not line.strip():
                continue
            r = json.loads(line)
            obj = parse_output(r.get("output", ""))
            if isinstance(obj, dict):
                r["output"] = dumps(expand_label(obj, reg))
            else:
                bad += 1
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            n += 1
    print(json.dumps({"rows": n, "unparseable": bad}))


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("registry"); p.add_argument("files", nargs="+"); p.add_argument("--out", required=True)
    p.add_argument("--top", type=int, default=3); p.add_argument("--min-uses", type=int, default=2)
    p.add_argument("--min-cats", type=int, default=3, help="top categories a global synonym must appear in")
    p.add_argument("--min-prod", type=int, default=2, help="uses of a synonym for one product to list it there")
    p.add_argument("--cat-prods", type=int, default=2, help="products a category synonym must be used for")
    p.set_defaults(f=cmd_registry)
    p = sp.add_parser("to-compact"); p.add_argument("inp"); p.add_argument("out"); p.set_defaults(f=cmd_to_compact)
    p = sp.add_parser("expand"); p.add_argument("inp"); p.add_argument("out"); p.add_argument("--registry", required=True)
    p.set_defaults(f=cmd_expand)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
