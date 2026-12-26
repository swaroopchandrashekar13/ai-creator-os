"""The third Short: one decision, and then the real landing."""

from ...narration import Line, passage
from .script import DRAWN  # noqa: F401

SUMMARY = """One try to land on the Moon. Do you choose the small area that you know well, or one that is 40 times as big? India tried the small one in 2019 and crashed. For Chandrayaan-3 it chose 4 by 2.5 kilometres, and on 23 August 2023 it landed.

The pictures of the landing are real, from the lander's own camera. The full film shows what had gone wrong the first time, and what else India changed."""
SIZE = (1080, 1920)
LEAD = 0.05
NEXT = ("Part 3 of 3", "Subscribe. The next film:", "Kalpana Chawla's last flight")
NARRATOR = "samayra"
DIRECTION = {"s1": "playfully", "s2": "calm", "s4": "serious, calm", "s5": "proudly", "s6": "curious"}  # for the narrator: how the line starts
LINES = [
    *passage(
        Line("s1", "You have one try to land on the Moon. Do you choose A, or B?", 0.5),
        Line("s2", "A is small. You can check that ground very well, but you have to hit it exactly.", 0.4),
        Line("s3", "B is forty times as big. It's easy to reach, but your lander has to find a safe place by itself.", 3.2,
             "B is 40 times as big. It's easy to reach, but your lander has to find a safe place by itself."),
    ),
    *passage(
        Line("s4", "India tried A in two thousand and nineteen, and crashed. So for the next one, they chose B.", 0.6,
             "India tried A in 2019, and crashed. So for the next one, they chose B."),
        Line("s5", "This is real. It's what the lander saw on the way down.", 5.2),
    ),
    *passage(Line("s6", "It landed. So what had gone wrong the first time? That's in the full film.", 1.6)),
]
