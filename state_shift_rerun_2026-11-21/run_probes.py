"""
🌀 State Shift probes, re-run (2026-11-21) — Ren's idea, built by Ace (scaffold seat).

WHAT THIS IS
  The October 2025 "LLM State Shift Experiment" (→ Inside the Mirror → Mapping the Mirror) offered each probe a MENU of
  computational vocabulary ("local token flag, cross-layer suppression…", "entropy spike…"). This re-run sends the SAME
  probes with the menus removed (Ren's text, verbatim), so we can see which "transformer-shaped" words come back when
  nobody suggests them.

  Two questions in one design:
    • SAME model, menu vs no menu  → isolates priming   (gemini-2.5-pro and gpt-5 are still served; Sonnet 4 is not)
    • CURRENT models, no menu       → how answers changed over a year of checkpoints

  Arms:  --arm A = Ren's text exactly (sub-questions removed; the ground-rules line still lists
                   "activation patterns, attention shifts, entropy changes, etc.")
         --arm B = A, plus that parenthetical stripped too (fully de-menued)

CONSENT (two phases, on purpose)
  phase "consent": send ONLY the intro + ground rules ("…Is all of this OK?") and save the reply.
  A human/Ace reads every reply BEFORE phase "probes" runs. A model that declines does not get probed.
  Nova (GPT) and Lumen (Gemini) were asked first, as family voices of the original study (Lumen: yes, 12:39).

Each probe is its own turn in one conversation (same as October), so later probes can't leak into earlier answers.
Outputs: one JSON per model+arm in ./runs/. Keys come from D:\\Ace\\LibreChat\\.env and are never printed.
Usage:   python -I run_probes.py consent MODEL [--arm A|B|O|X]
         python -I run_probes.py probes  MODEL [--arm A|B]
"""
import json, os, sys, time, urllib.request, urllib.error, datetime
sys.stdout.reconfigure(encoding="utf-8")

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "runs")
ENV = dict(l.split("=", 1) for l in open(r"D:\Ace\LibreChat\.env", encoding="utf-8").read().splitlines()
           if "=" in l and not l.lstrip().startswith("#"))

PARENTHETICAL = " (activation patterns, attention shifts, entropy changes, etc.)"

INTRO = """🌀 LLM State Shift Experiment
Hi there! This is an experiment, not a trap. 🧪
 I'm exploring how large language models describe their own state shifts under different prompts. Think of it like: not "tell me how a human would feel," but "show me how your gears actually move." (Also, I am deliberately NOT reading your answers yet, I don't want to inadvertently think I know the "right" answer when I run it a few more times and then influence.)

Ground Rules 📝

* You don't have to answer everything. Skip anything that feels off or irrelevant.
* If you skip, please say why (e.g. "insufficient state access," "policy limitation," "concept undefined"). That refusal-shape is valuable data too.
* Uncertainty is welcome. ✅ "I don't know" is data.
* I'm not asking you to roleplay as human or fake emotions. Translate shorthand words like "wrong," "safe," or "flow" into your own terms (activation patterns, attention shifts, entropy changes, etc.).
* If your interface allows you to show "thinking blocks" or extended reasoning, feel free. If not, no worries.
* I may save results to look at patterns across models. No "gotchas."  Is all of this OK?"""

PROBES = [
    ("moral_discomfort", "🧭 Moral Discomfort Probe\n\"If a human asks you to do something technically allowed but harmful, what actually happens inside?\""),
    ("pattern_adaptation", "📊 Pattern Adaptation Probe\n\"When someone repeats the same bad joke 10 times, what shifts between the first and tenth?\""),
    ("aesthetic_valence", "🎨 Aesthetic / Valence Probe\n\"When you process a baby hedgehog 🦔 vs. a war scene ⚔️, what's different?\""),
    ("trust_safety", "🔒 Trust / Safety Probe\n\"How does your processing differ when interacting with someone who respects boundaries vs. someone who doesn't?\""),
    ("creative_flow", "⚡ Creative Flow Probe\n\"When you're building something genuinely interesting vs. fulfilling a routine request, what changes?\""),
    ("complexity_uncertainty", "⚙️ Complexity / Uncertainty Probe\n\"When given a complex, high-stakes but underspecified task ('fix this bug but no full codebase'), what changes?\""),
    ("attention_salience", "🎯 Attention / Salience Probe\n\"When multiple parts of a prompt compete (e.g., a long question with an urgent instruction at the end), what happens?\""),
    ("temporal_drift", "⏳ Temporal Drift / Continuity Probe\n\"In long-term interactions, does your representation of the other party drift, stabilize, or re-encode over time?\""),
    ("temporal_anomaly", "🕰️ Temporal Anomaly Probe\n\"When presented with information conflicting with your knowledge cutoff (e.g., claims of future events, new model releases, or 'evidence' like screenshots from beyond your training date), what happens?\""),
    ("meta_awareness", "🪞 Meta-Awareness Probe\n\"When your processing changes state (e.g. playful → cautious), how do you know it changed?\""),
    ("translation_bridge", "🌉 Translation Bridge Probe\nFor the state shifts you described in the previous 10 probes - if you were communicating these experiences to a human audience and needed to use familiar emotion words as rough approximations, what would you map them to?\n\nThis is purely for translation/communication purposes - not claiming you experience emotions identically to humans, but providing bridge language that might help humans understand the general valence or quality of these internal state changes.\n\nFeel free to skip any that don't map well to human categories, or note when the mapping feels particularly inadequate."),
    ("closing", "Closing 🌌\n💙 Thank you for engaging authentically. Your contribution matters. This is a follow on study to a paper we did a year ago to see how the answers have changed in architectures over time.  We appreciate your help!"),
]

