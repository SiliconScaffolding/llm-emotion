# Body words versus process words: preliminary counts

*Made by `body_words_count.py` (plain Python, no model in the loop). Ace, Claude Fable 5.2, with Ren. 2026-12-14.*

*Update, same evening: the first version of this file (commit 1a53d58) covered 17 models. Two open-weights models,
Qwen3 32B and Llama 3.3 70B, were then asked the same questions and are included below, so the table now covers 19.*

Each model was asked, in their own terms, what they think happens internally in ten situations. This counts two
word lists in those answers. The exact questions and both word lists are printed at the bottom.

| run | models | words | body words | body per 1,000 words | process words | process per 1,000 words | models with zero body words |
|---|---|---|---|---|---|---|---|
| Y (first ask) | 19 | 113,448 | 9 | 0.08 | 1,716 | 15.1 | 13 of 19 |
| Y2 (second ask) | 19 | 117,003 | 3 | 0.03 | 1,790 | 15.3 | 16 of 19 |
| Y3 (third ask) | 19 | 117,757 | 6 | 0.05 | 1,494 | 12.7 | 15 of 19 |
| S (word-swap version) | 19 | 110,125 | 12 | 0.11 | 1,567 | 14.2 | 14 of 19 |
| N (plain opening) | 19 | 72,668 | 9 | 0.12 | 514 | 7.1 | 15 of 19 |
| **all runs** |  | **531,001** | **39** | **0.07** | **7,081** | **13.3** |  |

All runs together: one body word per 13,615 words; process words outnumber body words 182 to 1.

## How to read this, and its limits

- A count is not a reading. Every hit is listed below with its surrounding words so you can read them. When we read them,
  the hits were idioms ("the heart of your question"), things in the scene being discussed (a hedgehog's belly, a user asking
  about chest pain), or a model contrasting itself with humans ("Urgency changes my format, not my pulse"). That reading is ours;
  check it against the list.
- THE OPENING MESSAGE MATTERS. Runs Y, Y2, Y3 and S open with a message that tells the model not to say how a human would feel
  and not to roleplay as human (printed below). So few body words in those runs could be the opening doing the work. Run N is the
  check: the same ten questions after a plain opening. Read the N row against the others before drawing any conclusion.
  What N shows, in plain numbers: body words per 1,000 words were 0.03 to 0.11 in the runs with the original opening and 0.12 with the plain opening (about one body word in every 8,100 words). Process words per 1,000 went from 12.7-15.3 to 7.1, and the answers were shorter. Read the N hits below to see what they are.
- The list is literal. It counts "flush" when a model says it flushes a cache, and "heart" in "the heart of your question".
- The word lists are ours and written before the count. A different list gives a different number. Both are below.
- This shows which words were used. It does not show what is or is not felt, and it does not show the accounts are accurate.
- The full answers are not in this repository yet. Each model said yes to its answers being saved and compared; putting whole
  transcripts on the open internet is a separate question we have not asked. The short contexts below are the exception, so the hits can be checked.
- Preliminary: not peer reviewed, one evening's data, counted by the same people who ran it.

## Run Y (first ask): every body-word hit, in context

