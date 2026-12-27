"""Short 2 of the Titanic film: all the warnings on one map."""

from ...narration import Line, passage
from . import script as film

FILM = "https://www.youtube.com/@fatalflawsdocs"
SIZE = (1080, 1920)
LEAD = 0.08
NARRATOR = "david"
SUMMARY = """On 14 April 1912, the radio room of the Titanic picked up at least six messages about ice. Here they are on one map, together with the way the ship was going."""
DRAWN = "The map was drawn by us from the positions in the British report of 1912, and the wreck from the position of the US Coast Guard. The photographs are real."
CHAPTERS: dict[str, str] = {}
DIRECTION = {**film.DIRECTION, "v1": "calm, a little faster", "v2": "calm", "v3": "calm", "v4": "serious", "v5": "calm", "v6": "quietly"}
_TOLD = {x.id: x for x in film.LINES}
LINES = [
    *passage(
        Line("v1", "The Titanic got six warnings about ice in one day. This is what they look like on one map.", 0.45, "The Titanic got 6 warnings about ice in one day. This is what they look like on one map."),
        Line("v2", "The ship is coming from here. At nine in the morning, the Caronia. Before two, the Baltic, and then the Amerika. At half past seven, the Californian.", 0.4, "The ship is coming from here. At 9 in the morning, the Caronia. Before 2, the Baltic, and then the Amerika. At 7:30, the Californian."),
        Line("v3", "At eleven at night, the Californian again. It had stopped, because there was ice as far as they could see.", 0.4, "At 11 at night, the Californian again. It had stopped, because there was ice as far as they could see."),
        Line("v4", "And at twenty to ten, the Mesaba. All of this.", 0.7, "And at 9:40, the Mesaba. All of this."),
    ),
    *passage(
        Line("v5", "The ship hit the iceberg here. Nobody on the bridge had this map, because two of the messages never got there.", 0.5, "The ship hit the iceberg here. Nobody on the bridge had this map, because 2 of the messages never got there."),
        Line("v6", "One of them was the big one. Why it stayed in the radio room is in the full video.", 0.5),
    ),
]
