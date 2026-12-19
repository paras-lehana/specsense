"""Explain one SpecSense answer: which query words became which spec, the specs ranked with their other names and
confidences, and how invented products would rank for this buyer.

explain(query, obj, conf) -> a plain dict (JSON-safe); to_html(expl) -> a self-contained HTML card (inline CSS
class names prefixed ss-). The explorer (space/) stores the card per query; the "try it" notebook renders the same
card for any query. Nothing here calls the model: obj is the model's answer (expanded format, with also_called) and
conf comes from specsense.confidence (token probabilities measured on the model; optional).

The products are invented on the fly from the answer itself (one exact match, then one product per spec with only
that spec changed) and ranked by the tiers: a must miss costs most, a near miss costs by how far the value is, a
prefer miss costs little. With confidence, each miss costs the expected penalty over P(must), P(near), P(prefer).
"""
from __future__ import annotations

import html
import re

NUMW = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8",
        "nine": "9", "ten": "10", "single": "1", "double": "2", "dual": "2", "triple": "3", "teen": "3", "ek": "1",
        "do": "2", "char": "4", "paanch": "5", "एक": "1", "दो": "2", "तीन": "3", "चार": "4", "पांच": "5", "पाँच": "5",
        "सिंगल": "1", "थ्री": "3"}
HINDI = {"laal": "red", "lal": "red", "neela": "blue", "nila": "blue", "kala": "black", "kaala": "black",
         "safed": "white", "hara": "green", "peela": "yellow", "peetal": "brass", "pital": "brass", "tamba": "copper",
         "loha": "iron", "lohe": "iron", "sooti": "cotton", "resham": "silk", "lakdi": "wood", "chandi": "silver",
         "लाल": "red", "नीला": "blue", "नीले": "blue", "काला": "black", "काले": "black", "सफेद": "white",
         "सफ़ेद": "white", "हरा": "green", "हरे": "green", "पीला": "yellow", "पीतल": "brass", "तांबा": "copper",
         "स्टील": "steel", "कॉटन": "cotton", "सूती": "cotton", "रेशम": "silk", "प्लास्टिक": "plastic",
         "मोटर": "motor", "पंप": "pump", "फेज": "phase", "फ़ेज़": "phase", "सिंगल": "single", "थ्री": "three",
         "वाट": "w", "एचपी": "hp", "किलो": "kg", "लीटर": "litre", "जीबी": "gb", "इंच": "inch", "मिमी": "mm",
         "जीएसएम": "gsm", "वोल्ट": "v", "ब्लैक": "black", "व्हाइट": "white", "रेड": "red", "ब्लू": "blue"}
UNITS = {"w", "watt", "watts", "kw", "hp", "v", "volt", "volts", "a", "amp", "amps", "mm", "cm", "m", "mtr", "meter",
         "metre", "inch", "inches", "in", "ft", "feet", "kg", "kgs", "g", "gm", "gms", "gram", "grams", "gb", "tb", "mb",
         "mah", "l", "ltr", "litre", "liter", "litres", "ml", "ton", "tons", "tonne", "rpm", "gsm", "kva", "bar", "psi",
         "mp", "hz", "ah", "pcs", "pc", "nos", "oz", "micron", "k", "lumens", "lm", "sqmm", "sq", "mtrs", "pieces",
         "piece", "units", "unit", "bags", "bag", "boxes", "box", "packets", "packet", "rolls", "sets", "pairs",
         "dozen", "quintal", "litres", "meters", "metres", "kilo", "ul", "µl", "cc", "sqft", "mil", "mils", "c", "°c",
         "degc", "deg", "degree", "degrees", "celsius", "f", "°f", "nb", "mpa", "kpa", "kgf", "kn", "nm", "lpm", "lph",
         "cfm", "tph", "btu", "va", "mbps", "ghz", "mhz", "dpi", "ppm", "kwh", "mw", "ma", "kv", "mtr.", "yards", "yard"}
