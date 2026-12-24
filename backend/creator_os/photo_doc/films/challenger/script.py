"""The Challenger film, line by line: what she says, the extra pause after it, and the caption if it should read differently.

The viewer is the investigator: four pieces of evidence, each with its source on the screen, then a vote, then what was missing.
One lesson at the end, and only one.

Checked on 24 December 2026 against the report of the Presidential Commission (1986) and its hearings. Temperatures are spoken
in Celsius and shown in both scales. Who said what in the closed room is known only from testimony, so the film names whose
memory it is. The chart is the Commission's own, drawn after the accident; what the Commission says of that night is that only
the flights with damage were compared, and that is all the film claims."""

from ...narration import Line, passage

SUMMARY = """On the night of 27 January 1986, the engineers who built the space shuttle's boosters said it was too cold to launch Challenger. Thirty minutes later, their company said yes.

This film gives you the evidence one piece at a time, with its source on the screen, and asks you to decide: launch, or wait? Then it shows what was missing. It took investigators to notice.

Out of respect for the crew and their families, the film does not show the moment the shuttle broke apart.

The chart is redrawn from figures 6 and 7 of the Commission's report. It was made after the accident. The comparison it shows, only the flights with damage, is the one the Commission says the managers made that night."""
DRAWN = "The photographs are real. Scenes marked “Reconstruction” are computer animation made by us: the joint follows the drawings in the report, the meeting room is our own. Lines and labels are drawn on top. We blurred one screen."
CHAPTERS = {
    "o1": "Three questions",
    "r1": "Evidence 1: the rubber ring",
    "s1": "Evidence 2: the soot",
    "k1": "Evidence 3: the forecast",
    "v1": "Your vote: launch or wait?",
    "h1": "Thirty minutes",
    "m1": "28 January 1986",
    "t1": "Why they said yes",
    "x1": "What was missing",
    "e1": "The question to keep",
}  # line: chapter that starts there
LEAD = 0.10  # she starts at once: there is no slow opening
LINES = [
    *passage(
        Line("o1", "The night before Challenger launched, the engineers who built its rockets said no.", 0.05),
        Line("o2", "Thirty minutes later, their company said yes.", 0.25, "30 minutes later, their company said yes."),
    ),
    *passage(
        Line("q1", "So what happened in those thirty minutes?", 0.15, "So what happened in those 30 minutes?"),
        Line("q2", "What was missing from the evidence?", 0.15),
        Line("q3", "And would you have noticed?", 0.7),
    ),
    *passage(Line("q4", "I'll give you the evidence one piece at a time, and then you decide whether to launch.", 1.1)),
    # ---------------------------------------------------------------- evidence 1
    *passage(
        Line("r1", "Let's start with the two white rockets. They were built in Utah, sent to Florida in pieces, and joined together there.", 0.2),
        Line("r2", "Every joint was sealed with rubber rings that went all the way around the rocket.", 0.1),
        Line("r3", "They were about as thick as a pencil.", 0.6),
    ),
    *passage(
        Line("g1", "When the rocket lights, the pressure inside bends the metal, and for a moment a small gap opens.", 0.3),
        Line("g2", "The rubber has to spring out and close that gap before the hot gas gets through.", 0.6),
        Line("g3", "Warm rubber springs back quickly.", 0.3),
        Line("g4", "Cold rubber is about five times slower.", 1.1, "Cold rubber is about 5 times slower."),
    ),
    # ---------------------------------------------------------------- evidence 2
    *passage(
        Line("s1", "The second piece of evidence came a year earlier, after the coldest launch so far.", 0.1),
        Line("s2", "When they took the rockets apart, they found black soot behind the ring. Hot gas had already got past it.", 0.7),
    ),
    *passage(
        Line(
            "b1",
            "One of the engineers, Roger Bo-zha-lay, wrote to his bosses. If this joint failed, he said, it would mean the loss of human life.",
            1.2,
            "One of the engineers, Roger Boisjoly, wrote to his bosses. If this joint failed, he said, it would mean the loss of human life.",
        ),
    ),
    # ---------------------------------------------------------------- evidence 3
    *passage(
        Line("k1", "The third piece of evidence is the weather.", 0.3),
        Line(
            "k2",
            "It's the twenty seventh of January, at a quarter to nine in the evening, and the engineers in Utah are on a phone call with NASA.",
            0.3,
            "It's the 27th of January, at a quarter to nine in the evening, and the engineers in Utah are on a phone call with NASA.",
        ),
    ),
    *passage(
        Line("k3", "The forecast for the night is minus eight degrees.", 0.2, "The forecast for the night is −8 degrees."),
        Line("k4", "On the coldest launch so far, the rubber was at twelve.", 0.2, "On the coldest launch so far, the rubber was at 12."),
        Line("k5", "So the engineers say, wait until it's at least that warm.", 0.6, "So the engineers say: wait until it's at least that warm."),
    ),
    *passage(
        Line("k6", "NASA's managers push back. One of them says he's appalled.", 0.2, "NASA's managers push back. One of them says he's “appalled”."),
        Line("k7", "And they make a fair point. A ring had been damaged on a warm day too.", 0.5),
        Line("k8", "So the company asks for five minutes to talk it over, and puts the call on mute.", 1.3, "So the company asks for 5 minutes to talk it over, and puts the call on mute."),
    ),
    # ---------------------------------------------------------------- the vote
    *passage(
        Line("v1", "This is where you come in. These are the flights they compared that night.", 0.3),
        Line("v2", "Every dot is a flight that came back with a damaged ring. The cold ones are on the left, and the warm ones are on the right.", 0.6),
    ),
    *passage(
        Line("v3", "The coldest one was at twelve degrees.", 0.2, "The coldest one was at 12 degrees."),
        Line("v4", "But this one was at twenty four, on a warm day.", 0.5, "But this one was at 24, on a warm day."),
        Line("v5", "And tomorrow will be colder than any of them.", 0.7),
    ),
    *passage(
        Line("v6", "So would you launch, or would you wait?", 0.2),
        Line("v7", "You have five seconds.", 5.7, "You have 5 seconds."),
    ),
    *passage(Line("v8", "Write your answer in the comments before you see theirs.", 1.2)),
    # ---------------------------------------------------------------- thirty minutes
    *passage(
        Line("h1", "Those five minutes turned into thirty.", 0.3, "Those 5 minutes turned into 30."),
        Line(
            "h2",
            "Two of the engineers kept asking them to wait. Bo-zha-lay said he only stopped when it was clear that nobody was listening.",
            0.6,
            "Two of the engineers kept asking them to wait. Boisjoly said he only stopped when it was clear that nobody was listening.",
        ),
    ),
    *passage(
        Line("h3", "Then one of the managers turned to Bob Lund, the head of engineering.", 0.2),
        Line(
            "h4",
            "The way Bo-zha-lay remembered it, he told Lund to take off his engineering hat, and put on his management hat.",
            0.9,
            "The way Boisjoly remembered it, he told Lund to take off his engineering hat, and put on his management hat.",
        ),
        Line("h5", "Four managers made the decision. The engineers were not asked again.", 0.7, "4 managers made the decision. The engineers were not asked again."),
    ),
    *passage(
        Line("f1", "When the call came back, the company said launch.", 0.3),
        Line("f2", "This is the document they sent. It calls the temperature data not conclusive.", 0.6, "This is the document they sent. It calls the temperature data “not conclusive”."),
    ),
    *passage(
        Line("f3", "Their own man at the launch site, Allan McDonald, refused to sign it.", 0.3),
        Line("f4", "And the people who gave the final go were never told that the engineers had said no.", 1.2),
    ),
    # ---------------------------------------------------------------- the launch
    *passage(Line("m1", "The next morning, the air was at two degrees. No shuttle had ever launched in that kind of cold.", 0.9, "The next morning, the air was at 2 degrees. No shuttle had ever launched in that kind of cold.")),
    *passage(Line("m2", "At eleven thirty eight, Challenger lifted off.", 1.6, "At 11:38, Challenger lifted off.")),
    *passage(
        Line("m3", "This is less than a second later. That dark smoke is coming out of the joint.", 0.8),
        Line("m4", "Then it stopped. Investigators think that burnt fuel plugged the gap.", 0.5),
        Line("m5", "For almost a minute, it held.", 1.0),
    ),
    *passage(Line("m6", "Then a flame appeared, right beside the main fuel tank.", 1.6)),
    *passage(Line("m7", "Seventy three seconds after launch, Challenger was lost, with seven people on board.", 6.8, "73 seconds after launch, Challenger was lost, with 7 people on board.")),
    # ---------------------------------------------------------------- why
    *passage(
        Line("t1", "Afterwards, the investigators asked Bob Lund why he had changed his mind.", 0.3),
        Line("t2", "He said he was used to proving that it was safe to fly. That night, he was trying to prove that it wasn't, and he couldn't.", 0.5),
        Line("t3", "The question had been turned around, and he didn't realise it until days later.", 1.0),
    ),
    # ---------------------------------------------------------------- what was missing
    *passage(
        Line("x1", "Then they went back to the evidence. The same dots you voted on. And something was missing.", 0.6),
        Line("x2", "These are only the flights with damage. So where are the flights where nothing went wrong?", 1.5),
    ),
    *passage(
        Line("x3", "Here they are. Every one of them was warm.", 0.7),
        Line(
            "x4",
            "Below eighteen degrees, every flight had damage. Four out of four. Above it, only three out of twenty.",
            0.8,
            "Below 18 degrees, every flight had damage. 4 out of 4. Above it, only 3 out of 20.",
        ),
    ),
    *passage(
        Line("x5", "And this is where Challenger was that morning.", 1.9),
        Line("x6", "The pattern was there. They were only looking at part of the evidence.", 1.1),
    ),
    # ---------------------------------------------------------------- the lesson
    *passage(Line("e1", "So the next time someone shows you evidence, for anything, ask one more question. What am I not seeing?", 1.4)),
    *passage(Line("e2", "Did you notice what was missing? Tell me honestly, and tell me how you voted.", 0.7)),
    *passage(Line("e3", "Next, a dam that started leaking at breakfast, and was gone by noon.", 1.2)),
]
