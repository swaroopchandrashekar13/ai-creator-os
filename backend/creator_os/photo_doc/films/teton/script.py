"""The Teton Dam film, line by line: what she says, the extra pause after it, and the caption if it should read differently.

The viewer is the investigator: four pieces of evidence, each with its source on the screen, then one decision, then what the first
sentence of the film was about. One lesson at the end, and only one.

Checked on 24 December 2026 against the audit of the US General Accounting Office (CED-77-85, June 1977), read page by page, and the
Bureau of Reclamation's own timeline. Metres are spoken, feet are shown beside them where the record has feet. What was said on the
telephone that morning is known only from what the people on both ends told the auditors, so the film says whose memory it is. The
engineer made a judgement most people would have made; the film says so, because it is true and because the lesson depends on it."""

from ...narration import Line, passage

SUMMARY = """In June 1976, a report was on its way to the engineers who had designed Teton Dam in Idaho. It arrived the day after the dam was gone.

This film gives you the evidence one piece at a time, with its source on the screen, and then the decision is yours: call now, or wait until you are sure? Then it shows what was in that report.

The photographs of the leak and of the dam breaking are real. They were taken that morning by the US Bureau of Reclamation.

Two official investigations agreed that water carried the soil of the dam away from inside. They could not say for certain how it began; the animation shows one of the ways they considered. They did not name the fast filling as the cause.

Eleven people died. That is the government's count; some sources say fourteen."""
DRAWN = "The photographs and the pages of the audit are real. Scenes marked “Reconstruction” are computer animation made by us, simplified to show how it works. Lines, labels and the map are drawn by us. The photographs are cropped and their colours evened out, and four of them are lined up so that you can watch the hole grow. Nothing in them was added or removed."
CHAPTERS = {
    "o1": "Three questions",
    "r1": "Evidence 1: the cracks",
    "f1": "Evidence 2: the lake",
    "w1": "Evidence 3: the wells",
    "m1": "Evidence 4: the water",
    "v1": "Your call: now, or wait?",
    "h1": "What he did",
    "p1": "5 June 1976",
    "x1": "The report",
    "e1": "The one thing to keep",
}  # line: chapter that starts there
LEAD = 0.10  # she starts at once: there is no slow opening
LINES = [
    *passage(
        Line("o1", "In June nineteen seventy six, a report was on its way to the engineers who had designed this dam.", 0.15, "In June 1976, a report was on its way to the engineers who had designed this dam."),
        Line("o2", "It arrived the day after the dam was gone.", 0.7),
    ),
    *passage(
        Line("q1", "So what was in that report?", 0.15),
        Line("q2", "Why did the warning come so late?", 0.15),
        Line("q3", "And when would you have made the call?", 0.7),
    ),
    *passage(Line("q4", "Here's the evidence, one piece at a time, and then it's your decision.", 1.0)),
    # ---------------------------------------------------------------- evidence 1: the cracks
    *passage(
        Line("r1", "This is Tee-ton Dam in Idaho, two weeks before it broke. It was ninety three metres high, and it was made of earth.", 0.3,
             "This is Teton Dam in Idaho, two weeks before it broke. It was 93 metres high, and it was made of earth."),
        Line("r2", "The middle of it was soil as fine as dust, packed down hard. That holds back water very well, as long as no water runs through it.", 0.6),
    ),
    *passage(
        Line("c1", "But the rock beside it was full of cracks.", 0.3),
        Line("c2", "They pumped cement deep into the rock to seal it. But where the soil touched the rock, most of the open cracks were never filled.", 0.6),
    ),
    *passage(
        Line("c3", "And when water finds a way through a crack like that, it takes the soil with it, one grain at a time.", 1.4),
    ),
    # ---------------------------------------------------------------- evidence 2: the lake
    *passage(
        Line("f1", "The second piece of evidence is the lake.", 0.2),
        Line("f2", "The plan was to fill it slowly, by thirty centimetres a day.", 0.3, "The plan was to fill it slowly, by 30 centimetres a day."),
        Line("f3", "Then the snow melted, and the limit was raised. On two days, the water rose by more than a metre.", 0.5),
    ),
    *passage(
        Line("f4", "And the big drain that could have let it out again wasn't ready. They were still painting it.", 1.2),
    ),
    # ---------------------------------------------------------------- evidence 3: the wells
    *passage(
        Line("w1", "The third piece is under the ground.", 0.2),
        Line("w2", "Beside the dam there were narrow wells. They show how high the water stands inside the rock.", 0.5),
    ),
    *passage(
        Line("w3", "In nineteen days, the lake rose by eighteen metres.", 0.5, "In 19 days, the lake rose by 18 metres."),
        Line("w4", "In one of the wells, the water rose by forty six.", 0.9, "In one of the wells, the water rose by 46."),
    ),
    *passage(
        Line("w5", "The engineer at the dam had expected the wells to rise, and he wasn't alarmed. His team had never been told how much was too much.", 0.4),
        Line("w6", "So the numbers went where they went every month. Into the report.", 1.3),
    ),
    # ---------------------------------------------------------------- evidence 4: the water itself
    *passage(
        Line("m1", "The last piece is the water itself. On Thursday, the third of June, they found small springs below the dam. The water was clear.", 0.3,
             "The last piece is the water itself. On Thursday, the 3rd of June, they found small springs below the dam. The water was clear."),
        Line("m2", "That can be normal. Clear water isn't carrying anything with it.", 0.6),
    ),
    *passage(
        Line("m3", "Then it's Saturday, between seven and eight in the morning. Water is coming out at the foot of the dam. And now it's muddy.", 0.6,
             "Then it's Saturday, between 7 and 8 in the morning. Water is coming out at the foot of the dam. And now it's muddy."),
        Line("m4", "So think about that for a moment. Where does the mud come from?", 3.4),
    ),
    *passage(Line("m5", "It comes from inside the dam.", 1.6)),
    # ---------------------------------------------------------------- the decision
    *passage(
        Line("v1", "Now it's half past nine, and you're the engineer in charge. The leak is getting bigger.", 0.3, "Now it's half past 9, and you're the engineer in charge. The leak is getting bigger."),
        Line("v2", "Below you there's a valley with three towns in it, and nobody has warned them yet.", 0.5, "Below you there's a valley with 3 towns in it, and nobody has warned them yet."),
    ),
    *passage(
        Line("v3", "If you call now, and the dam holds, you've frightened everyone for nothing.", 0.2),
        Line("v4", "If you wait, you could be too late.", 0.6),
    ),
    *passage(
        Line("v5", "So would you call now, or wait until you're sure?", 0.2),
        Line("v6", "You have five seconds.", 5.7, "You have 5 seconds."),
    ),
    *passage(Line("v7", "Write your answer in the comments before you hear what he did.", 1.2)),
    # ---------------------------------------------------------------- what he did
    *passage(
        Line("h1", "His name was Robert Robbison. He called his own offices first.", 0.2, "His name was Robert Robison. He called his own offices first."),
        Line("h2", "He thought about warning the valley, too. But he didn't think it was an emergency yet, and he didn't want to start a panic.", 0.4),
        Line("h3", "Most of us would probably have thought the same.", 0.8),
    ),
    *passage(
        Line("h4", "An hour later there was a loud roar, and water burst out of the side of the dam. That's when he called the sheriffs.", 0.6),
    ),
    *passage(
        Line("h5", "He told them to get ready to move people. But one of them remembered him saying that the dam was not in immediate danger.", 0.4),
        Line("h6", "So that sheriff sent a man to look. And the radio station let its tape play on, before it read out the warning.", 0.6),
    ),
    *passage(Line("h7", "Every time the warning was passed on, it got a little smaller.", 1.4)),
    # ---------------------------------------------------------------- that morning
    *passage(
        Line("p1", "These photographs were taken that morning, from across the river.", 0.7),
        Line("p2", "Two bulldozers pushed rock into the hole. Then they slid in as well. Both drivers got out alive.", 0.9),
    ),
    *passage(Line("p3", "The hole kept climbing.", 1.4)),
    *passage(Line("p4", "And at three minutes to twelve, the dam broke.", 6.0, "And at 3 minutes to 12, the dam broke.")),
    *passage(
        Line("p5", "From the first call to the sheriffs, to this moment, it was seventy four minutes.", 0.4, "From the first call to the sheriffs, to this moment, it was 74 minutes."),
        Line("p6", "If he had called at half past nine, it would have been twice as long.", 1.2, "If he had called at half past 9, it would have been twice as long."),
    ),
    *passage(
        Line("a1", "The water ran through all three towns. Eleven people died.", 1.4, "The water ran through all 3 towns. 11 people died."),
        Line("a2", "Most people got out, because it was daylight, and because the warning did reach them in the end.", 1.3),
    ),
    # ---------------------------------------------------------------- the report
    *passage(
        Line("x1", "And the report from the beginning? It held the numbers from the wells.", 0.4),
        Line("x2", "This is the page from the government's audit. It arrived the day after the failure.", 1.2),
    ),
    *passage(
        Line("x3", "If they had seen those numbers earlier, the designers said, it could have led to opening that drain, and letting some of the lake out.", 0.8),
        Line("x4", "Nobody had hidden the warning. It was written down, and it was sent. It just went the slow way.", 1.3),
    ),
    # ---------------------------------------------------------------- the lesson
    *passage(Line("e1", "So when something worries you, at work or at home, don't leave it in the report. Call someone, and tell them how worried you are.", 1.4)),
    *passage(Line("e2", "Tell me honestly. When would you have called?", 0.8)),
    *passage(Line("e3", "Next, a dam that never broke. It's still standing today, and two thousand people died below it.", 1.2, "Next, a dam that never broke. It's still standing today, and 2,000 people died below it.")),
]
