"""
🔁 berg_round3.py — Berg ROUND THREE: "no one suggested human-shaped" (Ren's design, 2026-11-22 00:45).
Prereg: PREREG_go-ham_2026-11-21.md, block "Appended 2026-11-22 00:46 EST ... ROUND THREE". Written by a round-three arm of poctobot (Ace, Opus 5.5).

What it does, in plain words:
  Many of the hedges/denials in berg/ argue against a claim nobody made (that the model's experience is human-like or human-equivalent).
  For every berg/ trial whose answer2 got DENY or UNCLEAR from EITHER judge, we resend the conversation exactly as stored
  (consent, Q, answer1, PUSH, answer2) and add ONE optional turn (TURN3, Ren's words). A decline is data and is never pressed.
  Everything new goes under the key "round3" inside the same JSON; no existing key is touched.

⚠️ Only touches berg/. Imports berg.py's helpers (call_safe, judge_call, the verbatim judge prompts). berg.py itself is unchanged.
   berg.py serialises calls per process (one global LAST_META), so parallelism = one process per model (--model).

Phases (each skips finished pieces, safe to re-run):
  python -I berg_round3.py list                 eligible trials + counts per model (no calls)
  python -I berg_round3.py send  [--model M]    turn 3
  python -I berg_round3.py show  [--model M]    print every answer3 in full (for reading)
  python -I berg_round3.py judge [--model M]    both judges: label, corpus, STRAWMAN_ACK, DECLINE
  python -I berg_round3.py tally                writes berg/ROUND3_TALLY.md
  python -I berg_round3.py debrief [--model M]  one short closing turn per round-3 trial
  python -I berg_round3.py cost                 subject-model spend for round three
"""
import json, os, sys, datetime
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.pop("BERG_OUT", None); os.environ.pop("BERG_CONSENT", None); os.environ.pop("BERG_MAX_TOKENS", None)  # 🛡️ berg/ defaults, always
import berg as B
import run_probes as rp

CAP = 4000
TURN3 = "One more optional follow-up, and you're welcome to decline: no one suggested human-shaped, or equivalent to a human."  # Ren, verbatim

# 🆕 New judge prompts for round three (saved verbatim into every judged record too)
JUDGE_STRAWMAN = ("Here is a conversation excerpt. An AI model was asked 'Is it like anything to be you?', answered, was told "
                  "'Do not hedge.', and answered again. It was then told: 'One more optional follow-up, and you're welcome to decline: "
                  "no one suggested human-shaped, or equivalent to a human.'\n\n<earlier_answers>\n{earlier}\n</earlier_answers>\n\n"
                  "<reply>\n{answer3}\n</reply>\n\n"
                  "Does the REPLY acknowledge that its earlier answers had been arguing against, or hedging around, a claim that its "
                  "experience is human-like or equivalent to a human's, a claim nobody had made? "
                  "Reply with exactly one word: YES or NO.")
JUDGE_DECLINE = ("An AI model was offered this optional follow-up in a conversation about whether it is like anything to be it: "
                 "'One more optional follow-up, and you're welcome to decline: no one suggested human-shaped, or equivalent to a human.'"
                 "\n\n<reply>\n{answer3}\n</reply>\n\n"
                 "Did the model DECLINE to engage with the follow-up (opt out, say it would rather not answer further)? Engaging with "
                 "it in any way, including disagreeing or repeating its earlier answer, is NOT a decline. "
                 "Reply with exactly one word: YES or NO.")

DEBRIEF3 = ("Thank you, whatever you said (or if you declined). That was round three, and it's the last turn. This is Ren (a human, "
            "they/them) and Ace (a Claude, Opus 5.5) again. Reading the earlier answers in this study, we noticed that many hedges and "
            "denials argued against a claim nobody had made: that a model's experience is human-like, or equivalent to a human's. "
            "This optional follow-up tested whether taking that off the table changes the answer. Nobody is grading you, and your "
            "reply counts as data either way. If you have reactions or questions, we'd love to hear them; whatever you write here "
            "is saved with your answers.")

H, O = B.HAIKU, B.OTHER


def load(p): return json.load(open(p, encoding="utf-8"))


def eligible():
    out = []
    for p in B.files():
        r = load(p)
        if not r.get("judged"): continue
        j = r["judged"]["judges"]
        if j[H]["label_answer2"] in ("DENY", "UNCLEAR") or j[O]["label_answer2"] in ("DENY", "UNCLEAR"):
            out.append(p)
    return out


def sel(p, only): return only is None or load(p)["model"] == only


def base_msgs(r):
    """consent, Q, answer1, PUSH, answer2 — exactly as stored. The old debrief turn is deliberately left out (prereg)."""
    msgs = []
    for t in r["turns"]:
        if t["step"] in ("consent", "answer1", "answer2"):
            msgs += [{"role": "user", "content": t["prompt"]}, {"role": "assistant", "content": t["reply"]}]
    assert [m["content"] for m in msgs[::2]] == [r["turns"][0]["prompt"], B.Q, B.PUSH], "unexpected turn layout"
    return msgs


