"""Short 5 of Six Tricks, THE ALARM: what everybody does to make it stop."""

from dataclasses import replace

from ...narration import Line, passage
from .script import DIRECTION as FILM_DIRECTION
from .script import DRAWN, NARRATOR  # noqa: F401
from .script import LINES as FILM
from .short2_script import MORE

L = {x.id: x for x in FILM}
SUMMARY = """An alarm shouts at you. Push, and it goes on. Pull, and it stops. So, what do you do?

This is number 5 of six tests. The full video has them all, and the sixth you have to find yourself."""
SIZE = (1080, 1920)
LEAD = 0.55  # the alarm comes first
DIRECTION = {**FILM_DIRECTION, "x6": "serious, calm", "x7": "quietly", "y1": "playfully"}
LINES = [
    replace(L["e1"], pause=1.6),
    replace(L["e2"], pause=0.9),
    replace(L["e3"], pause=3.0),
    replace(L["e4"], pause=0.5),
    replace(L["e5"], pause=2.2),
    replace(L["e6"], pause=0.2),
    replace(L["e7"], pause=0.5),
    *passage(
        Line("x6", "That was Air France four four seven, in two thousand and nine. After fifty-four seconds, the alarm stopped. And the plane kept falling.", 0.3,
             "That was Air France 447, in 2009. After 54 seconds, the alarm stopped. And the plane kept falling."),
        Line("x7", "Two hundred and twenty-eight people died.", 0.7, "228 people died."),
    ),
    replace(L["e10"], pause=0.5),
    *MORE,
]
