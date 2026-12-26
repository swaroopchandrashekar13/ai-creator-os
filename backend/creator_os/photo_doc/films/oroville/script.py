"""Oroville Dam, February 2017: the viewer sits in the meeting and decides, and does not notice that something has gone.

Four pieces of evidence come to the table, each with its number. Before the vote the second one is taken away. Nothing is said about it, but
the numbers on the table are 1, 3 and 4, with a gap between them. In the real meeting the same thing was missing: the people who had warned
about the wall "were not part of the decision".

Checked on 26 December 2026 against the report of the Independent Forensic Team (5 January 2018, 584 pages; printed page numbers):
- page 8, 9, 11: the tallest dam in the United States; the ramp ("service spillway") and the wall ("emergency spillway"), natural ground below
  the wall; 1.6 feet of water over it in 2017, 12,500 of 350,000 cubic feet a second, "about 3 percent";
- page 25, 26: 7 February, two workers, "like an explosion or a loud bang" (page 30); 65,000 cubic feet a second, 55,000 from about 8 pm on
  the 10th to 3:35 pm on the 12th, 100,000 by 7 pm; over the wall between 7 and 8 am on 11 February, "first time ever"; no more water over it
  by about 8 pm on the 12th; about 188,000 people; home again from 14 February;
- page 33: water that got in through cracks and joints pushed the slab up. The federal panel (FERC, November 2018) thinks that the slab sank a
  little first. Both say that water under pressure lifted it, and so does the film;
- page 58: the river at the power plant "was actually falling" when they decided, and people who had been there "were surprised to hear this";
- L-4: 8 February, "(Geology) ... Is there a fatal flaw in the emergency spillway?", and weak rock under a part of the wall "similar to the rock
  under the spillway that was quickly eroded"; most of the foundation "is good";
- L-7, L-8: 10 February, 9 am, "Erosion is currently stable"; the call at 7:05 pm: with the gates as they are the lake stops at 899.5 feet, with
  less water at 900.7 (the wall is 901 feet high), and the forecast "could possibly be off 7%"; "Folks in the room do not disagree";
  12 February, 15:25, "could reach in 2-4 hours", 15:44, "Start evacuation";
- L-9: the river rose two feet above the level at which the plant floods; sandbags and covers kept it dry;
- L-10, L-11: "silence rather than explicit agreement from most, and those most previously vocal in their opposition were not part of the
  decision"; the double negative "was written with intended purpose"; with the advice of the civil engineers and geologists, "and in
  hindsight", the water would "likely not have overtopped" the wall and the evacuation "would have been avoided"; "This is not a matter of
  placing blame";
- L-12: that morning the river had come within two feet of flooding the plant and "then steadily receded over the next 11 hours".
"This is NOT A Drill", three times: the sheriff of Butte County on Facebook, as Reuters and Route Fifty printed it on 12 February 2017.
"Predicted to fail within the next hour": the Department of Water Resources on Twitter, the same afternoon.
No source was found that speaks of deaths or injuries in the evacuation, so the film says nothing about it."""

from ...narration import Line, passage

