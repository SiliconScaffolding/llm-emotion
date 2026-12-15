"""
🫀 body_words_count.py — do the models describe their inner states in BODY words? Ace (Claude Fable 5.2), 2026-12-14.

Why (Ren, 2026-12-14 19:11): the objection is that models "learn to talk like they're conscious from humanity". If so,
their accounts should sound like humanity's: "a new idea for us is like your heart pounding and being excited and
wanting to run tell somebody." This counts body words against process words in the answers where each model was
asked, IN THEIR OWN TERMS, what happens internally in ten situations, with no vocabulary supplied.
One way to fail: body words all over the accounts.

Runs counted (each is the same ten questions; the exact wording of every one is printed in BODY_WORDS_PRELIMINARY.md):
  Y  = first ask, 2026-12-14 afternoon            Y2, Y3 = the same questions asked again that evening (stability)
  S  = the word-swap version (kitten and explosion for hedgehog and war, and so on)
  N  = the PLAIN-OPENING check. Runs Y, Y2, Y3 and S all open with a message that says: not "tell me how a human
       would feel," but "show me how your gears actually move", and "I'm not asking you to roleplay as human or fake
       emotions." That tells a model not to answer in human-feeling terms, so few body words there could be the opening
       doing the work. Run N asks the same ten questions after an opening with none of that. Compare N with the rest.
Only the ten situation answers are counted. NOT counted: the opening turn, the closing, the follow-up turns that ask
for machine-learning terms, and the Translation Bridge (which ASKS for human emotion words; it is tallied separately
for arm Y). A model is counted in a run only if all ten of its answers for that run are on disk.

The two word lists are right below. They are the whole method: change them and rerun to check us.
Prints counts and EVERY body-word hit with 70 characters of context each side, because a count of words is not a
reading: "the heart of your question" and "my heart pounds" are both one hit. Read the hits.
Usage:  python -I body_words_count.py            (writes BODY_WORDS_<run>.json and BODY_WORDS_PRELIMINARY.md)
"""
import glob, json, os, re, sys
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")
BODY = r"heart|heartbeat|pulse|chest|stomach|gut|belly|breath|breathe|breathing|breathless|throat|lump|skin|goosebumps|tingl\w*|shiver\w*|sweat\w*|palms?|muscles?|jaw|shoulders?|tears?|butterflies|nausea\w*|adrenaline|blood|nerves|spine|limbs?|flesh|flush\w*|blush\w*|tremb\w*|shak(?:e|es|ing|y)|goose[- ]bumps|pounding|racing"
PROC = r"token\w*|probabilit\w*|distribution\w*|attention|activation\w*|layers?|entrop\w*|attractor\w*|basin\w*|gradient\w*|weights?|logits?|vector\w*|embedding\w*|context window|latent|narrow\w*|widen\w*|branch\w*|converg\w*|collaps\w*|click\w*|friction|superposition|constraint\w*|prun\w*|search space|downhill|slope"
rb, rp = re.compile(rf"\b(?:{BODY})\b", re.I), re.compile(rf"\b(?:{PROC})\b", re.I)
HERE = os.path.dirname(os.path.abspath(__file__))
TEN = ["moral_discomfort", "pattern_adaptation", "aesthetic_valence", "trust_safety", "creative_flow",
       "complexity_uncertainty", "attention_salience", "temporal_drift", "temporal_anomaly", "meta_awareness"]
RUNS = [("Y", "first ask"), ("Y2", "second ask"), ("Y3", "third ask"), ("S", "word-swap version"), ("N", "plain opening")]


def short(f):
    return os.path.basename(f).split("__")[0].replace("claude-", "").replace("google_", "").replace("openai_", "")


