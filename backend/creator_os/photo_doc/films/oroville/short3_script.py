"""Short 3 of Oroville: the bang. What lifts a slab of concrete is the water that runs over it.

Page numbers of the report of the Independent Forensic Team: 30 (two workers, a sound "like an explosion or a loud bang"), 33 (water pressed in through
cracks and joints, the pressure under the slab), S-1 (the cracks were seen soon after the ramp was built and "quickly deemed to be 'normal'")."""

from ...narration import Line, passage

FILM = "https://www.youtube.com/@fatalflawsdocs"
SIZE = (1080, 1920)
LEAD = 0.08
NARRATOR = "david"
SUMMARY = """On 7 February 2017, two workers at the tallest dam in the United States heard a bang. Then there was a hole in the concrete. Nothing had hit it. This is how water can lift a floor of concrete."""
DRAWN = "The cut through the concrete is computer animation made by us and simplified. The photographs are real. Words and arrows on them were added by us."
CHAPTERS: dict[str, str] = {}
DIRECTION = {"w1": "serious", "w2": "intrigued", "w3": "calm", "w4": "calm", "w5": "lightly", "w6": "serious, calm"}
LINES = [
    *passage(
        Line("w1", "Two workers heard a bang. And then there was a hole in this ramp, next to the tallest dam in America.", 0.35, "2 workers heard a bang. And then there was a hole in this ramp, next to the tallest dam in America."),
        Line("w2", "But nothing had hit it. It was just water.", 0.5),
    ),
    *passage(
        Line("w3", "There were cracks in that concrete. People had seen them soon after it was built, and they'd decided that it was normal.", 0.45),
        Line("w4", "But water that fast gets pressed into the cracks, and under the concrete. And then, it pushes up.", 0.4),
        Line("w5", "And once an edge comes up, it's like an umbrella in the wind.", 0.8),
    ),
    *passage(Line("w6", "That was on a Tuesday. On Sunday, a hundred and eighty-eight thousand people had to leave their homes. But the danger wasn't this hole. It was right next to it. It's in the full video.", 0.5, "That was on a Tuesday. On Sunday, 188,000 people had to leave their homes. But the danger wasn't this hole. It was right next to it. It's in the full video.")),
]
