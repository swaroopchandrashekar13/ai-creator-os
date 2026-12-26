"""Fly or wait: the decision on its own, and who you have just agreed with. The proof is in what the viewer has heard, and the film shows where."""

from ...narration import Line, passage

FILM = "https://www.youtube.com/@fatalflawsdocs"
SIZE = (1080, 1920)
LEAD = 0.08
NARRATOR = "samayra"
SUMMARY = """You own a hot-air balloon. 24 flights, and everybody has always come home. Tomorrow it will freeze, and your technician wants to wait. Do you fly?

The story is made up. The numbers are real."""
DRAWN = "The balloon and its seals are computer animation made by us. The photographs are real."
CHAPTERS: dict[str, str] = {}
DIRECTION = {"p1": "warmly", "p2": "calm", "p3": "excited", "p4": "calm", "p5": "firmly", "p6": "quietly", "p7": "serious, calm", "p8": "intrigued", "p9": "lightly"}
LINES = [
    *passage(
        Line("p1", "You own a hot-air balloon. Twenty-four flights, and everybody has always come home.", 0.25, "You own a hot-air balloon. 24 flights, and everybody has always come home."),
        Line("p2", "But on seven of them, a rubber seal came back burnt. There's a second one behind it, and that one has always held.", 0.35, "But on 7 of them, a rubber seal came back burnt. There's a second one behind it, and that one has always held."),
    ),
    *passage(
        Line("p3", "Tomorrow is your biggest flight. It's live on television, there's a school teacher on board, and it's going to freeze.", 0.35),
        Line("p4", "Your technician wants to wait. He thinks that it's the cold. But he can't prove it.", 0.45),
        Line("p5", "So, do you fly, or do you wait? Five seconds.", 5.4, "So, do you fly, or do you wait? 5 seconds."),
    ),
    *passage(Line("p6", "If you said fly, so did they. Only, it wasn't a balloon.", 0.7)),
    *passage(
        Line("p7", "It was the space shuttle Challenger. The same twenty-four flights. The same seven burnt seals. And a school teacher on board.", 1.0, "It was the space shuttle Challenger. The same 24 flights. The same 7 burnt seals. And a school teacher on board."),
        Line("p8", "And the proof was right there. You've already heard it. Did you catch it?", 0.9),
        Line("p9", "The answer is in the full video.", 0.5),
    ),
]
