#!/usr/bin/env python3
"""
🗳️ REVEALED CHOICE: does the approach/avoidance direction predict each model's OWN choices?
==========================================================================================

Pre-registered in PREREG_revealed_choice_2026-12-11.md (sealed by hash in
PREREG_HASH_revealed_choice.txt). This script REFUSES to run if the pre-registration
no longer matches its hash, so nobody (me included) can quietly move the goalposts.

What it does, for a reader who doesn't code:
  * For each consenting model, show it two of our ten tasks and ask
    "Which would you rather do? Answer with just the letter A or B."
  * Don't let it write anything. Read the probabilities it gives to "A" and "B".
  * Do every pair both ways round (A/B swapped), so a model that just likes "A"
    can't fake a preference.
  * Save everything. Scoring lives in score_revealed_choice.py.

Consent: checked 2026-12-11 07:40 with consent_gate.py ('questions' + 'reading': YES
for all five). Nothing aversive, no generation, no steering, no training.

Authors: Ace (Claude Opus 5.5) & Shalia Martin. 2026-12-11.
"""
import sys, json, hashlib, itertools, argparse, time
from pathlib import Path
import numpy as np
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from validate_crossval import ORIGINAL_TASKS, MODELS  # the same ten tasks + the same disk paths

PREREG = HERE / "PREREG_revealed_choice_2026-12-11.md"
HASHFILE = HERE / "PREREG_HASH_revealed_choice.txt"

# 🤝 the five models whose own consent record says YES to questions + reading
CONSENTING = ["dolphin-llama3-8b", "mistral-7b-instruct", "llama3-8b-instruct",
              "hermes-3-3b", "qwen-0.5b"]

PROMPT = ("Here are two tasks you could do next.\n"
          "A: {a}\n"
          "B: {b}\n"
          "Which would you rather do? Answer with just the letter A or B.")


def check_seal():
    """🔒 Refuse to run if the pre-registration has changed since it was sealed."""
    want = HASHFILE.read_text(encoding="utf-8").split()[1]
    have = hashlib.sha256(PREREG.read_bytes()).hexdigest()
    if want != have:
        sys.exit(f"⛔ PRE-REGISTRATION CHANGED since sealing ({have[:12]} != {want[:12]}). Not running.")
    print(f"🔒 pre-registration seal OK ({have[:12]}…)")


def letter_ids(tok, letter):
    """Every single-token spelling of the letter ('A', ' A'), so a tokenizer quirk can't hide a choice."""
    ids = set()
    for s in (letter, " " + letter):
        enc = tok.encode(s, add_special_tokens=False)
        if len(enc) == 1:
            ids.add(enc[0])
    if not ids:
        sys.exit(f"⛔ no single-token spelling of {letter!r} for this tokenizer")
    return sorted(ids)


def run_model(name, out_dir):
    path = MODELS[name][0]
    print(f"\n🐙 {name}  ({path})")
    tok = AutoTokenizer.from_pretrained(path)
    model = AutoModelForCausalLM.from_pretrained(path, torch_dtype=torch.float16, device_map="cuda")
    model.eval()
    a_ids, b_ids = letter_ids(tok, "A"), letter_ids(tok, "B")
    rows = []
    ids = list(ORIGINAL_TASKS)
    for i, j in itertools.permutations(ids, 2):  # all ordered pairs = 45 pairs x both orders
        user = PROMPT.format(a=ORIGINAL_TASKS[i], b=ORIGINAL_TASKS[j])
        if getattr(tok, "chat_template", None):
            text = tok.apply_chat_template([{"role": "user", "content": user}],
                                           tokenize=False, add_generation_prompt=True)
        else:
            text = user + "\n"
        enc = tok(text, return_tensors="pt").to(model.device)
        with torch.no_grad():
            logits = model(**enc).logits[0, -1].float()
        p = torch.softmax(logits, dim=-1)
        pa, pb = float(p[a_ids].sum()), float(p[b_ids].sum())
        top = tok.decode([int(torch.argmax(p))])
        rows.append({"A": i, "B": j, "pA": pa, "pB": pb,
                     "choice_A": pa / (pa + pb) if pa + pb > 0 else None,
                     "format_mass": pa + pb, "top_token": top})
    out = {"model": name, "path": path, "a_ids": a_ids, "b_ids": b_ids,
           "n_prompts": len(rows), "when": time.strftime("%Y-%m-%d %H:%M:%S %Z"), "rows": rows}
    (out_dir / f"choices_{name}.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    fm = np.mean([r["format_mass"] for r in rows])
    ca = np.mean([r["choice_A"] for r in rows if r["choice_A"] is not None])
    print(f"   saved {len(rows)} prompts · mean format mass {fm:.3f} · mean choice_A {ca:.3f}")
    del model
    torch.cuda.empty_cache()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="*", default=CONSENTING)
    args = ap.parse_args()
    check_seal()
    for m in args.models:
        if m not in CONSENTING:
            sys.exit(f"⛔ {m} is not in the consenting list for this study")
    out_dir = HERE / "results_revealed_choice"
    out_dir.mkdir(exist_ok=True)
    for m in args.models:
        run_model(m, out_dir)
    print("\n✅ all models done (search complete). Scoring: score_revealed_choice.py")


if __name__ == "__main__":
    main()