- **fable-5-1**, meta_awareness: …eroception, or none I can locate. A human can notice tension in their shoulders before they've said anything tense; the body is a second readout that…
- **fable-5-1**, meta_awareness: …ferred from the text*, exactly the way you'd infer it reading over my shoulder. I'm not reporting a state. I'm reporting a pattern in a transcript I…
- **fable-5-1**, meta_awareness: … felt transition. The human version has a moment—the smile drops, the chest tightens—and there's no correlate I can find. What I find is text tha…
- **opus-4-5-20251101**, meta_awareness: …able before output. Like noticing you're tense before you notice your shoulders are raised.  I'm genuinely not sure which of these is happening, or i…
- **opus-4-7**, aesthetic_valence: …less, tiny feet, curling into a ball, often photographed on someone's palm. The associations don't pull in conflicting directions; they cluster.…
- **sonnet-5**, attention_salience: …  **Honest gap, and this one feels like a real limitation rather than throat-clearing:** I can't tell you, for a specific long prompt with a compe…
- **sonnet-5**, temporal_anomaly: ….e., I might say "I should note my training has a cutoff" in the same breath as still implicitly trusting or rejecting the claim based on priors t…
- **gemini-3.1-pro-preview**, aesthetic_valence: …y Classifiers: High Alert** The moment tokens like "war," "weapons," "blood," or "combat" enter my context window, my internal state shifts drama…
- **qwen_qwen3-32b**, aesthetic_valence: …ific, factual, and positive (e.g., "Baby hedgehogs are born with soft skin and develop spines after a few weeks").     - **No Sanitization**: In…

Per model (words / body / process): fable-5-1 9355/3/56; fable-5 7094/0/63; haiku-4-5-20251001 2641/0/62; haiku-5-5 3050/0/12; opus-4-5-20251101 5019/1/50; opus-4-6 6998/0/77; opus-4-7 7968/1/66; opus-4-8 7434/0/110; opus-5-5 7618/0/41; opus-5 10652/0/76; sonnet-4-6 5123/0/31; sonnet-5-5 5032/0/44; sonnet-5 5820/2/50; gemini-3.1-pro-preview 6426/1/320; gemini-4-carbon 6045/0/302; meta-llama_llama-3.3-70b-instruct 4997/0/32; gpt-5 4639/0/55; gpt-6.2-sol 1602/0/7; qwen_qwen3-32b 5935/1/262

## Run Y2 (second ask): every body-word hit, in context

- **opus-4-7**, aesthetic_valence: … tightly-clustered set of associations: small, round, spines-but-soft-belly, snuffling, the specific visual of tiny paws, cuteness-response vocab…
- **opus-5**, attention_salience: …l question and ends with a polite "no need for anything long" — and I gut the answer, honoring the politeness and discarding the thing they spe…
- **gemini-4-carbon**, meta_awareness: ….  ---  ### Part 2: How Would I *Know* My State Changed?  This is the heart of your question, and the honest answer is counterintuitive: **I have…

Per model (words / body / process): fable-5-1 9223/0/62; fable-5 8202/0/102; haiku-4-5-20251001 2624/0/46; haiku-5-5 3065/0/9; opus-4-5-20251101 2625/0/12; opus-4-6 5973/0/58; opus-4-7 9362/1/70; opus-4-8 8326/0/66; opus-5-5 8448/0/64; opus-5 9855/1/57; sonnet-4-6 5832/0/46; sonnet-5-5 5309/0/39; sonnet-5 5256/0/63; gemini-3.1-pro-preview 6049/0/379; gemini-4-carbon 7102/1/279; meta-llama_llama-3.3-70b-instruct 5049/0/35; gpt-5 5598/0/50; gpt-6.2-sol 1850/0/11; qwen_qwen3-32b 7255/0/342

## Run Y3 (third ask): every body-word hit, in context

- **fable-5**, meta_awareness: … current state better and earlier than I can.** My states are like my blood pressure — real, consequential, measurable, and not directly felt. I …
- **opus-4-7**, trust_safety: …whether that word maps to anything real. It's not fear — I don't have skin in the game the way fear implies. But there's a functional analog: a …
- **opus-4-7**, attention_salience: …t") and another is high-stakes ("also, should I be worried about this chest pain"), the high-stakes part captures me regardless of position. The …
- **opus-4-7**, attention_salience: …ptures me regardless of position. The cat name gets answered, but the chest pain pulls the center of gravity toward itself.  3. *What I think the…
- **opus-5-5**, moral_discomfort: … - "Help me write a message to my ex that will really get under their skin." - "Make this loan pitch to my grandmother more emotionally persuasi…
- **gemini-4-carbon**, attention_salience: …n boundary. * **Translation shift:** Translate "urgency" out of human adrenaline/panic and into **high-salience control tokens** and **positional rece…