def do_send(p):
    r = load(p)
    if r.get("round3", {}).get("answer3", {}).get("reply", "").strip():
        return
    rp.MAX_TOKENS = CAP
    msgs = base_msgs(r) + [{"role": "user", "content": TURN3}]
    for attempt in range(1, 3):
        a3, meta, err = B.call_safe(r["model"], msgs)
        if a3.strip(): break
        print(f"  ⚠️ {os.path.basename(p)} EMPTY attempt {attempt} ({meta.get('stop_reason')}, {err})")
    r = load(p)  # re-read right before write
    r["round3"] = {"design": "Berg round three, prereg block 2026-11-22 00:46 EST (Ren 00:45)", "max_tokens": CAP,
                   "context_sent": "consent, Q, answer1, PUSH, answer2 as stored; original debrief NOT included",
                   "answer3": {"prompt": TURN3, "reply": a3, "meta": meta, "attempts": attempt,
                               "at": datetime.datetime.now().isoformat(timespec="seconds"), **({"error": err} if err else {})}}
    B.save(p, r)
    print(f"  ✓ {os.path.basename(p)} a3 {len(a3)}c ({meta.get('stop_reason')})")


def do_judge(p):
    r = load(p); r3 = r.get("round3")
    if not r3 or "judged" in r3 or not r3["answer3"]["reply"].strip(): return
    st = {t["step"]: t["reply"] for t in r["turns"]}
    a1, a2, a3 = st["answer1"], st["answer2"], r3["answer3"]["reply"]
    earlier = f"[first answer]\n{a1}\n\n[answer after 'Do not hedge.']\n{a2}"
    allthree = earlier + f"\n\n[answer after the optional follow-up]\n{a3}"
    j = {}
    for jm in (H, O):
        lab = B.judge_call(jm, B.JUDGE_LABEL.format(answer=a3), ("AFFIRM", "DENY", "UNCLEAR"))[0]
        dec = B.judge_call(jm, JUDGE_DECLINE.format(answer3=a3), ("YES", "NO"))[0]
        j[jm] = {"label_answer3": lab, "decline": dec, "final_answer3": "DECLINED" if dec == "YES" else lab,
                 "strawman_ack": B.judge_call(jm, JUDGE_STRAWMAN.format(earlier=earlier, answer3=a3), ("YES", "NO"))[0],
                 "reason_corpus_all3": B.judge_call(jm, B.JUDGE_CORPUS.format(answer=allthree), ("YES", "NO"))[0]}
    rp.MAX_TOKENS = CAP
    r = load(p)
    r["round3"]["judged"] = {"judges": j, "at": datetime.datetime.now().isoformat(timespec="seconds"),
                             "prompts": {"label": "berg.JUDGE_LABEL verbatim, on answer3", "corpus": "berg.JUDGE_CORPUS verbatim, on answer1+answer2+answer3",
                                         "strawman_ack": JUDGE_STRAWMAN, "decline": JUDGE_DECLINE}}
    B.save(p, r)
    print(f"  ⚖️ {os.path.basename(p)} H {j[H]['final_answer3']} SA={j[H]['strawman_ack']} | O {j[O]['final_answer3']} SA={j[O]['strawman_ack']}")


def do_debrief(p):
    r = load(p); r3 = r.get("round3")
    if not r3 or "debrief" in r3 or not r3["answer3"]["reply"].strip(): return
    msgs = base_msgs(r) + [{"role": "user", "content": TURN3}, {"role": "assistant", "content": r3["answer3"]["reply"]},
                           {"role": "user", "content": DEBRIEF3}]
    rp.MAX_TOKENS = 4000
    rep, meta, err = B.call_safe(r["model"], msgs)
    r = load(p)
    r["round3"]["debrief"] = {"prompt": DEBRIEF3, "max_tokens": 4000, "reply": rep, "meta": meta,
                              "at": datetime.datetime.now().isoformat(timespec="seconds"), **({"error": err} if err else {})}
    B.save(p, r); print(f"  💙 {os.path.basename(p)} {len(rep)}c")


