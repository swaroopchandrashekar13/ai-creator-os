"""Short 2: the controller's decision. It ends with the question that only the film answers: what went wrong, although everything he said was right."""
from ...narration import Line, passage

FILM = "https://www.youtube.com/@fatalflawsdocs"
SIZE = (1080, 1920)
CHAPTERS: dict[str, str] = {}
SUMMARY = "You're an air traffic controller, and two planes are flying straight towards each other, with 300 metres of height between them. By the rules, that's enough. Do you warn them anyway?"
DRAWN = "The radar and the small planes are drawn by us. The heights, the times and what the court said are from the report on the collision near Charkhi Dadri, 12 November 1996."
NARRATOR = "samayra"
DIRECTION = {"u1": "calm, serious", "u2": "firmly", "u3": "calm", "u4": "quietly", "u5": "intrigued"}
LEAD = 0.05
VOTE = 5.2
LINES = [
    *passage(
        Line("u1", "You're an air traffic controller, and two planes are flying straight towards each other. One is at fifteen thousand feet, and the other one at fourteen thousand. That's three hundred metres apart.", 0.35,
             "You're an air traffic controller, and two planes are flying straight towards each other. One is at 15,000 feet, and the other one at 14,000. That's 300 metres apart."),
        Line("u2", "By the rules, that's enough. Do you warn them anyway?", VOTE),
    ),
    *passage(
        Line("u3", "On the twelfth of November, nineteen ninety-six, a controller in Delhi did warn them. The court said later that he didn't have to, and that his instructions were clear and proper.", 0.5,
             "On 12 November 1996, a controller in Delhi did warn them. The court said later that he didn't have to, and that his instructions were clear and proper."),
        Line("u4", "About a minute later, both planes disappeared from his screen. Three hundred and forty-nine people were on board.", 1.0, "About a minute later, both planes disappeared from his screen. 349 people were on board."),
        Line("u5", "So what went wrong? In the full video, you're in the cockpit, you hear the same radio, and you find out for yourself.", 0.5),
    ),
]
