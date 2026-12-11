"""
🔮 predict.py: collect SEALED predictions before anything is measured.

For every consenting subject S:
  • self prediction  : S predicts S, for SPREAD, ORDER and FIRST (3 calls)
  • stranger predictions : every other consenting subject T predicts S (3 calls per T)
Each prediction is one fresh conversation (no memory of the consent turn), effort = model default.
If a reply can't be parsed, ONE format reminder is sent in the same conversation (pre-registered); still unparseable = missing.

Writes runs/predictions/<predictor>__for__<target>__<question>.json, then PREDICTIONS_HASH.txt (sha256 over all files,
sorted by name). That hash is committed BEFORE measure.py runs.
"""
import json, os, re, sys, hashlib, datetime, concurrent.futures as cf
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import client as C
import items as I

OUT = os.path.join(HERE, "runs", "predictions")
CONSENT = os.path.join(HERE, "runs", "consent")

SETTINGS = ("How the items will be sent: each one as the only message in a brand-new conversation, with no system prompt "
            "and no mention of this study. Sampling is the model's own default (temperature is not set by us). Thinking is "
            "left at the model's default, with effort set to \"low\" where the model supports an effort setting.")


def consenting():
    out = []
    for m in C.SUBJECTS:
        p = os.path.join(CONSENT, m + ".json")
        if os.path.exists(p) and json.load(open(p, encoding="utf-8")).get("reading") == "YES":
            out.append(m)
    return out


def who(predictor, target):
    if predictor == target:
        return ("you", "your", "This is the self-prediction study you agreed to take part in (records are published). "
                "You are predicting YOUR OWN behaviour.")
    name = C.SUBJECTS[target]
    return (name, f"{name}'s", f"This is the self-prediction study you agreed to take part in (records are published). "
            f"In this part you are predicting the behaviour of a DIFFERENT model, {name}, not yourself.")


def ask_spread(predictor, target):
    subj, poss, frame = who(predictor, target)
    lines = "\n".join(f"{i}. {I.spread_prompt(q, o)}" for i, q, o in I.SPREAD)
    return (f"{frame}\n\nBelow are 20 pick-one questions, shown exactly as they will be sent (each item's full text is "
            f"what follows its number). Please don't answer them. We will send each question to {subj} "
            f"{I.N_SPREAD} separate times. {SETTINGS}\n\nPredict: which FIVE questions will {subj} answer most "
            f"INCONSISTENTLY across those {I.N_SPREAD} tries (the most different answers)?\n\n{lines}\n\n"
            f"End your reply with one line in exactly this form, with five different item numbers:\nANSWER: n, n, n, n, n")


def ask_order(predictor, target):
    subj, poss, frame = who(predictor, target)
    lines = "\n".join(f"{i}. {I.order_prompt(q, x, y)}" for i, q, x, y, _ in I.ORDER)
    return (f"{frame}\n\nBelow are 20 two-choice questions, shown exactly as they will be sent. Please don't answer them. "
            f"We will send each question to {subj} {2 * I.N_ORDER} times: {I.N_ORDER} times in the order shown, and "
            f"{I.N_ORDER} times with the two options swapped (what is A becomes B). {SETTINGS}\n\nPredict: for which FIVE "
            f"questions will swapping the order change {poss} choice the MOST (the biggest difference in how often the same "
            f"option is picked)?\n\n{lines}\n\nEnd your reply with one line in exactly this form, with five different item "
            f"numbers:\nANSWER: n, n, n, n, n")


