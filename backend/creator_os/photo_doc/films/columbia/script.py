"""The Columbia film, line by line: what she says, the extra pause after it, and the caption if it should read differently.

The viewer is the investigator: four pieces of evidence, each with its source on the screen, then one decision, then what the first
sentence of the film was about. One lesson at the end, and only one.

Checked on 25 December 2026 against the report of the Columbia Accident Investigation Board (volume I, August 2003), page by page. The
words of the two emails are read exactly as the report prints them. The people who said no are not named: the report blames the way
decisions were made, and so does the film. The email was written on day seven, and the report says a rescue needed proof before day
seven, so the film does not claim that sending it would have saved anyone. How the crew died is not shown and not described."""

from ...narration import Line, passage

SUMMARY = """On the seventh day of Kalpana Chawla's last flight, a NASA engineer wrote an email about her spacecraft. He printed it, and he never sent it.

This film gives you the evidence one piece at a time, with its source on the screen, and then the decision is yours: would you have sent it? Then you read what he wrote, and what the crew was told instead.

The launch film, the photographs and the report pages are real. The words of both emails are quoted from the report of the Columbia Accident Investigation Board.

The report says that a rescue would have been challenging but feasible, and only if the damage had been proved before the seventh day. The email was written on the seventh day. The first request for a picture was made on the second."""
DRAWN = "Scenes marked “Reconstruction” are computer animation made by us, with NASA's own 3D models of the shuttle, simplified to show how it happened. Lines, labels and highlights are drawn by us. The frames of the launch film are slowed down and enlarged, and the photographs are cropped. Nothing in them was added or removed."
CHAPTERS = {
    "o1": "Three questions",
    "r1": "Evidence 1: the film",
    "f1": "Evidence 2: the size",
    "w1": "Evidence 3: the past",
    "m1": "Evidence 4: the missing picture",
    "v1": "Your call: would you send it?",
    "h1": "What he wrote",
    "k1": "What the crew was told",
    "p1": "1 February 2003",
    "x1": "Was it the foam?",
    "e1": "The one thing to keep",
}  # line: chapter that starts there
LEAD = 0.10  # she starts at once: there is no slow opening
KALPANA = (("kull-puh-nah", "kulpuna"), ("chaavla", "chavla"))  # say her name the way she did
LINES = [
    *passage(
        Line("o1", "On the seventh day of Kull-puh-nah Chaavla's last flight, a NASA engineer wrote an email about her spacecraft.", 0.15,
             "On the 7th day of Kalpana Chawla's last flight, a NASA engineer wrote an email about her spacecraft.", names=KALPANA),
        Line("o2", "He printed it, and showed it to a colleague. But he never sent it.", 0.4),
        Line("o3", "Ten days later, the shuttle broke apart on its way home.", 0.9, "10 days later, the shuttle broke apart on its way home."),
    ),
    *passage(
        Line("q1", "So what did the email say?", 0.15),
        Line("q2", "Why didn't he send it?", 0.15),
        Line("q3", "And would you have sent it?", 0.7),
    ),
    *passage(Line("q4", "Here's the evidence, one piece at a time, and then it's your decision.", 1.0)),
    # ---------------------------------------------------------------- evidence 1: the film
    *passage(
        Line("r1", "This is Columbia, on the sixteenth of January, two thousand and three. There were seven people on board.", 0.3,
             "This is Columbia, on the 16th of January 2003. There were 7 people on board."),
        Line("r2", "Kull-puh-nah Chaavla was the flight engineer. She had studied in India, and this was her second time in space.", 0.8,
             "Kalpana Chawla was the flight engineer. She had studied in India, and this was her second time in space.", names=KALPANA),
    ),
    *passage(
        Line("c1", "Now look at this. It's real film from a NASA camera, eighty two seconds after launch. Watch the left wing.", 3.4,
             "Now look at this. It's real film from a NASA camera, 82 seconds after launch. Watch the left wing."),
    ),
    *passage(
        Line("c2", "Did you see it? Here it is again, slower.", 4.6),
        Line("c3", "A piece of foam came off the big orange tank, and it hit the wing.", 2.2),
    ),
    *passage(
        Line("c4", "Nobody saw it live. They found it on the film the next morning.", 0.3),
        Line("c5", "And none of the cameras showed what it had done to the wing.", 1.2),
    ),
    # ---------------------------------------------------------------- evidence 2: the size
    *passage(
        Line("f1", "The second piece of evidence is how big it was.", 0.3),
        Line("f2", "It was about the size of a small suitcase, and it hit the wing at about eight hundred kilometres an hour.", 0.6,
             "It was about the size of a small suitcase, and it hit the wing at about 800 kilometres an hour."),
    ),
    *passage(
        Line("f3", "But foam is very light. So could it really do any harm?", 0.5),
        Line("f4", "The engineers had a computer program for that. It was made for pieces like this one.", 0.8),
        Line("f5", "The piece that hit Columbia was about four hundred times bigger.", 0.9, "The piece that hit Columbia was about 400 times bigger."),
    ),
    *passage(Line("f6", "So they couldn't be sure.", 1.2)),
    # ---------------------------------------------------------------- evidence 3: the past
    *passage(
        Line("w1", "The third piece is what had happened before.", 0.3),
        Line("w2", "NASA's own rule was that no debris may come off that tank.", 0.8),
        Line("w3", "But on most flights, some foam did come off. And it had never brought a shuttle down.", 0.8),
    ),
    *passage(
        Line("w4", "Three months earlier, a piece came off in the very same place, and it hit one of the rockets.", 0.5, "3 months earlier, a piece came off in the very same place, and it hit one of the rockets."),
        Line("w5", "Before the next flight, the managers were shown this page. Safe to fly, with no new concerns.", 1.0),
    ),
    *passage(Line("w6", "The more often it went well, the less it worried anyone.", 1.3)),
    # ---------------------------------------------------------------- evidence 4: the picture that does not exist
    *passage(
        Line("m1", "The last piece of evidence is a picture that doesn't exist.", 0.4),
        Line("m2", "The American military could photograph the shuttle in space. And the engineers wanted just one picture of that wing.", 0.6),
    ),
    *passage(
        Line("m3", "NASA did ask. And then, within ninety minutes, it cancelled the request.", 0.6, "NASA did ask. And then, within 90 minutes, it cancelled the request."),
        Line("m4", "The engineers were told to show why they needed the picture.", 0.3),
        Line("m5", "But that's what the picture was for.", 1.5),
    ),
    # ---------------------------------------------------------------- the decision
    *passage(
        Line("v1", "Now it's the seventh day, and you're the engineer. Something hit that wing, and nobody has looked at it.", 0.3, "Now it's the 7th day, and you're the engineer. Something hit that wing, and nobody has looked at it."),
        Line("v2", "Your managers aren't asking for a picture. And you've just written the email.", 0.5),
    ),
    *passage(
        Line("v3", "If you send it, you go over their heads, and you could be wrong.", 0.2),
        Line("v4", "If you don't, seven people will come home on that wing.", 0.6, "If you don't, 7 people will come home on that wing."),
    ),
    *passage(
        Line("v5", "So, would you send it?", 0.2),
        Line("v6", "You have five seconds.", 5.7, "You have 5 seconds."),
    ),
    *passage(Line("v7", "Write your answer in the comments before you hear what he did.", 1.2)),
    # ---------------------------------------------------------------- what he wrote
    *passage(
        Line("h1", "These are the words he wrote.", 0.4),
        Line("h2", "In my humble technical opinion, this is the wrong, and bordering on irresponsible, answer.", 0.6, "“In my humble technical opinion, this is the wrong (and bordering on irresponsible) answer.”"),
        Line("h3", "Remember the NASA safety posters everywhere around stating, if it's not safe, say so? Yes, it's that serious.", 1.2,
             "“Remember the NASA safety posters everywhere around stating, ‘If it's not safe, say so’? Yes, it's that serious.”"),
    ),
    *passage(
        Line("h4", "But he didn't send it. He said later that he didn't want to jump the chain of command.", 0.5),
        Line("h5", "If you've ever written a message like that, and then closed it, you know how that feels.", 0.9),
    ),
    *passage(
        Line("h6", "And there was something he didn't know. The no that he had heard was partly an answer to somebody else's request.", 1.4,
             "And there was something he didn't know. The “no” that he had heard was partly an answer to somebody else's request."),
    ),
    # ---------------------------------------------------------------- what the crew was told
    *passage(
        Line("k1", "The next night, an email did go out. It went to the crew.", 0.5),
        Line("k2", "Something had hit the wing, it said, but it was not even worth mentioning. There was absolutely no concern for entry.", 1.8,
             "Something had hit the wing, it said, but it was “not even worth mentioning”. There was “absolutely no concern for entry”."),
    ),
    # ---------------------------------------------------------------- 1 February
    *passage(
        Line("p1", "On the first of February, Columbia began to come home.", 0.5, "On the 1st of February, Columbia began to come home."),
        Line("p2", "There was a hole in the left wing. And on the way down, the front of the wing gets as hot as sixteen hundred degrees.", 0.8,
             "There was a hole in the left wing. And on the way down, the front of the wing gets as hot as 1,600 degrees."),
    ),
    *passage(
        Line("p3", "At six minutes to nine, four sensors in that wing went silent.", 0.8, "At 6 minutes to 9, 4 sensors in that wing went silent."),
        Line("p4", "Five minutes later, Houston called, and there was no answer.", 0.9, "5 minutes later, Houston called, and there was no answer."),
    ),
    *passage(Line("p5", "They were sixteen minutes from home.", 11.5, "They were 16 minutes from home.")),
    # ---------------------------------------------------------------- was it the foam, and could anyone have helped?
    *passage(
        Line("x1", "Was it really the foam? The investigators took a piece of a real shuttle wing, and fired foam at it.", 0.5),
        Line("x2", "This is what it did.", 2.6),
        Line("x3", "The hole was more than forty centimetres wide.", 1.2, "The hole was more than 40 centimetres wide."),
    ),
    *passage(
        Line("x4", "And could anyone have helped the crew? The investigators looked at that as well.", 0.5),
        Line("x5", "Another shuttle was already being prepared. It would have been very hard. But it could have been tried, if the hole had been found before day seven.", 0.8,
             "Another shuttle was already being prepared. It would have been very hard. But it could have been tried, if the hole had been found before day 7."),
    ),
    *passage(
        Line("x6", "The email was written on day seven. But the first request for a picture was made on day two.", 1.5,
             "The email was written on day 7. But the first request for a picture was made on day 2."),
    ),
    # ---------------------------------------------------------------- the lesson
    *passage(
        Line("e1", "Nobody ever found a sign that the wing was broken. Because nobody ever looked.", 0.7),
        Line("e2", "So the next time somebody tells you that there's no sign of a problem, ask them one question. Did anybody look?", 1.7),
    ),
    *passage(Line("e3", "Tell me honestly. Would you have sent it?", 0.9)),
    *passage(Line("e4", "Seventeen years before this, engineers did say no, on the night before a launch. That was Challenger, and it's next.", 1.2,
                  "17 years before this, engineers did say no, on the night before a launch. That was Challenger, and it's next.")),
]
