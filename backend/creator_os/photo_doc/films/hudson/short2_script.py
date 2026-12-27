"""Short 2: four runways, four times no. The real words on the radio, in the order in which they were said."""
from ...narration import Line, passage

FILM = "https://www.youtube.com/@fatalflawsdocs"
SIZE = (1080, 1920)
CHAPTERS: dict[str, str] = {}
SUMMARY = "The real words between the captain of US Airways flight 1549 and the controller in New York, 15 January 2009. Four runways, and four times no."
DRAWN = "The map and the plane on it are drawn by us, and the flight path is simplified. The words are from the cockpit voice recorder, and the photographs are real."
NARRATOR = "david"
DIRECTION = {"v1": "calm, serious", "v2": "calm", "v5": "quietly", "v6": "warmly"}
LEAD = 0.05
LINES = [
    *passage(Line("v1", "We're gonna be in the Hudson. That's what the captain said on the radio. And the controller asked him to say that again.", 0.7, "“We're gonna be in the Hudson.” That's what the captain said on the radio. And the controller asked him to say that again.")),
    *passage(
        Line("v2", "Two minutes earlier, his plane had hit a flock of geese, and both engines were gone. The controller offers him runway thirteen. We're unable.", 0.4, "Two minutes earlier, his plane had hit a flock of geese, and both engines were gone. The controller offers him runway 13. “We're unable.”"),
        Line("v3", "Runway thirty-one. Unable. Runway four. I'm not sure we can make any runway.", 0.4, "Runway 31. “Unable.” Runway 4. “I'm not sure we can make any runway.”"),
        Line("v4", "Then runway one, at Teterboro. We can't do it. Okay, which runway would you like?", 0.35, "Then runway 1, at Teterboro. “We can't do it.” “Okay, which runway would you like?”"),
        Line("v5", "We're gonna be in the Hudson. I'm sorry, say again?", 1.3, "“We're gonna be in the Hudson.” “I'm sorry, say again?”"),
    ),
    *passage(
        Line("v6", "There was no answer. About a minute later, the plane was in the river. And all hundred and fifty-five people lived.", 0.7, "There was no answer. About a minute later, the plane was in the river. And all 155 people lived."),
        Line("v7", "Why did he say no four times? That's in the full video.", 0.6, "Why did he say no 4 times? That's in the full video."),
    ),
]
