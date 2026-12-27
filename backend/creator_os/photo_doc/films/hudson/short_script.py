"""Short 1: where do you land? The question comes in the first sentence, and the answer brings a harder one."""
from ...narration import Line, passage

FILM = "https://www.youtube.com/@fatalflawsdocs"
SIZE = (1080, 1920)
CHAPTERS: dict[str, str] = {}
SUMMARY = "Both engines have stopped, and you're at 3,000 feet above New York. You have 5 seconds. Where do you land?"
DRAWN = "The view through the windows and the map are made by us, the cockpit is a real one of another A320. The photographs from the river are real."
NARRATOR = "david"
DIRECTION = {"w1": "serious, a little faster", "w2": "firmly", "w3": "calm", "w5": "intrigued"}
LEAD = 0.05
VOTE = 5.4
LINES = [
    *passage(
        Line("w1", "Both engines of your plane have just stopped. You're at three thousand feet above New York, with a hundred and fifty passengers.", 0.35, "Both engines of your plane have just stopped. You're at 3,000 feet above New York, with 150 passengers."),
        Line("w2", "Where do you land? You have five seconds.", VOTE, "Where do you land? You have 5 seconds."),
    ),
    *passage(
        Line("w3", "The airport was the captain's first idea, too. But then he took the river.", 0.7),
        Line("w4", "The first ferry was there within three minutes, and all hundred and fifty-five people lived.", 0.8, "The first ferry was there within 3 minutes, and all 155 people lived."),
    ),
    *passage(Line("w5", "And then pilots tried it again in a simulator. In eight of fifteen attempts, they made it to a runway. So was he wrong? The answer is in the full video, and it has to do with you.", 0.6, "And then pilots tried it again in a simulator. In 8 of 15 attempts, they made it to a runway. So was he wrong? The answer is in the full video, and it has to do with you.")),
]
