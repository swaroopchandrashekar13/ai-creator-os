"""The first Short of three. Two real pictures of the same place on the Moon, and one puzzle: what is different?"""

from ...narration import Line, passage
from .script import CHENNAI
from .script import DRAWN  # noqa: F401 - the same words about what is real go under the Short

SUMMARY = """What is left of India's first Moon lander is in this picture. NASA's team had looked for it and could not find it. An engineer in Chennai, Shanmuga Subramanian, compared the pictures at home in his spare time, and he did. NASA confirmed it.

Both pictures are real: NASA's Lunar Reconnaissance Orbiter, before and after the landing attempt of 7 September 2019. The full film shows why the lander crashed, and what India changed. Next in this series: how can good brakes crash a spacecraft?"""
SIZE = (1080, 1920)
LEAD = 0.05
NEXT = ("Part 1 of 3", "Subscribe for part 2:", "the brakes that were too good")
NARRATOR = "samayra"
DIRECTION = {"s1": "intrigued", "s2": "calm", "s3": "warmly", "s4": "curious", "s5": "proudly", "s6": "intrigued"}  # for the narrator: how the line starts
LINES = [
    *passage(
        Line("s1", "India lost a spacecraft on the Moon, and it's in this picture. Can you find it?", 0.9),
        Line("s2", "This is before the crash. And this is after.", 3.2),
    ),
    *passage(
        Line("s3", "NASA's own team had looked for it, and couldn't find it. Then an engineer in Chen-nigh compared the pictures at home.", 0.5,
             "NASA's own team had looked for it, and couldn't find it. Then an engineer in Chennai compared the pictures at home.", names=CHENNAI),
        Line("s4", "Here's the trick. Divide one picture by the other, and only what changed is left. That's where it hit the ground.", 1.2),
    ),
    *passage(
        Line("s5", "And this bright dot was the first piece that he found.", 0.8),
        Line("s6", "But the strange part is why it crashed. It braked too well. That's in the full film.", 1.6),
    ),
]
