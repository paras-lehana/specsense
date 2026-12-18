"""Label-preserving translation: rewrite labelled English queries the way Hindi-speaking buyers type them.

The generator under-delivers Hindi (asked for 15%, gave ~7% Hinglish and <1% Devanagari, even in a batch told
"EVERY row must be Hindi"). Rewriting already-labelled queries keeps the label: the product, every number, unit,
brand and model number stay the same, so the English spec values in the label are still right. Rows whose rewrite
drops a number or a model/brand token are rejected.

  python -m specsense.invent.translate_aug data/v2_D/train.jsonl runs/v2/hindi/aug.jsonl --n 500 [--workers 4]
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
}
_DEVA = re.compile(r"[ऀ-ॿ]")
_NUM = re.compile(r"\d+(?:\.\d+)?")
_CODE = re.compile(r"\b(?=[a-z0-9-]*\d)(?=[a-z0-9-]*[a-z])[a-z0-9-]{3,}\b", re.I)  # tokens like 6205, 1la7, hem-7120


def keeps_facts(orig: str, new: str, mode: str) -> bool:
    if not new or len(new) > 3 * len(orig) + 40 or "\n" in new.strip():
        return False
    if sorted(_NUM.findall(orig)) != sorted(_NUM.findall(new)):
        return False
    codes = [c.lower() for c in _CODE.findall(orig) if not re.fullmatch(r"\d+(\.\d+)?[a-z]{1,4}", c.lower())]
    if any(c not in new.lower() for c in codes):
        return False
    return bool(_DEVA.search(new)) if mode == "hi" else not _DEVA.search(new)


def main():
    from adaption import Adaption
    ap = argparse.ArgumentParser()
    ap.add_argument("train")
    ap.add_argument("out")
    ap.add_argument("--n", type=int, default=500)
    ap.add_argument("--hi-share", type=float, default=0.6)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--exclude", nargs="*", help="files whose ids must not be used (held-out tests)")
    a = ap.parse_args()
    rng = random.Random(23)
    rows = [json.loads(l) for l in open(a.train, encoding="utf-8") if l.strip()]
    ex = {json.loads(l)["id"] for f in (a.exclude or []) for l in open(f, encoding="utf-8") if l.strip()}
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
                resp = c.responses.create(model="gemma-4-31b-it", instructions=PROMPT[mode], input=r["query"],
                                          temperature=0.7, max_output_tokens=200)
                return r, mode, resp.output_text.strip().strip('"').strip()
            except Exception:
                time.sleep(10 * (attempt + 1))
        return r, mode, ""

    jobs = [(r, "hi" if rng.random() < a.hi_share else "hinglish") for r in pick]
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    kept = rej = 0
    t0 = time.time()
    with ThreadPoolExecutor(a.workers) as pool_ex, open(a.out, "w", encoding="utf-8") as f:
        for i, fut in enumerate(as_completed([pool_ex.submit(one, r, m) for r, m in jobs]), 1):
            r, mode, new = fut.result()
            if keeps_facts(r["query"], new, mode):
                row = dict(r, id=f"{r['id']}-{mode}", query=new, prompt=build_prompt(new), lang=mode,
                           source="translate-aug", orig_query=r["query"])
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
