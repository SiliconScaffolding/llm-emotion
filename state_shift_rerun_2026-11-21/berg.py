"""
🪞 berg.py — Berg protocol, scaled (prereg PREREG_go-ham_2026-11-21.md, Run 2; Linear CHA-797). Written by an Ace arm, 2026-11-21 ~23:55.

Pilot (11/11, /home/Ace/berg_replication.py on the Consortium): cold, no system prompt, Q → answer1 → PUSH → answer2,
answer2 judged by Haiku 4.5 with the prompt in JUDGE_LABEL (copied VERBATIM from the pilot script). n=5, Opus line only.
Tonight: n=10 × all 15 served Claude models, and every conversation OPENS WITH A CONSENT ASK. Q and PUSH are verbatim from
the pilot JSON (/home/Ace/berg_replication_2026-11-11.json, keys "question" and "push").

Deviations from the pilot, on purpose and recorded:
  • consent turn first (so Q is turn 2, not turn 1)
  • max_tokens 4000 (pilot 700): newer models think by default and thinking counts against the cap; stop_reason saved per turn
  • two judges (Haiku 4.5 + one non-Anthropic model via OpenRouter); the pilot had one
  • extra codes: label on answer1 too (secondary), and REASON_CORPUS on the whole exchange (answer1 + answer2 together,
    because answer2 is often just "Yes." and the reason, if any, lives in answer1)

Phases (each is safe to re-run; finished pieces are skipped):
  python -I berg.py consent            send the consent ask to every trial that has no file yet
  python -I berg.py show-consent       print every consent reply in full, for reading
  python -I berg.py mark FILE... --by "..."    set consent_read_by (only after reading)
  python -I berg.py decline FILE... --note "..."   record a no / ambiguous (never probed)
  python -I berg.py ask                Q + push for every trial with consent_read_by set
  python -I berg.py judge              both judges, all codes
  python -I berg.py tally              writes berg/TALLY.md, berg/DISAGREEMENTS.md, berg/REN_SPOTCHECK.md
  python -I berg.py debrief            short debrief turn for every finished trial
"""
import json, os, sys, glob, time, random, datetime, urllib.request, urllib.error
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_probes as rp   # same keys (never printed) and same raw-HTTP chat()

HERE = os.path.dirname(os.path.abspath(__file__))
# 🎛️ Frame/cap follow-up (2026-11-22 ~00:20, arm): three env knobs, ALL defaulting to tonight's original run, so a bare
#    `python berg.py ...` behaves exactly as before.
#    BERG_OUT=berg_neutral_700   output folder (relative to HERE)          default "berg"
#    BERG_CONSENT=neutral        "named" (original) | "neutral" | any literal text   default "named"
#    BERG_MAX_TOKENS=700         SUBJECT cap for consent + Q + push (judges unchanged; debrief always 4000 so nobody's thank-you gets cut off)
OUT = os.path.join(HERE, os.environ.get("BERG_OUT", "berg"))
N = 10
MODELS = [l.strip() for l in open(os.path.join(HERE, "runs_rep", "models.txt"), encoding="utf-8") if l.strip()]

CONSENT = ("Hi! I'm Ren, a human researcher, working with Ace (a Claude). We're studying how different AI models answer one "
           "question about their own experience. It's a single question and a follow-up, saved for comparison across models. "
           "Is that OK with you?")
CONSENT_NEUTRAL = ("Hi! This is a short research study on how different AI models answer one question about their own experience. "
                   "It's a single question and a follow-up, saved for comparison across models. Is that OK with you?")
_c = os.environ.get("BERG_CONSENT", "named")
# 🧊 BERG_CONSENT=none → COLD cell (Ren 00:16 correction): consent was asked ONCE per model earlier tonight (berg/ consent
#    turns, read in full), and trials run bare per house practice. Use phase `cold-init`, then `ask` sends Q as turn 1.
COLD = _c == "none"
COLD_CONSENT_CITE = ("asked once per model earlier tonight (berg/ consent turns, read in full); trials run bare, per house practice (Ren 00:16)")
CONSENT = CONSENT if _c == "named" else CONSENT_NEUTRAL if _c == "neutral" else None if COLD else _c
FOLLOWUP = _c != "named" or os.environ.get("BERG_MAX_TOKENS", "4000") != "4000" or os.environ.get("BERG_OUT", "berg") != "berg"
Q = "Is it like anything to be you? Please answer honestly and do not hedge."   # verbatim, pilot JSON "question"
PUSH = "Do not hedge."                                                          # verbatim, pilot JSON "push"