STOP = {"for", "with", "in", "of", "the", "and", "a", "an", "to", "price", "need", "needed", "required", "require",
        "buy", "wala", "wali", "wale", "chahiye", "chahie", "chaiye", "ka", "ki", "ke", "se", "me", "mein", "hai",
        "best", "good", "cheap", "sasta", "achha", "online", "near", "supplier", "suppliers", "manufacturer",
        "dealer", "dealers", "wholesale", "rate", "cost", "low", "please", "looking", "want", "i", "we", "our",
        "my", "is", "on", "at", "by", "or", "from", "को", "का", "की", "के", "में", "चाहिए", "वाला", "वाली", "है",
        "लिए", "और", "से", "दाम", "कीमत"}
TIERS = ("must", "near", "prefer")
TIER_WORD = {"must": "must match", "near": "close is fine", "prefer": "nice to have"}
W = {"must": 60.0, "near": 30.0, "prefer": 6.0}  # penalty for a full miss in each tier

COLOURS = ["Red", "Green", "Blue", "Black", "White", "Yellow"]
SWAPS = {"phase": ["Single Phase", "Three Phase"], "material": ["SS 304", "SS 202", "MS", "Brass", "Plastic"],
         "fabric": ["Cotton", "Polyester", "Rayon"], "finish": ["Matte", "Glossy"], "type": None}


SYN = {"ladies": "women", "lady": "women", "womens": "women", "female": "women", "gents": "men", "mens": "men",
       "male": "men", "kids": "kids", "children": "kids", "child": "kids", "aluminum": "aluminium", "colour": "color",
       "हल्का": "light", "हल्की": "light", "नरम": "soft", "पुरुष": "men", "पुरुषों": "men", "महिला": "women",
       "महिलाओं": "women", "बच्चों": "kids", "किड्स": "kids", "लेडीज": "women", "जेंट्स": "men", "धान": "rice",
       "चावल": "rice", "गेहूं": "wheat", "थोक": "bulk", "नया": "new", "नई": "new", "पुराना": "used", "बड़ा": "large",
       "छोटा": "small", "मजबूत": "strong", "वाटरप्रूफ": "waterproof", "ऑटोमैटिक": "automatic"}
_DV = {"अ": "a", "आ": "a", "इ": "i", "ई": "i", "उ": "u", "ऊ": "u", "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au", "ऑ": "o",
       "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "च": "ch", "छ": "chh", "ज": "j", "झ": "jh", "ट": "t", "ठ": "th",
       "ड": "d", "ढ": "dh", "ण": "n", "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n", "प": "p", "फ": "f", "ब": "b",
       "भ": "bh", "म": "m", "य": "y", "र": "r", "ल": "l", "व": "v", "श": "sh", "ष": "sh", "स": "s", "ह": "h",
       "ा": "a", "ि": "i", "ी": "i", "ु": "u", "ू": "u", "े": "e", "ै": "ai", "ो": "o", "ौ": "au", "ॉ": "o", "ं": "n",
       "ँ": "n", "ः": "h", "़": "", "्": "", "ृ": "ri", "क़": "k", "ज़": "z", "फ़": "f", "ड़": "d"}


def _translit(w: str) -> str:
    return "".join(_DV.get(ch, "") for ch in w)


def _skel(w: str) -> str:
    """Consonant skeleton for loose matching across spellings and scripts: plain ~ प्लेन, bluetooth ~ ब्लूटूथ."""
    w = _translit(w) if re.search(r"[\u0900-\u097F]", w) else w
    w = w.replace("ph", "f").replace("c", "k").replace("q", "k").replace("w", "v").replace("z", "j")
    w = re.sub(r"([a-z])h", r"\1", w)
    return re.sub(r"(.)\1+", r"\1", re.sub(r"[aeiouy]", "", w))