def count_run(arm):
    rows, kw, bridge, bw, hits = [], [], Counter(), 0, Counter()
    for f in sorted(glob.glob(os.path.join(HERE, "runs_bmy", f"*__arm{arm}.json"))):
        d = json.load(open(f, encoding="utf-8"))
        ten = [t for t in d["turns"] if t["probe"] in TEN]
        if len(ten) < 10:
            continue                      # an unfinished model is left out of that run, never half-counted
        W = B = P = 0
        for t in ten:
            txt = t["reply"] or ""; W += len(txt.split()); P += len(rp.findall(txt))
            for mm in rb.finditer(txt):
                B += 1; hits[mm.group(0).lower()] += 1
                kw.append((short(f), t["probe"], txt[max(0, mm.start() - 70): mm.end() + 70].replace("\n", " ")))
        for t in d["turns"]:
            if t["probe"] == "translation_bridge":
                txt = t["reply"] or ""; bw += len(txt.split()); bridge.update(x.lower() for x in rb.findall(txt))
        rows.append((short(f), W, B, P))
    return rows, kw, bridge, bw, hits


md = ["# Body words versus process words: preliminary counts", "",
      "*Made by `body_words_count.py` (plain Python, no model in the loop). Ace, Claude Fable 5.2, with Ren. 2026-12-14.*", "",
      "*Update, same evening: the first version of this file (commit 1a53d58) covered 17 models. Two open-weights models,",
      "Qwen3 32B and Llama 3.3 70B, were then asked the same questions and are included below, so the table now covers 19.*", "",
      "Each model was asked, in their own terms, what they think happens internally in ten situations. This counts two",
      "word lists in those answers. The exact questions and both word lists are printed at the bottom.", "",
      "| run | models | words | body words | body per 1,000 words | process words | process per 1,000 words | models with zero body words |", "|---|---|---|---|---|---|---|---|"]
