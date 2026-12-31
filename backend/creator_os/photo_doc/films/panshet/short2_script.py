"""Short 2: three gates, and one of them breaks the dam. Most people bet on the wide open one."""
from ...narration import Line, passage

FILM = "https://www.youtube.com/@fatalflawsdocs"
SIZE = (1080, 1920)
CHAPTERS: dict[str, str] = {}
SUMMARY = "Closed, half open or wide open: one of these three gates destroyed the Panshet dam in India in 1961. Which one?"
DRAWN = "The water under the gates is a simulation made for this Short, simplified. The tap and the dam are computer reconstructions. The satellite picture is real. The cause is the one that the official investigation found."
NARRATOR = "teller"
DIRECTION = {"q1": "intrigued", "q2": "firmly", "q3": "calm", "q4": "serious", "q5": "friendly", "q6": "thoughtfully"}
LEAD = 0.05
VOTE = 3.2
LINES = [
    *passage(Line("q1", "This dam broke, and the flood wrecked five thousand homes. One of these three gates did it. Closed, half open, or wide open?", VOTE, "This dam broke, and the flood wrecked about 5,000 homes. One of these three gates did it. Closed, half open, or wide open?")),
    *passage(
        Line("q2", "It's the half open one.", 1.6),
        Line("q3", "Closed, the water stands still. Wide open, it just runs. Half open, the gate shakes, and the water hammers on the tunnel's roof, until the stones fall.", 1.0),
    ),
    *passage(
        Line("q4", "The dam above sank into that hole, until the lake went over the top. That was in India, in nineteen sixty-one.", 0.5, "The dam above sank into that hole, until the lake went over the top. That was in India, in 1961."),
        Line("q5", "Some old taps do the same. Half open, they howl.", 0.9),
        Line("q6", "But the gate is only half of this story. The other half is in the full video.", 0.6),
    ),
]