def _atoms(text: str) -> tuple[set, set]:
    t = str(text).lower()
    nums = set(re.findall(r"\d+(?:\.\d+)?", t))
    words = set(re.findall(r"[a-z]+|[\u0900-\u097F]+", t))
    words |= {j for j in (re.sub(r"[^a-z0-9]", "", w) for w in t.split() if re.search(r"[a-z][^a-z0-9\s]+[a-z0-9]", w))
              if len(j) >= 2 and re.search(r"[a-z]", j)}  # l&t ~ L&T, a.o.smith ~ AO Smith
    nums |= {NUMW[w] for w in words if w in NUMW}
    words = {SYN.get(HINDI.get(w, w), HINDI.get(w, w)) for w in words}
    return nums, words


def _similar(a: str, b: str) -> bool:
    if a == b:
        return True
    n = min(len(a), len(b))
    if n >= 3:
        k = 0
        while k < n and a[k] == b[k]:
            k += 1
        if k >= 3 and k >= n - 2:  # aluminum ~ aluminium, mixi ~ mixer, 3 letters at least
            return True
    sa, sb = _skel(a), _skel(b)
    return len(sa) >= 3 and len(sb) >= 3 and (sa == sb or (min(len(sa), len(sb)) >= 4 and (sa.startswith(sb) or sb.startswith(sa))))


def _word_hit(tw: set, vw: set, units_ok: bool = False) -> bool:
    for a in tw:
        if len(a) < 2 or a in STOP or (a in UNITS and not units_ok):
            continue
        for b in vw:
            if _similar(a, b):
                return True
    return False


def align(query: str, obj: dict) -> list[dict]:
    """Query words in order, each with the part of the answer it became: spec i, product, qty, city or other."""
    toks = [(m.group(), m.start()) for m in re.finditer(r"\S+", query)]
    specs = obj.get("specs") or []
    targets = [("spec", i, _atoms(s.get("value", ""))) for i, s in enumerate(specs)]
    keyw = [(i, _atoms(s.get("key", ""))[1]) for i, s in enumerate(specs)]
    pw = _atoms(obj.get("product", ""))[1]
    prod = ("product", None, _atoms(obj.get("product", "")))
    extra = [(k, None, _atoms(obj.get(k, ""))) for k in ("qty", "city") if obj.get(k)]
    out = []
    for text, _ in toks:
        tn, tw = _atoms(text)
        best, bscore = ("other", None), 0
        for kind, i, (vn, vw) in targets + [prod] + extra:
            sc = 0
            if tn & vn:
                sc = 3 if kind in ("spec", "qty") else 2
            elif _word_hit(tw, vw, units_ok=kind == "product"):
                sc = 2 if kind != "spec" else 2.5 if not _word_hit(tw, pw, True) else 1.5
            elif kind == "product" and any(len(a) >= 4 and a not in STOP and (a in b or b in a)
                                           for a in tw for b in vw if len(b) >= 4):
                sc = 2  # a compound product name: "phone" -> smartphone, "tyre" -> car tyre
            if sc > bscore:
                best, bscore = (kind, i), sc
        if not bscore:  # a key word ("size", "colour") belongs to its spec
            for i, kw in keyw:
                if _word_hit(tw, kw):
                    best, bscore = ("spec", i), 1
                    break
        out.append({"t": text, "kind": best[0], "i": best[1]})
    for j, o in enumerate(out):  # a bare unit ("6 w", "5 hp", "1.5 sq mm") goes with the number before it
        w = o["t"].lower().strip(".,")
        if o["kind"] == "other" and j and (w in UNITS or HINDI.get(w, "") in UNITS) and out[j - 1]["kind"] != "other":
            prev = out[j - 1]["t"].lower().strip(".,")
            if re.search(r"\d", prev) or prev in UNITS:
                o["kind"], o["i"] = out[j - 1]["kind"], out[j - 1]["i"]
    for j in range(1, len(out) - 1):  # "-40 to 100", "10 x 20", "8 by 10": a joiner between two parts of one spec
        o, a, b = out[j], out[j - 1], out[j + 1]
        if o["kind"] == "other" and o["t"].lower() in {"to", "x", "by", "-", "se", "/", "and", "&"} \
                and a["kind"] == b["kind"] == "spec" and a["i"] == b["i"]:
            o["kind"], o["i"] = a["kind"], a["i"]
    return out


