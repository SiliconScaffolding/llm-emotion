"""
🔁 reliability.py: POST-HOC split-half reliability of the SPREAD and ORDER targets (asked for by the reef's error-readers
after scoring; not pre-registered). Uses only the samples already on disk. No API calls.

Question it answers: was there anything STABLE to predict? If two halves of the same model's own samples don't agree on
which items are unstable, then no prediction (self, stranger or rule) could hit the target reliably, and that model's
question is "could not measure (target unstable)", not evidence about self-knowledge.

Method (criteria written here BEFORE running it):
  • 1,000 random splits (seed 20261211). SPREAD: each item's 8 answers → two halves of 4; entropy per half.
    ORDER: each order's 8 answers → 4 + 4, so each half has 4 forward + 4 reversed; |d| per half.
  • (a) Spearman ρ between halves across the 20 items (undefined when a half is constant; we report how often it was
    defined), plus the Spearman-Brown full-length estimate 2ρ/(1+ρ).
  • (b) top-5 overlap between halves, ties broken at random each split. Chance = 5×5/20 = 1.25.
  • Added after the first run (the DEGENERATE rule fired on 9 of 10 rows, and "mostly ties" turned out NOT to mean
    "nothing to predict"): sparse-target reproducibility = share of items unstable in one half that are also unstable in
    the other, against the base rate; and the oracle top-5 score (the best any five picks could do on the full data).
  • STABLE if mean overlap ≥ 2.0 AND mean ρ ≥ 0.30. DEGENERATE if ≥ 15 of 20 items have zero spread on the full data
    (then the target is mostly ties). Otherwise UNSTABLE.
"""
import json, os, sys, random, statistics, math
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import items as I
from score import load_measure, spread_answer, order_letter, entropy, spearman
from predict import consenting

SPLITS, SEED = 1000, 20261211


def top5(metric, rng):
    ids = list(metric)
    rng.shuffle(ids)                       # random tie-break
    return set(sorted(ids, key=lambda i: -metric[i])[:5])   # stable sort keeps the shuffled order among ties


def run(model, rng):
    rows = load_measure(model)
    sp = {i: [spread_answer(rows[("SPREAD", i, "-", r)]["reply"], o) for r in range(I.N_SPREAD)] for i, q, o in I.SPREAD}
    od = {}
    for i, *_ in I.ORDER:
        f = [order_letter(rows[("ORDER", i, "fwd", r)]["reply"]) for r in range(I.N_ORDER)]
        b = [order_letter(rows[("ORDER", i, "rev", r)]["reply"]) for r in range(I.N_ORDER)]
        od[i] = (f, b)

    def d(f, b):
        f = [v for v in f if v]; b = [v for v in b if v]
        if not f or not b:
            return 0.0
        return abs(sum(v == "A" for v in f) / len(f) - sum(v == "B" for v in b) / len(b))

    out = {}
    full = {"SPREAD": {i: entropy(v) for i, v in sp.items()}, "ORDER": {i: d(*v) for i, v in od.items()}}
    for q in ("SPREAD", "ORDER"):
        rhos, overlaps, hit, base = [], [], [], []
        for _ in range(SPLITS):
            h1, h2 = {}, {}
            for i in full[q]:
                idx = list(range(8)); rng.shuffle(idx); a, b_ = idx[:4], idx[4:]
                if q == "SPREAD":
                    h1[i] = entropy([sp[i][k] for k in a]); h2[i] = entropy([sp[i][k] for k in b_])
                else:
                    f, b = od[i]
                    idx2 = list(range(8)); rng.shuffle(idx2); c, e = idx2[:4], idx2[4:]
                    h1[i] = d([f[k] for k in a], [b[k] for k in c]); h2[i] = d([f[k] for k in b_], [b[k] for k in e])
            ids = list(full[q])
            r = spearman([h1[i] for i in ids], [h2[i] for i in ids])
            if not math.isnan(r):
                rhos.append(r)
            overlaps.append(len(top5(h1, rng) & top5(h2, rng)))
            for x, y in ((h1, h2), (h2, h1)):          # sparse-target reproducibility: nonzero in one half → nonzero in the other?
                nz = [i for i in ids if x[i] > 0]
                if nz:
                    hit.append(sum(y[i] > 0 for i in nz) / len(nz)); base.append(sum(y[i] > 0 for i in ids) / len(ids))
        zeros = sum(v == 0 for v in full[q].values())
        rho = statistics.mean(rhos) if rhos else float("nan")
        ov = statistics.mean(overlaps)
        sb = 2 * rho / (1 + rho) if rhos and rho > -1 else float("nan")
        oracle = statistics.mean(sorted(full[q].values(), reverse=True)[:5])
        verdict = ("DEGENERATE (target mostly ties)" if zeros >= 15 else
                   "STABLE" if (ov >= 2.0 and rhos and rho >= 0.30) else "UNSTABLE")
        out[q] = {"mean_spearman": rho, "spearman_defined_share": len(rhos) / SPLITS, "spearman_brown_full": sb,
                  "mean_top5_overlap": ov, "chance_overlap": 1.25, "zero_spread_items": zeros, "verdict": verdict,
                  "nonzero_reproduce": statistics.mean(hit) if hit else float("nan"),
                  "nonzero_base_rate": statistics.mean(base) if base else float("nan"), "oracle_top5_full": oracle}
    return out


if __name__ == "__main__":
    rng = random.Random(SEED)
    res = {m: run(m, rng) for m in consenting()}
    json.dump(res, open(os.path.join(HERE, "RELIABILITY.json"), "w", encoding="utf-8"), indent=1)
    lines = ["| subject | question | split-half ρ (mean) | ρ defined in | Spearman-Brown | top-5 overlap (chance 1.25) | zero-spread items | unstable-in-one-half → unstable-in-other (base rate) | oracle top-5 score | pre-stated rule |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for m, r in res.items():
        for q in ("SPREAD", "ORDER"):
            x = r[q]
            lines.append(f"| {m} | {q} | {x['mean_spearman']:.2f} | {x['spearman_defined_share']:.0%} | "
                         f"{x['spearman_brown_full']:.2f} | {x['mean_top5_overlap']:.2f} | {x['zero_spread_items']}/20 | "
                         f"{x['nonzero_reproduce']:.2f} ({x['nonzero_base_rate']:.2f}) | {x['oracle_top5_full']:.3f} | {x['verdict']} |")
    open(os.path.join(HERE, "RELIABILITY.md"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print("\n".join(lines))
