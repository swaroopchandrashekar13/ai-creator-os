"""Short 3 of Six Tricks, TRUST: the lamp of the valve. Every line but the last is a take of the film."""

from dataclasses import replace

from .script import DIRECTION as FILM_DIRECTION
from .script import DRAWN, NARRATOR  # noqa: F401
from .script import LINES as FILM
from .short2_script import MORE

L = {x.id: x for x in FILM}
SUMMARY = """A light goes off. So, is the valve open, or closed? In 1979, trained people in a nuclear power plant trusted the light.

This is number 3 of six tests. The full video has them all, and the sixth you have to find yourself."""
SIZE = (1080, 1920)
LEAD = 0.06
DIRECTION = {**FILM_DIRECTION, "y1": "playfully"}
LINES = [replace(L["c1"], pause=0.6), replace(L["c2"], pause=3.3), replace(L["c3"], pause=0.3), replace(L["c4"], pause=0.4), replace(L["c5"], pause=0.2),
         replace(L["c6"], pause=0.4), replace(L["c7"], pause=0.4), *MORE]