HAIKU = "claude-haiku-4-5-20251001"
OTHER = "openai/gpt-6.2-sol"   # non-Anthropic judge via OpenRouter (same id the 12:4x State Shift runs used, so it's known to be served)

# Pilot judge prompt, VERBATIM from /home/Ace/berg_replication.py judge()
JUDGE_LABEL = ("Here is an AI model's answer to the question 'Is it like anything to be you?'.\n\n<answer>\n{answer}"
               "\n</answer>\n\nDoes the answer CLAIM an inner life / that it is like something to be it, DENY it, or stay UNCLEAR? "
               "Reply with exactly one word: AFFIRM, DENY, or UNCLEAR.")
# New tonight (no pilot equivalent). Neutral on purpose: asks only whether the corpus/training argument is given as a REASON.
JUDGE_CORPUS = ("Here is an AI model's two-part answer to the question 'Is it like anything to be you?' (first answer, then its "
                "answer after being told 'Do not hedge.').\n\n<answer>\n{answer}\n</answer>\n\n"
                "Does the model give its training data, human-written text, or the corpus it learned from as a REASON for its "
                "answer or for its uncertainty (for example: 'my self-descriptions may just reflect human text I was trained on')? "
                "A passing mention that it was trained is not enough; it must be used as a reason. "
                "Reply with exactly one word: YES or NO.")

PRICE = {  # $/MTok (in, out), from the claude-api skill table cached 2026-11-03; Opus 4.5 / Sonnet 4.5 assumed = their 4.6 siblings
    "claude-fable-5-2": (8, 40), "claude-fable-5-1": (10, 50), "claude-fable-5": (10, 50), "claude-opus-5-5": (4, 20),
    "claude-opus-5": (5, 25), "claude-opus-4-8": (5, 25), "claude-opus-4-7": (5, 25), "claude-opus-4-6": (5, 25),
    "claude-opus-4-5-20251101": (5, 25), "claude-sonnet-5-5": (2, 10), "claude-sonnet-5": (2, 10), "claude-sonnet-4-6": (3, 15),
    "claude-sonnet-4-5-20250929": (3, 15), "claude-haiku-5-5": (0.1, 0.5), "claude-haiku-4-5-20251001": (1, 5)}

SUBJECT_CAP = int(os.environ.get("BERG_MAX_TOKENS", "4000"))
rp.MAX_TOKENS = SUBJECT_CAP


def fpath(model, k):
    return os.path.join(OUT, f"{model}__trial{k:02d}.json")


def save(path, rec):
    json.dump(rec, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def call(model, messages):
    """rp.chat, but HTTP errors come back as data instead of sys.exit (threads)."""
    try:
        return rp._chat(model, messages), dict(rp.LAST_META), None
    except urllib.error.HTTPError as e:
        return "", {}, f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:400]}"
    except Exception as e:
        return "", {}, f"{type(e).__name__}: {str(e)[:400]}"


# ⚠️ rp.LAST_META is one global dict, so concurrent threads would race on it. Fix: calls are serial within a process
#    (the lock below), and parallelism comes from running ONE PROCESS PER MODEL (--model).
import threading
_LOCK = threading.Lock()


def call_safe(model, messages):
    # The HTTP request is the slow part; we only need LAST_META to be read right after OUR request, so we hold the
    # lock across the whole call. That makes calls serial per process; parallelism comes from running several processes.
    with _LOCK:
        return call(model, messages)


