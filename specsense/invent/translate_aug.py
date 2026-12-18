"""Label-preserving rewrites: Hindi/Hinglish translation, or long buyer messages (--mode long).

The generator under-delivers Hindi (asked for 15%, gave ~7% Hinglish and <1% Devanagari, even in a batch told
"EVERY row must be Hindi"). Rewriting already-labelled queries keeps the label: the product, every number, unit,
brand and model number stay the same, so the English spec values in the label are still right. Rows whose rewrite
drops a number or a model/brand token are rejected.

  python -m specsense.invent.translate_aug data/v2_D/train.jsonl runs/v2/hindi/aug.jsonl --n 500 [--workers 4]

--mode long: Invent ignores length instructions (a batch told "EVERY row is 12-35 words" had a median of 8 words,
like every other batch), so long queries come from rewriting labelled rows with 3+ specs into long enquiry
messages that add only filler (intent, politeness, context with no requirement). Same checks: numbers and codes
unchanged, no new city, at least 12 words.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from dotenv import load_dotenv

from specsense.schema import build_prompt

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

PROMPT = {
    "hi": "Rewrite this buyer's product search query the way a Hindi-speaking Indian buyer types it in DEVANAGARI "
          "script on a marketplace. Keep every number, unit, brand, model or part number exactly as written (they may "
          "stay in Latin script, e.g. 5hp, 9w, Havells, 6205). Use natural Hindi for the other words (colour, material, "
          "intent words such as चाहिए, वाला, का, के लिए, सस्ता). Do not add or drop any requirement. Reply with the "
          "query only.",
    "hinglish": "Rewrite this buyer's product search query the way an Indian buyer types Hinglish (Hindi in Latin "
                "script mixed with English) on a marketplace. Keep every number, unit, brand, model or part number "
                "exactly as written. Use everyday Hinglish words (chahiye, wala, ka, ke liye, sasta, rate kya hai, "
                "laal, safed, kala, peetal, lohe ka) where natural. Do not add or drop any requirement. Reply with "
                "the query only.",
    "deva": "Rewrite this buyer's product search query fully in DEVANAGARI script, the way Hindi phone keyboards "
            "write it: English product, material and technical words are transliterated, not translated (flour mill -> "
            "फ्लोर मिल, polyester -> पॉलिएस्टर, semi dull -> सेमी डल, stainless steel -> स्टेनलेस स्टील, submersible "
            "pump -> सबमर्सिबल पंप), brand names too (Crompton -> क्रॉम्पटन), and Hindi words where a Hindi buyer "
            "would use them (चाहिए, वाला, का, के लिए, रेट). Keep every number as digits and keep model or part codes "
            "(6205, 1LA7, HEM-7120) in Latin script. Units may be Devanagari (एचपी, वाट, लीटर, इंच, एमएम). Do not add "
            "or drop any requirement. Reply with the query only.",
    "long": "Rewrite this buyer's product search query as a longer message (14 to 35 words) a busy Indian business "
            "buyer would type. STYLE: {style}. Keep every requirement and every number, unit, brand, model or part "
            "number exactly as written; you may reorder them and spread them through the message. Add only words that "
            "carry no requirement, for example: {filler}. Never add a new quantity, city, colour, size, material, "
            "brand, grade or certification. Reply with the message only.",
}
LONG_STYLES = [
    "an enquiry sentence typed in a search box, lower case, little punctuation",
    "an RFQ line with requirements separated by commas or slashes",
    "a WhatsApp-style message with short fragments and abbreviations (pls, reqd, asap)",
    "a question to sellers that names the requirements one by one",
    "requirements first, the product name in the middle, the ask at the end",
    "a formal purchase-department note",
    "a long seller-style listing title in Title Case",
    "a run-on sentence with the requirements scattered and the product named late",
]
LONG_FILLER = ["need", "required", "reqd", "looking for", "pls share price", "best rate", "kindly quote", "urgent",
               "asap", "for our plant", "for our shop", "for regular use", "for resale", "dealers contact",
               "manufacturers only", "share catalogue", "with bill", "ready stock", "genuine sellers", "price per unit",
               "send quotation", "want to buy", "interested suppliers", "what is the rate", "available?",
               "please call back"]
_CITY = re.compile(r"\b(delhi|mumbai|pune|surat|chennai|kolkata|bangalore|bengaluru|hyderabad|ahmedabad|jaipur|"
                   r"ludhiana|rajkot|indore|lucknow|kanpur|nagpur|coimbatore|noida|gurgaon|gurugram|faridabad|"
                   r"vadodara|nashik|patna|bhopal|kochi|meerut|agra|india)\b", re.I)
_DEVA = re.compile(r"[ऀ-ॿ]")
_NUM = re.compile(r"\d+(?:\.\d+)?")
_CODE = re.compile(r"\b(?=[a-z0-9-]*\d)(?=[a-z0-9-]*[a-z])[a-z0-9-]{3,}\b", re.I)  # tokens like 6205, 1la7, hem-7120


def keeps_facts(orig: str, new: str, mode: str) -> bool:
    if not new or len(new) > (8 if mode == "long" else 3) * len(orig) + 60 or "\n" in new.strip():
        return False
    if sorted(_NUM.findall(orig)) != sorted(_NUM.findall(new)):
        return False
    codes = [c.lower() for c in _CODE.findall(orig) if not re.fullmatch(r"\d+(\.\d+)?[a-z]{1,4}", c.lower())]
    if any(c not in new.lower() for c in codes):
        return False
    if mode == "long":
        return (not _DEVA.search(new) and len(new.split()) >= 12
                and set(m.lower() for m in _CITY.findall(new)) <= set(m.lower() for m in _CITY.findall(orig)))
    if mode == "deva":  # mostly Devanagari: at most 2 Latin words besides code tokens
        latin = [w for w in re.findall(r"[A-Za-z][A-Za-z.-]*", new) if not _CODE.fullmatch(w)]
        return bool(_DEVA.search(new)) and len(latin) <= 2
    return bool(_DEVA.search(new)) if mode == "hi" else not _DEVA.search(new)


def _nspecs(r: dict) -> int:
    try:
        return len(json.loads(r["completion"]).get("specs", []))
    except (ValueError, KeyError):
        return 0


def main():
    from adaption import Adaption
    ap = argparse.ArgumentParser()
    ap.add_argument("train")
    ap.add_argument("out")
    ap.add_argument("--n", type=int, default=500)
    ap.add_argument("--hi-share", type=float, default=0.6)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--exclude", nargs="*", help="files whose ids must not be used (held-out tests)")
    ap.add_argument("--mode", default="", help="'long' = long enquiry rewrites (labelled rows with 3+ specs); "
                    "'deva' = fully Devanagari with transliterated English words")
    ap.add_argument("--avoid", nargs="*", help="earlier augmentation files: their source rows are not reused")
    a = ap.parse_args()
    rng = random.Random(23)
    rows = [json.loads(l) for l in open(a.train, encoding="utf-8") if l.strip()]
    ex = {json.loads(l)["id"] for f in (a.exclude or []) for l in open(f, encoding="utf-8") if l.strip()}
    ex |= {json.loads(l)["id"].rsplit("-", 1)[0] for f in (a.avoid or []) for l in open(f, encoding="utf-8") if l.strip()}
    if a.mode == "long":
        pool = [r for r in rows if r.get("source", "").split("-")[0] in ("invent", "real") and r.get("lang", "en") == "en"
                and r["id"] not in ex and len(r["query"].split()) <= 12 and _nspecs(r) >= 3]
    else:
        pool = [r for r in rows if r.get("source") == "invent" and r.get("lang", "en") == "en" and r["id"] not in ex
                and len(r["query"].split()) <= 14]
    by_ind = defaultdict(list)  # spread over industries
    for r in pool:
        by_ind[r.get("industry") or "other"].append(r)
    for v in by_ind.values():
        rng.shuffle(v)
    pick = []
    while len(pick) < a.n and any(by_ind.values()):
        for k in list(by_ind):
            if by_ind[k] and len(pick) < a.n:
                pick.append(by_ind[k].pop())
    c = Adaption()

    def one(r, mode):
        for attempt in range(6):
            try:
                ins = PROMPT[mode]
                if mode == "long":
                    rr = random.Random(r["id"])
                    ins = ins.format(style=rr.choice(LONG_STYLES), filler=", ".join(rr.sample(LONG_FILLER, 4)))
                resp = c.responses.create(model="gemma-4-31b-it", instructions=ins, input=r["query"],
                                          temperature=0.7, max_output_tokens=200)
                return r, mode, resp.output_text.strip().strip('"').strip()
            except Exception:
                time.sleep(10 * (attempt + 1))
        return r, mode, ""

    jobs = [(r, a.mode or ("hi" if rng.random() < a.hi_share else "hinglish")) for r in pick]
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    kept = rej = 0
    t0 = time.time()
    with ThreadPoolExecutor(a.workers) as pool_ex, open(a.out, "w", encoding="utf-8") as f:
        for i, fut in enumerate(as_completed([pool_ex.submit(one, r, m) for r, m in jobs]), 1):
            r, mode, new = fut.result()
            if keeps_facts(r["query"], new, mode):
                row = dict(r, id=f"{r['id']}-{mode}", query=new, prompt=build_prompt(new), orig_query=r["query"],
                           lang=r.get("lang", "en") if mode == "long" else ("hi" if mode == "deva" else mode),
                           source={"long": "long-aug", "deva": "deva-aug"}.get(mode, "translate-aug"))
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()
                kept += 1
            else:
                rej += 1
            if i % 50 == 0:
                print(f"{i}/{len(jobs)} kept {kept} rejected {rej} {time.time() - t0:.0f}s", flush=True)
    print(json.dumps({"asked": len(jobs), "kept": kept, "rejected": rej}))


if __name__ == "__main__":
    main()
