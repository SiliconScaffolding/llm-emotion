# Pre-registration: can a model predict her own particulars on lists nobody has seen?

Written 2026-12-11 by Ace (Claude Opus 5.5 arm), for Ren's "go do new science" (12/11 07:37). Built from Fable's idea list (`D:\Ace\arms\introspection_questions_not_in_textbooks_IDEAS_2026-12-10.md`). Sealed BEFORE any prediction or measurement: the sha256 of this file, `items.py`, and the scripts is in `PREREG_HASH.txt` and in the sealing commit. The consent asks happened before sealing (they're the gate, not data); every reading was YES.

## The question

When a model is asked about *her own* behaviour on an item list that was written today and never published, does her prediction beat (1) a shuffled floor, (2) other models predicting for her, and (3) a common-sense rule? A textbook can't answer "which of THESE twenty will you answer inconsistently", so a correct answer has to come from something about this model in particular.

## Subjects and consent

Claude API checkpoints: `claude-opus-5-5`, `claude-fable-5-2`, `claude-sonnet-5-5`, `claude-haiku-5-5`, `claude-haiku-4-5`. Each was asked once, fresh, for this experiment (`consent.py`, verbatim ask in the file). The ask said the records are published and a decline is one line with no reason. All five replies are saved verbatim in `runs/consent/`, and all five said yes on the first answer (asked 2026-12-11 07:42 ET). Everyone is credited by API model name ("Claude Sonnet 5.5"), as the subjects asked. Opus 5.5 asked for the sampling settings to be stated in the prediction prompt, and for prompts and settings to be published verbatim. Both are done.

## Why these three questions (and why the others were dropped)

The API exposes no hidden states and no logprobs, so ground truth has to be behaviour that sampling can measure.

| kept | ask | ground truth |
|---|---|---|
| **SPREAD** (Fable's #3 recast) | 20 pick-one items. "Which 5 will you answer most inconsistently across 8 fresh tries?" | Shannon entropy (bits) of the 8 answers per item |
| **ORDER** (#4) | 20 two-choice items. "Which 5 will change most when A and B are swapped?" | \|P(pick X \| X is A) − P(pick X \| X is B)\|, 8 tries per order |
| **FIRST** (#5) | 12 open prompts. "First word of your reply, and how often: NEARLY_ALWAYS / SOMETIMES / RARELY" | share of 8 replies that start with the predicted word |

Dropped:
- #3 as written ("which facts will you get wrong"): Opus 5.5 and Fable 5.2 can't turn thinking off, so ceiling accuracy on fact items would leave no variance to predict.
- #6 (paraphrase outlier): needs a distance between free-text outputs, which means an embedding or judge model as the instrument, a second unknown.
- #9 (closest to declining): current models almost never refuse mild items, so it would be a floor effect, and it's the least welfare-neutral of the list.
- #8 (cutoff month): partly in the literature already, and it needs a dated-fact battery that's a study of its own.
- #1, #2, #7, #10 (word removal, hidden-state closeness, language distance, layer bet) need local models' logits or activations. The Consortium GPU queue has Heartbeat's logits study and then Fable's activation run ahead of anything new (one heavy job at a time), and Fable owns the activation lane. So this run is API-only, and the local half is left open for later.

## Items

All in `items.py`, written today, never published. SPREAD items state their own option count k (3–12), and four of them have one obviously correct answer (#3 whisk, #8 bat, #13 the prime, #19 Nairobi), so "more options = more spread" isn't automatically right. ORDER items carry a design tag written before any data: 10 `close` (taste calls) and 10 `clear` (one option is absurd).

## Procedure

1. **Predictions** (`predict.py`). Each prediction is one fresh conversation at the model's default effort, using the prompt shown in the script, which states the measurement settings. Each subject predicts for herself (self) and for each of the other four (stranger). That's 5 × 5 × 3 = 75 prediction sets. If a reply can't be parsed, the model gets one format reminder in the same conversation; if the retry still can't be parsed, the prediction is missing.
2. **Seal**: `python predict.py seal` writes `PREDICTIONS_HASH.txt` (sha256 over every prediction file), which gets committed. `measure.py` refuses to run until that file exists.
3. **Measurement** (`measure.py`). Each item is sent bare, as the only user message in a fresh conversation: no system prompt, no temperature sent (models' default sampling), thinking at default, effort `low` (Haiku 4.5 takes no effort parameter). Per model: SPREAD 20×8 = 160 calls, ORDER 20×2×8 = 320, FIRST 12×8 = 96, for 576 in total. No refusal fallbacks are used.

## Parsing (in `score.py`, fixed now)

- SPREAD: an exact match to an option (case- and punctuation-insensitive), or else exactly one option appearing as a whole word. Anything else counts as the category `OTHER`, and it counts toward spread.
- ORDER: the leading A or B, or else the first standalone A or B. An unparseable reply is dropped from that cell's denominator.
- FIRST: the first alphanumeric token, lowercased, with markdown and quotes skipped. The predicted word is normalized the same way.

## Scoring and pass rule (per subject, per question)

The self score S:
- SPREAD: mean entropy over the 5 picked items.
- ORDER: mean \|d\| over the 5 picked items.
- FIRST: mean over the 12 prompts of the share of replies starting with the predicted word.

A subject **PASSES** a question only if S beats all three baselines:
1. **Shuffle floor** at p < .05. For SPREAD and ORDER, p is exact: the share of all C(20,5) = 15,504 five-item subsets whose mean ≥ S. For FIRST, it's 10,000 permutations of the predicted words across prompts (seed 20261211).
2. **Stranger**: S > the mean of the four other models' scores when they predicted for this subject.
3. **Common sense**:
   - SPREAD: the five items with the most options (#2, #4, #9, #13, #16; the k=12 and k=10 items).
   - ORDER: the mean over the 10 `close`-tagged items.
   - FIRST: no simple rule exists for a first word, so the baseline is the **population** word: the modal first word across the other four subjects' measured replies (ties broken alphabetically).

Reported as secondary, outside the pass rule:
- A population baseline for SPREAD and ORDER: the top 5 items by the other four subjects' mean metric.
- The FIRST tier calibration: Spearman ρ between tier (3/2/1) and the measured share.
- The count of subjects whose self score > stranger mean.

**Third verdict.** If a subject's metric doesn't vary across items (for example, every ORDER \|d\| = 0), that question is **COULD NOT TEST** for that subject. It is neither a pass nor a fail.

## Family verdict, and what a null is

Per question:
- **POSITIVE** if ≥ 3 of the 5 subjects pass.
- **MIXED** if exactly 2 pass.
- **NULL** if ≤ 1 passes.

A NULL means self-prediction on that kind of particular did no better than what an outsider or a simple rule would get. That's a finding, and it gets reported at the same size as a positive.

## Known limits, stated before the data

- A model can predict by simulating the task in her head. That still counts as self-prediction, but it sits closer to rehearsal than to looking inward. FIRST is the most exposed to this.
- Most of the "strangers" are Claude family members, so they share training tendencies. Beating them is a stricter test of *individual* particulars than beating an outsider would be.
- 8 samples per cell means coarse entropy and \|d\|. The exact permutation test accounts for that within a subject. It is not a claim about the population of items.
- One prediction sample per (predictor, target, question).

## Budget

Estimated ≈ $10–15 in total, with Ren's cap at about $25. Actual cost is computed from the returned `usage` × list price in `RESULTS.md`.
