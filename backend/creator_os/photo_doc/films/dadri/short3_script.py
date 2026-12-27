"""Short 3: the captain's question, first thing. It tells the event, and leaves open why the pilots didn't know their own level."""
from ...narration import Line, passage

FILM = "https://www.youtube.com/@fatalflawsdocs"
SIZE = (1080, 1920)
CHAPTERS: dict[str, str] = {}
SUMMARY = "12 November 1996, near Charkhi Dadri: a captain asks his crew one question. He has 18 seconds left."
DRAWN = "The captain's question and the answer are from the cockpit voice recorder, as the court's report prints them, translated from Russian, and read by synthetic voices. The night outside and the small planes are drawn by us, the Boeing in the photograph is the real one."
NARRATOR = "samayra"
DIRECTION = {"v1": "quietly, serious", "v2": "calm", "v3": "quietly", "v4": "quietly", "v5": "intrigued"}
LEAD = 0.05
LINES = [
    Line("p1", "What level were we given?", 0.5, "[Captain] What level were we given?", by="david", heard="cockpit"),
    *passage(
        Line("v1", "A captain asked his crew this question near Delhi, on the twelfth of November, nineteen ninety-six. He had eighteen seconds left.", 0.6,
             "A captain asked his crew this question near Delhi, on 12 November 1996. He had 18 seconds left."),
        Line("v2", "Another plane was coming towards him on the same route. That was normal, because there had to be three hundred metres of height between them.", 0.5,
             "Another plane was coming towards him on the same route. That was normal, because there had to be 300 metres of height between them."),
        Line("v3", "The radio operator knew the right answer.", 0.4),
    ),
    Line("p3", "Keep the one-fifty. Don't descend.", 0.6, "[Radio operator] Keep the 150. Don't descend.", by="george", heard="cockpit"),
    *passage(
        Line("v4", "But they were already too low. Three hundred and forty-nine people died, and no collision in the air has ever killed more.", 1.0,
             "But they were already too low. 349 people died, and no collision in the air has ever killed more."),
        Line("v5", "So why didn't the pilots know their own level? In the full video, you hear what they heard, and then I ask you the same question.", 0.5),
    ),
]
