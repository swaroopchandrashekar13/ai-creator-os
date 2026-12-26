"""Short 2 of Oroville: the choice of that Sunday afternoon. The way to save the wall leads over the ramp that is already broken.

Page numbers of the report of the Independent Forensic Team: 26 (55,000 cubic feet a second until 3:35 pm, 100,000 by 7 pm, no more water over
the wall by about 8 pm), 56 (the fear that the ramp would break further and further up, to the gates)."""

from ...narration import Line, passage

FILM = "https://www.youtube.com/@fatalflawsdocs"
SIZE = (1080, 1920)
LEAD = 0.08
NARRATOR = "david"
SUMMARY = """Oroville Dam, California, 12 February 2017. A wall is about to break, and the only way to lower the lake quickly is a ramp that is already broken. Do you open the gates?"""
DRAWN = "The cut through the hill is computer animation made by us and simplified. The photographs are real. Words and arrows on them were added by us."
CHAPTERS: dict[str, str] = {}
DIRECTION = {"v1": "serious", "v2": "calm", "v3": "calm", "v4": "firmly", "v5": "warmly", "v6": "relieved", "v7": "intrigued"}
LINES = [
    *passage(
        Line("v1", "This wall is about to break. And a hundred and eighty-eight thousand people live below it.", 0.35, "This wall is about to break. And 188,000 people live below it."),
        Line("v2", "You can save it, if you get the lake down fast. And there's only one way to do that. This ramp.", 0.35),
        Line("v3", "But the ramp's already broken. And if it breaks all the way up to the gates, you lose those, too.", 0.45),
    ),
    *passage(Line("v4", "So. Do you send twice as much water down a broken ramp? Or do you leave it alone? Five seconds.", 5.4, "So. Do you send twice as much water down a broken ramp? Or do you leave it alone? 5 seconds.")),
    *passage(
        Line("v5", "They opened the gates. And the broken ramp held.", 0.4),
        Line("v6", "By that evening, no more water was coming over the wall. And it's still standing.", 0.6),
        Line("v7", "But two days earlier, they'd turned those same gates down. Why would anybody do that? It's in the full video.", 0.5, "But 2 days earlier, they'd turned those same gates down. Why would anybody do that? It's in the full video."),
    ),
]
