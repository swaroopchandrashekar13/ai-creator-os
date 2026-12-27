"""Short 3: the judge. Eight of fifteen simulator runs reach a runway, the viewer decides, and then comes what the simulator left out."""
from ...narration import Line, passage

FILM = "https://www.youtube.com/@fatalflawsdocs"
SIZE = (1080, 1920)
CHAPTERS: dict[str, str] = {}
SUMMARY = "He landed on a river. In a simulator, 8 of 15 attempts reached a runway. Was he wrong? You're the judge."
DRAWN = "The map and the planes on it are drawn by us, and simplified. The numbers and the page are from the accident report, and the photograph is real."
NARRATOR = "david"
DIRECTION = {"x1": "intrigued", "x3": "calm", "x4": "firmly", "x5": "calm", "x7": "quietly"}
LEAD = 0.05
VOTE = 4.4
LINES = [
    *passage(
        Line("x1", "This captain landed on a river. But in a simulator, other pilots reached a runway. So was he wrong?", 0.45),
        Line("x2", "Geese had stopped both of his engines, right after take-off from New York. He chose the Hudson, and everybody lived.", 0.5),
    ),
    *passage(
        Line("x3", "Later, the investigators put pilots in a simulator, with the same plane in the same place. Eight of fifteen attempts landed on a runway.", 0.4, "Later, the investigators put pilots in a simulator, with the same plane in the same place. 8 of 15 attempts landed on a runway."),
        Line("x4", "You're the judge. Was he wrong?", VOTE),
    ),
    *passage(
        Line("x5", "Here's what those numbers don't tell you. The pilots knew what was coming, so they turned around immediately.", 0.4),
        Line("x6", "In one attempt, the pilot had to wait first. For thirty-five seconds, because that's how long it takes to understand what has happened. That plane didn't make it.", 0.8, "In one attempt, the pilot had to wait first. For 35 seconds, because that's how long it takes to understand what has happened. That plane didn't make it."),
        Line("x7", "In the full video, you get those thirty-five seconds yourself.", 0.6, "In the full video, you get those 35 seconds yourself."),
    ),
]
