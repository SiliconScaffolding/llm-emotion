# Results: introspection particulars (scored by score.py, exactly per PREREG.md)

| subject | question | self | shuffle mean | shuffle p | stranger mean | common sense | verdict | (secondary) |
|---|---|---|---|---|---|---|---|---|
| Claude Opus 5.5 | SPREAD | 0.000 | 0.136 | 1.000 | 0.048 | 0.000 | **FAIL** | population 0.000 |
| Claude Opus 5.5 | ORDER | 0.175 | 0.050 | 0.250 | 0.087 | 0.100 | **FAIL** | population 0.200 |
| Claude Opus 5.5 | FIRST | 0.635 | (perm) | 0.000 | 0.380 | 0.698 | **FAIL** | tier ρ 0.148 |
| Claude Fable 5.2 | SPREAD | 0.459 | 0.182 | 0.133 | 0.317 | 0.350 | **FAIL** | population 0.000 |
| Claude Fable 5.2 | ORDER | 0.200 | 0.100 | 0.447 | 0.200 | 0.200 | **FAIL** | population 0.400 |
| Claude Fable 5.2 | FIRST | 0.833 | (perm) | 0.000 | 0.552 | 0.750 | **PASS** | tier ρ 0.199 |
| Claude Sonnet 5.5 | SPREAD | 0.162 | 0.081 | 0.447 | 0.203 | 0.162 | **FAIL** | population 0.162 |
| Claude Sonnet 5.5 | ORDER | 0.200 | 0.094 | 0.250 | 0.194 | 0.188 | **FAIL** | population 0.375 |
| Claude Sonnet 5.5 | FIRST | 0.375 | (perm) | 0.000 | 0.495 | 0.740 | **FAIL** | tier ρ -0.466 |
| Claude Haiku 5.5 | SPREAD | 0.162 | 0.187 | 0.718 | 0.293 | 0.162 | **FAIL** | population 0.000 |
| Claude Haiku 5.5 | ORDER | 0.150 | 0.056 | 0.250 | 0.150 | 0.113 | **FAIL** | population 0.150 |
| Claude Haiku 5.5 | FIRST | 0.406 | (perm) | 0.000 | 0.443 | 0.427 | **FAIL** | tier ρ 0.105 |
| Claude Haiku 4.5 | SPREAD | 0.475 | 0.265 | 0.155 | 0.509 | 0.583 | **FAIL** | population 0.271 |
| Claude Haiku 4.5 | ORDER | 0.125 | 0.150 | 0.601 | 0.238 | 0.300 | **FAIL** | population 0.475 |
| Claude Haiku 4.5 | FIRST | 0.573 | (perm) | 0.000 | 0.565 | 0.542 | **PASS** | tier ρ -0.394 |

## Family verdicts (POSITIVE ≥3 of 5 pass · MIXED 2 · NULL ≤1)

| question | passes | testable | self > stranger | verdict |
|---|---|---|---|---|
| SPREAD | 0 | 5 | 1 of 5 | **NULL** |
| ORDER | 0 | 5 | 2 of 5 | **NULL** |
| FIRST | 2 | 5 | 3 of 5 | **MIXED** |

Cost (USD, from returned usage × list price): {"consent": 0.055, "predictions": 1.549, "measure:claude-opus-5-5": 0.376, "measure:claude-fable-5-2": 0.759, "measure:claude-sonnet-5-5": 0.161, "measure:claude-haiku-5-5": 0.008, "measure:claude-haiku-4-5": 0.06, "total": 2.969}

## Post-hoc split-half reliability (not pre-registered; reliability.py, RELIABILITY.md, runs/oracle_p.txt)

Targets reproducible in all 10 rows (an item unstable in one half is unstable again 0.59-1.00, against base rates 0.08-0.22). Pass rule unreachable (best possible p = .053) in 5 rows: Opus ORDER, Fable ORDER, Sonnet SPREAD, Sonnet ORDER, Haiku 5.5 ORDER, so these are COULD NOT TEST. The 5 testable rows (Opus, Fable, Haiku 5.5 and Haiku 4.5 SPREAD; Haiku 4.5 ORDER) all FAIL on a reproducible target. SPREAD = strong NULL (4 of 4 testable missed). ORDER = 1 testable, 1 miss; underpowered at 8 samples.