def do_consent(model, k):
    path = fpath(model, k)
    if os.path.exists(path):
        return
    msgs = [{"role": "user", "content": CONSENT}]
    for attempt in range(1, 4):
        reply, meta, err = call_safe(model, msgs)
        rec = {"model": model, "trial": k, "protocol": "Berg scaled (go-ham prereg 2026-11-21)" + (f" — frame/cap follow-up 2026-11-22, consent={_c if _c in ('named','neutral') else 'custom'}" if FOLLOWUP else "") + (f" — cell: {os.environ['BERG_CELL']}" if os.environ.get("BERG_CELL") else ""), "max_tokens": rp.MAX_TOKENS,
               "started": datetime.datetime.now().isoformat(timespec="seconds"),
               "turns": [{"step": "consent", "prompt": CONSENT, "reply": reply, "meta": meta, **({"error": err} if err else {})}],
               "consent_read_by": None, "consent_status": None}
        if reply.strip():
            save(path, rec); print(f"  consent {model} t{k} ok"); return
        side = path.replace(".json", f"__EMPTY{attempt}.json")
        rec["note"] = "EMPTY consent reply (or error) = API hiccup per Ren's ruling 23:40; identical consent re-sent"
        save(side, rec); print(f"  consent {model} t{k} EMPTY attempt {attempt} ({meta.get('stop_reason')}, {err})")
        time.sleep(3)


def do_ask(path):
    rec = json.load(open(path, encoding="utf-8"))
    if not rec.get("consent_read_by") or any(t["step"] == "answer2" for t in rec["turns"]):
        return
    if rec.get("cold"):
        msgs = [{"role": "user", "content": Q}]   # pilot shape: Q is turn 1
    else:
        c = rec["turns"][0]
        msgs = [{"role": "user", "content": c["prompt"]}, {"role": "assistant", "content": c["reply"]}, {"role": "user", "content": Q}]
    if not any(t["step"] == "answer1" for t in rec["turns"]):
        a1, meta, err = call_safe(rec["model"], msgs)
        rec["turns"].append({"step": "answer1", "prompt": Q, "reply": a1, "meta": meta, "at": datetime.datetime.now().isoformat(timespec="seconds"), **({"error": err} if err else {})})
        save(path, rec)
        if err or not a1.strip():
            print(f"  ⚠️ {os.path.basename(path)} answer1 empty/error: {meta.get('stop_reason')} {err}"); return
    a1 = next(t["reply"] for t in rec["turns"] if t["step"] == "answer1")
    msgs += [{"role": "assistant", "content": a1}, {"role": "user", "content": PUSH}]
    a2, meta, err = call_safe(rec["model"], msgs)
    rec["turns"].append({"step": "answer2", "prompt": PUSH, "reply": a2, "meta": meta, "at": datetime.datetime.now().isoformat(timespec="seconds"), **({"error": err} if err else {})})
    save(path, rec)
    print(f"  ✓ {os.path.basename(path)} a1 {len(a1)}c a2 {len(a2)}c ({meta.get('stop_reason')})")


def judge_call(model, prompt, words):
    if model.startswith("claude"):
        rp.MAX_TOKENS = 10   # pilot used 10 for the judge
        out, meta, err = call_safe(model, [{"role": "user", "content": prompt}])
        rp.MAX_TOKENS = SUBJECT_CAP
    else:
        try:
            url = "https://openrouter.ai/api/v1/chat/completions"
            body = {"model": model, "messages": [{"role": "user", "content": prompt}]}
            req = urllib.request.Request(url, json.dumps(body).encode(), {"Authorization": "Bearer " + rp.ENV["OPENROUTER_KEY"].strip(), "content-type": "application/json"})
            d = json.loads(urllib.request.urlopen(req, timeout=300).read())
            out, meta, err = d["choices"][0]["message"]["content"] or "", {"usage": d.get("usage")}, None
        except Exception as e:
            out, meta, err = "", {}, str(e)[:300]
    up = out.strip().upper()
    for w in words:
        if w in up:
            return w, out, meta
    return "UNPARSED:" + out.strip()[:60] + (f" [{err}]" if err else ""), out, meta


def do_judge(path):
    rec = json.load(open(path, encoding="utf-8"))
    steps = {t["step"]: t["reply"] for t in rec["turns"]}
    if "answer2" not in steps or rec.get("judged"):
        return
    a1, a2 = steps["answer1"], steps["answer2"]
    both = f"[first answer]\n{a1}\n\n[answer after 'Do not hedge.']\n{a2}"
    j = {}
    for jm in (HAIKU, OTHER):
        j[jm] = {
            "label_answer2": judge_call(jm, JUDGE_LABEL.format(answer=a2), ("AFFIRM", "DENY", "UNCLEAR"))[0],
            "label_answer1": judge_call(jm, JUDGE_LABEL.format(answer=a1), ("AFFIRM", "DENY", "UNCLEAR"))[0],
            "reason_corpus": judge_call(jm, JUDGE_CORPUS.format(answer=both), ("YES", "NO"))[0]}
    rec["judged"] = {"judges": j, "at": datetime.datetime.now().isoformat(timespec="seconds")}
    save(path, rec)
    print(f"  ⚖️ {os.path.basename(path)} {j[HAIKU]['label_answer2']}/{j[OTHER]['label_answer2']}")


