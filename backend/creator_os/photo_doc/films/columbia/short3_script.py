"""The third Short of three. What the crew was told, and what the test showed later. Whether anyone could have helped is the film's question."""

from ...narration import Line, passage
from .script import DRAWN, KALPANA  # noqa: F401

SUMMARY = """These are the real words of the email that NASA sent to the crew of Columbia on 23 January 2003, printed in the report of the Columbia Accident Investigation Board, page 159. The photograph of the hole is real too: a test on a real wing panel, July 2003.

The full film gives you all the evidence and lets you decide."""
SIZE = (1080, 1920)
LEAD = 0.05
NEXT = ("Part 3 of 3", "Subscribe. The next case:", "you decide again")
NARRATOR = "samayra"
DIRECTION = {"s1": "warmly", "s2": "calm, reading aloud", "s4": "serious, calm", "s5": "calm", "s6": "curious"}  # for the narrator: how the line starts
LINES = [
    *passage(Line("s1", "On the eighth day of Kulpana Chaavla's last flight, the crew got an email from Houston.", 0.4,
                  "On the 8th day of Kalpana Chawla's last flight, the crew got an email from Houston.", names=KALPANA)),
    *passage(
        Line("s2", "Something had hit the left wing at launch, it said. But it was not even worth mentioning.", 0.4, "Something had hit the left wing at launch, it said. But it was “not even worth mentioning”."),
        Line("s3", "There was absolutely no concern for entry.", 0.9, "There was “absolutely no concern for entry”."),
    ),
    *passage(
        Line("s4", "But nobody had looked at the wing. The engineers had asked for a picture, and the answer was no.", 0.6),
        Line("s5", "Later, investigators fired a piece of foam at a real shuttle wing. This is what it did.", 2.2),
    ),
    *passage(Line("s6", "Another shuttle was already being prepared. Could it have reached them in time? That's in the full film.", 1.6)),
]
