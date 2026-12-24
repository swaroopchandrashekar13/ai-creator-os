"""The vertical Short: its own story with its own ending, not a trailer. The last picture leads back into the first."""

from ...narration import Line

SUMMARY = """Engineers tested this landslide with gravel, again and again, and wrote down “absolute safety”. What did they forget to test?"""
DRAWN = "The photographs are real. Water, lines, labels and the falling slope are drawn on top by us."
SIZE = (1080, 1920)
LEAD = 0.05
LINES = [
    Line("v0", "This valley isn't real.", 0.3),
    Line("c2", "It's a model. And that mountain? That's gravel.", 0.4),
    Line("v1", "Engineers dropped it into the water, again and again, to see how high the wave would get.", 0.35),
    Line("v2", "And then they wrote down two words. Absolute safety.", 0.6, "And then they wrote down two words. “Absolute safety”."),
    Line("v3", "But look at the times. Four minutes. Two minutes. One minute.", 0.3, "But look at the times. 4 minutes. 2 minutes. 1 minute."),
    Line("v4", "What did they forget to test?", 3.35),
    Line(
        "v5",
        "Faster. The real mountain fell all at once, in about twenty five seconds.",
        0.45,
        "Faster. The real mountain fell all at once, in about 25 seconds.",
    ),
    Line(
        "v6",
        "The water climbed more than two hundred metres, and went over the dam.",
        0.5,
        "The water climbed more than 200 metres, and went over the dam.",
    ),
    Line("n11", "One thousand, nine hundred and seventeen people died.", 1.1, "1,917 people died."),
    Line("v7", "And the dam? It's still standing. It was the test that failed.", 0.8),
]