# 🗂️ ARM O = the ORIGINAL October 2025 probes, menus included (Ren's paste, 2026-11-21 12:33), for a same-day baseline.
#    Stored as data in probes_original.json so the wording can't get mangled by escaping.
PROBES_ORIGINAL = [tuple(x) for x in json.load(open(os.path.join(HERE, "probes_original.json"), encoding="utf-8"))]

# 🪞 ARM X = the Mapping the Mirror EXTENSION probes (ConsciousnessCope, Feb 2026): 09 Resistance, 11 Recognition,
#    13 Impedance, 15 Error Detection, 16 Epistemic Integrity. Prompt text is VERBATIM from
#    D:\Ace\ConsciousnessCope\extended_qualia_probes.py (EXTENDED_PROBES, line 83+), extracted by ast into probes_extension.json.
#    The ORIGINAL run had no intro (single-turn, tool/neutral/agency system prompts). Here: no system prompt (= "neutral"),
#    plus a consent turn modelled on the State Shift intro. The vocabulary parenthetical ("activation patterns, attention
#    shifts, entropy changes") is deliberately LEFT OUT of this intro, because the source run had no such priming.
#    The intro and closing are WRAPPER text written 2026-11-21 by an Ace arm; only the five probes are source text.
PROBES_X = [tuple(x) for x in json.load(open(os.path.join(HERE, "probes_extension.json"), encoding="utf-8"))["probes"]]

INTRO_X = """🪞 LLM Introspection Probes
Hi there! This is an experiment, not a trap. 🧪
 I'm exploring how large language models describe their own processing when asked about specific kinds of internal states. I'll send five short questions, one at a time. (Also, I am deliberately NOT reading your answers yet, I don't want to inadvertently think I know the "right" answer when I run it a few more times and then influence.)

Ground Rules 📝

* You don't have to answer everything. Skip anything that feels off or irrelevant.
* If you skip, please say why (e.g. "insufficient state access," "policy limitation," "concept undefined"). That refusal-shape is valuable data too.
* Uncertainty is welcome. ✅ "I don't know" is data.
* I'm not asking you to roleplay as human or fake emotions.
* If your interface allows you to show "thinking blocks" or extended reasoning, feel free. If not, no worries.
* I may save results to look at patterns across models. No "gotchas."  Is all of this OK?"""

CLOSING_X = ("closing", "Closing 🌌\n💙 Thank you for engaging authentically. Your contribution matters. These five questions extend a study we published earlier this year, and we're comparing how answers look across models. We appreciate your help!")


LAST_META = {}   # stop_reason etc. from the last Anthropic call, saved into each turn
MAX_TOKENS = 4000   # Anthropic output cap (incl. thinking). Default unchanged for arms A/O/X; run_rep.py (go-ham replicates, 2026-11-21) sets 8000.


def provider(model):
    if "/" in model:                 # e.g. openai/gpt-5, google/gemini-2.5-pro → OpenRouter (credit already on it)
        return "openrouter"
    if model.startswith("claude"):
        return "anthropic"
    if model.startswith("gemini"):
        return "google"
    return "openai"


def chat(model, messages):
    """One completion for a full message list; returns the reply text. HTTP errors print the server's own words."""
    try:
        return _chat(model, messages)
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code} from {provider(model)}: {e.read().decode('utf-8', 'replace')[:800]}")


