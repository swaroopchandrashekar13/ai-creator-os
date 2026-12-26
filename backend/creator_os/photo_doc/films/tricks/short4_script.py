"""Short 4 of Six Tricks, FIX IT: two engines and one very small needle."""

from dataclasses import replace

from ...narration import Line, passage
from .script import DIRECTION as FILM_DIRECTION
from .script import DRAWN, NARRATOR  # noqa: F401
from .script import LINES as FILM
from .short2_script import MORE

L = {x.id: x for x in FILM}
SUMMARY = """One of your two engines is coming apart. Which one do you shut down? The answer is on the panel the whole time.

This is number 4 of six tests. The full video has them all, and the sixth you have to find yourself."""
SIZE = (1080, 1920)
LEAD = 0.06
DIRECTION = {**FILM_DIRECTION, "x3": "tense", "x4": "serious, calm", "x5": "quietly", "y1": "playfully"}
LINES = [
    *passage(Line("x3", "You're the pilot, and one of your two engines is coming apart. The whole plane is shaking, and there's smoke.", 0.2,
                  "You're the pilot, and 1 of your 2 engines is coming apart. The whole plane is shaking, and there's smoke.")),
    replace(L["d2"], pause=3.4),
    replace(L["d3"], pause=1.3),
    replace(L["d4"], pause=0.6),
    replace(L["d5"], pause=0.4),
    *passage(
        Line("x4", "That was a real flight, over England, in nineteen eighty-nine. Just before the runway, the left engine gave up.", 0.2,
             "That was a real flight, over England, in 1989. Just before the runway, the left engine gave up."),
        Line("x5", "Forty-seven people died.", 0.7, "47 people died."),
    ),
    replace(L["d8"], pause=0.5),
    *MORE,
]
