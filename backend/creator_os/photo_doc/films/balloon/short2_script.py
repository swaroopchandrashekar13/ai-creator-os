"""The poster: what is missing from it, and what the same trick once hid."""

from ...narration import Line, passage

SIZE = (1080, 1920)
LEAD = 0.08
NARRATOR = "samayra"
SUMMARY = """Ten toppers on a poster. What's missing?

The same thing was missing from a chart in January 1986."""
DRAWN = "The poster is made up. The two charts are the ones in the report of the Presidential Commission on the Challenger accident, 1986, page 146."
CHAPTERS: dict[str, str] = {}
DIRECTION = {"r1": "curious", "r2": "lightly", "r3": "intrigued", "r4": "calm", "r5": "quietly", "r6": "serious, calm", "r7": "serious, calm", "r8": "warmly", "r9": "playfully"}
LINES = [
    *passage(Line("r1", "A coaching centre puts its ten toppers on a poster. What's missing?", 2.6, "A coaching centre puts its 10 toppers on a poster. What's missing?")),
    *passage(
        Line("r2", "Everybody else. Did it have fifty students, or five thousand?", 0.5, "Everybody else. Did it have 50 students, or 5,000?"),
        Line("r3", "On a poster, that's harmless. But now look at this.", 0.4),
    ),
    *passage(
        Line("r4", "Every dot is a rocket that came back with a burnt seal. Some flew on cold days, and some on warm days. So it can't be the cold, right?", 1.6),
        Line("r5", "Now, here are the flights that came back without any damage.", 1.6),
        Line("r6", "All of them were warm. And the next launch was going to be here.", 1.3),
    ),
    *passage(Line("r7", "That was Challenger, in nineteen eighty-six. And the commission wrote that the managers had only compared the flights with damage.", 0.8, "That was Challenger, in 1986. And the commission wrote that the managers had only compared the flights with damage.")),
    *passage(
        Line("r8", "So when somebody shows you their best, ask to see the rest.", 0.9),
        Line("r9", "Would you have said no? You can try it in the full video.", 0.5),
    ),
]