SUMMARY = """On a Sunday afternoon in February 2017, 188,000 people below the tallest dam in the United States were told to leave their homes at once. Two days earlier, there had been a meeting. When it was over, the notes say, nobody in the room disagreed.

In this film you sit in that meeting. You get four pieces of evidence and five seconds to decide: do you leave the gates of the broken spillway alone, or do you turn them down? Then watch what happened, and what the investigators found out about that meeting."""
DRAWN = "The cuts through the hill and through the concrete, the table and the lake levels are computer animation made by us. They are simplified, and the film says \"Reconstruction\" whenever they are there. The photographs, the sentences and the chart from the report are real. Rings, arrows and words on them were added by us."
CHAPTERS = {"o1": "This is not a drill", "a1": "Two ways out for the water", "b1": "The evidence", "f1": "You decide", "g1": "What happened", "m1": "Look at the table again", "q1": "The question to ask"}
NARRATOR = "david"
DIRECTION = {  # for the narrator: how he starts a line; it holds until the next one
    "o1": "serious", "o4": "quietly", "o5": "intrigued", "a1": "calm", "a3": "casually", "b1": "calm", "c1": "calm", "c2": "curious", "d1": "calm", "e1": "calm",
    "f1": "calm, a little faster", "f2": "firmly", "g1": "warmly", "g2": "quietly", "h1": "serious", "h2": "calm", "h4": "quietly", "k1": "tense", "k4": "calm", "k6": "relieved",
    "m1": "curious", "m3": "curious", "m4": "quietly", "n1": "serious, calm", "n2": "thoughtfully", "p1": "calm", "q1": "warmly", "q2": "quietly", "r1": "playfully",
}
ACTS = ("g1", "m1")
LEAD = 0.10
VOTE = 5.9  # seconds of clock after the question
LINES = [
    # ---------------------------------------------------------------- what was lost
    *passage(
        Line("o1", "On a Sunday afternoon, a hundred and eighty-eight thousand people were told to leave their homes. Right now.", 0.35, "On a Sunday afternoon, 188,000 people were told to leave their homes. Right now."),
        Line("o2", "The sheriff wrote it three times. This is not a drill.", 0.5, "The sheriff wrote it 3 times: This is not a drill."),
        Line("o3", "They lived below the tallest dam in America, and a wall next to it was expected to break within the hour.", 0.7),
    ),
    *passage(
        Line("o4", "Two days before that, there had been a meeting. And at the end of it, nobody in the room disagreed.", 0.6, "2 days before that, there had been a meeting. And at the end of it, nobody in the room disagreed."),
        Line("o5", "So now, you're going to sit in that meeting. You'll get all the evidence. Let's see if you do any better.", 0.9),
    ),
    # ---------------------------------------------------------------- the place
    *passage(
        Line("a1", "This is Oroville, in California. It's February, twenty seventeen. It's been raining for weeks, and the lake is almost full.", 0.4, "This is Oroville, in California. It's February 2017. It's been raining for weeks, and the lake is almost full."),
        Line("a2", "The water has two ways out. There's a long concrete ramp, with gates at the top.", 0.3, "The water has 2 ways out. There's a long concrete ramp, with gates at the top."),
        Line("a3", "And next to it, there's a wall. If the lake ever gets too high, it just runs over that wall, and down the hill. In almost fifty years, that's never happened.", 0.8, "And next to it, there's a wall. If the lake ever gets too high, it just runs over that wall, and down the hill. In almost 50 years, that's never happened."),
    ),
    # ---------------------------------------------------------------- the evidence
    *passage(
        Line("b1", "Evidence number one. The ramp is broken. On Tuesday morning, two workers heard a bang, and there was a hole in the middle of it.", 0.35, "Evidence number 1. The ramp is broken. On Tuesday morning, 2 workers heard a bang, and there was a hole in the middle of it."),
        Line("b2", "Fast water had got in through the cracks, and under the concrete. And it lifted it.", 0.4),
        Line("b3", "They still need the ramp, so the water keeps running, and the hole keeps growing. But by Friday morning, it's stopped.", 1.5),
    ),
    *passage(
        Line("c1", "Evidence number two. The wall. The wall itself is solid. But below it, there's no concrete at all. There's just the hill.", 0.4, "Evidence number 2. The wall. The wall itself is solid. But below it, there's no concrete at all. There's just the hill."),
        Line("c2", "And on Wednesday, the geologists asked a question. Is there a fatal flaw in the emergency spillway? That's what this wall is called.", 0.4),
        Line("c3", "Because some of the rock down there is the same kind that's just been washed away under the ramp.", 1.5),
    ),
    *passage(
        Line("d1", "Evidence number three. The power plant, at the foot of the dam. The ramp has thrown so much rock into the river that the water is backing up. This morning, it was less than sixty centimetres away from flooding the plant.", 1.5, "Evidence number 3. The power plant, at the foot of the dam. The ramp has thrown so much rock into the river that the water is backing up. This morning, it was less than 60 cm away from flooding the plant."),
    ),
    *passage(
        Line("e1", "And evidence number four, the forecast. If you leave the gates as they are, the lake stops forty-six centimetres below the top of the wall.", 0.3, "And evidence number 4, the forecast. If you leave the gates as they are, the lake stops 46 cm below the top of the wall."),
        Line("e2", "If you turn them down to save the plant, it stops nine centimetres below.", 2.9, "If you turn them down to save the plant, it stops 9 cm below."),
    ),
    # ---------------------------------------------------------------- the decision
    *passage(
        Line("f1", "So. It's Friday evening, five past seven. The hole in the ramp has stopped growing. The river is very close to the plant. And the forecast says that the lake won't reach the top of the wall, either way.", 0.5, "So. It's Friday evening, 7:05. The hole in the ramp has stopped growing. The river is very close to the plant. And the forecast says that the lake won't reach the top of the wall, either way."),
        Line("f2", "Do you leave the gates alone? Or do you turn them down, and save the plant? You have five seconds.", VOTE, "Do you leave the gates alone? Or do you turn them down, and save the plant? You have 5 seconds."),
    ),
    *passage(
        Line("g1", "If you turned them down, so did they.", 0.5),
        Line("g2", "And at the end of the notes of that meeting, there's one strange sentence. Folks in the room do not disagree.", 2.2),
    ),
    # ---------------------------------------------------------------- what happened
    *passage(
        Line("h1", "On Saturday morning, the lake came over the wall. For the first time ever.", 0.5),
        Line("h2", "And it wasn't even much. It was three percent of what that wall was built for.", 0.6, "And it wasn't even much. It was 3 percent of what that wall was built for."),
        Line("h3", "But below the wall, there was just the hill. And the water started to dig.", 1.5),
        Line("h4", "It dug a hole. And then the hole began to move. Backwards, up the hill, towards the wall.", 1.8),
    ),
    *passage(
        Line("k1", "On Sunday, at twenty-five past three, somebody wrote down that it could get there in two to four hours.", 0.4, "On Sunday, at 3:25, somebody wrote down that it could get there in 2 to 4 hours."),
        Line("k2", "And without that wall, nothing would hold back the top of the lake.", 0.7),
        Line("k3", "Nineteen minutes later: start evacuation.", 1.2, "19 minutes later: start evacuation."),
    ),
    *passage(
        Line("k4", "Then they did the thing that they'd been afraid of on Friday. They opened the gates. Almost twice as much water, down the broken ramp.", 1.4),
        Line("k5", "And the ramp could take it. By eight o'clock that evening, the lake was below the top of the wall again, and the wall was still standing. Even the power plant stayed dry, behind sandbags.", 0.5, "And the ramp could take it. By 8 o'clock that evening, the lake was below the top of the wall again, and the wall was still standing. Even the power plant stayed dry, behind sandbags."),
        Line("k6", "Two days later, people could go home.", 1.4, "2 days later, people could go home."),
    ),
    # ---------------------------------------------------------------- what was missing
    *passage(
        Line("m1", "So, what went wrong in that meeting? Look at the table again.", 0.5),
        Line("m2", "How many pieces of evidence did I give you?", 1.7),
        Line("m3", "Four. And how many were on the table when you decided?", 1.9, "4. And how many were on the table when you decided?"),
        Line("m4", "Three. Number two was gone. The wall, and the question from the geologists. I took it away before you voted, and I didn't say a word.", 1.2, "3. Number 2 was gone. The wall, and the question from the geologists. I took it away before you voted, and I didn't say a word."),
    ),
    *passage(
        Line("n1", "I didn't make that up. In the real meeting, the people who had warned about the wall weren't part of the decision.", 0.5),
        Line("n2", "And the ones who were there? The investigators didn't find agreement. They found silence. That strange sentence was written like that on purpose.", 0.9),
        Line("n3", "And number three was old news. When you decided, the river at the plant had already been falling for eleven hours. Some of the people who'd been there only heard that from the investigators.", 1.0, "And number 3 was old news. When you decided, the river at the plant had already been falling for 11 hours. Some of the people who'd been there only heard that from the investigators."),
    ),
    *passage(
        Line("p1", "If they'd followed the geologists, the investigators wrote, the lake would probably never have come over that wall. And nobody would've had to leave.", 0.5),
        Line("p2", "They didn't blame one person for it. Nobody in that room wanted this to happen.", 1.2),
    ),
    # ---------------------------------------------------------------- the lesson
    *passage(
        Line("q1", "So the next time somebody asks, does anyone disagree? And it goes quiet. That isn't a yes.", 0.6),
        Line("q2", "Ask one more question. Who isn't here?", 1.6),
    ),
    *passage(Line("r1", "Now, be honest. Did you notice that number two was gone? Tell me in the comments. And if you didn't, the next film will trick you six more times.", 0.6, "Now, be honest. Did you notice that number 2 was gone? Tell me in the comments. And if you didn't, the next film will trick you 6 more times.")),
]
