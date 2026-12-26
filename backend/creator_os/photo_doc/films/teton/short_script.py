"""The vertical Short. Two glasses of water: the viewer works out which one is dangerous, and sees the proof in real photographs.
The question it leaves open, why the engineer waited, is answered in the film."""

from ...narration import Line, passage
from .script import DRAWN  # noqa: F401 - the same words about what is real go under the Short

SUMMARY = """Big dams leak a little, and clear water can be normal. Muddy water means that soil is leaving with it, so it has to be reported at once.

The photographs are real: Teton Dam, Idaho, on the morning of 5 June 1976. The full film gives you the evidence and lets you decide when to call."""
SIZE = (1080, 1920)
LEAD = 0.05
NARRATOR = "david"
DIRECTION = {"s1": "intrigued", "s2": "calm", "s3": "curious", "s4": "quietly", "s5": "calm", "s6": "serious, calm", "s7": "serious, calm", "s8": "curious"}  # for the narrator: how the line starts
LINES = [
    *passage(
        Line("s1", "One of these two glasses means that a dam is about to break. Which one?", 1.0),
        Line("s2", "Big dams leak a little, and if the water is clear, that can be normal.", 0.3),
    ),
    *passage(
        Line("s3", "But if it's muddy, ask yourself where the mud comes from.", 0.9),
        Line("s4", "It comes from inside the dam.", 0.8),
    ),
    *passage(
        Line("s5", "At Teeton Dam in Idaho, they saw muddy water before eight in the morning.", 0.3, "At Teton Dam in Idaho, they saw muddy water before 8 in the morning."),
        Line("s6", "These are real photographs of what came next. Before noon, the dam was gone.", 1.2),
    ),
    *passage(
        Line("s7", "But the people in the valley weren't warned until almost eleven. The engineer had a reason to wait.", 0.2, "But the people in the valley weren't warned until almost 11. The engineer had a reason to wait."),
        Line("s8", "Would you have waited? Judge for yourself, in the full film.", 1.3),
    ),
]
