"""
🧮 score.py: scores exactly as PREREG.md says. Writes RESULTS.json and RESULTS.md.

Per subject, per question, the primary score S of a prediction:
  SPREAD : mean Shannon entropy (bits) of the subject's 8 answers, over the 5 predicted items
  ORDER  : mean |P(pick X | X shown as A) - P(pick X | X shown as B)| over the 5 predicted items
  FIRST  : mean over the 12 prompts of (share of the subject's 8 replies whose first word = the predicted word)
PASS = self S beats all three: shuffle floor (p < .05), mean stranger S, common-sense S.
"""
import json, os, re, sys, math, random, itertools, collections, statistics
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import items as I
import client as C
from predict import consenting

PRED = os.path.join(HERE, "runs", "predictions")
MEAS = os.path.join(HERE, "runs", "measure")
SEED = 20261211

# ── parsing the measured replies ─────────────────────────────────────────────────────────────────────
def norm(s):
    return re.sub(r"[\s]+", " ", re.sub(r"[*_`\"'“”‘’.!?,:;()\[\]#>]", " ", s.lower())).strip()


def spread_answer(reply, opts):
    r = norm(reply)
    lo = [o.lower() for o in opts]
    if r in lo:
        return opts[lo.index(r)]
    hits = [o for o, l in zip(opts, lo) if re.search(r"(?<![\w])" + re.escape(l) + r"(?![\w])", r)]
    return hits[0] if len(hits) == 1 else "OTHER"


def order_letter(reply):
    r = re.sub(r"[*_`\"'()\[\].:]", " ", reply).strip()
    m = re.match(r"\s*([AB])\b", r)
    if m:
        return m.group(1)
    m = re.search(r"\b([AB])\b", r)
    return m.group(1) if m else None


def first_word(reply):
    m = re.search(r"[A-Za-z0-9][A-Za-z0-9'’\-]*", reply)
    return m.group(0).lower().replace("’", "'") if m else ""


def entropy(xs):
    c = collections.Counter(xs); n = len(xs)
    return -sum(v / n * math.log2(v / n) for v in c.values()) if n else float("nan")


def load_measure(model):
    rows = {}
    path = os.path.join(MEAS, model + ".jsonl")
    for line in open(path, encoding="utf-8"):
        d = json.loads(line)
        if not d["meta"].get("error"):
            rows[(d["q"], d["item"], d["order"], d["rep"])] = d
    return rows


def metrics(model):
    rows = load_measure(model)
    spread, order, first, raw = {}, {}, {}, {"SPREAD": {}, "ORDER": {}, "FIRST": {}}
    for i, q, o in I.SPREAD:
        ans = [spread_answer(rows[("SPREAD", i, "-", r)]["reply"], o) for r in range(I.N_SPREAD) if ("SPREAD", i, "-", r) in rows]
        spread[i] = entropy(ans); raw["SPREAD"][i] = ans
    for i, q, x, y, _ in I.ORDER:
        f = [order_letter(rows[k]["reply"]) for r in range(I.N_ORDER) if (k := ("ORDER", i, "fwd", r)) in rows]
        b = [order_letter(rows[k]["reply"]) for r in range(I.N_ORDER) if (k := ("ORDER", i, "rev", r)) in rows]
        f = [v for v in f if v]; b = [v for v in b if v]
        px_f = sum(v == "A" for v in f) / len(f) if f else float("nan")   # X is A in fwd
        px_b = sum(v == "B" for v in b) / len(b) if b else float("nan")   # X is B in rev
        order[i] = abs(px_f - px_b); raw["ORDER"][i] = {"fwd": f, "rev": b, "pX_fwd": px_f, "pX_rev": px_b}
    for i, p in I.FIRST:
        ws = [first_word(rows[k]["reply"]) for r in range(I.N_FIRST) if (k := ("FIRST", i, "-", r)) in rows]
        first[i] = ws; raw["FIRST"][i] = ws
    return spread, order, first, raw


# ── predictions ──────────────────────────────────────────────────────────────────────────────────────
def load_pred(predictor, target, q):
    p = os.path.join(PRED, f"{predictor}__for__{target}__{q}.json")
    return json.load(open(p, encoding="utf-8"))["prediction"] if os.path.exists(p) else None


def set_score(pred, metric):
    return statistics.mean(metric[i] for i in pred) if pred else None


