"""Short 3 of the Titanic film: what the ship answered to the last warning, and what happened a few minutes later."""

from ...narration import Line, passage
from . import script as film

FILM = "https://www.youtube.com/@fatalflawsdocs"
SIZE = (1080, 1920)
LEAD = 0.08
NARRATOR = "david"
SUMMARY = """"Say, old man, we are stopped and surrounded by ice." - "Shut up, shut up, I am busy; I am working Cape Race." That was the last ice warning the Titanic got, and its answer, as the other radio man told it to the United States Senate."""
DRAWN = "The desk is computer animation made by us and not a copy of the one on the ship. The photographs are real."
CHAPTERS: dict[str, str] = {}
DIRECTION = {**film.DIRECTION, "w1": "matter-of-fact", "w2": "calm", "w3": "calm", "w4": "quietly", "w5": "calm", "w6": "quietly"}
_TOLD = {x.id: x for x in film.LINES}
LINES = [
    *passage(
        Line("w1", "Shut up, I am busy. That's what the Titanic answered to its last warning about ice.", 0.5, "“Shut up, I am busy.” That's what the Titanic answered to its last warning about ice."),
        Line("w2", "It came from the Californian. That ship had stopped for the night, because there was ice as far as they could see. So its radio man called over. Say, old man, we are stopped and surrounded by ice.", 0.5, "It came from the Californian. That ship had stopped for the night, because there was ice as far as they could see. So its radio man called over: “Say, old man, we are stopped and surrounded by ice.”"),
        Line("w3", "The Titanic's radio man was sending the passengers' telegrams to a station on land, and he couldn't hear it with somebody else talking.", 0.45),
    ),
    _TOLD["g3"],
    *passage(
        Line("w4", "A few minutes later, the Titanic hit an iceberg.", 0.9),
        Line("w5", "The Carpathia was much further away. But it heard the call for help, and it came. Seven hundred and eleven people were saved.", 0.6, "The Carpathia was much further away. But it heard the call for help, and it came. 711 people were saved."),
        Line("w6", "And all evening, there had been another warning on the Titanic's desk. You can read it in the full video.", 0.5),
    ),
]
