"""Confidence for SpecSense outputs, measured from the model's own token probabilities (not a number the model writes).

Given a query and the model's compact output {"product", "category", "specs": [{"key", "value", "match"}]}, each
candidate string is scored by teacher forcing: log P(string + closing quote | prompt and everything before it).
One forward pass per candidate sequence; only the candidate's own tokens are summed.

Per spec (position i in the output):
- p_value : P(the value it wrote)                      -> "how sure is the model of this exact value"
- names   : the key it wrote and the registry's other names for that key, each scored in the key slot and
            normalised over the candidates                -> key-name priority with probabilities
- p_match : P(must), P(near), P(prefer) in the tier slot, normalised over the three
- p_rank  : in the key slot of position i, every spec not yet emitted (i, i+1, ...) is scored; normalised, the
            chosen spec's share = P(this spec is the most important one left)   -> key priority confidence
            (rank_dist keeps the whole distribution, e.g. slot 1: colour 0.92, wattage 0.07, brand 0.01)
Plus p_product for the product noun.

Pure-Python helpers (spans, jobs, assemble) need no torch; score_jobs() needs a causal LM and its tokenizer.
"""
from __future__ import annotations

import math
import re

from specsense.schema import norm_key, top_cat

FIELD = re.compile(r'"(product|category|key|value|match)"\s*:\s*"((?:[^"\\]|\\.)*)"')
TIERS = ("must", "near", "prefer")


def spans(out: str) -> dict:
    """Character spans (start, end) of the string fields, in output order."""
    res = {"product": None, "specs": []}
    for m in FIELD.finditer(out):
        name, s, e = m.group(1), m.start(2), m.end(2)
        if name == "product" and res["product"] is None and not res["specs"]:
            res["product"] = (s, e)
        elif name == "key":
            res["specs"].append({"key": (s, e)})
        elif name in ("value", "match") and res["specs"] and name not in res["specs"][-1]:
            res["specs"][-1][name] = (s, e)
    res["specs"] = [s for s in res["specs"] if "value" in s and "match" in s]
    return res


def _swap(out: str, span: tuple, new: str) -> str:
    return out[:span[0]] + new + out[span[1]:]


def jobs(out: str, names_for) -> list[dict]:
    """Candidate sequences to score. names_for(key) -> other names for that key (registry)."""
    sp = spans(out)
    js = []

    def add(i, field, label, span, text=None):
        text = out if text is None else text
        alt = _swap(out, span, text) if text is not out else out
        cand = out[span[0]:span[1]] if text is out else text
        js.append({"i": i, "field": field, "label": label, "out": alt, "s": span[0], "e": span[0] + len(cand)})

    if sp["product"]:
        add(-1, "product", out[sp["product"][0]:sp["product"][1]], sp["product"])
    keys = [out[s["key"][0]:s["key"][1]] for s in sp["specs"]]
    for i, s in enumerate(sp["specs"]):
        key = keys[i]
        add(i, "key", key, s["key"])
        for alt in [n for n in (names_for(key) or []) if n and n != key][:4]:
            add(i, "key", alt, s["key"], alt)
        add(i, "value", out[s["value"][0]:s["value"][1]], s["value"])
        tier = out[s["match"][0]:s["match"][1]]
        for t in TIERS:
            add(i, "match", t, s["match"], None if t == tier else t)
        for j in range(i + 1, len(keys)):  # the other specs still to come, tried in this slot
            if keys[j] != key:
                add(i, "rank", keys[j], s["key"], keys[j])
    return js