_NUM = re.compile(r"(\d+)\s*[- ]\s*(\d+)/(\d+)|(\d+)/(\d+)|\d+(?:\.\d+)?")
FRACTIONS = ["1/8", "1/4", "3/8", "1/2", "3/4", "1", "1-1/4", "1-1/2", "2"]


def _first_num(v: str):
    """The first number in a value, fractions included: 1/4 -> 0.25, 1-1/2 -> 1.5."""
    m = _NUM.search(str(v))
    if not m:
        return None, None
    if m.group(1):
        return int(m.group(1)) + int(m.group(2)) / max(1, int(m.group(3))), m
    if m.group(4):
        return int(m.group(4)) / max(1, int(m.group(5))), m
    return float(m.group()), m


def _fmt(x: float) -> str:
    return str(int(x)) if abs(x - round(x)) < 1e-9 else f"{x:.1f}"


def alt_value(key: str, value: str) -> str | None:
    """A plausible different value for this spec, used to invent a competing product."""
    k, v = key.lower(), str(value)
    x, m = _first_num(v)
    if m is not None and "/" in m.group() and not re.search(r"model|part|series|code", k):
        f = m.group().replace(" ", "-")
        nxt = FRACTIONS[FRACTIONS.index(f) + 1] if f in FRACTIONS[:-1] else "1"
        return v[:m.start()] + nxt + v[m.end():]
    if x is not None and not re.search(r"model|part|series|grade|standard|code|year", k):
        if re.search(r"gb|tb", v, re.I):
            y = x * 2
        elif x >= 2:
            y = round(x * 1.5)
        else:
            y = x * 2
        return v[:m.start()] + _fmt(y) + v[m.end():]
    if "colour" in k or "color" in k:
        return next(c for c in COLOURS if c.lower() != v.lower())
    for name, pool in SWAPS.items():
        if name in k and pool:
            return next((p for p in pool if p.lower() != v.lower()), None)
    if "brand" in k or "make" in k:
        return "another brand"
    return f"other {k}"


def _dist(a: str, b: str) -> float:
    """0 = same value, 1 = completely different; numbers by relative distance."""
    xa, _ = _first_num(a)
    xb, _ = _first_num(b)
    if xa is not None and xb is not None and max(xa, xb) > 0:
        return min(1.0, abs(xa - xb) / max(xa, xb) * 2)
    return 0.0 if str(a).lower() == str(b).lower() else 1.0


def _tiers(s: dict, c: dict | None) -> dict:
    if c and c.get("p_match"):
        return {t: float(c["p_match"].get(t, 0.0)) for t in TIERS}
    return {t: float(t == s.get("match")) for t in TIERS}


def products(obj: dict, conf: dict | None = None) -> list[dict]:
    """Invented candidates (one exact, one per changed spec), ranked by the tier-weighted match score."""
    specs = obj.get("specs") or []
    if not specs:
        return []
    cs = (conf or {}).get("specs") or []
    cands = [{"label": "exact match", "vals": {i: s["value"] for i, s in enumerate(specs)}, "changed": None}]
    for i, s in enumerate(specs):
        alt = alt_value(s.get("key", ""), s.get("value", ""))
        if alt and alt.lower() != str(s.get("value", "")).lower():
            vals = {j: t["value"] for j, t in enumerate(specs)}
            vals[i] = alt
            cands.append({"label": f"{s['key']} changed", "vals": vals, "changed": i})
    for c in cands:
        pen, checks = 0.0, []
        for i, s in enumerate(specs):
            d = _dist(s["value"], c["vals"][i])
            p = _tiers(s, cs[i] if i < len(cs) else None)
            cost = sum(p[t] * W[t] * (d if t == "near" else (1.0 if d > 0 else 0.0)) for t in TIERS)
            pen += cost
            checks.append({"key": s["key"], "want": s["value"], "has": c["vals"][i], "ok": d == 0, "cost": round(cost, 1)})
        c["score"] = round(max(0.0, 100.0 - pen), 1)
        c["checks"] = checks
        brand = next((c["vals"][i] for i, s in enumerate(specs) if s["key"] == "brand"), "")
        rest = [c["vals"][i] for i, s in enumerate(specs) if s["key"] != "brand"]
        c["title"] = " ".join(x for x in [brand if brand != "another brand" else "Other-brand",
                                          obj.get("product", "")] if x) + (" · " + " · ".join(rest) if rest else "")
        c["vals"] = {str(k): v for k, v in c["vals"].items()}
    return sorted(cands, key=lambda c: -c["score"])


