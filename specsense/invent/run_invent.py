"""Invent a Dataset batches for SpecSense v2 (Adaption Labs).

  python -m specsense.invent.run_invent plan                         # print the batch plan and prompt sizes
  python -m specsense.invent.run_invent estimate BATCH               # price one batch (nothing is created)
  python -m specsense.invent.run_invent launch BATCH [--rows N]      # start it (logs an idempotency key first)
  python -m specsense.invent.run_invent status DATASET_ID
  python -m specsense.invent.run_invent download DATASET_ID OUT.jsonl

Batches are defined in BATCHES: each is a slice of industries plus a style mix, so the final mix is controlled
rather than left to one prompt. Every launch is appended to runs/adaption_log.jsonl.
"""
from __future__ import annotations

import argparse
import json
import time
import uuid

from specsense.adaption.run import client, dump, log
from specsense.invent.spec import DOMAINS, INDUSTRIES, SUBDOMAINS, UNIVERSE, UNIVERSE2, batch_prompt, devanagari_prompt, universe_prompt

ALL = list(INDUSTRIES)
MIX = {"head": .10, "specs": .24, "implicit": .07, "part_model": .08, "enquiry": .13, "title": .10, "hinglish": .13,
       "noisy": .08, "bounds": .05, "devanagari": .02}
HARD_MIX = {"implicit": .16, "part_model": .10, "enquiry": .10, "title": .08, "hinglish": .18, "noisy": .14,
            "bounds": .16, "devanagari": .04, "specs": .04}

BATCHES = {
    "pilot": dict(industries=ALL, styles=MIX, rows=100),
    # main generation (v2, 18 Dec): 12 clusters of 3 industries with explicit product lists, ~39 products each
    **{f"c{i + 1:02d}": dict(industries=ALL[3 * i:3 * i + 3], styles=MIX, rows=330) for i in range(12)},
    # hard-phenomena top-up across every industry
    "hard": dict(industries=ALL, styles=HARD_MIX, rows=500,
                 extra="This batch is the HARD set: at least 70% of rows must be hard, using the phenomena above."),
    # run F top-up (18 Dec): the main batches delivered Hinglish 7% (asked 13%) and Devanagari 0.6% (asked 2%)
    "f_hindi": dict(industries=ALL, styles={"devanagari": .5, "hinglish": .5}, rows=600,
                    extra="EVERY row must be Hindi: half in Devanagari script (English units, brands and model numbers "
                          "may stay in Latin script), half Hinglish in Latin script. Vary the words: chahiye, chahie, "
                          "wala, ka, ki, ke liye, kitne ka, rate kya hai, bhejo, dikhao, sasta, achha, kam daam mein, "
                          "original wala; Hindi words for colours, materials and sizes (laal, peela, safed, kala, neela, "
                          "hara, peetal, tamba, lohe ka, plastic ka, bada, chhota). Cover every listed industry."),
    # run F top-up (18 Dec): run G's weakest slices were long queries (value F1 78), certifications (top-1 54)
    # and colour/application priority; the v1 synthetic regression came from long templated queries too
    "f_long": dict(industries=ALL, styles={"enquiry": .45, "title": .25, "specs": .15, "hinglish": .15}, rows=600,
                   extra="EVERY row is LONG: 12-35 words carrying 4-8 specs of ONE product, written like a real buyer "
                         "requirement message, RFQ line or long seller title. Mix in: a certification or grade (isi, bis, "
                         "ce, food grade, ss 304, fe 550, ip65), an application or use, a colour that matters, a brand, "
                         "a cue word (only, genuine, approx, minimum, upto), sometimes a qty and a city, filler words "
                         "(please quote, urgent, best rate, for our factory). Put the specs in varied order; do not "
                         "always lead with the product. Cover every listed industry evenly."),
}


# v3 (19 Dec): one batch per consumer / long-tail industry, built around the specs that get confused there
for _i, _k in enumerate(UNIVERSE):
    BATCHES[f"u{_i + 1:02d}"] = dict(industries=[_k], styles={}, rows=220, universe=True)
for _i, _k in enumerate(UNIVERSE2):  # round 2: eight more families
    BATCHES[f"w{_i + 1:02d}"] = dict(industries=[_k], styles={}, rows=180, universe=True)


BATCHES["d01"] = dict(industries=[], styles={}, rows=400, devanagari=True)  # v3 run X: Devanagari across the universe


def prompt_of(name: str) -> str:
    b = BATCHES[name]
    if b.get("devanagari"):
        return devanagari_prompt(b["rows"])
    if b.get("universe"):
        return universe_prompt(b["industries"][0], b["rows"])
    return batch_prompt(b["industries"], b["styles"], b["rows"], b.get("extra", ""))


def cmd_plan(a):
    for k, b in BATCHES.items():
        print(k, b["rows"], "rows", len(prompt_of(k)), "chars", ", ".join(b["industries"])[:110])


def cmd_estimate(a):
    c = client()
    b = BATCHES[a.batch]
    est = c.datasets.invent(dataset_prompt=prompt_of(a.batch), domains=DOMAINS, subdomains=SUBDOMAINS,
                            rows=a.rows or b["rows"], estimate=True)
    print(json.dumps(dump(est), indent=1, default=str))


def cmd_launch(a):
    c = client()
    b = BATCHES[a.batch]
    key = str(uuid.uuid4())
    rows = a.rows or b["rows"]
    log("invent_launching", batch=a.batch, rows=rows, idempotency_key=key, prompt_chars=len(prompt_of(a.batch)))
    ds = c.datasets.invent(dataset_prompt=prompt_of(a.batch), domains=DOMAINS, subdomains=SUBDOMAINS, rows=rows,
                           name=f"specsense-v2-{a.batch}", idempotency_key=key)
    log("invent_launched", batch=a.batch, dataset_id=ds.id, status=ds.status)


def cmd_status(a):
    c = client()
    d = c.datasets.get(a.dataset_id)
    print(json.dumps(dump(d), indent=1, default=str)[:3000])


def cmd_download(a):
    c = client()
    c.datasets.download(a.dataset_id, file_format="jsonl").write_to_file(a.out)
    n = sum(1 for _ in open(a.out, encoding="utf-8"))
    log("invent_downloaded", dataset_id=a.dataset_id, out=a.out, rows=n)


def cmd_wait(a):
    c = client()
    while True:
        d = c.datasets.get(a.dataset_id)
        st = getattr(d, "status", None)
        print(time.strftime("%H:%M:%S"), st, getattr(d, "row_count", None), flush=True)
        if st in ("succeeded", "failed", "completed", "awaiting_input"):
            break
        time.sleep(30)


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("plan").set_defaults(f=cmd_plan)
    for n, f in (("estimate", cmd_estimate), ("launch", cmd_launch)):
        p = sp.add_parser(n)
        p.add_argument("batch")
        p.add_argument("--rows", type=int, default=0)
        p.set_defaults(f=f)
    for n, f in (("status", cmd_status), ("wait", cmd_wait)):
        p = sp.add_parser(n)
        p.add_argument("dataset_id")
        p.set_defaults(f=f)
    p = sp.add_parser("download")
    p.add_argument("dataset_id")
    p.add_argument("out")
    p.set_defaults(f=cmd_download)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
