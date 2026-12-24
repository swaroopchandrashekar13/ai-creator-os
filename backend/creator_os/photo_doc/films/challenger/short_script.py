"""The vertical Short: one puzzle with its own answer. Its last picture leads back into the first."""

from ...narration import Line

SUMMARY = """The night before Challenger launched, the engineers said it was too cold. Their managers compared the flights where a rubber seal had been damaged, and saw no pattern. Can you see what is missing?"""
SIZE = (1080, 1920)
LEAD = 0.05
LINES = [
    Line("s1", "That's ice. On a launch pad.", 0.35),
    Line("s2", "The night before, the engineers said, don't launch. It's too cold for the rubber seals.", 0.4, "The night before, the engineers said: don't launch. It's too cold for the rubber seals."),
    Line("s3", "So their bosses compared every flight where a seal got damaged. Some were cold. Some were warm. No pattern.", 0.4),
    Line("s4", "And they said go.", 0.7),
    Line("s5", "Seven people died.", 1.7, "7 people died."),
    Line("s6", "But something is missing from this chart. Can you see it?", 3.2),
    Line("s7", "It's the flights where nothing went wrong. Here they are.", 1.0),
    Line("s8", "All of them were warm. Every cold flight had damage.", 0.5),
    Line("s9", "And that morning was here.", 1.0),
]
