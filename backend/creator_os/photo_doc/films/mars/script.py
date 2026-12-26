"""The Mars Climate Orbiter film, line by line: what she says, the extra pause after it, and the caption if it should read differently.

The viewer is the investigator, and this time also the test: in the first seconds she says a number and leaves out its unit, tells the
viewer that she has just made the mistake of the film, and only comes back to it at the end. Whoever did not ask "a hundred and seventy
what?" has seen from the inside how it happened. Nobody was hurt, and nobody is named except the NASA official who is quoted.

Checked on 25 December 2026 against the Phase I report of the investigation board (10 November 1999); the pages are in photos.json. What
is not in it is not in the film: nobody knows whether the spacecraft burned or flew on, and the board never says that the last correction
would have saved it. The decision is set on the last day, when the calculations still said 150 to 170 kilometres; 110 came one hour
before the engine started, 57 only afterwards."""

from ...narration import Line, passage

SUMMARY = """In 1999, NASA's Mars Climate Orbiter flew to Mars for nine months, arrived far too low and was never heard from again. There was a mistake in the numbers. But NASA's head of space science said that the mistake was not the problem.

This film gives you the evidence one piece at a time, with its source on the screen: a signal that stopped 49 seconds too early, a spacecraft with one wing, a number that two teams read differently, and the people who had noticed. Then it is the day before Mars, and you decide: A or B?

And in the first seconds, the narrator makes the same mistake himself.

The photographs and the pages of NASA's investigation report are real."""
DRAWN = "Scenes marked “Reconstruction” are computer animation made by us: our own simplified model of the spacecraft, built after NASA's drawing and photographs, over NASA's real pictures of Mars. Sizes and distances are not to scale, and the small engines are drawn much brighter than they would look. The number 10 in the file is an example. Photographs are cropped and enlarged; nothing in them was added or removed."
CHAPTERS = {
    "q1": "Three questions",
    "d1": "Evidence 1: 49 seconds",
    "s1": "Evidence 2: one wing",
    "a1": "Evidence 3: the number",
    "b1": "Evidence 4: they noticed",
    "v1": "Your call: A or B?",
    "w1": "What they did",
    "i1": "India's first try",
    "e1": "The one thing to keep",
}  # line: chapter that starts there
NARRATOR = "david"  # chosen by the owner, 26 December 2026
DIRECTION = {  # for the narrator: how he starts a line; it holds until the next one
    "o1": "calm", "o3": "warmly", "o4": "serious", "q1": "curious", "q4": "calm", "s1": "curious",
    "a1": "calm", "b1": "intrigued", "v1": "calm", "v6": "softly", "w1": "serious", "w4": "quietly",
    "x1": "calm", "i1": "warmly", "e1": "warmly", "e4": "thoughtfully", "e5": "curious",
}
LEAD = 0.10  # the voice starts at once: there is no slow opening
MOONCRAFT = (("chundra-yaan", "chundrayan"),)  # spelled the way it sounds, and what the recogniser writes when it sounds right
LINES = [
    *passage(
        Line("o1", "One mistake in the numbers cost NASA this spacecraft.", 0.25),
        Line("o2", "It came to Mars a hundred and seventy too low, and nobody ever heard from it again.", 0.4, "It came to Mars 170 too low, and nobody ever heard from it again."),
    ),
    *passage(
        Line("o3", "And I've just made the same mistake. Did you catch it?", 0.8),
    ),
    *passage(
        Line("o4", "NASA's head of space science said that the mistake was not the problem.", 0.5),
    ),
    *passage(
        Line("q1", "So what pushed it down?", 0.15),
        Line("q2", "Did anybody notice?", 0.15),
        Line("q3", "And if the mistake was not the problem, what was?", 0.6),
    ),
    *passage(
        Line("q4", "Here's the evidence, one piece at a time. And my own mistake comes at the end.", 0.9),
    ),
    # ---------------------------------------------------------------- evidence 1: 49 seconds
    *passage(
        Line("d1", "This is the Mars Climate Orbiter, a few weeks before its launch. It was built to watch the weather on Mars.", 0.6),
        Line("d2", "On the twenty third of September, it reached the planet and started its engine, to slow down.", 0.5,
             "On the 23rd of September, it reached the planet and started its engine, to slow down."),
    ),
    *passage(
        Line("d3", "On its way, it had to pass behind Mars. So everybody knew that its signal would stop, and they knew exactly when.", 0.5),
        Line("d4", "But it stopped forty nine seconds too early.", 1.6, "But it stopped 49 seconds too early."),
    ),
    *passage(
        Line("d5", "That was the first clue. If Mars got in the way too early, the spacecraft was closer to Mars than anybody thought.", 0.7),
        Line("d6", "And it never came out on the other side.", 1.5),
    ),
    # ---------------------------------------------------------------- evidence 2: one wing
    *passage(
        Line("s1", "So what had pushed it down? Look at its shape. It had one wing, and only on one side.", 0.7),
        Line("s2", "Sunlight pushes. It's a tiny push, but it never stops. So the light slowly turned the spacecraft, like wind on an open door.", 0.7),
    ),
    *passage(
        Line("s3", "Wheels inside held it straight. And every now and then, small engines had to fire, to help the wheels.", 0.5),
        Line("s4", "They fired ten to fourteen times more often than the navigators had expected.", 0.6,
             "They fired 10 to 14 times more often than the navigators had expected."),
    ),
    *passage(
        Line("s5", "And each time, they also pushed the spacecraft a little bit off its path. That's no problem, as long as you know how big each push was.", 1.1),
    ),
    # ---------------------------------------------------------------- evidence 3: the number
    *passage(
        Line("a1", "So after each push, a computer on Earth wrote a number into a file. Let's say, ten.", 0.6, "So after each push, a computer on Earth wrote a number into a file. Let's say, 10."),
        Line("a2", "One team had written it in pounds. The other team read it in newtons.", 0.8),
    ),
    *passage(
        Line("a3", "But a pound of push is almost four and a half newtons. So every push was really four and a half times as big as the navigators believed.", 0.7,
             "But a pound of push is almost 4½ newtons. So every push was really 4½ times as big as the navigators believed."),
        Line("a4", "The written rule said newtons. The file had pounds.", 0.8),
    ),
    *passage(
        Line("a5", "For nine months, push after push, the real path and the path on their screens moved apart.", 1.2,
             "For 9 months, push after push, the real path and the path on their screens moved apart."),
    ),
    # ---------------------------------------------------------------- evidence 4: they noticed
    *passage(
        Line("b1", "And here's the strange part. They noticed.", 0.7),
        Line("b2", "In April, five months before Mars, the navigators could see that something about those pushes was wrong.", 0.5,
             "In April, 5 months before Mars, the navigators could see that something about those pushes was wrong."),
        Line("b3", "It was noted, but only informally reported. They relied on emails, and not on NASA's own system for tracking problems.", 0.9,
             "It was “noted but only informally reported”. They relied on emails, and not on NASA's own system for tracking problems."),
    ),
    *passage(
        Line("b4", "And the right numbers were already on Earth. The spacecraft had worked out every push by itself, and had sent the answers home.", 0.5),
        Line("b5", "But the navigators didn't know that, until long after the launch.", 1.3),
    ),
    # ---------------------------------------------------------------- the decision
    *passage(
        Line("v1", "Now it's your turn. It's the day before Mars, and you're in charge.", 0.5),
        Line("v2", "The plan was to pass two hundred and twenty six kilometres above the ground. The newest calculations say a hundred and seventy, maybe a hundred and fifty.", 0.4,
             "The plan was to pass 226 kilometres above the ground. The newest calculations say 170, maybe 150."),
        Line("v3", "Below eighty, the spacecraft can't survive. And nobody can explain why the number is falling.", 0.8,
             "Below 80, the spacecraft can't survive. And nobody can explain why the number is falling."),
    ),
    *passage(
        Line("v4", "Option A, you lift it up now. There's an emergency correction for that, but nobody has tested it.", 0.6),
        Line("v5", "Or option B, you leave it alone. A hundred and fifty is still enough, and one mistake now could cost you everything.", 0.7,
             "Or option B, you leave it alone. 150 is still enough, and one mistake now could cost you everything."),
    ),
    *passage(
        Line("v6", "So, A, or B?", 0.2),
        Line("v7", "You have five seconds.", 5.7, "You have 5 seconds."),
    ),
    *passage(Line("v8", "Write your letter in the comments, before you hear what they did.", 1.2)),
    # ---------------------------------------------------------------- what they did
    *passage(
        Line("w1", "They talked about A. But it was never done.", 0.9),
        Line("w2", "One hour before Mars, there was a new number. A hundred and ten.", 0.7, "One hour before Mars, there was a new number. 110."),
        Line("w3", "Nobody had prepared the correction, and now there was no time left for it. So the engine started, exactly as planned.", 1.4),
    ),
    *passage(
        Line("w4", "Afterwards, they calculated it once more, with the right numbers. It was fifty seven.", 1.4, "Afterwards, they calculated it once more, with the right numbers. It was 57."),
        Line("w5", "Maybe it burned up in the air of Mars. Or maybe it flew on, and it's still going around the sun. Nobody knows.", 1.5),
    ),
    *passage(
        Line("x1", "Four days later, the navigators and the engineers talked it through together. And two days after that, the mistake was found.", 0.6,
             "4 days later, the navigators and the engineers talked it through together. And 2 days after that, the mistake was found."),
        Line("x2", "It had been there for nine months. Once they talked, it took two days.", 1.2, "It had been there for 9 months. Once they talked, it took 2 days."),
    ),
    *passage(
        Line("x3", "So this is what NASA's head of space science said. People sometimes make errors. The problem here was not the error.", 0.5,
             "So this is what NASA's head of space science said. “People sometimes make errors. The problem here was not the error.”"),
        Line("x4", "The problem was that nothing had caught it.", 1.3),
    ),
    # ---------------------------------------------------------------- India's first try
    *passage(
        Line("i1", "Fifteen years later, almost to the day, India's first spacecraft came to Mars.", 0.5, "15 years later, almost to the day, India's first spacecraft came to Mars."),
        Line("i2", "Its main engine had been asleep for three hundred days. So two days before Mars, they woke it up for four seconds, just to ask, do you still work?", 0.5,
             "Its main engine had been asleep for 300 days. So 2 days before Mars, they woke it up for 4 seconds, just to ask, do you still work?"),
        Line("i3", "It did. And on the very first try, India was in orbit around Mars.", 1.6),
    ),
    # ---------------------------------------------------------------- the lesson
    *passage(
        Line("e1", "And now, my own mistake. At the start, I told you that the spacecraft arrived a hundred and seventy too low.", 0.8,
             "And now, my own mistake. At the start, I told you that the spacecraft arrived 170 too low."),
        Line("e2", "A hundred and seventy what? I never said it.", 1.5, "170 what? I never said it."),
    ),
    *passage(
        Line("e3", "It was kilometres. And if you didn't notice, don't feel bad. Very good engineers missed it for nine months.", 0.7,
             "It was kilometres. And if you didn't notice, don't feel bad. Very good engineers missed it for 9 months."),
        Line("e4", "So keep this one thing. When somebody gives you a number, ask, in what? And ask it out loud.", 1.6),
    ),
    *passage(Line("e5", "So tell me. Did you catch it? And what did you choose, A, or B?", 0.9)),
    *passage(Line("e6", "If you want to know how braking too well can crash a spacecraft, our film about Chundra-yaan two is next.", 1.2,
             "If you want to know how braking too well can crash a spacecraft, our film about Chandrayaan-2 is next.", names=MOONCRAFT)),
]