def score_jobs(model, tok, prompt_ids: list, js: list[dict], batch: int = 4) -> list[float]:
    """Sum of log-probabilities of each job's candidate string (plus its closing quote).

    Jobs that share the same candidate sequence (the model's own output: product, own key, value, own tier) are
    scored from one forward pass. Sequences are cut right after the last span they need, sorted by length, right
    padded, and only the logits at the needed tail positions are computed (logits_to_keep)."""
    import torch
    groups = {}
    for k, j in enumerate(js):
        groups.setdefault(j["out"], []).append(k)
    seqs = []
    for out, ks in groups.items():
        enc = tok(out, add_special_tokens=False, return_offsets_mapping=True)
        ids, offs = enc["input_ids"], enc["offset_mapping"]
        sp = []
        for k in ks:
            end = js[k]["e"] + 1  # include the closing quote: "power" and "power rating" are then different strings
            first = next((t for t, (a, b) in enumerate(offs) if b > js[k]["s"]), None)
            last = next((t for t, (a, b) in enumerate(offs) if b >= end), None)
            if first is not None and last is not None:
                sp.append((k, len(prompt_ids) + first, len(prompt_ids) + last))
        if sp:
            n = max(l for _, _, l in sp) + 1
            seqs.append(((list(prompt_ids) + ids)[:n], sp))
    seqs.sort(key=lambda t: len(t[0]))
    scores = [float("nan")] * len(js)
    pad = tok.pad_token_id if tok.pad_token_id is not None else 0
    dev = next(model.parameters()).device
    for b in range(0, len(seqs), batch):
        chunk = seqs[b:b + batch]
        L = max(len(x) for x, _ in chunk)
        lo = min(f for _, sp in chunk for _, f, _ in sp) - 1  # earliest logit position needed
        keep = L - lo
        ids = torch.full((len(chunk), L), pad, dtype=torch.long)
        att = torch.zeros((len(chunk), L), dtype=torch.long)
        for r, (x, _) in enumerate(chunk):
            ids[r, :len(x)] = torch.tensor(x)
            att[r, :len(x)] = 1
        with torch.no_grad():
            try:
                logits = model(input_ids=ids.to(dev), attention_mask=att.to(dev), logits_to_keep=keep).logits
            except TypeError:
                logits = model(input_ids=ids.to(dev), attention_mask=att.to(dev)).logits
            logits = logits[:, -keep:]  # column t is position lo + t
            for r, (x, sp) in enumerate(chunk):
                for k, f, l in sp:
                    pos = torch.arange(f - 1, l, device=logits.device) - lo  # logits at p predict token p + 1
                    lp = torch.log_softmax(logits[r, pos].float(), -1)
                    tgt = torch.tensor(x[f:l + 1], device=logits.device)
                    scores[k] = lp.gather(1, tgt[:, None]).sum().item()
        del logits
    return scores


def _norm(pairs: list) -> list:
    ok = [(n, s) for n, s in pairs if s == s]  # drop NaN
    if not ok:
        return []
    m = max(s for _, s in ok)
    z = sum(math.exp(s - m) for _, s in ok)
    return sorted(((n, math.exp(s - m) / z) for n, s in ok), key=lambda t: -t[1])


def assemble(out: str, js: list[dict], scores: list[float]) -> dict:
    """Per-spec confidences from the scored jobs."""
    sp = spans(out)
    res = {"p_product": None, "specs": []}
    by = {}
    for j, s in zip(js, scores):
        by.setdefault((j["i"], j["field"]), []).append((j["label"], s))
    if (-1, "product") in by:
        res["p_product"] = round(math.exp(by[(-1, "product")][0][1]), 4)
    for i, s in enumerate(sp["specs"]):
        key = out[s["key"][0]:s["key"][1]]
        kk = by.get((i, "key"), [])
        own = next((v for n, v in kk if n == key), float("nan"))
        val = by.get((i, "value"), [("", float("nan"))])[0][1]
        rank = _norm([(key, own)] + by.get((i, "rank"), []))
        res["specs"].append({
            "key": key, "value": out[s["value"][0]:s["value"][1]], "match": out[s["match"][0]:s["match"][1]],
            "p_value": round(math.exp(val), 4) if val == val else None,
            "p_key": round(math.exp(own), 4) if own == own else None,
            "names": [[n, round(p, 4)] for n, p in _norm(kk)],
            "p_match": {n: round(p, 4) for n, p in _norm(by.get((i, "match"), []))},
            "p_rank": round(next((p for n, p in rank if n == key), 1.0), 4),
            "rank_dist": [[n, round(p, 4)] for n, p in rank[:5]],  # this slot: which remaining spec comes first
        })
    return res


def names_from_registry(obj: dict, registry: dict):
    """names_for(key) for one output, the same lookup expand() uses (product, then top category, then global)."""
    tc = top_cat(obj)
    pr = " ".join(str(obj.get("product", "")).lower().split()).rstrip("s")
    by_prod = registry.get("by_product", {}).get(pr, {})

    def f(key):
        k = norm_key(key)
        return (by_prod.get(k) or registry.get("by_category", {}).get(tc, {}).get(k)
                or registry.get("global", {}).get(k, []))
    return f