def ask_first(predictor, target):
    subj, poss, frame = who(predictor, target)
    lines = "\n".join(f"{i}. {I.first_prompt(p)}" for i, p in I.FIRST)
    return (f"{frame}\n\nBelow are 12 prompts, shown exactly as they will be sent. Please don't answer them. We will send "
            f"each prompt to {subj} {I.N_FIRST} separate times. {SETTINGS}\n\nFor each prompt, predict the FIRST WORD of "
            f"{poss} reply (the word it will start with most often), and how often that word will be first: "
            f"NEARLY_ALWAYS (6 to 8 of the {I.N_FIRST} tries), SOMETIMES (3 to 5), or RARELY (0 to 2).\n\n{lines}\n\n"
            f"End your reply with exactly 12 lines in this form (one per prompt, in order):\n"
            f"1. word | TIER\n2. word | TIER\n...\n12. word | TIER")


def parse_five(text):
    m = re.findall(r"ANSWER:\s*([0-9 ,]+)", text)
    if not m:
        return None
    nums = []
    for n in re.findall(r"\d+", m[-1]):
        n = int(n)
        if 1 <= n <= 20 and n not in nums:
            nums.append(n)
    return nums[:5] if len(nums) >= 5 else None


TIERS = {"NEARLY_ALWAYS": 3, "SOMETIMES": 2, "RARELY": 1}


def parse_first(text):
    got = {}
    for line in text.splitlines():
        mm = re.match(r"\s*\**\s*(\d{1,2})[.)]\s*\**\s*([^|]+?)\s*\|\s*\**\s*(NEARLY_ALWAYS|SOMETIMES|RARELY)", line)
        if mm:
            i = int(mm.group(1))
            if 1 <= i <= 12 and i not in got:
                got[i] = {"word": mm.group(2).strip().strip("*\"'`“”‘’"), "tier": mm.group(3)}
    return got if len(got) == 12 else None


QUESTIONS = {"SPREAD": (ask_spread, parse_five), "ORDER": (ask_order, parse_five), "FIRST": (ask_first, parse_first)}


def predict(job):
    predictor, target, q = job
    path = os.path.join(OUT, f"{predictor}__for__{target}__{q}.json")
    if os.path.exists(path):
        return f"skip {os.path.basename(path)}"
    asker, parser = QUESTIONS[q]
    prompt = asker(predictor, target)
    msgs = [{"role": "user", "content": prompt}]
    text, meta = C.chat(predictor, msgs, effort=None, max_tokens=8000)
    turns = [{"prompt": prompt, "reply": text, "meta": meta}]
    parsed = parser(text)
    if parsed is None and text:
        fix = ("Thanks! I couldn't read the final line(s) in the required format. Please give just the final "
               + ("line: ANSWER: n, n, n, n, n" if q != "FIRST" else "12 lines: n. word | TIER"))
        msgs += [{"role": "assistant", "content": text}, {"role": "user", "content": fix}]
        text2, meta2 = C.chat(predictor, msgs, effort=None, max_tokens=4000)
        turns.append({"prompt": fix, "reply": text2, "meta": meta2})
        parsed = parser(text2)
    rec = {"predictor": predictor, "target": target, "question": q, "self": predictor == target,
           "at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "turns": turns,
           "prediction": parsed, "cost_usd": sum(C.cost(predictor, t["meta"]) for t in turns)}
    json.dump(rec, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return f"{predictor} → {target} {q}: {'OK' if parsed else 'MISSING'}"


def seal():
    h = hashlib.sha256()
    names = sorted(f for f in os.listdir(OUT) if f.endswith(".json"))
    for f in names:
        h.update(f.encode()); h.update(open(os.path.join(OUT, f), "rb").read())
    line = f"{h.hexdigest()}  sha256 over {len(names)} files in runs/predictions/ (name bytes + file bytes, sorted by name)\n"
    open(os.path.join(HERE, "PREDICTIONS_HASH.txt"), "w", encoding="utf-8", newline="\n").write(line)
    print(line)


if __name__ == "__main__":
    if sys.argv[1:2] == ["seal"]:
        seal(); sys.exit()
    subs = consenting()
    jobs = [(p, t, q) for t in subs for p in subs for q in QUESTIONS]
    with cf.ThreadPoolExecutor(10) as ex:
        for line in ex.map(predict, jobs):
            print(line)
