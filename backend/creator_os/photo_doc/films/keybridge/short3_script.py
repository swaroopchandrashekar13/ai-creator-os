"""Short 3, for viewers in India: the sailors who stayed on board when the bridge on their ship was blown up.

Checked on 28 December 2026: 21 sailors, 20 from India and one from Sri Lanka; no visas or shore passes, two investigations, and the ship still had to be run; on 13 May
2024, seven weeks after the accident, charges cut the part of the bridge that lay on the bow, with the crew below deck (BBC, 15 May 2024; CNN, 20 May 2024; US Coast Guard)."""
from ...narration import Line, passage

FILM = "https://www.youtube.com/@fatalflawsdocs"
SIZE = (1080, 1920)
CHAPTERS: dict[str, str] = {}
SUMMARY = "In May 2024, a bridge was about to be blown up on top of the ship Dali, and 21 sailors were still on board, 20 of them from India. Why did nobody let them off?"
DRAWN = "The photographs are real. The ship at night is a computer reconstruction, simplified."
NARRATOR = "samayra"
DIRECTION = {"r1": "serious", "r2": "curious", "r3": "calm", "r5": "quietly", "r6": "intrigued"}
LEAD = 0.05
VOTE = 4.4
LINES = [
    *passage(
        Line("r1", "They're about to blow up a bridge, right on top of this ship. And twenty Indian sailors are still on board.", 0.35, "They're about to blow up a bridge, right on top of this ship. And 20 Indian sailors are still on board."),
        Line("r2", "Why doesn't anybody let them off? A, it's safer on board. B, they're not allowed to go ashore. Or C, the ship needs them.", VOTE,
             "Why doesn't anybody let them off? A: it's safer on board. B: they're not allowed to go ashore. Or C: the ship needs them."),
    ),
    *passage(
        Line("r3", "It's B and C. Seven weeks earlier, their ship had lost its power and hit the Key Bridge in Baltimore. Six road workers died, and a part of the bridge came down on the bow.", 0.5),
        Line("r4", "After that, the crew couldn't go home. They had no passes for going ashore, there were two investigations, and somebody had to keep the ship running.", 0.5),
        Line("r5", "So on the thirteenth of May, twenty twenty-four, they waited below deck, while the explosives cut the steel on the bow above them.", 1.0,
             "So on 13 May 2024, they waited below deck, while the explosives cut the steel on the bow above them."),
    ),
    *passage(Line("r6", "But why had the ship lost its power at all? It was one small label on one wire. The whole story is in the full video, and you'll have to make a decision in it.", 0.6)),
]