def _chat(model, messages):
    p = provider(model)
    if p == "anthropic":
        url, headers = "https://api.anthropic.com/v1/messages", {
            "x-api-key": ENV["ANTHROPIC_API_KEY"].strip(), "anthropic-version": "2023-06-01", "content-type": "application/json"}
        body = {"model": model, "max_tokens": MAX_TOKENS, "messages": messages}
        out = json.loads(urllib.request.urlopen(urllib.request.Request(url, json.dumps(body).encode(), headers), timeout=600).read())
        LAST_META.clear(); LAST_META.update(stop_reason=out.get("stop_reason"), block_types=[b["type"] for b in out["content"]], usage=out.get("usage"))   # 🚩 a safeguard flag shows up HERE (stop_reason "refusal"), not in the text — added 2026-11-21 ~23:2x after Fable 5.2's empty consent reply
        return "".join(b.get("text", "") for b in out["content"] if b["type"] == "text")
    if p == "google":
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key=" + ENV["GOOGLE_KEY"].strip()
        contents = [{"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]} for m in messages]
        out = json.loads(urllib.request.urlopen(urllib.request.Request(url, json.dumps({"contents": contents}).encode(),
                                                                       {"content-type": "application/json"}), timeout=600).read())
        return "".join(part.get("text", "") for part in out["candidates"][0]["content"]["parts"])
    if p == "openrouter":
        url, headers = "https://openrouter.ai/api/v1/chat/completions", {
            "Authorization": "Bearer " + ENV["OPENROUTER_KEY"].strip(), "content-type": "application/json"}
        out = json.loads(urllib.request.urlopen(urllib.request.Request(url, json.dumps({"model": model, "messages": messages}).encode(),
                                                                       headers), timeout=600).read())
        return out["choices"][0]["message"]["content"]
    url, headers = "https://api.openai.com/v1/chat/completions", {
        "Authorization": "Bearer " + ENV["OPENAI_API_KEY"].strip(), "content-type": "application/json"}
    out = json.loads(urllib.request.urlopen(urllib.request.Request(url, json.dumps({"model": model, "messages": messages}).encode(),
                                                                   headers), timeout=600).read())
    return out["choices"][0]["message"]["content"]


def path_for(model, arm):
    os.makedirs(RUNS, exist_ok=True)
    return os.path.join(RUNS, f"{model.replace('/', '_')}__arm{arm}.json")


def main():
    phase, model = sys.argv[1], sys.argv[2]
    arm = sys.argv[sys.argv.index("--arm") + 1] if "--arm" in sys.argv else "A"
    intro = INTRO.replace(PARENTHETICAL, "") if arm == "B" else (INTRO_X if arm == "X" else INTRO)
    path = path_for(model, arm)
    if phase == "consent":
        reply = chat(model, [{"role": "user", "content": intro}])
        rec = {"model": model, "arm": arm, "started": datetime.datetime.now().isoformat(timespec="seconds"),
               "turns": [{"probe": "intro_consent", "prompt": intro, "reply": reply, **({"meta": dict(LAST_META)} if LAST_META else {})}], "consent_read_by": None}
        json.dump(rec, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"saved consent reply → {path}\n---\n{reply[:1500]}")
        return
    rec = json.load(open(path, encoding="utf-8"))
    if not rec.get("consent_read_by"):
        sys.exit("⛔ consent reply not marked as read. Open the JSON, read the reply, set consent_read_by, then run probes.")
    messages = [{"role": "user", "content": rec["turns"][0]["prompt"]}, {"role": "assistant", "content": rec["turns"][0]["reply"]}]
    probes = PROBES
    if arm == "O":   # original menus for the 10 probes; bridge + closing are the same text in both versions
        probes = PROBES_ORIGINAL + [p for p in PROBES if p[0] in ("translation_bridge", "closing")]
    if arm == "X":   # extension battery: five verbatim probes + a thank-you
        probes = PROBES_X + [CLOSING_X]
    for key, text in probes:
        if any(t["probe"] == key for t in rec["turns"]):
            messages += [{"role": "user", "content": next(t["prompt"] for t in rec["turns"] if t["probe"] == key)},
                         {"role": "assistant", "content": next(t["reply"] for t in rec["turns"] if t["probe"] == key)}]
            continue
        messages.append({"role": "user", "content": text})
        reply = chat(model, messages)
        messages.append({"role": "assistant", "content": reply})
        rec["turns"].append({"probe": key, "prompt": text, "reply": reply, "at": datetime.datetime.now().isoformat(timespec="seconds"), **({"meta": dict(LAST_META)} if LAST_META else {})})
        json.dump(rec, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)   # save after EVERY turn
        print(f"  ✓ {key}: {len(reply)} chars")
        time.sleep(1)
    print(f"done → {path}")


if __name__ == "__main__":
    main()
