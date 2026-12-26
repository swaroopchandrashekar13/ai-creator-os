"""Short 1 of Oroville: what the sheriff wrote three times, and what was happening below the wall."""

from ...narration import Line, passage
from . import script as film

FILM = "https://www.youtube.com/@fatalflawsdocs"
SIZE = (1080, 1920)
LEAD = 0.08
NARRATOR = "david"
SUMMARY = """On 12 February 2017, 188,000 people below the tallest dam in the United States were told to leave their homes at once. The sheriff wrote it three times: this is not a drill. This is what was happening below the wall next to the dam."""
DRAWN = "The cut through the hill is computer animation made by us and simplified. The photographs are real. Words and arrows on them were added by us."
CHAPTERS: dict[str, str] = {}
DIRECTION = {**film.DIRECTION, "s1": "calm", "s2": "calm", "s3": "quietly"}
_TOLD = {x.id: x for x in film.LINES}
LINES = [
    *(_TOLD[i] for i in ("o1", "o2", "o3")),
    *passage(Line("s1", "The lake was running over that wall, for the first time ever. And below it, there was just a hill.", 0.45)),
    *(_TOLD[i] for i in ("h4", "k2")),
    *passage(
        Line("s2", "They got the lake down in time. But four days earlier, the geologists had asked if that wall had a fatal flaw.", 0.45, "They got the lake down in time. But 4 days earlier, the geologists had asked if that wall had a fatal flaw."),
        Line("s3", "What happened to that question? It's in the full video.", 0.5),
    ),
]
