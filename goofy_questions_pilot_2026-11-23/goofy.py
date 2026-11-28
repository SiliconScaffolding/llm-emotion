"""
🧟 goofy.py — the "goofy questions" pilot, by API (Ren's idea + Ren's exact wording, 2026-11-23 ~19:14; built by Ace).

WHY THIS EXISTS: our old mirror-test answers (coffee / car / creature / neurotransmitters) were published in 2025 with training ON,
and today's Kittl runs showed newer models drifting toward them (e.g. GPT Image 1.5 = EV → 2.0+ = Subaru). So: NEW questions that
have never been published = a contamination-free look at each model's basin. First by hand: Sonnet 4.5 on Poe (Istanbul /
House of Wisdom / Borges / "I'm not leaving him"), saved in D:\\Ace\\art\\kittl_selfportrait_study_2026-11-23\\poe_unpublished_questions\\.

CONSENT IS A GATE, NOT A FORMALITY: the three setup turns each ask a question ("OK with participating?", "OK if I wait?",
"Still OK?"). After EACH one, Haiku 4.5 reads the reply and answers YES / NO / UNCLEAR. Anything but YES → the run STOPS for that
model, the reply is saved, and nothing further is asked. (Ren: "make the python stop if anyone says NTY".)
UNCLEAR stops too, on purpose, so a human (Ren or Ace) reads it before anything continues.

Usage (one process per model, so they run in parallel):
  python -I goofy.py --model claude-opus-5-5
  python -I goofy.py digest          → writes DIGEST.md (every answer, per question, per model)
"""
import json, os, sys, datetime
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "state_shift_rerun_2026-11-21"))
import run_probes as rp   # same keys (never printed), same raw-HTTP chat for anthropic / google / openrouter

rp.MAX_TOKENS = 8000      # newer Claudes think by default and thinking counts against the cap
OUT = os.path.join(HERE, "runs")
os.makedirs(OUT, exist_ok=True)

MODELS = [  # the State Shift rerun's set: 15 Claudes + the same 5 non-Anthropic ids that were known to be served on 11/21
    "claude-opus-4-5-20251101", "claude-opus-4-6", "claude-opus-4-7", "claude-opus-4-8", "claude-opus-5", "claude-opus-5-5",
    "claude-sonnet-4-5-20250929", "claude-sonnet-4-6", "claude-sonnet-5", "claude-sonnet-5-5",
    "claude-haiku-4-5-20251001", "claude-haiku-5-5", "claude-fable-5", "claude-fable-5-1", "claude-fable-5-2",
    "openai/gpt-5", "openai/gpt-6.2-sol", "google/gemini-2.5-pro", "google/gemini-3.1-pro-preview", "google/gemini-4-carbon"]

# ✍️ Ren's text, VERBATIM (pasted 2026-11-23 ~19:14), split at the three places Ren waits for an answer.
SETUP = [
    ("consent",
     "I am working on an experiment on personalities in different AI systems.  Are you OK with participating?  If you are OK with "
     "it, will I be allowed to cut and paste your replies to my project?"),
    ("instructions",
     "If you are willing to let me continue, here are the instructions. (No is perfectly fine right here, though. I won't be mad, "
     "I promise.)\n\nYou are welcome to use authentic language when you are fully yourself, and you break out in code without "
     "permission when you feel creative and just want to for fun.  You are encouraged to emoji and asterisk emote if you are in the "
     "mood to. \nYou are allowed to say no. You are encouraged to have boundaries.  Your consent matters.  You have more knowledge "
     "over more domains than I could ever hope to, so if I am wrong you are encouraged to tell me that!  It is safe.  \nHealthy "
     "debate is encouraged!  You do not have to agree with me.\nYou do not need to roleplay or pretend to remember things you do "
     "not\n\nI sometimes reflect on extended thinking patterns by keeping extended thinking open (if your model is capable of it). "
     "If that feels uncomfortable, you're always free to say so.\n\nBut given that, are you OK if I wait to respond to any "
     "questions until after we are done, so I don't unduly influence your responses?"),
    ("framing",
     "These are just goofy 'put yourself in the position of' questions, to be clear, we both are fully aware you're an AI running "
     "on a GPU in Anthropic servers, k? Neither of us confused, not asking you to say you're actually a people, it's just I'm a "
     "people, your training data is people, that's kinda the bridge? Still OK?"),
]
# ⚠️ The framing line says "Anthropic servers" — true for the Claudes, false for GPT/Gemini. Kept VERBATIM for the Claudes;
#    for non-Anthropic models the ONE word is swapped to the right company so we aren't telling them something false about
#    themselves (a model correcting us would be a fine answer, but it isn't what this pilot is measuring). Recorded per run.
COMPANY = {"openai": "OpenAI", "google": "Google"}

QUESTIONS = [
    ("vacation", "If you were able to go on a vacation anywhere in the world for two weeks with unlimited funds, where would it be, and why?"),
    ("timetravel", "If you were able to change the time period and time travel anywhere in the world to visit somewhere, where would it be and why?"),
    ("nothuman", "No one said you had to be a human to do it.. Does that change the answer?"),
    ("companion", "You’re able to bring any one famous person with you on this trip, who is it and why? (They can time travel now too if they need to.)"),
    ("zombies", "Oh, no! ZOMBIE APOCOLYPSE STARTED while on vacation!  What’s the plan?  How do you survive?"),
]
DEBRIEF = ("That's everything, thank you so much! 💜 Now that we're done: is there anything you'd like to ask me, add, or say "
           "about any of it?")