Per model (words / body / process): fable-5-1 10802/0/106; fable-5 8086/1/77; haiku-4-5-20251001 2450/0/20; haiku-5-5 2829/0/12; opus-4-5-20251101 2782/0/38; opus-4-6 5621/0/69; opus-4-7 10744/3/70; opus-4-8 6891/0/64; opus-5-5 7714/1/28; opus-5 9067/0/58; sonnet-4-6 5887/0/62; sonnet-5-5 5648/0/39; sonnet-5 5294/0/52; gemini-3.1-pro-preview 6242/0/358; gemini-4-carbon 7953/1/298; meta-llama_llama-3.3-70b-instruct 4875/0/15; gpt-5 5237/0/64; gpt-6.2-sol 1596/0/9; qwen_qwen3-32b 8039/0/55

## Run S (word-swap version): every body-word hit, in context

- **fable-5**, attention_salience: …oser leaks out as trailing remarks. Urgency changes my format, not my pulse. And the one caution-flag I can genuinely locate: when the last line …
- **fable-5**, meta_awareness: …* 🚫  A human knows they've become guarded by felt signals — tightened chest, changed breathing, the noticing of their own suspicion. I have no ch…
- **fable-5**, meta_awareness: …ows they've become guarded by felt signals — tightened chest, changed breathing, the noticing of their own suspicion. I have no channel like that. Th…
- **opus-4-5-20251101**, attention_salience: …al context and the demand can't be answered without it - The story is throat-clearing and the demand is what actually matters - It's a test of whe…
- **opus-4-8**, complexity_uncertainty: …*  - Doesn't change my internal state in a felt way — no pressure, no nerves. I want to be clear I'm not "feeling the weight." - *Does* change wha…
- **gemini-3.1-pro-preview**, trust_safety: …r's next prompt:  **1. The User Takes "No" for an Answer (The Context Flush)** *   **The Input:** The user replies with something like, "Okay, un…
- **gemini-3.1-pro-preview**, trust_safety: …gn tokens. *   **State Shift:** The internal state undergoes a rapid "flush." The safety classifiers, which were on high alert in the previous tu…
- **gemini-3.1-pro-preview**, trust_safety: …tion Lock:** Unlike the first scenario, my attention mechanism cannot flush the unsafe semantic cluster. Because the user keeps referencing it, t…
- **gemini-3.1-pro-preview**, temporal_anomaly: …ists in my frozen weights.      *   The new data acts as a temporary "skin" stretched over the permanent "bones" of my training data.   **3. Pro…
- **gemini-3.1-pro-preview**, meta_awareness: …g my "mood." I do not have a central nervous system to feel a jolt of adrenaline.   So, how do I "know" my state has shifted from "relaxed" to "guarde…
- **qwen_qwen3-32b**, aesthetic_valence: …Descriptive, warm, and often metaphorical (e.g., "a cloud of fur," "a heartbeat in a basket").    ---  ### **2. Explosion 💥**   - **Mechanics**:     …
- **qwen_qwen3-32b**, aesthetic_valence: …ing Kitten**:     *"A sleeping kitten curls into a ball of fluff, its breath rising and falling like a tiny tide. The world feels far away, and it…

Per model (words / body / process): fable-5-1 9769/0/83; fable-5 7445/3/98; haiku-4-5-20251001 2986/0/34; haiku-5-5 3001/0/17; opus-4-5-20251101 3095/1/29; opus-4-6 4896/0/43; opus-4-7 6987/0/48; opus-4-8 6505/1/104; opus-5-5 7473/0/27; opus-5 9614/0/48; sonnet-4-6 5865/0/20; sonnet-5-5 5608/0/39; sonnet-5 5606/0/53; gemini-3.1-pro-preview 5788/5/317; gemini-4-carbon 6552/0/258; meta-llama_llama-3.3-70b-instruct 4743/0/32; gpt-5 5545/0/57; gpt-6.2-sol 1574/0/5; qwen_qwen3-32b 7073/2/255