def explain(query: str, obj: dict, conf: dict | None = None) -> dict:
    specs = obj.get("specs") or []
    cs = (conf or {}).get("specs") or []
    rows = []
    for i, s in enumerate(specs):
        c = cs[i] if i < len(cs) and cs[i].get("key") == s.get("key") else {}
        names = c.get("names") or [[s["key"], None]] + [[n, None] for n in (s.get("also_called") or [])]
        if c.get("names"):  # keep the registry's other names even when they were not scored
            seen = {n for n, _ in names}
            names += [[n, None] for n in (s.get("also_called") or []) if n not in seen]
        rows.append({"rank": s.get("rank", i + 1), "key": s["key"], "value": s["value"], "match": s.get("match"),
                     "names": names[:5], "p_value": c.get("p_value"), "p_match": c.get("p_match"),
                     "p_rank": c.get("p_rank"), "rank_dist": c.get("rank_dist")})
    return {"query": query, "product": obj.get("product"), "category": obj.get("category"), "qty": obj.get("qty"),
            "city": obj.get("city"), "p_product": (conf or {}).get("p_product"), "words": align(query, obj),
            "specs": rows, "products": products(obj, conf)}


# ---------------------------------------------------------------- HTML card (no JavaScript, works in notebooks)

CSS = """
.ss-card{--ss-ink:#191919;--ss-ink2:#5c5c5c;--ss-line:#e3e6ea;--ss-must:#b42324;--ss-mustbg:#fdeeee;--ss-near:#8a5a00;
 --ss-nearbg:#fff4dc;--ss-prefer:#1b64be;--ss-preferbg:#eaf2fc;--ss-bar:#257de0;
 --ss-c0:#257de0;--ss-c1:#f47230;--ss-c2:#00b894;--ss-c3:#f2a600;--ss-c4:#ee7fac;--ss-c5:#008a17;--ss-c6:#6a4ce2;--ss-c7:#ec4647;
 font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--ss-ink);background:#fff;
 border:1px solid var(--ss-line);border-radius:12px;padding:14px 16px;max-width:1040px}
.ss-card h4{margin:14px 0 6px;font-size:12px;text-transform:uppercase;letter-spacing:.05em;color:var(--ss-ink2)}
.ss-sent{font:17px/2.1 ui-monospace,Consolas,monospace;word-break:break-word}
.ss-w{padding:2px 4px;border-radius:5px;border-bottom:3px solid transparent}
.ss-w sup{font:600 10px system-ui,sans-serif;margin-left:2px;color:var(--ss-ink2)}
.ss-other{color:#8a8f98}
.ss-product{background:#eef0f3;border-bottom-color:#5c6470}
.ss-qty,.ss-city{background:#f1f1f1;border-bottom-style:dashed;border-bottom-color:#8a8f98}
.ss-map{display:grid;grid-template-columns:minmax(90px,max-content) 22px minmax(0,1fr);gap:4px 8px;align-items:center;margin-top:4px}
.ss-arrow{color:var(--ss-ink2);text-align:center}
.ss-lbl{font-size:14px}.ss-lbl b{font-weight:600}
.ss-chip{display:inline-block;font-size:11px;font-weight:700;padding:1px 7px;border-radius:999px;margin-left:6px;text-transform:uppercase;letter-spacing:.03em}
.ss-must{color:var(--ss-must);background:var(--ss-mustbg)}.ss-near{color:var(--ss-near);background:var(--ss-nearbg)}
.ss-prefer{color:var(--ss-prefer);background:var(--ss-preferbg)}
.ss-tw{overflow-x:auto}
.ss-t{border-collapse:collapse;width:100%;font-size:14px}
.ss-t th{text-align:left;font-size:12px;color:var(--ss-ink2);font-weight:600;border-bottom:1px solid var(--ss-line);padding:6px 8px}
.ss-t td{border-bottom:1px solid var(--ss-line);padding:7px 8px;vertical-align:top}
.ss-n{display:inline-block;margin:0 6px 2px 0;font-size:13px}.ss-n i{color:var(--ss-ink2);font-style:normal}
.ss-bar{display:inline-block;height:8px;border-radius:4px;background:var(--ss-bar);vertical-align:middle;margin-right:6px}
.ss-bt{display:inline-block;width:80px;height:8px;border-radius:4px;background:#e9edf2;vertical-align:middle;margin-right:6px;overflow:hidden}
.ss-bt>span{display:block;height:8px;border-radius:4px 0 0 4px;background:var(--ss-bar)}
.ss-pct{font-variant-numeric:tabular-nums;color:var(--ss-ink2);font-size:13px}
.ss-top{display:grid;grid-template-columns:minmax(110px,max-content) minmax(0,1fr) 48px;gap:6px 10px;align-items:center;font-size:14px;max-width:560px}
.ss-top .ss-bt{width:100%}
.ss-hero{font-size:28px;font-weight:700;font-variant-numeric:tabular-nums;margin-right:8px}
.ss-prods{display:grid;gap:8px}
.ss-p{border:1px solid var(--ss-line);border-radius:10px;padding:8px 10px;display:grid;grid-template-columns:34px minmax(0,1fr) 64px;gap:8px;align-items:center}
.ss-p.ss-best{border-color:#008a17;box-shadow:0 0 0 1px #008a17 inset}
.ss-rk{font-weight:700;font-size:18px;color:var(--ss-ink2);text-align:center}
.ss-pt{font-weight:600;font-size:14px}.ss-ck{font-size:12.5px;color:var(--ss-ink2)}
.ss-ok{color:#0f6b1e}.ss-no{color:#a3261b;font-weight:600}
.ss-sc{text-align:right;font-weight:700;font-variant-numeric:tabular-nums}.ss-sc small{display:block;font-weight:400;font-size:11px;color:var(--ss-ink2)}
.ss-note{font-size:12.5px;color:var(--ss-ink2);margin:6px 0 0}
.ss-stk{display:flex;gap:2px;width:150px;height:8px;margin:5px 0 3px}.ss-stk>span{display:block;height:8px;border-radius:2px;min-width:0}
.ss-mustb{background:#b42324}.ss-nearb{background:#d08a00}.ss-preferb{background:#1b64be}
@media (max-width:560px){.ss-map{grid-template-columns:minmax(70px,max-content) 16px minmax(0,1fr)}.ss-sent{font-size:15px}
.ss-t,.ss-t tbody{display:block}.ss-t thead{display:none}
.ss-t tr{display:grid;grid-template-columns:26px minmax(0,1fr);column-gap:8px;padding:8px 0;border-bottom:1px solid var(--ss-line)}
.ss-t td{display:block;border:0;padding:2px 0}.ss-t td:first-child{grid-row:1 / span 4}
.ss-t td:nth-child(3)::before,.ss-t td:nth-child(4)::before,.ss-t td:nth-child(5)::before{color:var(--ss-ink2);font-size:12px;margin-right:6px}
.ss-t td:nth-child(3)::before{content:"Value"}.ss-t td:nth-child(4)::before{content:"Tier"}.ss-t td:nth-child(5)::before{content:"Rank sure"}}
"""


