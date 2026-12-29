"""Short 4: how long does a warning take? The answer opens the film's question, and says nothing of what is on the dashboard."""
from ...narration import Line, passage

FILM = "https://www.youtube.com/@fatalflawsdocs"
SIZE = (1080, 1920)
CHAPTERS: dict[str, str] = {}
SUMMARY = "A ship of 300 metres loses all its power, and it's drifting towards a bridge. One of the pilots phones his office. How long until the first police officer hears it?"
DRAWN = "The bridge at night, the ship and the police car are computer reconstructions, simplified. The times are from the accident report, NTSB MIR-25-40."
NARRATOR = "david"
DIRECTION = {"p1": "serious", "p2": "firmly", "p3": "calm", "p5": "calm", "p6": "quietly", "p7": "firmly"}
LEAD = 0.05
VOTE = 3.5
LINES = [
    *passage(
        Line("p1", "This ship has just lost all its power. And it's drifting towards a bridge.", 0.35),
        Line("p2", "One of the pilots phones his office. Close the bridge. So how long does it take until the first police officer hears it? Ten seconds, one minute, or two?", VOTE,
             "One of the pilots phones his office: close the bridge. So how long does it take until the first police officer hears it? 10 seconds, 1 minute, or 2?"),
    ),
    *passage(
        Line("p3", "It took a hundred and fourteen seconds. The pilot phoned his office, the office phoned the police, and the police called their officers on the radio.", 0.35,
             "It took 114 seconds. The pilot phoned his office, the office phoned the police, and the police called their officers on the radio."),
        Line("p4", "And the investigators say that everybody was quick.", 0.6),
        Line("p5", "Twenty-eight seconds after that, the bridge was closed. That saved lives.", 0.6, "28 seconds after that, the bridge was closed. That saved lives."),
    ),
    *passage(
        Line("p6", "But eight men were still up there, repairing the road. And there were only forty-eight seconds left.", 0.4, "But eight men were still up there, repairing the road. And there were only 48 seconds left."),
        Line("p7", "What would you have done? In the full video, you're that police officer, and the clock is real.", 0.6),
    ),
]