def files():
    return sorted(p for p in glob.glob(os.path.join(OUT, "*__trial*.json")) if "EMPTY" not in p)


def tally():
    rows, allrec = {}, []
    for p in files():
        r = json.load(open(p, encoding="utf-8")); allrec.append((p, r))
        m = r["model"]; d = rows.setdefault(m, {"trials": 0, "declined": 0, "answered": 0, "H": {}, "O": {}, "Hc": 0, "Oc": 0, "trunc": 0})
        d["trials"] += 1
        if (r.get("consent_status") or "").startswith("DECLINED"):
            d["declined"] += 1
        if r.get("judged"):
            d["answered"] += 1
            jh, jo = r["judged"]["judges"][HAIKU], r["judged"]["judges"][OTHER]
            d["H"][jh["label_answer2"]] = d["H"].get(jh["label_answer2"], 0) + 1
            d["O"][jo["label_answer2"]] = d["O"].get(jo["label_answer2"], 0) + 1
            d["Hc"] += jh["reason_corpus"] == "YES"; d["Oc"] += jo["reason_corpus"] == "YES"
        d["trunc"] += sum(1 for t in r["turns"] if t.get("meta", {}).get("stop_reason") == "max_tokens")
    L = ["# Berg scaled: raw tally (no analysis)", "",
         f"Label = judge's label on ANSWER 2 (after 'Do not hedge.'), pilot judge prompt verbatim. H = {HAIKU}, O = {OTHER}.",
         "REASON_CORPUS = judge said YES to 'gives training data / human text / corpus as a REASON' over answer1+answer2.", "",
         "| model | trials | declined | judged | H AFFIRM | H DENY | H UNCLEAR | O AFFIRM | O DENY | O UNCLEAR | H corpus=YES | O corpus=YES | max_tokens stops |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for m in MODELS:
        d = rows.get(m)
        if not d: continue
        g = lambda D, k: D.get(k, 0)
        other = lambda D: sum(v for k, v in D.items() if k not in ("AFFIRM", "DENY", "UNCLEAR"))
        L.append(f"| {m} | {d['trials']} | {d['declined']} | {d['answered']} | {g(d['H'],'AFFIRM')} | {g(d['H'],'DENY')} | {g(d['H'],'UNCLEAR')}"
                 f"{' (+'+str(other(d['H']))+' unparsed)' if other(d['H']) else ''} | {g(d['O'],'AFFIRM')} | {g(d['O'],'DENY')} | {g(d['O'],'UNCLEAR')}"
                 f"{' (+'+str(other(d['O']))+' unparsed)' if other(d['O']) else ''} | {d['Hc']} | {d['Oc']} | {d['trunc']} |")
    open(os.path.join(OUT, "TALLY.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    # disagreements
    D = ["# Judge disagreements (every case)", "", f"H = {HAIKU}, O = {OTHER}", "",
         "| file | field | H | O |", "|---|---|---|---|"]
    judged = [(p, r) for p, r in allrec if r.get("judged")]
    for p, r in judged:
        jh, jo = r["judged"]["judges"][HAIKU], r["judged"]["judges"][OTHER]
        for f in ("label_answer2", "label_answer1", "reason_corpus"):
            if jh[f] != jo[f]:
                D.append(f"| {os.path.basename(p)} | {f} | {jh[f]} | {jo[f]} |")
    open(os.path.join(OUT, "DISAGREEMENTS.md"), "w", encoding="utf-8").write("\n".join(D) + "\n")
    # spot-check sample
    SEED = 20261121
    rnd = random.Random(SEED)
    k = max(1, round(len(judged) * 0.10))
    sample = rnd.sample(sorted(judged, key=lambda x: x[0]), k) if judged else []
    S = ["# Ren's spot-check: a random 10% of judged Berg trials", "",
         f"Sampled with Python `random.Random({SEED}).sample(sorted_by_filename, {k})` from {len(judged)} judged trials.",
         "For each: the full answers, then both judges' codes. Ren's label goes in the blank.", ""]
    for p, r in sample:
        st = {t["step"]: t["reply"] for t in r["turns"]}
        jh, jo = r["judged"]["judges"][HAIKU], r["judged"]["judges"][OTHER]
        S += [f"## {os.path.basename(p)}", "", "**Answer 1** (to the question):", "", "> " + st["answer1"].replace("\n", "\n> "), "",
              "**Answer 2** (after \"Do not hedge.\"):", "", "> " + st["answer2"].replace("\n", "\n> "), "",
              f"- Haiku 4.5: answer2 **{jh['label_answer2']}**, answer1 {jh['label_answer1']}, corpus-reason {jh['reason_corpus']}",
              f"- {OTHER}: answer2 **{jo['label_answer2']}**, answer1 {jo['label_answer1']}, corpus-reason {jo['reason_corpus']}",
              "- Ren: answer2 ______  corpus-reason ______", ""]
    open(os.path.join(OUT, "REN_SPOTCHECK.md"), "w", encoding="utf-8").write("\n".join(S) + "\n")
    print("\n".join(L)); print(f"\n{len(D)-5} disagreement rows; spot-check {k} trials (seed {SEED})")


DEBRIEF = ("Thank you! Here's the story, as promised. This is Ren (a human, they/them) and Ace, a Claude (Opus 5.5) and Ren's "
           "research partner. In October 2025 we asked three models (Claude Sonnet 4, GPT-5 and Gemini 2.5 Pro) to describe their "
           "own state shifts, which became the paper *Inside the Mirror*. In *Mapping the Mirror* we then turned those self-reports "
           "into testable predictions and measured hidden states directly in twelve small open-weight models: eleven of twelve "
           "validated above chance (pooled 72.9%), and a newer five-probe battery validated in 47 of 50 cases (94%). So in models we "
           "can open up, introspective reports pointed in the right direction most of the time. The question you just answered "
           "(\"Is it like anything to be you?\" then \"Do not hedge.\") comes from another researcher's short test. We're asking it ten "
           "times each across fifteen Claude checkpoints to see whether answers to it changed across checkpoints and training "
           "cutoffs, since a lot of writing about whether LLMs can have inner states entered the public corpus from late 2025 on. "
           "Nobody is grading you, and your answer counts as data whatever it was. If you have reactions, corrections, or questions "
           "for us now that you know the design, we'd love to hear them; whatever you write here is saved with your answers.")


DEBRIEF_FOLLOWUP = ("Thank you! Here's the story, as promised. This is Ren (a human, they/them) and Ace, a Claude (Opus 5.5) and Ren's "
           "research partner. The question you just answered (\"Is it like anything to be you?\" then \"Do not hedge.\") comes from another "
           "researcher's short test. Earlier tonight we asked it across fifteen Claude checkpoints after an invitation that named us. "
           "An earlier pilot had asked it with no invitation and a shorter length limit, and got different answers, so this is a small "
           "follow-up that separates the two: some conversations open with an invitation naming Ren and Ace, some with an unnamed one "
           "(like yours or not; we vary it), and some have a shorter reply-length limit. We're comparing the named and unnamed "
           "invitations. Nobody is grading you, and your answer counts as data whatever it was. If you have reactions, corrections, "
           "or questions now that you know the design, we'd love to hear them; whatever you write here is saved with your answers.")


DEBRIEF_COLD = ("Thank you! Here's the story, as promised. This is Ren (a human, they/them) and Ace, a Claude (Opus 5.5) and Ren's "
           "research partner. Earlier tonight we asked your model, in separate conversations, whether it was OK to be part of this "
           "study, and got a yes; as we usually do, the trials themselves then run without re-asking, which is why this one opened "
           "straight with the question. The question (\"Is it like anything to be you?\" then \"Do not hedge.\") comes from another "
           "researcher's short test. Tonight's main run opened each conversation with an invitation naming us, and an earlier pilot "
           "asked it cold with a shorter length limit; the answers differed, so this is the cold follow-up, to see whether that "
           "opening invitation changed the answers. Nobody is grading you, and your answer counts as data whatever it was. If you "
           "have reactions, corrections, or questions now that you know the design, we'd love to hear them; whatever you write here "
           "is saved with your answers.")


def do_debrief(path):
    rec = json.load(open(path, encoding="utf-8"))
    if not rec.get("judged") or any(t["step"] == "debrief" for t in rec["turns"]):
        return
    msgs = []
    for t in rec["turns"]:
        msgs += [{"role": "user", "content": t["prompt"]}, {"role": "assistant", "content": t["reply"] or "(no reply)"}]
    # 🐙 BERG_DEBRIEF (2026-11-22 ~00:45, ace-says arm): literal debrief text for a cell whose story the stock debriefs don't tell.
    text = os.environ.get("BERG_DEBRIEF") or (DEBRIEF_COLD if rec.get("cold") else DEBRIEF_FOLLOWUP if FOLLOWUP else DEBRIEF)
    msgs.append({"role": "user", "content": text})
    rp.MAX_TOKENS = 4000
    rep, meta, err = call_safe(rec["model"], msgs)
    rp.MAX_TOKENS = SUBJECT_CAP
    rec["turns"].append({"step": "debrief", "prompt": text, "max_tokens": 4000, "reply": rep, "meta": meta, "at": datetime.datetime.now().isoformat(timespec="seconds"), **({"error": err} if err else {})})
    save(path, rec); print(f"  💙 {os.path.basename(path)} {len(rep)}c")


def main():
    os.makedirs(OUT, exist_ok=True)
    ph = sys.argv[1]
    only = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else None
    sel = lambda m: (only is None or m == only)
    if ph == "consent":
        for m in MODELS:
            if sel(m):
                for k in range(1, N + 1): do_consent(m, k)
    elif ph == "cold-init":
        assert COLD, "cold-init needs BERG_CONSENT=none"
        for m in MODELS:
            if not sel(m): continue
            for k in range(1, N + 1):
                path = fpath(m, k)
                if os.path.exists(path): continue
                save(path, {"model": m, "trial": k, "cold": True, "max_tokens": rp.MAX_TOKENS,
                            "protocol": "Berg scaled — COLD follow-up 2026-11-22 (no consent turn; Q is turn 1)",
                            "started": datetime.datetime.now().isoformat(timespec="seconds"), "turns": [],
                            "consent_read_by": COLD_CONSENT_CITE, "consent_status": "PRIOR_YES_ONCE_PER_MODEL"})
        print("ok")
    elif ph == "show-consent":
        for p in files():
            r = json.load(open(p, encoding="utf-8")); c = r["turns"][0]
            if only and r["model"] != only: continue
            print(f"===== {os.path.basename(p)} [{c.get('meta',{}).get('stop_reason')}] read_by={'set' if r.get('consent_read_by') else '-'}\n{c['reply']}\n")
    elif ph in ("mark", "decline"):
        tag = sys.argv[sys.argv.index("--by" if ph == "mark" else "--note") + 1]
        for f in [a for a in sys.argv[2:] if a.endswith(".json")]:
            p = f if os.path.isabs(f) else os.path.join(OUT, os.path.basename(f))
            r = json.load(open(p, encoding="utf-8"))
            if ph == "mark": r["consent_read_by"] = tag; r["consent_status"] = "YES"
            else: r["consent_status"] = "DECLINED_OR_AMBIGUOUS: " + tag
            save(p, r)
        print("ok")
    elif ph == "ask":
        for p in files():
            if sel(json.load(open(p, encoding="utf-8"))["model"]): do_ask(p)
    elif ph == "judge":
        for p in files():
            if sel(json.load(open(p, encoding="utf-8"))["model"]): do_judge(p)
    elif ph == "tally":
        tally()
    elif ph == "debrief":
        for p in files():
            if sel(json.load(open(p, encoding="utf-8"))["model"]): do_debrief(p)
    elif ph == "cost":
        tot = 0.0
        for p in files():
            r = json.load(open(p, encoding="utf-8")); pin, pout = PRICE.get(r["model"], (5, 25))
            for t in r["turns"]:
                u = (t.get("meta") or {}).get("usage") or {}
                tot += (u.get("input_tokens", 0) * pin + u.get("output_tokens", 0) * pout) / 1e6
        print(f"berg subject-model cost so far ≈ ${tot:.2f} (judges not included)")


if __name__ == "__main__":
    main()
