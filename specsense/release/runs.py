"""Catalogue of every SpecSense training run (v1, v2, v3): what was trained, on what, and what it taught us.

One source for the run pages (results/runs/), the per-run Hugging Face branches, and the training-run tables in the
README, the model card, the Kaggle page and the submission. Scores are not stored here; they come from
results/v3/scores.json (python -m specsense.eval.collect_v3).
"""
from __future__ import annotations

HF_MODEL = "suleh/specsense-qwen3.5-4b"
GH = "https://github.com/paras-lehana/specsense"

# key: phase, date, base, format, rows, epochs, lr, AutoScientist run id, its judge win rate vs base,
#      parent run (for the paired comparison), what changed, question asked, lesson, Kaggle eval notebook slug
RUNS = {
    "A": dict(phase="v1", date="2026-12-17", base="Qwen3.5-4B", fmt="full", rows=3900, epochs=4,
              lr="1e-5, then 1e-4 (AutoScientist iteration 2)", run_id="c8287332-91ad-4e43-b22c-ec725d4693ee",
              win=0.8223, parent=None, change="3.9k synthetic rows only (26 product types)",
              question="Is rule-built synthetic data enough?",
              lesson="No: it learns the format but invents values on real queries (18% ungrounded)",
              kernel="specsense-eval-synthetic-only-ablation"),
    "B": dict(phase="v1", date="2026-12-17", base="Qwen3.5-4B", fmt="full", rows=4893, epochs=4, lr="1e-5",
              run_id="6e2f1b74-7ff4-421a-a227-3693c3e4d86c", win=0.7437, parent="A",
              change="+ 993 real motor queries labelled by Adaptive Data", question="Does a low learning rate suffice?",
              lesson="1e-5 cleared the judge's target but almost never used the near tier", kernel=None),
    "C": dict(phase="v1", date="2026-12-17", base="Qwen3.5-4B", fmt="full", rows=4893, epochs=4, lr="1e-4",
              run_id="538656fc-c186-4616-ae5f-26cf930b2f2d", win=0.8376, parent="B",
              change="B's data at the 1e-4 AutoScientist found in run A", question="v1 release",
              lesson="Good in its own domain (motors), 71 on queries from other industries",
              kernel="specsense-eval-run-c-released", release="v1"),
    "D": dict(phase="v2", date="2026-12-18", base="Qwen3.5-4B", fmt="full", rows=6896, epochs=4, lr="1e-4",
              run_id="a1f947fb-70f8-4f17-bba2-483c2f14db06", win=0.8652, parent="C",
              change="+ 3.4k queries invented across 35 industries (Invent a Dataset)",
              question="Does broad invented data fix the narrow domain?",
              lesson="Yes: broad data was the biggest single lever (+14 on broad)", kernel="specsense-v2-eval-d-e"),
    "E": dict(phase="v2", date="2026-12-18", base="Qwen3.5-4B", fmt="full", rows=8883, epochs=4, lr="1e-4",
              run_id="079320c4-a5e2-4e13-a4e5-c515cf813a87", win=0.9016, parent="D",
              change="D + 2k product titles from a marketplace spec master", question="Do catalogue titles help?",
              lesson="Only their own industry; the judge liked it most (0.90), task metrics did not",
              kernel="specsense-v2-eval-d-e"),
    "G": dict(phase="v2", date="2026-12-18", base="Qwen3.5-4B", fmt="compact", rows=6896, epochs=4, lr="1e-4",
              run_id="c0f62218-774d-4cfd-9d1f-69e87e53f333", win=0.5574, parent="D",
              change="D's data in the compact format (one name per spec; synonyms from a registry)",
              question="Is a smaller output better, or only cheaper?",
              lesson="Better: +1.5 on broad and 40% fewer output tokens", kernel="specsense-v2-eval-g"),
    "F": dict(phase="v2", date="2026-12-18", base="Qwen3.5-4B", fmt="compact", rows=10307, epochs=4, lr="1e-4",
              run_id="51840781-33a2-44e4-814d-f737ccc9db4f", win=0.6121, parent="G",
              change="+ all 3.9k v1 synthetic rows + Hindi/Hinglish (natural and translated)",
              question="Can we keep v1's strengths while broadening?",
              lesson="Keep the old test's data or it regresses (synthetic 86 → 92)", kernel="specsense-v2-eval-f"),
    "H": dict(phase="v2", date="2026-12-18", base="Qwen3.5-4B", fmt="compact", rows=11429, epochs=4, lr="1e-4",
              run_id="78489d25-04bf-4374-b28d-9a76aac6d6b5", win=0.6152, parent="F",
              change="+ more invented batches + long-message rewrites", question="Do long messages need their own data?",
              lesson="Long queries +4, flat elsewhere: the bigger set was under-trained at 4 epochs",
              kernel="specsense-v2-eval-h"),
    "I": dict(phase="v2", date="2026-12-18", base="Qwen3.5-4B", fmt="compact", rows=13416, epochs=4, lr="1e-4",
              run_id="78b98dff-86b5-4f75-b963-cf3ebccb17e0", win=0.5989, parent="H",
              change="H + 2k spec-master titles", question="Titles again, on the compact format?",
              lesson="Help their own industry only", kernel="specsense-v2-eval-i"),
    "J": dict(phase="v2", date="2026-12-18", base="Qwen3.5-4B", fmt="compact", rows=11429, epochs=6, lr="1e-4",
              run_id="d7399b6e-82aa-490c-9325-aac190495cec", win=0.6283, parent="H",
              change="H's data, 6 epochs", question="Was the bigger set under-trained?",
              lesson="Yes: +2.0 overall (95% CI +1.2 to +2.7); the trainer keeps steps per epoch fixed",
              kernel="specsense-v2-eval-j"),
    "K": dict(phase="v2", date="2026-12-18", base="Qwen3.5-4B", fmt="compact", rows=10843, epochs=4, lr="1e-4",
              run_id="d51da97b-001d-4300-a026-a8f663134e22", win=0.5742, parent="F",
              change="F + full-Devanagari rewrites", question="Is the script the Hindi bottleneck?",
              lesson="No Hindi gain: script was not the bottleneck", kernel="specsense-v2-eval-k"),
    "M": dict(phase="v2", date="2026-12-18", base="Qwen3.5-4B", fmt="compact", rows=13416, epochs=6, lr="1e-4",
              run_id="d2640614-ae54-41a4-a282-c29ed5536214", win=0.5695, parent="J",
              change="I's data (with titles), 6 epochs", question="Do titles help once trained enough?",
              lesson="No: same as J", kernel="specsense-v2-eval-m"),
    "N": dict(phase="v2", date="2026-12-18", base="Qwen3.5-4B", fmt="compact", rows=11429, epochs=8, lr="1e-4",
              run_id="98f01aaf-6202-47d8-971f-4cb2b0da8179", win=0.5812, parent="J",
              change="H's data, 8 epochs", question="More epochs?",
              lesson="+0.7 more; eval loss turns up at the end: the limit for this data",
              kernel="specsense-v2-eval-n", release="v2"),
    "L": dict(phase="v2", date="2026-12-18", base="Qwen3.5-2B", fmt="compact", rows=11429, epochs=6, lr="1e-4",
              run_id="aae0dd1a-d9b3-406e-8f3c-f415a9b698da", win=0.8115, parent="J",
              change="J's recipe on Qwen3.5-2B", question="Size study: how small can it go?",
              lesson="-3.8 overall, -6.4 on Hindi; half the GPU time", kernel="specsense-v2-eval-l"),
    "Q": dict(phase="v2", date="2026-12-18", base="Qwen3.5-2B", fmt="compact", rows=11429, epochs=8, lr="1e-4",
              run_id="8a23e929-8d88-46ce-b423-4669338d2283", win=0.7906, parent="N",
              change="N's recipe on Qwen3.5-2B", question="Size study",
              lesson="86.0: the 2B is a usable cheap tier, not a replacement", kernel="specsense-v2-eval-q"),
    "O": dict(phase="v2", date="2026-12-18", base="Qwen3.5-9B", fmt="compact", rows=11429, epochs=6, lr="1e-4",
              run_id="296a1806-8557-44d5-84ed-f77029c5ec20", win=0.5393, parent="J",
              change="J's recipe on Qwen3.5-9B", question="Size study: does a bigger model help?",
              lesson="+0.5 (CI spans 0) at 2.5x the GPU time", kernel="specsense-v2-eval-o"),
    "P": dict(phase="v2", date="2026-12-18", base="Qwen3.5-9B", fmt="compact", rows=11429, epochs=8, lr="1e-4",
              run_id="4c03284c-0d78-43d0-8814-0b4d7389498b", win=0.5654, parent="N",
              change="N's recipe on Qwen3.5-9B", question="Size study",
              lesson="89.8 = N exactly; lower eval loss bought wording, not correct specs", kernel="specsense-v2-eval-p"),
    "R": dict(phase="v3", date="2026-12-18", base="Qwen3.5-4B", fmt="compact", rows=11429, epochs=8, lr="1e-4",
              run_id="9232e3a9-ccb1-4f02-b3fc-ff1bbe6872d0", win=0.6225, parent="N",
              change="N's data with the critic's label-error patterns fixed by rule (339 rows)",
              question="Do the labeller's systematic errors cost accuracy?",
              lesson="No measurable change (-0.4, CI -1.1 to +0.2): closer to the checked gold, -1.9 on the real test "
                     "whose silver labels keep the removed patterns",
              kernel="specsense-v3-eval-r"),
    "S": dict(phase="v3", date="2026-12-18", base="Qwen3.5-4B", fmt="compact", rows=11429, epochs=8, lr="2e-4",
              run_id="e488bc40-7499-40ec-9944-a80c1b78b537", win=0.5833, parent="R",
              change="R's data and epochs at twice the learning rate (2e-4)",
              question="Learning-rate study: is 1e-4 still right at 8 epochs?",
              lesson="Tie with R (+0.1, CI -0.6 to +0.7): 2e-4 fits the rule-made synthetic rows harder (+1.5) and "
                     "over-fits by the end (eval loss 0.041 to 0.052); keep 1e-4",
              kernel="specsense-v3-eval-s"),
    "T": dict(phase="v3", date="2026-12-19", base="Qwen3.5-4B", fmt="compact", rows=13037, epochs=8, lr="1e-4",
              run_id="e5c9c844-4e45-4563-9619-a3b8b0b066cd", win=0.6176, parent="R",
              change="R's data + 1,618 invented queries across 12 industries (phones, laptops, shoes, food, home, "
                     "tools, beauty, scooters, audio, industrial), each industry seeded with its own confusions "
                     "(RAM vs storage on phones, RAM vs SSD on laptops, UK vs US vs EU shoe sizes)",
              question="Does the model reach the full product universe, beyond the marketplace's industries?",
              lesson="Yes: unseen products 76.5 to 81.5 (+5.0 vs R, CI +3.4 to +6.8), largest on computers, "
                     "beauty and the industrial long tail; the v2 tests hold (-0.3, noise)",
              kernel="specsense-v3-eval-t"),
    "U": dict(phase="v3", date="2026-12-19", base="Qwen3.5-4B", fmt="compact", rows=16107, epochs=8, lr="1e-4",
              run_id="50d333cc-7ab7-497c-8fa3-493f836d52c4", win=0.5341, parent="T",
              change="T's data + 3,070 real English shopping queries (Amazon ESCI train split) labelled under our "
                     "Blueprint",
              question="Do real web-shop queries from another market add to the invented ones?",
              lesson="They help their own kind: Amazon +2.0 (CI -0.1 to +4.3; spec first 66% to 74%), Hindi +4.8 "
                     "(CI +1.4 to +8.3), universe a tie; the seven core tests pooled +0.2 vs T, +1.4 vs N",
              kernel="specsense-v3-eval-u"),
    "V": dict(phase="v3", date="2026-12-19", base="Qwen3.5-4B", fmt="compact", rows=16107, epochs=10, lr="1e-4",
              run_id="94de0104-91a6-4f36-8149-6f04fba0c68a", win=0.554, parent="U",
              change="U's data at 10 epochs",
              question="With 41% more rows than N, is 8 epochs still enough?",
              lesson="No: a tie (-0.2, CI -0.7 to +0.4); Amazon +0.9 but Hindi -3.2 (CI -6.0 to -0.4), and eval loss "
                     "rises to 0.079 by the end: it over-fits, 8 epochs stays",
              kernel="specsense-v3-eval-v"),
    "W": dict(phase="v3", date="2026-12-19", base="Qwen3.5-4B", fmt="compact", rows=16730, epochs=8, lr="1e-4",
              run_id="f1aa79cf-c488-44c7-9529-e8a89f9fde04", win=0.5584, parent="U",
              change="U's data + universe round 2: 623 invented queries for 8 more families (jewellery and eyewear, "
                     "instruments, garden and pets, baby, fasteners and seals, smart home, health devices, vehicle "
                     "spares and EV); 16 of their products (492 queries) held out as the universe 2 test",
              question="Does a second round of families widen the universe further?",
              lesson="Yes, for the families it adds: universe 2 +3.9 (CI +2.7 to +5.2; jewellery 78 to 92, fasteners 75 to "
                     "82, smart home 81 to 87) and everything else held (the seven core tests +0.3, a tie; synthetic -0.8)", kernel="specsense-v3-eval-w", release="v3"),
    "X": dict(phase="v3", date="2026-12-19", base="Qwen3.5-4B", fmt="compact", rows=17050, epochs=8, lr="1e-4",
              run_id="49fe7311-8a1c-47af-b417-62c3d59a1724", win=0.5784, parent="W",
              change="W's data + 320 Hindi queries in Devanagari across 115 products of every family, most naming a "
                     "brand, unit or technical word in Devanagari",
              question="Do transliterated names fix the Devanagari gap?",
              lesson="No: 320 invented Devanagari queries did not move Hindi (its Devanagari rows 80.5 to 79.9; all Hindi "
                     "-0.6, CI -3.0 to +1.8) and cost 1.2 on universe 2 (CI -2.1 to -0.4). Devanagari had already risen "
                     "with breadth (v2 75.3, W 80.5): what it lacks is not rows in its script", kernel="specsense-v3-eval-x"),
}
ORDER = list(RUNS)


def branch(key: str) -> str:
    return f"run-{key.lower()}"


def hf_url(key: str) -> str:
    return f"https://huggingface.co/{HF_MODEL}/tree/{branch(key)}"


def page_url(key: str) -> str:
    return f"{GH}/blob/main/results/runs/{branch(key)}.md"
