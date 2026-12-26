"""The second Short: braking too well sounds impossible, and then it makes sense."""

from ...narration import Line, passage
from .script import DRAWN  # noqa: F401

SUMMARY = """India's first Moon lander crashed on 7 September 2019 because it had braked too hard. The government told parliament so in November 2019, and in 2023 the chairman of ISRO explained the rest: engines that pushed harder than expected, a turn that the software did not allow, and a small target that it tried to reach.

There was nobody on board. The full film shows all the evidence, and then you are in charge of the next lander. Next in this series: A or B, where would you land?"""
SIZE = (1080, 1920)
LEAD = 0.05
NEXT = ("Part 2 of 3", "Subscribe for part 3:", "A or B: where would you land?")
NARRATOR = "samayra"
DIRECTION = {"s1": "curious", "s2": "calm", "s3": "serious, calm", "s4": "calm", "s5": "thoughtfully", "s6": "curious"}  # for the narrator: how the line starts
LINES = [
    *passage(
        Line("s1", "This Moon lander crashed because it braked too well. How is that possible?", 0.5),
    ),
    *passage(
        Line("s2", "There's no air on the Moon, so you brake with your engines. It had five of them, and they pushed harder than expected.", 0.5,
             "There's no air on the Moon, so you brake with your engines. It had 5 of them, and they pushed harder than expected."),
        Line("s3", "So it was off its path, and to get back, it had to turn, very fast. But the software had a limit, and didn't let it.", 0.6),
    ),
    *passage(
        Line("s4", "And it still had one order. Land inside this square. So, almost at the ground, it sped up to get there.", 1.2),
        Line("s5", "It did exactly what it had been told to do. The plan just had no answer for a day like that.", 0.8),
    ),
    *passage(Line("s6", "So what would you change for the next one? Decide in the full film.", 1.6)),
]
