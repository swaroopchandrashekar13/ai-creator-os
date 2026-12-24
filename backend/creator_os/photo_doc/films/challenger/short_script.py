"""The vertical Short. The viewer solves the chart, and the answer opens the next question: that one is answered in the film."""

from ...narration import Line, passage
from .script import DRAWN  # noqa: F401 - the same words about what is real go under the Short

SUMMARY = """Something is missing from this chart. Can you spot it? The night before Challenger launched, only the flights with damage were compared.

The full film shows the thirty minutes in which “no” became “yes”."""
SIZE = (1080, 1920)
LEAD = 0.05
LINES = [
    *passage(
        Line("s1", "Something is missing from this chart. Can you spot it?", 0.3),
        Line("s2", "Every dot is a shuttle flight that came back with a damaged seal. Some were cold, and some were warm.", 0.3),
    ),
    *passage(
        Line("s3", "The night before Challenger launched, the engineers blamed the cold and said no.", 0.1),
        Line("s4", "Their managers looked at flights like these, and saw no clear pattern.", 0.9),
    ),
    *passage(
        Line("s5", "What's missing is every flight where nothing went wrong.", 0.3),
        Line("s6", "Here they are. All of them were warm.", 0.4),
        Line("s7", "And this is where Challenger was. Seven people died.", 1.0, "And this is where Challenger was. 7 people died."),
    ),
    *passage(
        Line("s8", "So why did the company say yes, only thirty minutes after its engineers said no?", 0.1, "So why did the company say yes, only 30 minutes after its engineers said no?"),
        Line("s9", "One of them remembered a sentence about a hat. That's in the full film.", 1.3),
    ),
]
