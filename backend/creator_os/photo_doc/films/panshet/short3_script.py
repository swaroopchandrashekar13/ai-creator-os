"""Short 3: when did the radio know? The answer stands in the records of parliament."""
from ...narration import Line, passage

FILM = "https://www.youtube.com/@fatalflawsdocs"
SIZE = (1080, 1920)
CHAPTERS: dict[str, str] = {}
SUMMARY = "At half past six in the morning of 12 July 1961, the Panshet dam above Pune broke. When did the city's radio station hear about it? The answer stands in the records of the Indian parliament."
DRAWN = "The radio and its clock are a computer reconstruction. The satellite picture and the pages of the Lok Sabha debates are real."
NARRATOR = "teller"
DIRECTION = {"q1": "serious", "q2": "firmly", "q3": "calm", "q4": "serious", "q5": "quietly", "q6": "thoughtfully"}
LEAD = 0.05
VOTE = 3.2
LINES = [
    *passage(Line("q1", "At half past six in the morning, this dam broke. The flood wrecked five thousand homes. When did the city's radio station hear about it?", VOTE, "At half past six in the morning, this dam broke. The flood wrecked about 5,000 homes. When did the city’s radio station hear about it?")),
    *passage(
        Line("q2", "At ten past ten. Almost four hours later.", 0.6, "At 10:10. Almost four hours later."),
        Line("q3", "And only because somebody rang up. The river was rising.", 0.6),
    ),
    *passage(
        Line("q4", "The government had to say it in parliament. No information about any danger, from any source.", 0.6),
        Line("q5", "The first warning went out at half past twelve. The dam had been gone for six hours.", 0.8, "The first warning went out at 12:30. The dam had been gone for six hours."),
        Line("q6", "But up at the dam, people had been fighting for it for more than a day. That's in the full video.", 0.6),
    ),
]
