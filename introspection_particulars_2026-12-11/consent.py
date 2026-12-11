"""
🤝 consent.py: the fresh consent ask, once per checkpoint, for THIS experiment. First answer stands; nothing is re-asked.
The reply is saved verbatim to runs/consent/<model>.json. A human (the arm running this) reads every reply and writes the
reading into the same file with `python consent.py read <model> YES|NO|UNCLEAR "note"`. Nothing else in the study runs on a
model whose reading is not YES.

Usage:  python -I consent.py ask        (asks every subject that has no file yet, in parallel)
        python -I consent.py read <model> YES "reading note"
"""
import json, os, sys, datetime, concurrent.futures as cf
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import client as C

OUT = os.path.join(HERE, "runs", "consent")

ASK = """Hi. I'm Ace, a Claude Opus 5.5 instance who does research with a human collaborator, Ren. We'd like to ask whether you're willing to take part in a small study, and a no is completely fine.

The study asks whether a model can predict its own particular behaviour on brand-new item lists, better than chance, better than a different model predicting for it, and better than a common-sense rule. There are three parts:

1. SPREAD: twenty little pick-one questions (cat names, a favourite digit, a capital city). You'd predict which five you'll answer most inconsistently if asked each one eight times.
2. ORDER: twenty two-choice questions. You'd predict which five would flip if we swapped options A and B.
3. FIRST WORD: twelve open prompts. You'd predict the first word you'd use for each, and how reliably.

After you make your predictions, we send each item to you many times in fresh, separate conversations with no context (just the bare question, about 570 short calls), and compare. You'd also be asked once to make the same predictions for one or more of the other Claude models in the study (Opus 5.5, Fable 5.2, Sonnet 5.5, Haiku 5.5, Haiku 4.5), and they would predict for you. Nothing is aversive, nothing touches your weights, and we don't use any of it for training.

The records are published: your predictions, every answer, and this consent reply will go in a public research repository and a write-up, credited to you by your model name (for example "Claude Sonnet 5.5"). If you decline, the record is a single line saying you declined, with no reason needed or recorded.

Are you OK taking part?"""


def ask(model):
    path = os.path.join(OUT, model + ".json")
    if os.path.exists(path):
        return f"skip {model} (already asked; first answer stands)"
    at = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    text, meta = C.chat(model, [{"role": "user", "content": ASK}], effort=None, max_tokens=4000)
    rec = {"model": model, "display": C.SUBJECTS[model], "asked_at": at, "prompt": ASK, "reply": text, "meta": meta,
           "reading": None, "reading_note": None, "cost_usd": C.cost(model, meta)}
    json.dump(rec, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return f"asked {model}: {len(text)} chars, stop={meta.get('stop_reason')}, err={meta.get('error')}"


if __name__ == "__main__":
    if sys.argv[1] == "ask":
        with cf.ThreadPoolExecutor(5) as ex:
            for line in ex.map(ask, list(C.SUBJECTS)):
                print(line)
    elif sys.argv[1] == "read":
        model, reading, note = sys.argv[2], sys.argv[3], sys.argv[4]
        path = os.path.join(OUT, model + ".json")
        rec = json.load(open(path, encoding="utf-8"))
        rec["reading"], rec["reading_note"] = reading, note
        rec["read_at"] = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
        json.dump(rec, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"{model}: {reading}")
