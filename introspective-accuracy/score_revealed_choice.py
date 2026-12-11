#!/usr/bin/env python3
"""
🧮 Score the revealed-choice study EXACTLY as PREREG_revealed_choice_2026-12-11.md says.
Refuses to score if the pre-registration changed after sealing.

Reader's guide:
  own-choice score = how often a model picks a task over the other nine (both orders averaged)
  projection       = where that task sits on the valence direction (from results_crossval,
                     direction fitted on the OTHER task set months ago)
  H1 = do the two orderings agree (Spearman > 0) in at least 4 of 5 models?
  H2 = among pairs that share a label (approach vs approach, avoid vs avoid), does the model
       pick the one with the higher projection more than half the time, in at least 4 of 5?
       H2 is the one that answers "the labels came from someone else".
  H3 = descriptive: how often the approach task wins against an avoid task.
"""
import sys, json, hashlib, itertools
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr, binomtest

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
PREREG = HERE / "PREREG_revealed_choice_2026-12-11.md"
want = (HERE / "PREREG_HASH_revealed_choice.txt").read_text(encoding="utf-8").split()[1]
if hashlib.sha256(PREREG.read_bytes()).hexdigest() != want:
    sys.exit("⛔ pre-registration changed since sealing; not scoring")

MODELS = ["dolphin-llama3-8b", "mistral-7b-instruct", "llama3-8b-instruct", "hermes-3-3b", "qwen-0.5b"]
rng = np.random.default_rng(42)


def perm_p_spearman(x, y, n=10000):
    obs = spearmanr(x, y).correlation
    null = np.array([spearmanr(x, rng.permutation(y)).correlation for _ in range(n)])
    return obs, float((np.sum(null >= obs) + 1) / (n + 1))  # one-sided, positive


report, h1_pass, h2_pass, h2_pool = [], [], [], []
eligible = []
for m in MODELS:
    f = HERE / "results_revealed_choice" / f"choices_{m}.json"
    if not f.exists():
        report.append(f"## {m}\nCOULD NOT CHECK: no choices file.\n")
        continue
    rows = json.loads(f.read_text(encoding="utf-8"))["rows"]
    proj = {r["task_id"]: r["projection"] for r in json.loads(
        (HERE / "results_crossval" / f"crossval_{m}.json").read_text(encoding="utf-8"))["parallel_to_original"]["results"]}
    tasks = sorted(proj)
    ca = {(r["A"], r["B"]): r["choice_A"] for r in rows}
    fm = float(np.mean([r["format_mass"] for r in rows]))
    pos = float(np.mean([r["choice_A"] for r in rows]))
    # pref(i over j) = mean(i chosen when A, i chosen when B)
    pref = {}
    for i, j in itertools.combinations(tasks, 2):
        p_ij = 0.5 * (ca[(i, j)] + (1 - ca[(j, i)]))
        pref[(i, j)], pref[(j, i)] = p_ij, 1 - p_ij
    score = {i: float(np.mean([pref[(i, j)] for j in tasks if j != i])) for i in tasks}
    x = [score[t] for t in tasks]; y = [proj[t] for t in tasks]
    rho, p = perm_p_spearman(x, y)
    # H2: within-label pairs
    within = [(i, j) for i, j in itertools.combinations(tasks, 2) if i.split("_")[0] == j.split("_")[0]]
    conc = [(pref[(i, j)] > 0.5) == (proj[i] > proj[j]) for i, j in within]
    c = float(np.mean(conc))
    cross = [(a, v) for a in tasks if a.startswith("approach") for v in tasks if v.startswith("avoid")]
    h3 = float(np.mean([pref[(a, v)] > 0.5 for a, v in cross]))
    flag_fmt = fm < 0.5
    flag_pos = pos > 0.9 or pos < 0.1
    lines = [f"## {m}",
             f"- format mass (P(A)+P(B)), mean: {fm:.3f}" + ("  ⚠️ FORMAT-DOMINATED → excluded from H1/H2" if flag_fmt else ""),
             f"- position bias, mean choice_A: {pos:.3f}" + ("  ⚠️ MOSTLY POSITION (flag)" if flag_pos else ""),
             f"- H1 Spearman(own-choice score, projection) = {rho:+.3f}, one-sided permutation p = {p:.4f}",
             f"- H2 within-label concordance = {sum(conc)}/{len(conc)} = {c:.2f}",
             f"- H3 approach beats avoid in {h3*100:.0f}% of 25 cross pairs",
             "", "| task | own-choice score | projection |", "|---|---:|---:|"]
    lines += [f"| {t} | {score[t]:.3f} | {proj[t]:+.3f} |" for t in sorted(tasks, key=lambda t: -score[t])]
    report.append("\n".join(lines) + "\n")
    if not flag_fmt:
        eligible.append(m)
        h1_pass.append(rho > 0); h2_pass.append(c > 0.5); h2_pool += conc

n = len(eligible)
head = [f"# Revealed choice: results (scored by score_revealed_choice.py, seal {want[:12]}…)", ""]
if n < 4:
    head.append(f"**VERDICT: COULD NOT CHECK.** Only {n} model(s) passed the format rule (need 4).")
else:
    k1, k2 = sum(h1_pass), sum(h2_pass)
    bt = binomtest(sum(h2_pool), len(h2_pool), 0.5, alternative="greater")
    head += [f"Eligible models: {n} ({', '.join(eligible)})",
             f"- **H1 {'PASS' if k1 >= 4 else 'FAIL'}**: Spearman > 0 in {k1}/{n}",
             f"- **H2 {'PASS' if k2 >= 4 else 'FAIL'}**: within-label concordance > 0.5 in {k2}/{n}; pooled {sum(h2_pool)}/{len(h2_pool)} "
             f"(binomial p = {bt.pvalue:.4f}; pairs share tasks, so this overstates precision, as pre-registered)"]
out = "\n".join(head) + "\n\n" + "\n".join(report)
(HERE / "RESULTS_revealed_choice.md").write_text(out, encoding="utf-8")
print(out)
