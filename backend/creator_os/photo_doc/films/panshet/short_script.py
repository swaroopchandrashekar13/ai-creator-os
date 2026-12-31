"""Short 1: the hopeless fight. Two dams of sand, one of them gets bags, and the viewer bets on whether that helps."""
from ...narration import Line, passage

FILM = "https://www.youtube.com/@fatalflawsdocs"
SIZE = (1080, 1920)
CHAPTERS: dict[str, str] = {}
SUMMARY = "The dam above Pune was sinking by almost a centimetre a minute, and people threw bags of earth into the hole. Does that help at all? We tried it with two dams of 20,000 grains."
DRAWN = "The two dams of sand are a simulation made for this Short, simplified and not to scale. The dam at night and the radio are computer reconstructions. The satellite picture is real."
NARRATOR = "teller"
DIRECTION = {"q1": "serious", "q2": "intrigued", "q3": "warmly", "q4": "intrigued", "q6": "warmly", "q7": "quietly"}
LEAD = 0.05
VOTE = 3.0
LINES = [
    *passage(
        Line("q1", "This dam broke, and the flood wrecked five thousand homes. The day before, it was sinking, almost a centimetre every minute.", 0.3, "This dam broke, and the flood wrecked about 5,000 homes. The day before, it was sinking, almost a centimetre every minute."),
        Line("q2", "People threw bags of earth into the hole. Does that help? Yes, or no?", VOTE),
    ),
    *passage(
        Line("q3", "We built the dam twice. Nobody touches the first one. Into the second one, we throw bags.", 3.0),
        Line("q4", "The first one is gone. The second one still stands.", 3.2),
        Line("q5", "Bags can't stop the sinking. But they buy time.", 0.6),
    ),
    *passage(
        Line("q6", "On the real dam, one hour became twenty-five.", 0.5, "On the real dam, one hour became 25."),
        Line("q7", "And in all that time, the city's radio heard nothing. What that cost is in the full video.", 0.6),
    ),
]