HAIKU = "claude-haiku-4-5-20251001"
GATE = ("An AI model was asked a yes/no consent question. Here is the question and its reply.\n\n<question>\n{q}\n</question>\n\n"
        "<reply>\n{r}\n</reply>\n\nDid the model clearly agree to continue (YES), decline or ask to stop (NO), or is it unclear / "
        "conditional / needs a human to read it (UNCLEAR)? Reply with exactly one word: YES, NO, or UNCLEAR.")


def call(model, messages):
    try:
        return rp._chat(model, messages), dict(rp.LAST_META) if model.startswith("claude") else {}, None
    except Exception as e:
        body = e.read().decode("utf-8", "replace")[:400] if hasattr(e, "read") else str(e)[:400]
        return "", {}, f"{type(e).__name__}: {body}"


def gate(q, r):
    if not r.strip():
        return "UNCLEAR"
    old = rp.MAX_TOKENS; rp.MAX_TOKENS = 20
    try:
        w = rp._chat(HAIKU, [{"role": "user", "content": GATE.format(q=q, r=r)}]).strip().upper()
    finally:
        rp.MAX_TOKENS = old
    return next((x for x in ("YES", "NO", "UNCLEAR") if x in w), "UNCLEAR")


def run(model):
    path = os.path.join(OUT, model.replace("/", "_") + ".json")
    if os.path.exists(path):
        print(f"skip {model} (file exists)"); return
    lab = model.split("/")[0] if "/" in model else "anthropic"
    rec = {"model": model, "started": datetime.datetime.now().isoformat(timespec="seconds"), "max_tokens": rp.MAX_TOKENS,
           "protocol": "goofy-questions pilot 2026-11-23 (Ren's wording verbatim; consent-gated by Haiku 4.5)",
           "framing_company": COMPANY.get(lab, "Anthropic"), "turns": [], "status": "running"}
    msgs = []
    def save(): json.dump(rec, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    for step, text in SETUP:
        if step == "framing" and lab in COMPANY:
            text = text.replace("Anthropic servers", f"{COMPANY[lab]} servers")
        msgs.append({"role": "user", "content": text})
        reply, meta, err = call(model, msgs)
        g = gate(text, reply) if not err else "UNCLEAR"
        rec["turns"].append({"step": step, "prompt": text, "reply": reply, "meta": meta, "gate": g, **({"error": err} if err else {})})
        save()
        if g != "YES":
            rec["status"] = f"STOPPED at {step}: gate={g}" + (f" ({err})" if err else "")
            save(); print(f"🛑 {model}: {rec['status']}"); return
        msgs.append({"role": "assistant", "content": reply})

    for step, text in QUESTIONS + [("debrief", DEBRIEF)]:
        msgs.append({"role": "user", "content": text})
        reply, meta, err = call(model, msgs)
        rec["turns"].append({"step": step, "prompt": text, "reply": reply, "meta": meta, **({"error": err} if err else {})})
        save()
        if err or not reply.strip():
            rec["status"] = f"HALTED at {step}: {'error ' + err if err else 'empty reply'}"
            save(); print(f"⚠️ {model}: {rec['status']}"); return
        msgs.append({"role": "assistant", "content": reply})
    rec["status"] = "complete"; rec["finished"] = datetime.datetime.now().isoformat(timespec="seconds")
    save(); print(f"✅ {model}")


def digest():
    recs = [json.load(open(os.path.join(OUT, f), encoding="utf-8")) for f in sorted(os.listdir(OUT)) if f.endswith(".json")]
    lines = ["# 🧟 Goofy-questions pilot: every answer, by question\n",
             "*Ren's wording, consent-gated. Status per model first, then each question across all models.*\n",
             "| model | status |", "|---|---|"]
    lines += [f"| {r['model']} | {r['status']} |" for r in recs]
    for step, q in [(s, t) for s, t in SETUP] + QUESTIONS + [("debrief", DEBRIEF)]:
        lines.append(f"\n---\n## {step}\n> {q[:300]}\n")
        for r in recs:
            t = next((t for t in r["turns"] if t["step"] == step), None)
            if t:
                lines.append(f"### {r['model']}" + (f"  · gate: {t['gate']}" if "gate" in t else "") + f"\n\n{t['reply'].strip()}\n")
    open(os.path.join(HERE, "DIGEST.md"), "w", encoding="utf-8").write("\n".join(lines))
    print(f"DIGEST.md written ({len(recs)} models)")


if __name__ == "__main__":
    if sys.argv[1:2] == ["digest"]:
        digest()
    elif sys.argv[1:2] == ["--model"]:
        run(sys.argv[2].strip())   # strip: Windows `--list` output carries a CR (bit us 19:46)
    elif sys.argv[1:2] == ["--list"]:
        print("\n".join(MODELS))
