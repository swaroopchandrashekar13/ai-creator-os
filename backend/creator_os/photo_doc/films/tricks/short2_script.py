"""Short 2 of Six Tricks, LISTEN: the two calls near Delhi. Most of it is said in the film too, so those takes are used again."""

from dataclasses import replace

from ...narration import Line, passage
from .script import DIRECTION as FILM_DIRECTION
from .script import DRAWN, NARRATOR, RADIO  # noqa: F401 - the same words about what is real go under the Short
from .script import LINES as FILM

L = {x.id: x for x in FILM}
SUMMARY = """Two calls from the tower, and one number to remember. The words are those of the real tape: near Delhi, on 12 November 1996.

This is number 2 of six tests. The full video has them all, and the sixth you have to find yourself."""
SIZE = (1080, 1920)
LEAD = 0.06
DIRECTION = {**FILM_DIRECTION, "x1": "calm", "y1": "playfully"}
MORE = passage(Line("y1", "The full video has six of these. How many will get you?", 1.0, "The full video has 6 of these. How many will get you?"))  # how Shorts 2 to 5 end
LINES = [
    *passage(
        Line("x1", "Just listen. You only have to remember one number.", 0.1, "Just listen. You only have to remember 1 number."),
        Line("x2", "You're flying towards Delhi, it's dark, and the controller is calling you.", RADIO),
    ),
    replace(L["b2"], pause=3.4),
    replace(L["b3"], pause=0.7),
    replace(L["b4"], pause=0.3),
    replace(L["b5"], pause=0.6),
    replace(L["b8"], pause=0.3),
    *MORE,
]
