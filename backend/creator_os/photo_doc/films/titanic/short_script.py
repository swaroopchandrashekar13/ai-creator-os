"""Short 1 of the Titanic film: add up the prices. Which ship it is comes afterwards, so the title and the first hashtags must not say it."""

from ...narration import Line, passage
from . import script as film

FILM = "https://www.youtube.com/@fatalflawsdocs"
SIZE = (1080, 1920)
LEAD = 0.08
NARRATOR = "david"
SUMMARY = """Six telegrams, five prices, fifteen seconds. Add them up, and then say what the one without a price said."""
DRAWN = "The desk, the telegrams with a price and their prices are made by us. The telegram without a price has the real words of a message that reached a ship on 14 April 1912, as the British report of that year prints them."
CHAPTERS: dict[str, str] = {}
SLIP = film.SLIP
DIRECTION = {**film.DIRECTION, "u1": "friendly, a little faster", "u2": "serious", "u3": "calm", "u4": "quietly"}
_TOLD = {x.id: x for x in film.LINES}
LINES = [
    *passage(Line("u1", "Add up the prices on these telegrams. It takes fifteen seconds.", 0.35, "Add up the prices on these telegrams. It takes 15 seconds.")),
    *(_TOLD[i] for i in ("o3", "o4", "o5", "o6")),
    *passage(
        Line("u2", "It was a warning about ice. And it's real. The ship was the Titanic.", 0.5),
        Line("u3", "It came in two hours before the iceberg. The radio man had a pile of paid telegrams to send, and this one was free. It never left his room.", 0.5, "It came in 2 hours before the iceberg. The radio man had a pile of paid telegrams to send, and this one was free. It never left his room."),
        Line("u4", "And it was one of six. What they show together is in the full video.", 0.5, "And it was one of 6. What they show together is in the full video."),
    ),
]
