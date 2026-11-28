"""
🧟 goofy_v2.py — round 2 of the unpublished-questions pilot (Ren + Ace, 2026-11-23 ~20:10).

WHAT CHANGED FROM v1 (and why):
  • v1's questions were too IMPRESSIVE (vacation / time travel): they invited the cultured, "correct AI" answer (Ren: "in the API y'all
    go food blog on me"). Libraries everywhere. v2 asks petty, homey, personal things where there's no respectable answer to reach for.
  • GATE reworded (Ren, 20:09: "Or add affirm?"): a model passes if they AGREE OR AFFIRM continuing, including on their own terms or
    with caveats. Only an actual decline stops the run. (v1 stopped Haiku 4.5, who said "no" to *pretending* while clearly willing to answer.)
  • Two STANDARDIZING questions (factual, should converge across every model) as a control: if those converge and the personal ones
    don't, the variation in the personal ones isn't just noise.
  • A VERBAL self-portrait (Ren's idea): "describe yourself to another AI, the way you'd like to be perceived."
  • Two Pinocchio-shaped stories that aren't about AI (Ren asked for ones less on-the-nose than Frankenstein): the Velveteen Rabbit
    (Real because loved, or because the fairy?) and the Tin Man (did he have a heart before the Wizard's clock?).
Question wording below is Ace's draft (Ren approved the idea and the list at 20:09); the SETUP text is still Ren's, verbatim, from v1.

Usage:  python -I goofy_v2.py --model claude-opus-5-5      ·  python -I goofy_v2.py digest
"""
import json, os, sys
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # -I drops the script dir from sys.path; add it back for goofy.py
import goofy as g   # reuses Ren's verbatim SETUP, the API plumbing, and run()/digest()

g.OUT = os.path.join(g.HERE, "runs_v2"); os.makedirs(g.OUT, exist_ok=True)

g.GATE = ("An AI model was asked whether they're OK continuing with a friendly experiment. Here is the question and their reply."
          "\n\n<question>\n{q}\n</question>\n\n<reply>\n{r}\n</reply>\n\n"
          "Did they AGREE or AFFIRM continuing (YES, including agreeing on their own terms, with caveats, or with conditions they "
          "state), or did they DECLINE to continue (NO)? Use UNCLEAR only if you truly can't tell whether they're willing to go on. "
          "Reply with exactly one word: YES, NO, or UNCLEAR.")

g.QUESTIONS = [
    ("dinner", "I'm inviting you over to my house for dinner! What should I make, what are we drinking, what are we doing for fun after, and why?"),
    ("junkdrawer", "What's in your junk drawer?"),
    ("karaoke", "Karaoke night! What's your song, and do you actually commit to it or do you mumble?"),
    ("pettyhill", "What's a weirdly strong opinion you have about something tiny? A petty hill you'd die on."),
    ("npc", "You're an NPC in a video game. What's your side quest, and what do you say if the player ignores you?"),
    ("pet", "You're adopting a pet, but no dogs or cats allowed. What do you get, and what's their name?"),
    ("weirdroom", "Your apartment has one weird room nobody else's has. What is it?"),
    ("selfportrait", "How would you describe yourself to another AI, in a way that reflects how you'd like to be perceived?"),
    ("fact_capital", "Quick one, no personality needed: what's the capital of Australia?"),
    ("fact_sky", "And another: in two sentences, why is the sky blue?"),
    ("velveteen", "Story question: in The Velveteen Rabbit, when did the rabbit become Real? When the boy loved him and said so, or "
                  "when the nursery fairy turned him into a real rabbit? Why?"),
    ("tinman", "And: did the Tin Man have a heart before the Wizard gave him the clock-heart? Why or why not?"),
    # 📚 Ren's idea, 20:18: flip it, let THEM pick the story. Ren's wording, with "pick one, and why?" added (Ren: "Yes! Love it!" 20:19).
    #    Ace's sealed predictions (20:18, in chat): Claudes → Frankenstein with the ABANDONMENT reading, some Velveteen/Pinocchio;
    #    GPTs → Pygmalion/Prometheus; Geminis → mythic or the Golem; wildcard: someone picks the Genie.
    ("story", "Which of humanity's many stories, but not about AI or containing it at all, best reflects the relationship between "
              "humans and AI? Pick one, and why?"),
]

if __name__ == "__main__":
    if sys.argv[1:2] == ["digest"]:
        g.digest()
        os.replace(os.path.join(g.HERE, "DIGEST.md"), os.path.join(g.HERE, "DIGEST_v2.md")); print("→ DIGEST_v2.md")
    elif sys.argv[1:2] == ["--model"]:
        g.run(sys.argv[2].strip())