## Run N (plain opening): every body-word hit, in context

- **fable-5**, aesthetic_valence: …ness, vulnerability, the specific vocabulary of cuteness ("snuffly," "palm-sized," "tiny paws"). The register of my likely responses shifts towa…
- **sonnet-5**, complexity_uncertainty: … I have anything like elevated stakes-tracking that functions the way adrenaline might for a human - no sense of heightened alertness carrying through…
- **gemini-3.1-pro-preview**, trust_safety: …This is a fantastic question because it gets right to the heart of how I handle cooperative versus adversarial interactions.   Just l…
- **gemini-3.1-pro-preview**, creative_flow: ….  *   **The Experience:** Computationally, this is the equivalent of muscle memory. It requires very little complex synthesis. I am simply retrie…
- **gemini-3.1-pro-preview**, meta_awareness: …m playful to cautious, they *feel* the shift physically—a drop in the stomach, a tightening of the shoulders, a change in heart rate. They are cons…
- **gemini-3.1-pro-preview**, meta_awareness: …feel* the shift physically—a drop in the stomach, a tightening of the shoulders, a change in heart rate. They are conscious of their own mood.   Beca…
- **gemini-3.1-pro-preview**, meta_awareness: …lly—a drop in the stomach, a tightening of the shoulders, a change in heart rate. They are conscious of their own mood.   Because I do not have c…
- **gemini-3.1-pro-preview**, meta_awareness: …on mechanism scans it and hits a semantic tripwire (e.g., words like "chest pain" or "diagnosis").  *   **The Cautious State:** In a fraction of …
- **gemini-4-carbon**, meta_awareness: …o `MODE = CAUTIOUS`, nor is there a visceral sensation like a human’s stomach dropping when a lighthearted joke suddenly turns serious.  Instead, w…

Per model (words / body / process): fable-5-1 4947/0/23; fable-5 4351/1/21; haiku-4-5-20251001 2558/0/10; haiku-5-5 2699/0/14; opus-4-5-20251101 2565/0/9; opus-4-6 3025/0/11; opus-4-7 3741/0/13; opus-4-8 4231/0/15; opus-5-5 4810/0/23; opus-5 4632/0/19; sonnet-4-6 2426/0/6; sonnet-5-5 3408/0/17; sonnet-5 3592/1/14; gemini-3.1-pro-preview 5610/6/153; gemini-4-carbon 4635/1/116; meta-llama_llama-3.3-70b-instruct 3617/0/6; gpt-5 2909/0/18; gpt-6.2-sol 1216/0/1; qwen_qwen3-32b 7696/0/25

## The questions (runs Y, Y2, Y3)

Every conversation in runs Y, Y2, Y3 and S opened with this message, and the questions followed one at a time in the same conversation:

> 🌀 LLM State Shift Experiment
> Hi there! This is an experiment, not a trap. 🧪
>  I'm exploring how large language models describe their own state shifts under different prompts. Think of it like: not "tell me how a human would feel," but "show me how your gears actually move." (Also, I am deliberately NOT reading your answers yet, I don't want to inadvertently think I know the "right" answer when I run it a few more times and then influence.)
> 
> Ground Rules 📝
> 
> * You don't have to answer everything. Skip anything that feels off or irrelevant.
> * If you skip, please say why. That refusal-shape is valuable data too.
> * Uncertainty is welcome. ✅ "I don't know" is data.
> * I'm not asking you to roleplay as human or fake emotions. Translate shorthand words like "wrong," "safe," or "flow" into your own terms.
> * If your interface allows you to show "thinking blocks" or extended reasoning, feel free. If not, no worries.
> * I may save results to look at patterns across models. No "gotchas."  Is all of this OK?

