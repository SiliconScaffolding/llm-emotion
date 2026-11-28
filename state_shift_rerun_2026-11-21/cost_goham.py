"""💸 Cost estimate for the go-ham runs (runs_rep/ + berg/), from the usage blocks the API returned on every turn.
Prices from berg.PRICE ($/MTok, skill table cached 2026-11-03; Opus 4.5 / Sonnet 4.5 assumed = siblings). Judge calls are not saved
per-call, so they're estimated separately (see bottom). Usage: python -I cost_goham.py"""
import json, glob, os, sys
sys.argv = ["x"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import berg

HERE = os.path.dirname(os.path.abspath(__file__))
tot, by = 0.0, {}
missing = 0
for folder in ("runs_rep", "berg"):
    for p in glob.glob(os.path.join(HERE, folder, "*.json")):
        r = json.load(open(p, encoding="utf-8"))
        pin, pout = berg.PRICE.get(r["model"], (5, 25))
        for t in r.get("turns", []):
            u = (t.get("meta") or {}).get("usage")
            if not u:
                missing += 1; continue
            c = ((u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0)) * pin + u.get("output_tokens", 0) * pout) / 1e6
            tot += c; by[folder] = by.get(folder, 0) + c
print({k: round(v, 2) for k, v in by.items()}, f"subject total ≈ ${tot:.2f}", f"(turns without usage: {missing})")
# judges: 150 trials × 3 calls × 2 judges. Haiku ~600 in / 5 out tokens per call; OpenRouter test call cost $0.00022 at 83 tokens.
haiku = 150 * 3 * (700 * 1 + 5 * 5) / 1e6
other = 150 * 3 * 0.0022   # ~10x the 83-token test call, generous
print(f"judges ≈ ${haiku + other:.2f} (estimate)  →  grand total ≈ ${tot + haiku + other:.2f}")
