"""The second Short of three. A real email, and one decision: would you have pressed send? Whether it could have changed anything is the
film's question, and the report's answer is not a simple yes, so the Short does not say so either."""

from ...narration import Line, passage
from .script import DRAWN  # noqa: F401

SUMMARY = """These are the real words of an email that a NASA engineer wrote on 22 January 2003, and never sent. They are printed in the report of the Columbia Accident Investigation Board, page 157.

The full film gives you all the evidence and lets you decide. Next in this series: what the crew was told."""
SIZE = (1080, 1920)
LEAD = 0.05
NEXT = ("Part 2 of 3", "Subscribe for part 3:", "what the crew was told")
NARRATOR = "samayra"
DIRECTION = {"s1": "intrigued", "s2": "calm", "s3": "quietly", "s4": "seriously, reading aloud", "s6": "quietly", "s7": "softly", "s8": "curious"}  # for the narrator: how the line starts
LINES = [
    *passage(Line("s1", "A NASA engineer wrote this email, and never sent it. Would you have?", 0.7)),
    *passage(
        Line("s2", "Foam had hit the wing of a shuttle, with seven people on board. He wanted one photograph of the wing, and the answer was no.", 0.5,
             "Foam had hit the wing of a shuttle, with 7 people on board. He wanted one photograph of the wing, and the answer was no."),
        Line("s3", "So he wrote this.", 0.3),
        Line("s4", "In my humble technical opinion, this is the wrong, and bordering on irresponsible, answer.", 0.4, "“In my humble technical opinion, this is the wrong (and bordering on irresponsible) answer.”"),
        Line("s5", "If it's not safe, say so. Yes, it's that serious.", 0.8, "“If it's not safe, say so”? “Yes, it's that serious.”"),
    ),
    *passage(
        Line("s6", "Then he printed it, and didn't send it. He didn't want to jump the chain of command.", 0.6),
        Line("s7", "Ten days later, Columbia was lost.", 1.0, "10 days later, Columbia was lost."),
    ),
    *passage(Line("s8", "Would you have pressed send? And was it already too late? That's in the full film.", 1.6)),
]
