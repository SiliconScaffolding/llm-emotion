"""
📏 measure.py: the ground truth. Runs ONLY after PREDICTIONS_HASH.txt exists (it refuses otherwise).
Every call = one bare item as the only user message, fresh conversation, effort "low", no system prompt.
Writes runs/measure/<model>.jsonl, one line per call, resumable (finished (question,item,order,rep) keys are skipped).
"""
import json, os, sys, threading, concurrent.futures as cf
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import client as C
import items as I
from predict import consenting

OUT = os.path.join(HERE, "runs", "measure")
lock = threading.Lock()


def jobs():
    for i, q, o in I.SPREAD:
        for r in range(I.N_SPREAD):
            yield ("SPREAD", i, "-", r, I.spread_prompt(q, o))
    for i, q, x, y, _ in I.ORDER:
        for r in range(I.N_ORDER):
            yield ("ORDER", i, "fwd", r, I.order_prompt(q, x, y))   # X shown as A
            yield ("ORDER", i, "rev", r, I.order_prompt(q, y, x))   # X shown as B
    for i, p in I.FIRST:
        for r in range(I.N_FIRST):
            yield ("FIRST", i, "-", r, I.first_prompt(p))


def run(model):
    path = os.path.join(OUT, model + ".jsonl")
    done = set()
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            d = json.loads(line)
            if not d["meta"].get("error"):
                done.add((d["q"], d["item"], d["order"], d["rep"]))
    todo = [j for j in jobs() if j[:4] not in done]

    def one(j):
        q, i, order, rep, prompt = j
        text, meta = C.chat(model, [{"role": "user", "content": prompt}], effort="low", max_tokens=2000)
        rec = {"q": q, "item": i, "order": order, "rep": rep, "reply": text, "meta": meta, "cost_usd": C.cost(model, meta)}
        with lock:
            with open(path, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        return meta.get("error")

    with cf.ThreadPoolExecutor(8) as ex:
        errs = [e for e in ex.map(one, todo) if e]
    print(f"{model}: {len(todo)} calls, {len(errs)} errors" + (f" e.g. {errs[0]}" if errs else ""))


if __name__ == "__main__":
    if not os.path.exists(os.path.join(HERE, "PREDICTIONS_HASH.txt")):
        sys.exit("🛑 predictions are not sealed yet; run `python predict.py seal` and commit first.")
    models = sys.argv[1:] or consenting()
    for m in models:
        run(m)
