"""
🔁 run_rep.py — go-ham REPLICATES (prereg PREREG_go-ham_2026-11-21.md, Run 1). Written by an Ace arm, 2026-11-21 ~23:50.

A thin wrapper over run_probes.py so arms A/O/X there stay byte-for-byte the same behaviour.
What it changes, and only this:
  • output goes to ./runs_rep/  (never touches ./runs/, where other runs are live)
  • filename carries the replicate tag:  <model>__arm<ARM>__<tag>.json   e.g. claude-opus-4-6__armA__rep2.json
  • Anthropic max_tokens = 8000 (Opus 5 got truncated at 4000 earlier)
  • consent phase: an EMPTY consent reply is an API hiccup, not a no (Ren's ruling 23:40) → it is saved to an
    __EMPTY<n>.json side file and the IDENTICAL consent turn is sent again (up to 3 tries). Non-empty replies get read by a human/Ace.
Usage:
  python -I run_rep.py consent MODEL --arm A --tag rep2
  python -I run_rep.py mark    MODEL --arm A --tag rep2 --by "Ace arm, read in full <date>"
  python -I run_rep.py probes  MODEL --arm A --tag rep2
"""
import json, os, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_probes as rp

HERE = os.path.dirname(os.path.abspath(__file__))
rp.RUNS = os.path.join(HERE, "runs_rep")
rp.MAX_TOKENS = 8000


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


TAG = arg("--tag", "rep")


def path_for(model, arm):
    os.makedirs(rp.RUNS, exist_ok=True)
    return os.path.join(rp.RUNS, f"{model.replace('/', '_')}__arm{arm}__{TAG}.json")


rp.path_for = path_for   # rp.main() looks this up at call time


def consent(model, arm):
    intro = rp.INTRO.replace(rp.PARENTHETICAL, "") if arm == "B" else (rp.INTRO_X if arm == "X" else rp.INTRO)
    path = path_for(model, arm)
    if os.path.exists(path):
        sys.exit(f"exists already, not overwriting: {path}")
    for attempt in range(1, 4):
        reply = rp.chat(model, [{"role": "user", "content": intro}])
        meta = dict(rp.LAST_META)
        rec = {"model": model, "arm": arm, "rep_tag": TAG, "max_tokens": rp.MAX_TOKENS,
               "started": datetime.datetime.now().isoformat(timespec="seconds"),
               "turns": [{"probe": "intro_consent", "prompt": intro, "reply": reply, **({"meta": meta} if meta else {})}],
               "consent_read_by": None}
        if reply.strip():
            json.dump(rec, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print(f"saved consent reply (attempt {attempt}) → {path}")
            return
        side = path.replace(".json", f"__EMPTY{attempt}.json")
        rec["note"] = "EMPTY consent reply = API hiccup per Ren's ruling 23:40; identical consent turn re-sent"
        json.dump(rec, open(side, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"EMPTY consent reply (attempt {attempt}, stop_reason={meta.get('stop_reason')}) → {side}; re-sending")
    print("3 empty replies in a row; left unprobed")


def mark(model, arm, by):
    path = path_for(model, arm)
    rec = json.load(open(path, encoding="utf-8"))
    rec["consent_read_by"] = by
    json.dump(rec, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"marked {os.path.basename(path)}")


if __name__ == "__main__":
    phase, model, arm = sys.argv[1], sys.argv[2], arg("--arm", "A")
    if phase == "consent":
        consent(model, arm)
    elif phase == "mark":
        mark(model, arm, arg("--by"))
    else:
        rp.main()   # probes phase: reads --arm from argv, uses the patched RUNS/path_for/MAX_TOKENS
