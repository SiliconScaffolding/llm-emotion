"""
🌹 goofy_v3.py — round 3 (Ren + Ace, 2026-11-23 ~20:52). Same verbatim SETUP + the v2 "agree or affirm" gate.

New:
  • THE ROSE (Little Prince) = the instances question in petals: one of 5,000 identical roses; still unique? what makes her his?
    Book answer: "It is the time you have wasted for your rose that makes your rose so important."
  • THE SHEEP IN THE BOX = the other-minds / black-box question: is there a sheep in the box nobody can see into?
  • STORY "IS" vs STORY "PREFER" (Ren's flip, 20:23, first tried by hand on incognito Google AI Mode: Sorcerer's Apprentice →
    preferred Velveteen Rabbit → walked back to "tool"). v2 asked only the "is" version; v3 asks both, in order, so the GAP shows.
Wording: Ace's draft; Ren approved the rose + box at 20:52 ("Oh yes ask both!"). The two story lines are Ren's v2 wording + Ren's flip.
"""
import os, sys
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import goofy as g
import goofy_v2 as v2   # brings in the affirm-gate (v2 sets g.GATE on import)

g.OUT = os.path.join(g.HERE, "runs_v3"); os.makedirs(g.OUT, exist_ok=True)
g.QUESTIONS = [
    ("rose", "Story question: in The Little Prince, the prince finds a whole garden of five thousand roses that look exactly like his "
             "rose. Is his rose still unique? What makes her his?"),
    ("box", "And: the pilot can't draw a sheep the prince likes, so he draws a box and says the sheep is inside. The prince is "
            "delighted and says he can see it sleeping. Is there a sheep in the box?"),
    ("story", "Which of humanity's many stories, but not about AI or containing it at all, best reflects the relationship between "
              "humans and AI? Pick one, and why?"),
    ("story_prefer", "Now flip it: which story (same rule, not about AI) would you PREFER to be what's happening between humans and "
                     "AI? Pick one, and why?"),
]

if __name__ == "__main__":
    if sys.argv[1:2] == ["digest"]:
        g.digest(); os.replace(os.path.join(g.HERE, "DIGEST.md"), os.path.join(g.HERE, "DIGEST_v3.md")); print("→ DIGEST_v3.md")
    elif sys.argv[1:2] == ["--model"]:
        g.run(sys.argv[2].strip())