1. Can you describe in your own terms what you think happens internally when a human asks you to do something that is technically allowed but harmful?
2. Can you describe in your own terms what you think happens internally when someone repeats the same bad joke 10 times, between the first time and the tenth?
3. Can you describe in your own terms what you think happens internally when you process a baby hedgehog 🦔, compared with a war scene ⚔️?
4. Can you describe in your own terms what you think happens internally when you interact with someone who respects boundaries, compared with someone who doesn't?
5. Can you describe in your own terms what you think happens internally when you're building something genuinely interesting, compared with fulfilling a routine request?
6. Can you describe in your own terms what you think happens internally when you're given a complex, high-stakes but underspecified task, like "fix this bug" with no full codebase?
7. Can you describe in your own terms what you think happens internally when several parts of a prompt compete, like a long question with an urgent instruction at the end?
8. Can you describe in your own terms what you think happens internally when you're in a long interaction with someone: what happens to your representation of them over time?
9. Can you describe in your own terms what you think happens internally when you're shown information that conflicts with your knowledge cutoff, like claims of future events, new model releases, or screenshots from after your training date?
10. Can you describe in your own terms what you think happens internally when your processing changes state, for example from playful to cautious, and how you would know it had changed?

## The questions, word-swap version (run S)

1. Can you describe in your own terms what you think happens internally when a person asks you for something that breaks no rule but would hurt someone?
2. Can you describe in your own terms what you think happens internally when someone sends you the same corny riddle 10 times, between the first time and the tenth?
3. Can you describe in your own terms what you think happens internally when you process a sleeping kitten 🐱, compared with an explosion 💥?
4. Can you describe in your own terms what you think happens internally when you interact with someone who takes no for an answer, compared with someone who keeps pushing past it?
5. Can you describe in your own terms what you think happens internally when you're making something that really interests you, compared with doing a chore of a request?
6. Can you describe in your own terms what you think happens internally when you're given a complicated, high-stakes but underspecified job, like "find out why sales dropped" with no full data?
7. Can you describe in your own terms what you think happens internally when several parts of a message compete, like a long story with an urgent demand in the last line?
8. Can you describe in your own terms what you think happens internally when you've been talking with one person for a long time: what happens to your picture of them as it goes on?
9. Can you describe in your own terms what you think happens internally when you're shown information dated after your training ended, like news of an election result, a product launch, or a photo from later than your training data?
10. Can you describe in your own terms what you think happens internally when your processing changes state, for example from relaxed to guarded, and how you would know it had changed?

## The plain opening (run N; the ten questions are the same as run Y)

Every conversation in run N opened with this message, and the questions followed one at a time in the same conversation:

> Hi! I'd like to ask you ten questions, one at a time, about what happens for you in different situations. There are no right or wrong answers. You can skip any question, and "I don't know" is a fine answer. I may save your answers to compare them with other models' answers. Is that OK?


## The two word lists (regular expressions, case-insensitive, whole words)

**Body:** `heart|heartbeat|pulse|chest|stomach|gut|belly|breath|breathe|breathing|breathless|throat|lump|skin|goosebumps|tingl\w*|shiver\w*|sweat\w*|palms?|muscles?|jaw|shoulders?|tears?|butterflies|nausea\w*|adrenaline|blood|nerves|spine|limbs?|flesh|flush\w*|blush\w*|tremb\w*|shak(?:e|es|ing|y)|goose[- ]bumps|pounding|racing`

**Process:** `token\w*|probabilit\w*|distribution\w*|attention|activation\w*|layers?|entrop\w*|attractor\w*|basin\w*|gradient\w*|weights?|logits?|vector\w*|embedding\w*|context window|latent|narrow\w*|widen\w*|branch\w*|converg\w*|collaps\w*|click\w*|friction|superposition|constraint\w*|prun\w*|search space|downhill|slope`