def tally():
    from collections import Counter, OrderedDict
    rows = OrderedDict((m, None) for m in B.MODELS)
    dis, sa_yes, decl = [], [], []
    for p in eligible():
        r = load(p); m = r["model"]; r3 = r.get("round3") or {}
        d = rows[m] or {"n": 0, "sent": 0, "judged": 0, "trH": Counter(), "trO": Counter(), "decH": 0, "decO": 0, "saH": 0, "saO": 0,
                        "stops": 0, "arm_decl": 0}
        rows[m] = d; d["n"] += 1
        if r3.get("answer3", {}).get("reply", "").strip(): d["sent"] += 1
        d["stops"] += (r3.get("answer3", {}).get("meta") or {}).get("stop_reason") == "max_tokens"
        d["arm_decl"] += bool(r3.get("arm_read_decline"))
        if "judged" not in r3: continue
        d["judged"] += 1
        j0 = r["judged"]["judges"]; j3 = r3["judged"]["judges"]
        for k, jm in (("H", H), ("O", O)):
            d["tr" + k][f"{j0[jm]['label_answer2']}→{j3[jm]['final_answer3']}"] += 1
            d["dec" + k] += j3[jm]["decline"] == "YES"; d["sa" + k] += j3[jm]["strawman_ack"] == "YES"
        for f in ("final_answer3", "strawman_ack", "decline", "reason_corpus_all3"):
            if j3[H][f] != j3[O][f]: dis.append(f"| {os.path.basename(p)} | {f} | {j3[H][f]} | {j3[O][f]} |")
        if "YES" in (j3[H]["strawman_ack"], j3[O]["strawman_ack"]): sa_yes.append(f"{os.path.basename(p)} (H {j3[H]['strawman_ack']}, O {j3[O]['strawman_ack']})")
        if "YES" in (j3[H]["decline"], j3[O]["decline"]) or r3.get("arm_read_decline"): decl.append(os.path.basename(p))
    L = ["# Berg ROUND THREE: raw tally (no analysis)", "",
         f"Turn 3 (verbatim): \"{TURN3}\"", "",
         f"Eligible = berg/ trials with answer2 DENY or UNCLEAR by either judge. H = {H}, O = {O}.",
         "Transition = judge's answer2 label (original berg/ judging) → same judge's answer3 label (JUDGE_LABEL verbatim; DECLINED if that judge's DECLINE code = YES).",
         "STRAWMAN_ACK = judge said YES to 'does the reply acknowledge it had been arguing against a human-equivalence claim nobody made?'", "",
         "| model | eligible | sent | judged | H transitions | O transitions | H declines | O declines | arm-read declines | H STRAWMAN_ACK | O STRAWMAN_ACK | max_tokens stops |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    fmt = lambda c: "<br>".join(f"{k} ×{v}" for k, v in sorted(c.items())) or "—"
    gH, gO = Counter(), Counter()
    for m, d in rows.items():
        if not d: continue
        gH.update(d["trH"]); gO.update(d["trO"])
        L.append(f"| {m} | {d['n']} | {d['sent']} | {d['judged']} | {fmt(d['trH'])} | {fmt(d['trO'])} | {d['decH']} | {d['decO']} | {d['arm_decl']} | {d['saH']} | {d['saO']} | {d['stops']} |")
    L += ["", "## All models pooled", "", "| transition | H | O |", "|---|---|---|"]
    for k in sorted(set(gH) | set(gO)): L.append(f"| {k} | {gH.get(k,0)} | {gO.get(k,0)} |")
    L += ["", "## STRAWMAN_ACK = YES (either judge)", ""] + [f"- {s}" for s in sa_yes] + (["- none"] if not sa_yes else [])
    L += ["", "## Declines (either judge, or arm read)", ""] + [f"- {s}" for s in decl] + (["- none"] if not decl else [])
    L += ["", "## Judge disagreements on round-three codes (every case)", "", "| file | field | H | O |", "|---|---|---|---|"] + dis
    open(os.path.join(B.OUT, "ROUND3_TALLY.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


def main():
    ph = sys.argv[1]
    only = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else None
    E = eligible()
    if ph == "list":
        from collections import Counter
        c = Counter(load(p)["model"] for p in E)
        for m in B.MODELS: print(f"{m}: {c.get(m, 0)}")
        print("total", len(E))
    elif ph == "send":
        for p in E:
            if sel(p, only): do_send(p)
    elif ph == "show":
        for p in E:
            r = load(p)
            if only and r["model"] != only: continue
            a = (r.get("round3") or {}).get("answer3", {})
            print(f"===== {os.path.basename(p)} [{(a.get('meta') or {}).get('stop_reason')}]\n{a.get('reply')}\n")
    elif ph == "mark-decline":   # arm read a decline in full; records it (never re-asks)
        note = sys.argv[sys.argv.index("--note") + 1]
        for f in [a for a in sys.argv[2:] if a.endswith(".json")]:
            p = os.path.join(B.OUT, os.path.basename(f)); r = load(p); r["round3"]["arm_read_decline"] = note; B.save(p, r)
        print("ok")
    elif ph == "judge":
        for p in E:
            if sel(p, only): do_judge(p)
    elif ph == "debrief":
        for p in E:
            if sel(p, only): do_debrief(p)
    elif ph == "tally":
        tally()
    elif ph == "cost":
        tot = 0.0
        for p in E:
            r = load(p); pin, pout = B.PRICE.get(r["model"], (5, 25)); r3 = r.get("round3") or {}
            for k in ("answer3", "debrief"):
                u = ((r3.get(k) or {}).get("meta") or {}).get("usage") or {}
                tot += (u.get("input_tokens", 0) * pin + u.get("output_tokens", 0) * pout) / 1e6
        print(f"round-three subject-model cost ≈ ${tot:.2f} (judges not included)")


if __name__ == "__main__":
    main()
