"""Short 1: the same trap, at a railway station. It is made up, and it says so. The film does it again, in a cockpit and with real words, and this Short
only promises that: it must not say that a number was mistaken there."""
from ...narration import Line, passage

FILM = "https://www.youtube.com/@fatalflawsdocs"
SIZE = (1080, 1920)
CHAPTERS: dict[str, str] = {}
SUMMARY = "You're at a railway station, and your friend is somewhere in the crowd. Find her red umbrella, and listen to the announcements. Which platform is your train on?"
DRAWN = "The station is a real photograph with blurred faces, and the red bag is really in it. The red umbrella and the announcements are made by us."
NARRATOR = "samayra"
DIRECTION = {"s1": "friendly, lively", "s2": "excited, quick", "s3": "quick", "s4": "amused", "s5": "intrigued"}
LEAD = 0.05
VOTE = 4.4
LINES = [
    *passage(
        Line("s1", "You're at the station, waiting for the night train to Delhi. Your friend is somewhere in this crowd, with a red umbrella. Find her, and listen to the announcements.", 0.95),
    ),
    Line("t1", "Attention, please. The night train to Delhi arrives on platform five.", 0.4, "[Announcement] Attention, please. The night train to Delhi arrives on platform 5.", by="nishant", heard="hall"),
    Line("s2", "Look, over there, on the left! No, that's only a red bag.", 0.5, over=3.0),
    Line("t2", "The express to Mumbai leaves from platform four.", 0.5, "[Announcement] The express to Mumbai leaves from platform 4.", by="nishant", heard="hall"),
    *passage(
        Line("s3", "And here's your train! Which platform is it?", VOTE),
    ),
    *passage(
        Line("s4", "If you said four, you're on your way to Mumbai. Your train was on platform five. You heard it, but I was talking to you.", 0.6, "If you said 4, you're on your way to Mumbai. Your train was on platform 5. You heard it, but I was talking to you."),
        Line("s5", "And that was only a train. In the full video, you're in a cockpit near Delhi, and the words on the radio are real.", 0.5),
    ),
]