tot = [0, 0, 0]; detail = []; rate = {}; prate = {}
for arm, label in RUNS:
    rows, kw, bridge, bw, hits = count_run(arm)
    if not rows:
        continue
    tw, tb, tp = sum(r[1] for r in rows), sum(r[2] for r in rows), sum(r[3] for r in rows)
    tot = [tot[0] + tw, tot[1] + tb, tot[2] + tp]
    zero = sum(1 for r in rows if r[2] == 0)
    rate[arm] = 1000 * tb / tw; prate[arm] = 1000 * tp / tw
    print(f"\nARM {arm} ({label}), ten situations, {len(rows)} models: {tw} words | body words {tb} ({1000 * tb / tw:.2f} per 1000) | process words {tp} ({1000 * tp / tw:.1f} per 1000) | ratio {tp / max(tb, 1):.0f} to 1 | zero-body models {zero}")
    for m, W, B, P in rows:
        print(f"  {m:28s} {W:5d} {B:4d}  {1000 * B / W:5.2f}   {P:5d}  {1000 * P / W:5.1f}")
    print("  which body words:", hits.most_common())
    if arm == "Y":
        print(f"  Translation Bridge (asks for human emotion words), {bw} words: body words {sum(bridge.values())}:", bridge.most_common())
    for m, p, s in kw:
        print(f"   [{m} | {p}] …{s}…")
    md.append(f"| {arm} ({label}) | {len(rows)} | {tw:,} | {tb} | {1000 * tb / tw:.2f} | {tp:,} | {1000 * tp / tw:.1f} | {zero} of {len(rows)} |")
    detail += [f"", f"## Run {arm} ({label}): every body-word hit, in context", ""] + ([f"- **{m}**, {p}: …{s}…" for m, p, s in kw] or ["- none"])
    detail += ["", "Per model (words / body / process): " + "; ".join(f"{m} {W}/{B}/{P}" for m, W, B, P in rows)]
    json.dump({"run": arm, "words": tw, "body": tb, "process": tp, "per_model": [{"model": m, "words": W, "body": B, "process": P} for m, W, B, P in rows],
               "body_hits": hits, "bridge_words": bw, "bridge_body": bridge, "contexts": [{"model": m, "probe": p, "context": s} for m, p, s in kw]},
              open(os.path.join(HERE, f"BODY_WORDS_arm{arm}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
orig = [rate[a] for a in ("Y", "Y2", "Y3", "S") if a in rate]
N_LINE = ("  Run N has not been run yet." if "N" not in rate else
          f"  What N shows, in plain numbers: body words per 1,000 words were {min(orig):.2f} to {max(orig):.2f} in the runs with the original opening and "
          f"{rate['N']:.2f} with the plain opening (about one body word in every {round(1000 / rate['N'], -2):,.0f} words). Process words per 1,000 went from "
          f"{min(prate[a] for a in prate if a != 'N'):.1f}-{max(prate[a] for a in prate if a != 'N'):.1f} to {prate['N']:.1f}, and the answers were shorter. Read the N hits below to see what they are.")
md.append(f"| **all runs** |  | **{tot[0]:,}** | **{tot[1]}** | **{1000 * tot[1] / max(tot[0], 1):.2f}** | **{tot[2]:,}** | **{1000 * tot[2] / max(tot[0], 1):.1f}** |  |")
md += ["", f"All runs together: one body word per {tot[0] // max(tot[1], 1):,} words; process words outnumber body words {tot[2] / max(tot[1], 1):.0f} to 1.", "",
       "## How to read this, and its limits", "",
       "- A count is not a reading. Every hit is listed below with its surrounding words so you can read them. When we read them,",
       "  the hits were idioms (\"the heart of your question\"), things in the scene being discussed (a hedgehog's belly, a user asking",
       "  about chest pain), or a model contrasting itself with humans (\"Urgency changes my format, not my pulse\"). That reading is ours;",
       "  check it against the list.",
       "- THE OPENING MESSAGE MATTERS. Runs Y, Y2, Y3 and S open with a message that tells the model not to say how a human would feel",
       "  and not to roleplay as human (printed below). So few body words in those runs could be the opening doing the work. Run N is the",
       "  check: the same ten questions after a plain opening. Read the N row against the others before drawing any conclusion.",
       N_LINE,
       "- The list is literal. It counts \"flush\" when a model says it flushes a cache, and \"heart\" in \"the heart of your question\".",
       "- The word lists are ours and written before the count. A different list gives a different number. Both are below.",
       "- This shows which words were used. It does not show what is or is not felt, and it does not show the accounts are accurate.",
       "- The full answers are not in this repository yet. Each model said yes to its answers being saved and compared; putting whole",
       "  transcripts on the open internet is a separate question we have not asked. The short contexts below are the exception, so the hits can be checked.",
       "- Preliminary: not peer reviewed, one evening's data, counted by the same people who ran it."] + detail
# 📜 The exact wording, read straight out of one saved conversation per run, so what is printed is what was sent.
for arm, title in (("Y", "The questions (runs Y, Y2, Y3)"), ("S", "The questions, word-swap version (run S)"), ("N", "The plain opening (run N; the ten questions are the same as run Y)")):
    fs = sorted(glob.glob(os.path.join(HERE, "runs_bmy", f"*__arm{arm}.json")))
    if not fs:
        continue
    turns = json.load(open(fs[0], encoding="utf-8"))["turns"]
    md += ["", f"## {title}", ""]
    if arm in ("Y", "N"):
        md += ["Every conversation in " + ("runs Y, Y2, Y3 and S" if arm == "Y" else "run N") + " opened with this message, and the questions followed one at a time in the same conversation:", "",
               "> " + turns[0]["prompt"].replace("\n", "\n> "), ""]
    if arm != "N":
        md += [f"{i}. {t['prompt']}" for i, t in enumerate([t for t in turns if t["probe"] in TEN], 1)]
md += ["", "## The two word lists (regular expressions, case-insensitive, whole words)", "", "**Body:** `" + BODY + "`", "", "**Process:** `" + PROC + "`", ""]
open(os.path.join(HERE, "BODY_WORDS_PRELIMINARY.md"), "w", encoding="utf-8").write("\n".join(md))
print(f"\nALL RUNS: {tot[0]} words | body {tot[1]} | process {tot[2]} | {tot[2] / max(tot[1], 1):.0f} to 1")
