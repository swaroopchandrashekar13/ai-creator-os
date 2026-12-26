"""The first Short of three. Real film, and one puzzle: can you see what hits the shuttle? What it did to the wing is the film's question."""

from ...narration import Line, passage
from .script import DRAWN  # noqa: F401 - the same words about what is real go under the Short

SUMMARY = """This is real film from a NASA tracking camera, 82 seconds after the launch of Columbia on 16 January 2003. Nobody saw it live. It was found on the film the next morning, with seven people already in space.

The full film gives you all the evidence and lets you decide. Next in this series: the email he never sent."""
SIZE = (1080, 1920)
LEAD = 0.05
NEXT = ("Part 1 of 3", "Subscribe for part 2:", "the email he never sent")
NARRATOR = "samayra"
DIRECTION = {"s1": "intrigued", "s2": "calm", "s3": "calm", "s4": "serious, calm", "s5": "calm", "s6": "curious"}  # for the narrator: how the line starts
LINES = [
    *passage(Line("s1", "Something is about to hit this space shuttle. Can you see it?", 3.2)),
    *passage(
        Line("s2", "Nobody saw it live. Here it is again, slower.", 2.6),
        Line("s3", "It's a piece of foam from the orange tank, about the size of a small suitcase.", 0.5),
    ),
    *passage(
        Line("s4", "This is real NASA film. They found it the next morning, and by then, seven people were already in space.", 0.6,
             "This is real NASA film. They found it the next morning, and by then, 7 people were already in space."),
        Line("s5", "The engineers wanted one photograph of the wing, to see how bad it was. And the answer was no.", 0.7),
    ),
    *passage(Line("s6", "So how bad was it? Judge for yourself, in the full film.", 1.6)),
]
