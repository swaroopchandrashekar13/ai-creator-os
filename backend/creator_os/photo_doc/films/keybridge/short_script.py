"""Short 1: the experiment. What falls when one pillar goes? The viewer says it first, and then watches it. The physics is worked out in scenes/src/collapse.py."""
from ...narration import Line, passage

FILM = "https://www.youtube.com/@fatalflawsdocs"
SIZE = (1080, 1920)
CHAPTERS: dict[str, str] = {}
SUMMARY = "A bridge on four pillars, and a ship that's about to knock one of them out. How much of the bridge falls? Say it before you see it."
DRAWN = "The model is a computer animation. It has the spans of the real Key Bridge in Baltimore and fewer bars, and how it falls is worked out from the weights, not drawn by hand."
NARRATOR = "david"
DIRECTION = {"m1": "intrigued", "m2": "friendly", "m3": "serious", "m4": "calm", "m5": "firmly"}
LEAD = 0.05
VOTE = 4.2
LINES = [
    *passage(Line("m1", "A ship is about to knock out one pillar of this bridge. How much of it falls? A, only the part next to it. B, half of the bridge. Or C, all of it.", VOTE,
                  "A ship is about to knock out one pillar of this bridge. How much of it falls? A: only the part next to it. B: half of the bridge. Or C: all of it.")),
    *passage(
        Line("m2", "First, a small ship. That really happened, in nineteen eighty, and there was hardly any damage.", 0.6, "First, a small ship. That really happened, in 1980, and there was hardly any damage."),
        Line("m3", "And now one that's ten times as big. Ten times the weight means ten times the energy.", 6.0, "And now one that's ten times as big. Ten times the weight means ten times the energy."),
    ),
    *passage(Line("m4", "It's C. The long part of this bridge was one single piece of steel. Take one pillar away, and the others can't carry it.", 0.7)),
    *passage(Line("m5", "The real one was the Key Bridge in Baltimore. And in the full video, you get seventy-six seconds to clear it.", 0.6, "The real one was the Key Bridge in Baltimore. And in the full video, you get 76 seconds to clear it.")),
]
