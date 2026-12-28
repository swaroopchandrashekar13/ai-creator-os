"""Short 2: find the wire. A search with one fair answer: the blue collar is missing on exactly one of them."""
from ...narration import Line, passage

FILM = "https://www.youtube.com/@fatalflawsdocs"
SIZE = (1080, 1920)
CHAPTERS: dict[str, str] = {}
SUMMARY = "One of these wires shut down a container ship of 300 metres, a few minutes before it hit the Key Bridge in Baltimore. Can you find it?"
DRAWN = "The wires and the ship at night are computer reconstructions, simplified, after the figures in the accident report NTSB MIR-25-40. The photograph of the wreck is real."
NARRATOR = "david"
DIRECTION = {"q1": "intrigued", "q2": "friendly", "q3": "calm", "q5": "serious", "q6": "thoughtfully"}
LEAD = 0.05
VOTE = 6.4
LINES = [
    *passage(Line("q1", "One of these wires shut down a ship that was three hundred metres long. Can you find it?", VOTE, "One of these wires shut down a ship that was 300 metres long. Can you find it?")),
    *passage(
        Line("q2", "Time's up. It's this one.", 0.7),
        Line("q3", "On all the others, you can see the blue collar. Here, the label sits on top of it. So the wire never went all the way in.", 0.8),
    ),
    *passage(
        Line("q4", "One night in March, twenty twenty-four, the contact failed, and the whole ship went dark.", 0.5, "One night in March 2024, the contact failed, and the whole ship went dark."),
        Line("q5", "Four minutes later, it hit the Key Bridge in Baltimore. Six people died.", 0.9),
    ),
    *passage(
        Line("q6", "There were thousands of wires like this on board, and nobody had noticed the one that was wrong.", 0.4),
        Line("q7", "But there's something else about that night. It's in the full video, and you'll probably miss it, too.", 0.6),
    ),
]
