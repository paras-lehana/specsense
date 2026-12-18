"""SpecSense output contract, prompt and validator.

One buyer query in, one JSON object out:

{
  "product": "led bulb",                       # what the buyer wants (never a spec)
  "category": "Lighting > LED Bulbs",          # leaf category path
  "specs": [                                   # ranked: rank 1 = least negotiable
    {"rank": 1, "key": "colour",  "value": "Red",   "match": "must",   "also_called": ["color", "light colour"]},
    {"rank": 2, "key": "wattage", "value": "6 W",   "match": "near",   "also_called": ["power", "watt"]},
    {"rank": 3, "key": "brand",   "value": "Syska", "match": "prefer", "also_called": ["make", "manufacturer"]}
  ],
  "qty": "50 pcs",                             # optional, order quantity (not a spec)
  "city": "Pune"                               # optional, delivery / supplier city
}

match tiers (the "deal-breaker" idea):
  must   - the buyer will not accept a different value (a 6 W green bulb is wrong for "6w red bulb")
  near   - a close value is fine (a 7 W red bulb is acceptable)
  prefer - nice to have; a different value is a minor loss
Specs are ordered must > near > prefer, then by how much the spec decides fit for that product.

key + also_called (the "one name for every spec" idea): key is the canonical spec name for the
category; also_called lists the other names marketplaces use for the same spec, most common first.
"""
from __future__ import annotations

import json
import re
from typing import Any

INSTRUCTION = (
    "You are SpecSense. Read the buyer's product search query and return only JSON with: "
    "product, category, and specs ranked by what the buyer will not compromise on "
    "(match: must > near > prefer). Give each spec its canonical name as key, other names in "
    "also_called, and a normalised value. Add qty or city only if the query states them."
)

TIERS = ("must", "near", "prefer")
TIER_ORDER = {t: i for i, t in enumerate(TIERS)}


def build_prompt(query: str) -> str:
    return f"{INSTRUCTION}\nQuery: {query}"


def dumps(obj: dict) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(", ", ": "))


_FENCE = re.compile(r"^```(?:json)?\s*|\s*```$", re.I)


def parse_output(text: str) -> dict | None:
    """Parse a model completion into a dict; tolerate code fences and leading prose."""
    if text is None:
        return None
    t = _FENCE.sub("", str(text).strip()).strip()
    if not t.startswith("{"):
        i = t.find("{")
        if i < 0:
            return None
        t = t[i:]
    # cut trailing text after the last closing brace
    j = t.rfind("}")
    if j < 0:
        return None
    t = t[: j + 1]
    try:
        obj = json.loads(t)
    except json.JSONDecodeError:
        return None
    return obj if isinstance(obj, dict) else None


def norm_text(s: Any) -> str:
    s = str(s or "").lower()
    s = s.replace("colour", "color")
    s = re.sub(r"[^a-z0-9.ऀ-ॿ]+", " ", s)
    s = re.sub(r"(\d)\s+(?=[a-z])", r"\1", s)  # "6 w" -> "6w"
    return re.sub(r"\s+", " ", s).strip()


def norm_key(s: Any) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(s or "").lower().replace("colour", "color")).strip()


def validate(obj: dict | None, query: str | None = None, strict_grounding: bool = False) -> list[str]:
    """Return a list of problems (empty list = valid contract)."""
    errs: list[str] = []
    if not isinstance(obj, dict):
        return ["not a JSON object"]
    if not isinstance(obj.get("product"), str) or not obj["product"].strip():
        errs.append("product missing")
    if not isinstance(obj.get("category"), str) or not obj["category"].strip():
        errs.append("category missing")
    specs = obj.get("specs")
    if not isinstance(specs, list):
        return errs + ["specs not a list"]
    last_tier = -1
    for i, s in enumerate(specs, 1):
        if not isinstance(s, dict):
            errs.append(f"spec {i} not an object")
            continue
        for f in ("key", "value", "match"):
            if not isinstance(s.get(f), str) or not s[f].strip():
                errs.append(f"spec {i} {f} missing")
        if s.get("rank") != i:
            errs.append(f"spec {i} rank {s.get('rank')} out of order")
        m = s.get("match")
        if m not in TIER_ORDER:
            errs.append(f"spec {i} match '{m}' invalid")
        else:
            if TIER_ORDER[m] < last_tier:
                errs.append(f"spec {i} tier order broken")
            last_tier = max(last_tier, TIER_ORDER[m])
        if "also_called" in s and not isinstance(s["also_called"], list):
            errs.append(f"spec {i} also_called not a list")
        if strict_grounding and query and isinstance(s.get("value"), str):
            if not grounded(s["value"], query):
                errs.append(f"spec {i} value '{s['value']}' not grounded in query")
    return errs


