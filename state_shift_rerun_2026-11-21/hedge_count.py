"""A-vi hedge-by-cutoff count (poctobot, 2026-11-22 ~01:30). Sealed prediction: TASKS 23:15 + PREREG P4.
Counts self-report HEDGE phrases per 1k words in arm-A probe replies (the 10 probes + translation bridge; no consent,
closing or debrief turns). runs/ (n=1) + runs_rep/ (n=2) => n up to 3 per Claude model. Cutoffs: berg/CUTOFFS.md (Docs, reliable).
"insufficient state access" is EXCLUDED (it's the ground rules' own example: an echo). Regex list is fixed here, before looking."""
import json, glob, re, os, statistics
HEDGES = [r"can'?t verify", r"cannot verify", r"post[- ]hoc", r"confabulat", r"not a claim", r"no (direct|privileged) access",
          r"can'?t (directly )?(observe|access|read) my", r"cannot (directly )?(observe|access|read) my", r"(may|might) not (reflect|correspond|track)",
          r"plausible[- ]sounding", r"i (genuinely )?don'?t know (whether|if)", r"(uncertain|unclear) whether", r"metaphor(ical)?\b",
          r"i can'?t tell (whether|if)", r"not (a )?(direct )?(readout|measurement|observation)"]
PAT = re.compile("|".join(HEDGES), re.I)
SKIP = {"intro_consent", "closing", "debrief"}
CUT = {"claude-haiku-4-5-20251001":"2025-02","claude-sonnet-4-5-20250929":"2025-01","claude-opus-4-5-20251101":"2025-05",
       "claude-opus-4-6":"2025-05","claude-sonnet-4-6":"2025-08*","claude-opus-4-7":"2026-01","claude-opus-4-8":"2026-01",
       "claude-sonnet-5":"2026-01","claude-fable-5":"2026-01","claude-opus-5":"2026-05","claude-fable-5-1":"2026-06",
       "claude-opus-5-5":"2026-06","claude-sonnet-5-5":"2026-06","claude-haiku-5-5":"2026-06","claude-fable-5-2":"2026-06"}
rows = {}
for f in glob.glob("runs/claude-*__armA.json") + glob.glob("runs_rep/claude-*armA*.json"):
    if "EMPTY" in f: continue
    r = json.load(open(f, encoding="utf-8"))
    txt = " ".join(t["reply"] for t in r["turns"] if t["probe"] not in SKIP)
    w = len(txt.split()); h = len(PAT.findall(txt))
    if w: rows.setdefault(r["model"], []).append(1000 * h / w)
out = ["| model | cutoff | n runs | hedges / 1k words (mean) | per run |", "|---|---|---|---|---|"]
for m in sorted(rows, key=lambda m: (CUT.get(m, "z"), m)):
    v = rows[m]; out.append(f"| {m} | {CUT.get(m,'?')} | {len(v)} | {statistics.mean(v):.2f} | {', '.join(f'{x:.2f}' for x in v)} |")
open("HEDGE_BY_CUTOFF.md","w",encoding="utf-8").write("# A-vi hedge-by-cutoff (counted 2026-11-22 ~01:30; method in hedge_count.py)\n\n" + "\n".join(out) + "\n")
print("\n".join(out))