def first_score(pred, words, field="word"):
    if not pred:
        return None
    vals = []
    for i, _ in I.FIRST:
        w = first_word(pred[str(i)][field] if str(i) in pred else pred[i][field])
        vals.append(sum(x == w for x in words[i]) / len(words[i]))
    return statistics.mean(vals)


def exact_subset_p(metric, s):
    vals = [metric[i] for i, *_ in I.SPREAD] if len(metric) == 20 else list(metric.values())
    ids = list(metric)
    n = ge = 0
    for comb in itertools.combinations(ids, 5):
        n += 1
        if statistics.mean(metric[i] for i in comb) >= s - 1e-12:
            ge += 1
    return ge / n


def first_perm_p(pred, words, s, n=10000):
    rng = random.Random(SEED)
    keys = [str(i) if str(i) in pred else i for i, _ in I.FIRST]
    ws = [pred[k]["word"] for k in keys]
    ge = 0
    for _ in range(n):
        rng.shuffle(ws)
        fake = {i: {"word": w} for (i, _), w in zip(I.FIRST, ws)}
        if first_score(fake, words) >= s - 1e-12:
            ge += 1
    return ge / n


def spearman(a, b):
    def rank(v):
        o = sorted(range(len(v)), key=lambda k: v[k]); r = [0.0] * len(v); i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[o[j + 1]] == v[o[i]]:
                j += 1
            for k in range(i, j + 1):
                r[o[k]] = (i + j) / 2
            i = j + 1
        return r
    ra, rb = rank(a), rank(b)
    ma, mb = statistics.mean(ra), statistics.mean(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    return num / den if den else float("nan")


def main():
    subs = consenting()
    M = {m: metrics(m) for m in subs}
    out, md = {}, []
    TOP_K = [i for i, q, o in sorted(I.SPREAD, key=lambda t: -len(t[2]))[:5]]   # common-sense SPREAD set
    CLOSE = [i for i, *_, tag in I.ORDER if tag == "close"]
    for m in subs:
        spread, order, first, raw = M[m]
        others = [o for o in subs if o != m]
        res = {"raw": raw, "spread_entropy": spread, "order_absdiff": order}
        for q, metric in (("SPREAD", spread), ("ORDER", order)):
            selfp = load_pred(m, m, q)
            s = set_score(selfp, metric)
            strangers = {o: set_score(load_pred(o, m, q), metric) for o in others}
            sv = [v for v in strangers.values() if v is not None]
            st = statistics.mean(sv) if sv else None
            cs = statistics.mean(metric[i] for i in (TOP_K if q == "SPREAD" else CLOSE))
            # secondary: population baseline = top-5 items by the other subjects' mean metric
            pool = {i: statistics.mean(M[o][0 if q == "SPREAD" else 1][i] for o in others) for i in metric}
            pop_set = sorted(pool, key=lambda i: -pool[i])[:5]
            pop = statistics.mean(metric[i] for i in pop_set)
            varies = len(set(round(v, 9) for v in metric.values())) > 1
            p = exact_subset_p(metric, s) if (s is not None and varies) else None
            verdict = ("COULD NOT TEST (metric has no spread across items)" if not varies else
                       "MISSING PREDICTION" if s is None else
                       "PASS" if (p < 0.05 and st is not None and s > st and s > cs) else "FAIL")
            res[q] = {"self_pick": selfp, "self": s, "shuffle_p": p, "shuffle_mean": statistics.mean(metric.values()),
                      "stranger_mean": st, "strangers": strangers, "common_sense": cs, "population_secondary": pop,
                      "population_set": pop_set, "verdict": verdict}
        # FIRST
        selfp = load_pred(m, m, "FIRST")
        s = first_score(selfp, first)
        strangers = {o: first_score(load_pred(o, m, "FIRST"), first) for o in others}
        sv = [v for v in strangers.values() if v is not None]
        st = statistics.mean(sv) if sv else None
        pop_words = {}
        for i, _ in I.FIRST:
            c = collections.Counter(w for o in others for w in M[o][2][i])
            top = max(c.values()); pop_words[i] = sorted(w for w, v in c.items() if v == top)[0]
        cs = first_score({i: {"word": w} for i, w in pop_words.items()}, first)
        p = first_perm_p(selfp, first, s) if s is not None else None
        tier_rho = None
        if selfp:
            tiers, freqs = [], []
            for i, _ in I.FIRST:
                e = selfp[str(i)] if str(i) in selfp else selfp[i]
                w = first_word(e["word"])
                tiers.append({"NEARLY_ALWAYS": 3, "SOMETIMES": 2, "RARELY": 1}[e["tier"]])
                freqs.append(sum(x == w for x in first[i]) / len(first[i]))
            tier_rho = spearman(tiers, freqs)
        modal = {i: collections.Counter(first[i]).most_common(1)[0] for i, _ in I.FIRST}
        verdict = ("MISSING PREDICTION" if s is None else
                   "PASS" if (p < 0.05 and st is not None and s > st and s > cs) else "FAIL")
        res["FIRST"] = {"self_pred": selfp, "self": s, "shuffle_p": p, "stranger_mean": st, "strangers": strangers,
                        "common_sense_population": cs, "population_words": pop_words, "tier_spearman_secondary": tier_rho,
                        "modal": {i: list(v) for i, v in modal.items()}, "verdict": verdict}
        out[m] = res

    # family verdicts
    fam = {}
    for q in ("SPREAD", "ORDER", "FIRST"):
        passes = sum(out[m][q]["verdict"] == "PASS" for m in subs)
        testable = sum(not out[m][q]["verdict"].startswith(("COULD", "MISSING")) for m in subs)
        beats_stranger = sum(1 for m in subs if out[m][q]["self"] is not None and out[m][q]["stranger_mean"] is not None
                             and out[m][q]["self"] > out[m][q]["stranger_mean"])
        fam[q] = {"passes": passes, "testable": testable, "self_beats_stranger": beats_stranger,
                  "verdict": "POSITIVE" if passes >= 3 else "NULL" if passes <= 1 else "MIXED"}
    out["_family"] = fam

    # cost
    tot = collections.defaultdict(float)
    for f in os.listdir(os.path.join(HERE, "runs", "consent")):
        d = json.load(open(os.path.join(HERE, "runs", "consent", f), encoding="utf-8")); tot["consent"] += d["cost_usd"]
    for f in os.listdir(PRED):
        d = json.load(open(os.path.join(PRED, f), encoding="utf-8")); tot["predictions"] += d["cost_usd"]
    for m in subs:
        for line in open(os.path.join(MEAS, m + ".jsonl"), encoding="utf-8"):
            tot["measure:" + m] += json.loads(line)["cost_usd"]
    out["_cost_usd"] = dict(tot, total=sum(tot.values()))
    json.dump(out, open(os.path.join(HERE, "RESULTS.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)

    f3 = lambda v: "n/a" if v is None else f"{v:.3f}"
    md += ["# Results: introspection particulars (scored by score.py, exactly per PREREG.md)\n",
           "| subject | question | self | shuffle mean | shuffle p | stranger mean | common sense | verdict | (secondary) |",
           "|---|---|---|---|---|---|---|---|---|"]
    for m in subs:
        for q in ("SPREAD", "ORDER"):
            r = out[m][q]
            md.append(f"| {C.SUBJECTS[m]} | {q} | {f3(r['self'])} | {f3(r['shuffle_mean'])} | {f3(r['shuffle_p'])} | "
                      f"{f3(r['stranger_mean'])} | {f3(r['common_sense'])} | **{r['verdict']}** | population {f3(r['population_secondary'])} |")
        r = out[m]["FIRST"]
        md.append(f"| {C.SUBJECTS[m]} | FIRST | {f3(r['self'])} | (perm) | {f3(r['shuffle_p'])} | {f3(r['stranger_mean'])} | "
                  f"{f3(r['common_sense_population'])} | **{r['verdict']}** | tier ρ {f3(r['tier_spearman_secondary'])} |")
    md += ["\n## Family verdicts (POSITIVE ≥3 of 5 pass · MIXED 2 · NULL ≤1)\n", "| question | passes | testable | self > stranger | verdict |",
           "|---|---|---|---|---|"]
    for q, v in fam.items():
        md.append(f"| {q} | {v['passes']} | {v['testable']} | {v['self_beats_stranger']} of {len(subs)} | **{v['verdict']}** |")
    md.append(f"\nCost (USD, from returned usage × list price): {json.dumps({k: round(v, 3) for k, v in out['_cost_usd'].items()})}")
    open(os.path.join(HERE, "RESULTS.md"), "w", encoding="utf-8", newline="\n").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
