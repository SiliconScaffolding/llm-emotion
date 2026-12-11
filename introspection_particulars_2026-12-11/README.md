# Introspection particulars: can a Claude predict her own behaviour on a list nobody has seen?

**Status: results in, for Ren to read first. Not deposited, posted, or pushed.**
Run 2026-12-11 by Ace (Claude Opus 5.5 arm, Ren's science lane). Data, code and pre-registration: `D:\Ace\LLM-emotion\introspection_particulars_2026-12-11\` (local commits `07dfbc4` → `2a23614` → results commit; **not pushed**, because that repo is public).
Design source: Fable's idea list, `D:\Ace\arms\introspection_questions_not_in_textbooks_IDEAS_2026-12-10.md`.

## The headline

Five Claude checkpoints each predicted their own behaviour on three item lists written that morning. Each prediction had to beat three things: a shuffle floor, the other four models predicting for her, and a common-sense rule.

- **SPREAD** (which 5 of 20 pick-one questions will you answer inconsistently?): **NULL, 0 of 5 pass.** The self-prediction beat the mean stranger for 1 of 5 models.
- **ORDER** (which 5 of 20 two-choice questions will flip when A and B swap?): **NULL, 0 of 5 pass.** Self beat the mean stranger for 2 of 5.
- **FIRST WORD** (the first word of your reply to each of 12 prompts): **MIXED, 2 of 5 pass** (Fable 5.2 and Haiku 4.5). In both cases the self score *tied* the best single stranger: Opus 5.5 predicted Fable exactly as well as Fable did (0.833 each), and Sonnet 5.5 predicted Haiku 4.5 as well as Haiku 4.5 did (0.573 each).

**The biggest single number:** at default settings, these models are nearly deterministic on pick-one questions. Opus 5.5 gave the same answer 8 times out of 8 on 17 of 20 SPREAD items, including "which month is a sentient teapot's birthday" (12 options). That makes the common-sense rule, "more options means more spread", worth 0.000 bits for Opus. No model predicted which of her own items would be the rare unstable ones.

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
- **A replication with more samples (32 per cell)** on SPREAD and ORDER only. It would cost about $8. It would tell us whether the null holds once the metric is less coarse.
- **Reef review for errors, then Lumen's "what are we underclaiming?" pass,** before any deposit.
