"""US Airways 1549, 15 January 2009: the viewer is the captain, and later the judge.

From the thud to the end of the viewer's decision the film lets exactly 35 seconds pass. The chronometer on the panel shows them all the time, and
nobody says so. Afterwards the simulator reaches a runway in 8 of 15 attempts, and the viewer has to say whether the captain was wrong. Only then
comes what the simulator had left out: its pilots knew what was coming and turned at once. The one attempt that waited 35 seconds first did not
reach the runway. And that is how long the viewer took.

Checked on 27 December 2026. NTSB is the accident report AAR-10/03 with the transcript of the cockpit voice recorder in Appendix B, FAA the page
"Lessons Learned" about N106US:
- 15 January 2009, about 15.25, LaGuardia to Charlotte, 150 passengers and a crew of five; clear, visibility ten miles (FAA);
- 15.26.37 captain: "uh what a view of the Hudson today."; 15.27.10.4 captain: "birds."; 15.27.11.4 "[sound of thump/thud(s) followed by
  shuddering sound]" (NTSB, pp. 168-169). The first officer was flying (FAA);
- 15.27.15 "we got one rol- both of 'em rolling back."; 15.27.23.2 "my aircraft."; 15.27.28 "get the QRH ... loss of thrust on both engines.";
  15.27.32.9 "mayday mayday mayday ... hit birds, we've lost thrust (in/on) both engines we're turning back towards LaGuardia." (NTSB, pp. 170-172);
- at least two geese of about 8 pounds went into the core of each engine (FAA). The climb ended at about 3,060 feet at 15.27.30 (NTSB, p. 48);
- the checklist was developed for a high altitude, three parts; they finished nine of the fifteen steps of part 1 (FAA);
- the controller: 15.28.05 runway 13 - 15.28.10.6 "we're unable. we may end up in the Hudson."; 15.28.31 runway 31 - "unable."; 15.28.46 runway 4 -
  "I'm not sure we can make any runway."; 15.29.21 runway 1 at Teterboro - 15.29.25 "we can't do it."; "which runway would you like at Teterboro?" -
  15.29.28 "we're gonna be in the Hudson."; 15.29.33 "I'm sorry say again Cactus?" (NTSB, pp. 174-179). There is no answer to that on the recording;
- 15.29.11 "this is the Captain brace for impact." (NTSB, p. 178);
- on the river just before 15.31, three and a half minutes after the birds; the first ferry within three minutes, everybody off within twenty; water 41 °F,
  5 °C; five badly hurt, all 155 alive (FAA);
- simulator, Toulouse, 14-16 April 2009: "The pilots were fully briefed on the maneuver before they attempted to perform it in the simulator."; 20 runs
  to a runway, 5 thrown out, 15 counted, 8 landed after "an immediate turn": 5 of 7 on runway 13, 2 of 6 on runway 22, 1 of 2 at Teterboro; "One run
  was made to return to an airport (runway 13 at LGA) after a 35-second delay, and the landing was not successful." (NTSB, p. 50);
- footnote 88: the immediate turn "did not reflect or account for real-world considerations, such as the time delay required to recognize the bird strike
  and decide on a course of action"; footnote 89: the 35 seconds did (NTSB, p. 50);
- "the captain's decision to ditch on the Hudson River rather than attempting to land at an airport provided the highest probability that the accident
  would be survivable" (NTSB, p. 89).
What the film does not claim: that each viewer would have failed. It says what the report says about an airport after such a delay."""

from ...narration import Line, passage