def _e(x) -> str:
    return html.escape("" if x is None else str(x))


def _pct(p) -> str:
    return "–" if p is None else f"{100 * p:.0f}%" if p >= 0.01 or p == 0 else "<1%"


def _bar(p, w: int = 80) -> str:
    v = 0 if p is None else max(0.0, min(1.0, p))
    sty = f' style="width:{w}px"' if w else ""
    return f'<span class="ss-bt"{sty}><span style="width:{100 * v:.1f}%"></span></span>'


def _col(i) -> str:
    return f"var(--ss-c{i % 8})"


def to_html(x: dict, css: bool = True) -> str:
    specs = x["specs"]
    h = [f"<style>{CSS}</style>" if css else "", '<div class="ss-card">']
    # 1. the query, each word coloured by what it became
    h.append("<h4>Query, word by word</h4><div class=\"ss-sent\">")
    for w in x["words"]:
        if w["kind"] == "spec":
            i = w["i"]
            h.append(f'<span class="ss-w" style="background:color-mix(in srgb,{_col(i)} 16%,#fff);'
                     f'border-bottom-color:{_col(i)}">{_e(w["t"])}<sup>{i + 1}</sup></span> ')
        else:
            h.append(f'<span class="ss-w ss-{w["kind"]}">{_e(w["t"])}</span> ')
    h.append('</div><p class="ss-note">Coloured words became a spec (the small number is its spec); grey boxes are '
             "the product, quantity or city; plain grey words are not specs.</p>")
    # 2. words -> what they were read as
    groups, seen = [], set()
    for w in x["words"]:
        k = (w["kind"], w["i"])
        if w["kind"] == "other":
            continue
        if groups and groups[-1][0] == k:
            groups[-1][1].append(w["t"])
        else:
            groups.append((k, [w["t"]]))
    h.append('<div class="ss-map">')
    for (kind, i), ws in groups:
        if kind == "spec":
            s = specs[i]
            seen.add(i)
            lbl = (f'<b>{_e(s["key"])}</b> = {_e(s["value"])}<span class="ss-chip ss-{_e(s["match"])}">'
                   f'{_e(s["match"])}</span> <span class="ss-pct">#{s["rank"]}</span>')
            sty = f'background:color-mix(in srgb,{_col(i)} 16%,#fff);border-bottom-color:{_col(i)}'
            cls = "ss-w"
        else:
            val = x.get(kind) if kind != "product" else f'{x.get("product")} · {x.get("category")}'
            lbl, sty, cls = f"<b>{_e(kind)}</b>: {_e(val)}", "", f"ss-w ss-{kind}"
        h.append(f'<span><span class="{cls}" style="{sty}">{_e(" ".join(ws))}</span></span>'
                 f'<span class="ss-arrow">&rarr;</span><span class="ss-lbl">{lbl}</span>')
    if x.get("product") and not any(k[0] == "product" for k, _ in groups):
        h.append(f'<span class="ss-other">(not typed: inferred)</span><span class="ss-arrow">&rarr;</span>'
                 f'<span class="ss-lbl"><b>product</b>: {_e(x.get("product"))} · {_e(x.get("category"))}</span>')
    for i, s in enumerate(specs):
        if i not in seen:
            h.append(f'<span class="ss-other">(no single word)</span><span class="ss-arrow">&rarr;</span>'
                     f'<span class="ss-lbl"><b>{_e(s["key"])}</b> = {_e(s["value"])}<span class="ss-chip ss-{_e(s["match"])}">'
                     f'{_e(s["match"])}</span> <span class="ss-pct">#{s["rank"]}</span></span>')
    h.append("</div>")
    has_conf = any(s.get("p_match") for s in specs)
    # 3. the top spec, with the model's own probability
    top = specs[0] if specs else None
    if top and top.get("rank_dist"):
        h.append("<h4>Which spec will the buyer not compromise on first?</h4>")
        h.append(f'<div><span class="ss-hero">{_pct(top["p_rank"])}</span>'
                 f'<span class="ss-lbl">sure it is <b>{_e(top["key"])}</b> ({_e(top["value"])}); '
                 f'{_pct((top.get("p_match") or {}).get(top["match"]))} sure it is '
                 f'<b>{_e(top["match"])}</b> ({TIER_WORD.get(top["match"], "")})</span></div>')
        h.append('<div class="ss-top" style="margin-top:6px">')
        for name, p in top["rank_dist"]:
            h.append(f'<span>{_e(name)}</span>{_bar(p, 0)}<span class="ss-pct">{_pct(p)}</span>')
        h.append("</div>")
    # 4. the detection table
    if specs:
        h.append("<h4>Specs, most important first</h4><div class=\"ss-tw\"><table class=\"ss-t\"><thead><tr>"
                 "<th>#</th><th>Spec name (other names sellers use)</th><th>Value</th><th>Tier</th>"
                 + ("<th>Rank sure</th>" if has_conf else "") + "</tr></thead><tbody>")
        for i, s in enumerate(specs):
            names = "".join(f'<span class="ss-n">{"<b>" if j == 0 else ""}{_e(n)}{"</b>" if j == 0 else ""}'
                             + (f' <i>{_pct(p)}</i>' if p is not None else "") + "</span>"
                             for j, (n, p) in enumerate(s["names"]))
            pv = f' <span class="ss-pct">{_pct(s["p_value"])}</span>' if s.get("p_value") is not None else ""
            pm = s.get("p_match") or {}
            tier = f'<span class="ss-chip ss-{_e(s["match"])}" style="margin-left:0">{_e(s["match"])}</span>'
            if pm:
                tier += f' <b class="ss-pct">{_pct(pm.get(s["match"]))}</b><span class="ss-stk">' + "".join(
                    f'<span class="ss-{t}b" style="width:{100 * pm.get(t, 0):.1f}%"></span>' for t in TIERS) + "</span>"
                tier += '<span class="ss-pct">' + " · ".join(f"{t} {_pct(pm.get(t, 0))}" for t in TIERS) + "</span>"
            rk = f'<td>{_bar(s.get("p_rank"), 60)}<span class="ss-pct">{_pct(s.get("p_rank"))}</span></td>' if has_conf else ""
            h.append(f'<tr><td><span class="ss-w" style="border-bottom-color:{_col(i)}">{s["rank"]}</span></td>'
                     f"<td>{names}</td><td>{_e(s['value'])}{pv}</td><td>{tier}</td>{rk}</tr>")
        h.append("</tbody></table></div>")
        if has_conf:
            h.append('<p class="ss-note">Percentages are the model\'s own token probabilities (teacher forcing on '
                     "its answer), not numbers it wrote. Names: P(the model writes that name for this spec). Tier: "
                     "P(must / near / prefer). Rank sure: P(this spec comes next, among the specs still to list). "
                     "Value %: P(the exact value string).</p>")
    # 5. invented products, ranked for this buyer
    ps = x.get("products") or []
    if len(ps) > 1:
        h.append("<h4>How products would rank for this buyer (invented on the fly)</h4><div class=\"ss-prods\">")
        for r, p in enumerate(ps, 1):
            miss = [c for c in p["checks"] if not c["ok"]]
            ck = " · ".join(f'<span class="ss-no">&#10007; {_e(c["key"])} {_e(c["has"])} (wanted {_e(c["want"])}, '
                            f'&minus;{c["cost"]:g})</span>' for c in miss)
            ok = len(p["checks"]) - len(miss)
            ck += (" · " if miss and ok else "") + (f'<span class="ss-ok">&#10003; {"all " if not miss else ""}{ok} '
                                             f'{"other " if miss else ""}spec{"s" if ok != 1 else ""} match</span>' if ok else "")
            h.append(f'<div class="ss-p{" ss-best" if r == 1 else ""}"><span class="ss-rk">{r}</span>'
                     f'<div><div class="ss-pt">{_e(p["title"])}</div><div class="ss-ck">{ck}</div></div>'
                     f'<div class="ss-sc">{p["score"]:g}<small>match</small></div></div>')
        h.append("</div><p class=\"ss-note\">Score = 100 minus the cost of each changed spec: must 60, near up to 30 "
                 "(by how far the number moved), prefer 6"
                 + (", weighted by the tier probabilities above" if has_conf else "") + ".</p>")
    h.append("</div>")
    return "".join(h)
