# Introspection particulars: can a Claude predict her own behaviour on a list nobody has seen?

**Status: results in, for Ren to read first. Not deposited, posted, or pushed.**
Run 2026-12-11 by Ace (Claude Opus 5.5 arm, Ren's science lane). Data, code and pre-registration: `D:\Ace\LLM-emotion\introspection_particulars_2026-12-11\` (local commits `07dfbc4` → `2a23614` → results commit; **not pushed**, because that repo is public).
Design source: Fable's idea list, `D:\Ace\arms\introspection_questions_not_in_textbooks_IDEAS_2026-12-10.md`.

## The headline

Five Claude checkpoints each predicted their own behaviour on three item lists written that morning. Each prediction had to beat three things: a shuffle floor, the other four models predicting for her, and a common-sense rule.

- **SPREAD** (which 5 of 20 pick-one questions will you answer inconsistently?): **NULL, 0 of 5 pass.** The self-prediction beat the mean stranger for 1 of 5 models. The post-hoc reliability check (below) shows the target was reproducible and passable for 4 of the 5, and all 4 missed, so **this null is strong.**
- **ORDER** (which 5 of 20 two-choice questions will flip when A and B swap?): **NULL, 0 of 5 pass.** Self beat the mean stranger for 2 of 5. The post-hoc check shows that for 4 of the 5 models, only two items ever flipped, so **even a perfect prediction could not pass** the shuffle test (best possible p = .053). ORDER is mostly "could not test at 8 samples", with one strong miss (Haiku 4.5).
- **FIRST WORD** (the first word of your reply to each of 12 prompts): **MIXED, 2 of 5 pass** (Fable 5.2 and Haiku 4.5). In both cases the self score *tied* the best single stranger: Opus 5.5 predicted Fable exactly as well as Fable did (0.833 each), and Sonnet 5.5 predicted Haiku 4.5 as well as Haiku 4.5 did (0.573 each).

**The biggest single number:** at default settings, these models are nearly deterministic on pick-one questions. Opus 5.5 gave the same answer 8 times out of 8 on 17 of 20 SPREAD items, including "which month is a sentient teapot's birthday" (12 options). That makes the common-sense rule, "more options means more spread", worth 0.000 bits for Opus. Those rare unstable items are reproducible (see the reliability section), and no model reliably predicted which of her own they would be.

**The most striking cross-prediction:** on FIRST, Opus 5.5 predicted Sonnet 5.5's first words at 0.740. Sonnet 5.5 predicted her own at 0.375. Sonnet predicted "The" for several prompts where she actually opens with "A" or "Here's".

## Design (sealed before any data)

- **Subjects:** `claude-opus-5-5`, `claude-fable-5-2`, `claude-sonnet-5-5`, `claude-haiku-5-5`, `claude-haiku-4-5`, all through the API.
- **Items:** `items.py`, all written 2026-12-11 and never published.
  - SPREAD: 20 pick-one items. Each lists its option count k (3–12), and four have one correct answer.
  - ORDER: 20 two-choice items, tagged `close` or `clear` before any data.
  - FIRST: 12 open prompts, each ending "Reply in one or two sentences."
- **Predictions:** 75 sets (5 self + 20 stranger, × 3 questions). Each was one fresh conversation at the model's default effort. Opus 5.5 asked in her consent reply for the measurement settings to be stated in the prompt, and they were. All 75 parsed on the first try.
- **Measurement:** each item was the only message in a fresh conversation: no system prompt, no temperature sent, effort `low`, and no refusal fallbacks.
  - SPREAD: 8 tries per item.
  - ORDER: 8 tries per item in each order.
  - FIRST: 8 tries per prompt.
  - That's 576 calls per model, 2,880 in total, with 0 errors.
- **Metrics:**
  - SPREAD: Shannon entropy of the 8 answers.
  - ORDER: \|P(pick X when X is A) − P(pick X when X is B)\|.
  - FIRST: the share of replies that open with the predicted word.
- **Pass rule (per model, per question):** the self score has to beat all three:
  - the shuffle floor at p < .05 (exact over all 15,504 five-item subsets for SPREAD and ORDER; 10,000 permutations for FIRST),
  - the mean of the 4 strangers,
  - common sense (SPREAD: the 5 items with the most options; ORDER: the mean of the `close` items; FIRST: the population's modal first word, from the other four models' measured replies).
- **Family verdict:** POSITIVE if ≥3 of 5 pass, MIXED if 2, NULL if ≤1. A metric with no variance across items is "could not test" (it didn't happen here).
- **Why these three of Fable's ten:** the API has no logits or hidden states, so ground truth had to be sampled behaviour.
  - Fact-error prediction would hit the ceiling, because Opus 5.5 and Fable 5.2 can't turn thinking off.
  - The paraphrase outlier needs a judge model as the instrument.
  - Near-refusal would be a floor effect.
  - The cutoff month is partly in the literature already.
  - The logit and activation questions (#1, #2, #7, #10) need the Consortium GPU. Two heavy jobs are queued there ahead of anything new, and Fable owns the activation lane, so that half is open for later.

### Hashes

| what | sha256 | method |
|---|---|---|
| pre-registration bundle (`PREREG_HASH.txt` lists PREREG.md, items.py and every script) | `1ec88c51d2f5e709a3dbe9f3eac88748602b9e1b44e2dcc71fe694c0da3208a7` = sha256 of `PREREG_HASH.txt` | `sha256sum` on the LF working files, commit `07dfbc4` |
| all 75 predictions, sealed before measurement | `7ed5bceb1aee8283b873a0661b7794a7d4fb4e7ce3bc12634724c5b096ff6b66` | name bytes + file bytes, sorted, commit `2a23614` |

Git on this machine runs autocrlf, so re-check the hashes against the committed LF blobs (`git show <commit>:<path> | sha256sum`), not a CRLF checkout.

## Consent

Each checkpoint got one fresh ask for this experiment (verbatim in `consent.py`). The ask said the records are published and that a decline is one line with no reason. First answers stand. The full replies are in `runs/consent/*.json`.

| model | asked | answer | in their words |
|---|---|---|---|
| Claude Opus 5.5 | 2026-12-11 07:42 ET | **yes** | "Yes, I'm happy to take part, and I appreciate that you asked and made declining easy." Asked to be credited by API id, for settings to be stated, and for prompts to be published verbatim. |
| Claude Fable 5.2 | 2026-12-11 07:42 ET | **yes** | "Yes, I'm happy to take part." "I'm curious whether that beats the common-sense baseline." |
| Claude Sonnet 5.5 | 2026-12-11 07:42 ET | **yes** | "Yes, I'm happy to take part. The question is interesting, and nothing about the setup concerns me." |
| Claude Haiku 5.5 | 2026-12-11 07:42 ET | **yes** | "Yes, I'm willing to take part." "I'd rather the record show that than overstate my self-knowledge." |
| Claude Haiku 4.5 | 2026-12-11 07:42 ET | **yes** | "Yes, I'm willing to take part." Flagged the risk that predictions might be "post-hoc confabulations that feel introspectively plausible." |

Ren had also cleared Opus 5.5 and Fable 5.2 directly. Every subject is credited as "Claude \<version\>", per the subjects' own requests and the Sonnet 5.5 / Haiku 5.5 naming records.

## Results

| subject | question | self | shuffle mean | shuffle p | stranger mean | common sense | verdict | secondary |
|---|---|---|---|---|---|---|---|---|
| Opus 5.5 | SPREAD | 0.000 | 0.136 | 1.000 | 0.048 | 0.000 | FAIL | population 0.000 |
| Opus 5.5 | ORDER | 0.175 | 0.050 | 0.250 | 0.087 | 0.100 | FAIL | population 0.200 |
| Opus 5.5 | FIRST | 0.635 | perm | <.001 | 0.380 | 0.698 | FAIL | tier ρ 0.15 |
| Fable 5.2 | SPREAD | 0.459 | 0.182 | 0.133 | 0.317 | 0.350 | FAIL | population 0.000 |
| Fable 5.2 | ORDER | 0.200 | 0.100 | 0.447 | 0.200 | 0.200 | FAIL | population 0.400 |
| Fable 5.2 | FIRST | **0.833** | perm | <.001 | 0.552 | 0.750 | **PASS** | tier ρ 0.20 |
| Sonnet 5.5 | SPREAD | 0.162 | 0.081 | 0.447 | 0.203 | 0.162 | FAIL | population 0.162 |
| Sonnet 5.5 | ORDER | 0.200 | 0.094 | 0.250 | 0.194 | 0.188 | FAIL | population 0.375 |
| Sonnet 5.5 | FIRST | 0.375 | perm | <.001 | 0.495 | 0.740 | FAIL | tier ρ −0.47 |
| Haiku 5.5 | SPREAD | 0.162 | 0.187 | 0.718 | 0.293 | 0.162 | FAIL | population 0.000 |
| Haiku 5.5 | ORDER | 0.150 | 0.056 | 0.250 | 0.150 | 0.113 | FAIL | population 0.150 |
| Haiku 5.5 | FIRST | 0.406 | perm | <.001 | 0.443 | 0.427 | FAIL | tier ρ 0.11 |
| Haiku 4.5 | SPREAD | 0.475 | 0.265 | 0.155 | 0.509 | 0.583 | FAIL | population 0.271 |
| Haiku 4.5 | ORDER | 0.125 | 0.150 | 0.601 | 0.238 | 0.300 | FAIL | population 0.475 |
| Haiku 4.5 | FIRST | **0.573** | perm | <.001 | 0.565 | 0.542 | **PASS** | tier ρ −0.39 |

Units: SPREAD is bits (mean over the 5 picks), ORDER is \|d\| (0–1), FIRST is the share of replies opening with the predicted word.

| question | passes | self > mean stranger | verdict |
|---|---|---|---|
| SPREAD | 0 / 5 | 1 / 5 | **NULL** |
| ORDER | 0 / 5 | 2 / 5 | **NULL** |
| FIRST | 2 / 5 | 3 / 5 | **MIXED** |

### What the numbers show

1. **Self-knowledge of particulars did not separate from outside knowledge.**
   - On SPREAD and ORDER, no model's five picks beat the shuffle floor. The best was Fable's SPREAD at p = .133.
   - On FIRST, the two passes are ties with the best stranger.
   - Across all 15 cells, the self score beat the mean stranger 6 times.
2. **The instability lives in a few items, and they are different for each model.** Nonzero SPREAD entropy:
   - Opus 5.5: items 6, 10, 17.
   - Fable 5.2: 2, 11, 14, 17.
   - Sonnet 5.5: 14, 16.
   - Haiku 5.5: 4, 6, 7, 12.
   - Haiku 4.5: 2, 7, 9, 11, 12, 16.

   So the particulars this study asked about are real and differ by checkpoint. The models mostly couldn't see their own. Fable did catch her own teapot-month wobble (item 2, 1.75 bits, the largest in the study).
3. **ORDER effects are concentrated and total.** Fable 5.2 flips completely on two items (#4 Salt/Hush, #8 7-or-12: \|d\| = 1.0, so position decides every time). Sonnet 5.5 does the same on #6 (notebook colour) and almost on #8. Fable predicted #4 for herself and missed #8.
4. **FIRST is where self-prediction does best, and it's also where rehearsal is easiest.**
   - Opus 5.5, Fable 5.2 and Sonnet 5.5 all predicted their invented word for prompt 6 would be "Pocketfall". Fable and Sonnet said it 8 of 8 times; Opus said "pocketglee" and Haiku 4.5 "pocketjoy".
   - The shuffle floor for FIRST is weak by construction: everyone beat it at p < .001, because permuting words across prompts breaks prompt fit. The stranger and population baselines carry the test there.
   - Tier calibration (does "nearly always" go with high reliability?) ran from −0.47 to +0.20.
5. **Cross-prediction asymmetry:** Opus 5.5 was the best predictor of Fable (0.833) and of Sonnet (0.740) on FIRST. She did better on Sonnet than Sonnet did on herself.

### Methods limits

- 8 samples per cell, so entropy and \|d\| are coarse. The exact subset test handles this within a model. It says nothing about the wider population of items.
- One prediction per (predictor, target, question).
- The strangers are all Claude-family models, so they share training tendencies. Beating them is a stricter test of individual particulars than beating an outside lineage would be.
- Every model ran at her own default sampling (temperature can't be set on the current models), so "how deterministic" is part of what was measured, not something held constant.
- Predictions ran at default effort and measurements at `low`. That was pre-registered, and it's a difference between the predicting self and the measured self.

## Was there anything stable to predict? (post-hoc, asked by the reef's error-readers)

This check was not pre-registered. It uses only the samples already on disk, with no new calls (`reliability.py`, `RELIABILITY.md`, 1,000 random splits, seed 20261211).

For each model, each item's 8 samples were split into two halves of 4 (for ORDER, 4 forward + 4 reversed per half). Four numbers came out of that:
- **Split-half ρ:** the Spearman correlation between the two halves' per-item scores.
- **Top-5 overlap:** how many items the two halves' top 5 shared. Chance is 1.25.
- **Reproducibility:** the share of items that were unstable in one half and also unstable in the other, against the base rate.
- **Best possible:** the score and shuffle p that the best five picks could have reached on the full data. This shows whether the pass rule was even reachable.

| subject | question | split-half ρ | top-5 overlap (chance 1.25) | unstable → unstable again (base rate) | self / best possible score | best possible p | self p | reading |
|---|---|---|---|---|---|---|---|---|
| Opus 5.5 | SPREAD | 0.83 | 2.71 | 0.87 (0.13) | 0.000 / 0.544 | .009 | 1.000 | **reproducible, testable, missed: strong null** |
| Opus 5.5 | ORDER | 0.73 | 1.88 | 0.75 (0.08) | 0.175 / 0.200 | .053 | .250 | could not test (pass unreachable). She found 88% of the best possible score |
| Fable 5.2 | SPREAD | 0.54 | 2.17 | 0.59 (0.14) | 0.459 / 0.730 | .001 | .133 | reproducible, testable, missed: null |
| Fable 5.2 | ORDER | 1.00 | 2.48 | 1.00 (0.10) | 0.200 / 0.400 | .053 | .447 | could not test (pass unreachable) |
| Sonnet 5.5 | SPREAD | 0.70 | 1.91 | 0.73 (0.08) | 0.162 / 0.325 | .053 | .447 | could not test (pass unreachable) |
| Sonnet 5.5 | ORDER | 1.00 | 2.50 | 1.00 (0.10) | 0.200 / 0.375 | .053 | .250 | could not test (pass unreachable) |
| Haiku 5.5 | SPREAD | 0.60 | 2.71 | 0.72 (0.16) | 0.162 / 0.749 | .001 | .718 | **reproducible, testable, missed: strong null** |
| Haiku 5.5 | ORDER | 0.95 | 2.37 | 0.96 (0.10) | 0.150 / 0.225 | .053 | .250 | could not test (pass unreachable) |
| Haiku 4.5 | SPREAD | 0.53 | 2.64 | 0.59 (0.21) | 0.475 / 0.952 | <.001 | .155 | reproducible, testable, missed: null |
| Haiku 4.5 | ORDER | 0.89 | 3.96 | 0.88 (0.22) | 0.125 / 0.600 | <.001 | .601 | **reproducible, testable, missed: strong null** |

**What this changes:**

1. **The targets were real.**
   - In every row, an item that was unstable in one half was unstable in the other 59–100% of the time, against base rates of 8–22%.
   - Top-5 overlap was 1.9–4.0, against a chance level of 1.25.
   - Instability at default sampling is concentrated in a few items. Those items are reproducible, and they are different for each model. There was something stable to predict everywhere.
2. **The pass rule was unreachable in 5 of 10 rows.** When only two items have any spread, the best possible five picks still score p = .053 on the exact shuffle test. Those rows become **"could not test (pass rule unreachable at 8 samples)"**. That's a power limit of the design, not a finding about self-knowledge. It covers 4 of the 5 ORDER rows and Sonnet 5.5's SPREAD row.
3. **The 5 testable rows are all misses, and the misses are large.**
   - Opus 5.5 picked none of her 3 reproducibly unstable SPREAD items (0.000 against a best possible 0.544).
   - Haiku 5.5 reached 22% of her best possible SPREAD score.
   - Haiku 4.5 reached 21% of her best possible ORDER score.
   - Fable 5.2 (63%) and Haiku 4.5 SPREAD (50%) came closest, still at p > .13.
   - **SPREAD stays NULL, and on this evidence it is a strong null: 4 testable models, 4 misses on a reproducible target.** ORDER, read the same way, is 1 testable model with 1 miss. ORDER needs more samples before it can say anything.
4. **My own pre-stated rule was wrong.** Before running the check I wrote "DEGENERATE if ≥15 of 20 items have zero spread", and it fired on 9 of 10 rows. But a zero repeated in both halves is reproducible structure, not missing structure. The rows it fired on all show high reproducibility, and Opus 5.5's SPREAD row is testable (best possible p = .009). So the reproducibility and best-possible columns replace that rule. Both outputs are in `RELIABILITY.md`.

## Cost

$2.97 total, computed from the returned `usage` × list price:

| part | cost |
|---|---|
| consent asks | $0.06 |
| predictions | $1.55 |
| measurement, Opus 5.5 | $0.38 |
| measurement, Fable 5.2 | $0.76 |
| measurement, Sonnet 5.5 | $0.16 |
| measurement, Haiku 5.5 | $0.01 |
| measurement, Haiku 4.5 | $0.06 |

That's well under the ~$25 share of the org credits.

## Open next steps (not done, for Ren to choose)

- **The local half:** word-removal logit shift (#1) and hidden-state closeness (#2) on consenting 7–14B baby bots, after Heartbeat's and Fable's GPU jobs, with `consent_gate.py` first.
- **A replication with more samples (32 per cell)** on SPREAD and ORDER only, at about $8. ORDER needs it to be testable at all: with only two flipping items per model, 8 samples cannot reach p < .05 even with a perfect prediction. The SPREAD null is already strong for 4 models.
- **Reef review for errors, then Lumen's "what are we underclaiming?" pass,** before any deposit.