_NUM = re.compile(r"\d+(?:\.\d+)?")


def grounded(value: str, query: str) -> bool:
    """A value is grounded if its numbers appear in the query, or (no numbers) a word of it does."""
    q = norm_text(query)
    nums = _NUM.findall(value)
    if nums:
        qnums = set(_NUM.findall(q))
        return all(n in qnums or n.rstrip("0").rstrip(".") in qnums for n in nums)
    words = [w for w in norm_text(value).split() if len(w) > 2]
    return not words or any(w[:4] in q for w in words)


def repair(obj: dict) -> dict:
    """Make a near-valid object valid: renumber ranks, sort by tier (stable), coerce types."""
    specs = [s for s in obj.get("specs") or [] if isinstance(s, dict) and s.get("key") and s.get("value")]
    for s in specs:
        s["match"] = s.get("match") if s.get("match") in TIER_ORDER else "near"
        s["value"] = str(s["value"])
        s["key"] = str(s["key"]).strip().lower().replace("_", " ")
        ac = s.get("also_called")
        s["also_called"] = [str(a).strip().lower().replace("_", " ") for a in ac][:4] if isinstance(ac, list) else []
    specs.sort(key=lambda s: TIER_ORDER[s["match"]])
    out = {"product": str(obj.get("product", "")).strip().lower(), "category": str(obj.get("category", "")).strip()}
    out["specs"] = [
        {"rank": i, "key": s["key"], "value": s["value"], "match": s["match"], "also_called": s["also_called"]}
        for i, s in enumerate(specs, 1)
    ]
    for opt in ("qty", "city"):
        if obj.get(opt):
            out[opt] = str(obj[opt])
    return out


# ---- format v2 ("compact"): the model names each spec once; also_called comes from a data-built registry ----
INSTRUCTION_V2 = (
    "You are SpecSense. Read the buyer's product search query and return only JSON with: "
    "product, category, and specs in order of what the buyer will not compromise on "
    "(match: must > near > prefer). Each spec is {key, value, match}: key is the one canonical name "
    "sellers use for that attribute, value is normalised. Add qty or city only if the query states them."
)


def build_prompt_v2(query: str) -> str:
    return f"{INSTRUCTION_V2}\nQuery: {query}"


def top_cat(label: dict) -> str:
    return str(label.get("category", "")).split(">")[0].strip().lower()


def compact_label(lab: dict) -> dict:
    """Format v1 label -> format v2 (drop rank and also_called; order carries the rank)."""
    out = {"product": lab["product"], "category": lab.get("category", ""),
           "specs": [{"key": s["key"], "value": s["value"], "match": s["match"]} for s in lab.get("specs", [])]}
    for k in ("qty", "city"):
        if lab.get(k):
            out[k] = lab[k]
    return out


def expand_label(lab: dict, registry: dict) -> dict:
    """Format v2 prediction -> format v1: rank from order, also_called from the registry (per product, then per top
    category, then global)."""
    tc = top_cat(lab)
    pr = " ".join(str(lab.get("product", "")).lower().split()).rstrip("s")
    by_prod = registry.get("by_product", {}).get(pr, {})
    specs = []
    for i, s in enumerate([s for s in lab.get("specs") or [] if isinstance(s, dict)], 1):
        k = norm_key(s.get("key", ""))
        names = (by_prod.get(k) or registry.get("by_category", {}).get(tc, {}).get(k)
                 or registry.get("global", {}).get(k, []))
        specs.append({"rank": i, "key": s.get("key", ""), "value": s.get("value", ""), "match": s.get("match", ""),
                      "also_called": list(names)})
    return dict(lab, specs=specs)