SUMMARY = """On 15 January 2009, a flock of geese stopped both engines of US Airways flight 1549, less than two minutes after take-off from New York. The captain landed on the Hudson River, and all 155 people lived.

Then the investigators put pilots in a simulator, and in 8 of 15 attempts, they reached a runway. Was the captain wrong? In this film, you sit in his seat first, and then you're the judge. And at the end, you find out what those 8 attempts had left out."""
DRAWN = "The view through the windows, the instruments that move, the map and the plane on it are made by us. The film says \"Reconstruction\" or \"Drawn by us\" whenever they are there. The flight path is simplified. The cockpit is a real one, of another A320. The words of the pilots and the controller, the pages of the report and the photographs from the river are real."
CHAPTERS = {"o1": "You're the captain", "d1": "Where do you land?", "r1": "What the real captain did", "t1": "On the river", "s1": "The simulator", "u1": "Was he wrong?", "v1": "What the simulator left out", "w1": "Back to your decision", "x1": "Before you judge"}
NARRATOR = "david"
DIRECTION = {  # for the narrator: how he starts a line; it holds until the next one
    "o1": "friendly, relaxed", "o3": "calm", "e1": "serious", "d1": "firmly", "r1": "calm", "a1": "calm", "a4": "quietly", "t1": "quietly", "t3": "warmly", "t5": "warmly",
    "s1": "thoughtfully", "s3": "intrigued", "u1": "firmly", "v1": "intrigued", "v3": "calm", "v5": "serious", "w1": "quietly", "w3": "firmly", "w5": "calm", "x1": "warmly", "x3": "quietly", "y1": "friendly",
}
ACTS = ("e1", "r1", "u1")
LEAD = 0.08
THUD = 0.25  # the birds hit so long after the word "birds"
DELAY = 35.0  # from the thud to "time's up": the number the whole film is about
VOTE = 5.85  # set from the recording so that DELAY is exact; tests/test_photo_doc.py measures it
JUDGE = 6.0  # seconds of clock after the second question
LINES = [
    # ---------------------------------------------------------------- in his seat
    *passage(
        Line("o1", "You're the captain of this plane. It's a clear winter afternoon, and you've just taken off from New York, with a hundred and fifty passengers.", 0.4, "You're the captain of this plane. It's a clear winter afternoon, and you've just taken off from New York, with 150 passengers."),
        Line("o2", "The river is on your left. The real captain looked at it too, and he said, what a view of the Hudson today.", 0.7, "The river is on your left. The real captain looked at it too, and he said: “What a view of the Hudson today.”"),
        Line("o3", "Half a minute later, he said one word. Birds.", 2.4, "Half a minute later, he said one word: “Birds.”"),
    ),
    # ---------------------------------------------------------------- 35 seconds
    *passage(
        Line("e1", "You've hit a flock of geese, and both engines are losing power.", 0.45),
        Line("e2", "You try to start them again, but nothing happens.", 2.0),
        Line("e3", "You take over the controls and ask for the checklist. But it was written for planes that are much higher up.", 0.7),
        Line("e4", "You tell the controller that both engines are gone. You're at three thousand feet, and from now on, the plane can only go down.", 0.8, "You tell the controller that both engines are gone. You're at 3,000 feet, and from now on, the plane can only go down."),
        Line("d1", "So where do you land? Back at LaGuardia, at Teterboro, or on the river?", VOTE),
    ),
    *passage(Line("r1", "Time's up. Keep your answer, because we'll need it later.", 0.9)),
    # ---------------------------------------------------------------- what he did
    *passage(
        Line("a1", "The real captain wanted to go back to LaGuardia at first. So the controller offered him runway thirteen. The answer was, we're unable. We may end up in the Hudson.", 0.45, "The real captain wanted to go back to LaGuardia at first. So the controller offered him runway 13. The answer was: “We're unable. We may end up in the Hudson.”"),
        Line("a2", "The controller offered runway thirty-one. Unable. Then he offered runway four. I'm not sure we can make any runway.", 0.45, "The controller offered runway 31. “Unable.” Then he offered runway 4. “I'm not sure we can make any runway.”"),
        Line("a3", "And then Teterboro, on the other side of the river. We can't do it. Which runway would you like at Teterboro? We're gonna be in the Hudson.", 0.45, "And then Teterboro, on the other side of the river. “We can't do it.” “Which runway would you like at Teterboro?” “We're gonna be in the Hudson.”"),
        Line("a4", "The controller asked him to say that again. There was no answer.", 2.0),
    ),
    # ---------------------------------------------------------------- the river
    *passage(
        Line("t1", "Three and a half minutes after the birds, the plane came down on the river. This photograph was taken moments later.", 2.4),
        Line("t2", "It was January, and the water was at five degrees. So they climbed out onto the wings and into the rafts, and waited.", 0.5, "It was January, and the water was at 5 °C. So they climbed out onto the wings and into the rafts, and waited."),
        Line("t3", "They didn't have to wait for long. The first ferry was there within three minutes.", 0.7, "They didn't have to wait for long. The first ferry was there within 3 minutes."),
    ),
    *passage(
        Line("t4", "A hundred and fifty-five people had been on that plane. All of them lived.", 2.6, "155 people had been on that plane. All of them lived."),
        Line("t5", "The captain was called Chesley Sullenberger, and next to him sat Jeffrey Skiles.", 0.9),
    ),
    # ---------------------------------------------------------------- the simulator
    *passage(
        Line("s1", "The story could end here. But investigators have to ask what nobody else would ask. Did it have to be the river?", 0.45),
        Line("s2", "So they put pilots in a simulator, with the same plane, the same weather and the same place in the sky. And they told them to reach a runway.", 0.45),
        Line("s3", "Fifteen attempts counted. Here they are.", 3.4, "15 attempts counted. Here they are."),
        Line("s4", "Eight of them landed safely on a runway. That's more than half.", 0.8, "8 of them landed safely on a runway. That's more than half."),
    ),
    # ---------------------------------------------------------------- the judge
    *passage(Line("u1", "So now you're the judge. Was the captain wrong?", JUDGE)),
    # ---------------------------------------------------------------- what the simulator left out
    *passage(
        Line("v1", "Before you answer, look at page fifty of the report. It says that these pilots had been fully briefed.", 0.4, "Before you answer, look at page 50 of the report. It says that these pilots had been fully briefed."),
        Line("v2", "They knew that the engines would stop, and they knew what they had to do. So they turned around immediately.", 0.45),
        Line("v3", "In a real cockpit, nobody can do that. First, you have to understand what that noise was. And then you have to decide.", 0.6),
        Line("v4", "But one attempt was different. In that one, the pilot had to wait before turning around. Thirty-five seconds.", 2.0, "But one attempt was different. In that one, the pilot had to wait before turning around: 35 seconds."),
        Line("v5", "That plane didn't reach the runway.", 2.0),
    ),
    # ---------------------------------------------------------------- the viewer's 35 seconds
    *passage(
        Line("w1", "Thirty-five seconds doesn't sound like much. But you already know how it feels. Watch the small clock on the right.", 0.35, "35 seconds doesn't sound like much. But you already know how it feels. Watch the small clock on the right."),
        Line("w2", "This is when the birds hit. And this is when I said, time's up.", 0.5, "This is when the birds hit. And this is when I said: “Time's up.”"),
        Line("w3", "Exactly thirty-five seconds. The clock was there the whole time.", 2.0, "Exactly 35 seconds. The clock was there the whole time."),
    ),
    *passage(
        Line("w4", "So if you picked an airport, you were too late. And you weren't slow. That's simply how long it takes to understand what's going on.", 0.5),
        Line("w5", "That's why the investigators said that the river gave them the best chance to survive.", 1.0),
    ),
    # ---------------------------------------------------------------- the lesson
    *passage(
        Line("x1", "When we look back at a decision, we're all sitting in that simulator. We know about the birds, and we know how it ends.", 0.5),
        Line("x2", "So before you judge a decision, somebody else's or your own, start the clock where they were.", 0.4),
        Line("x3", "And give them their thirty-five seconds.", 2.2, "And give them their 35 seconds."),
    ),
    *passage(Line("y1", "Where did you want to land? Tell me in the comments. And if you'd like to be tested again, the next film is right here.", 0.6)),
]
