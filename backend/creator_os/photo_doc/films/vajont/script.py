"""The Vajont film, line by line: what she says, the pause after it, and the caption if it should read differently.

Names are spelt the way they sound (Vah-yont). Years are shown on screen, not spoken. Facts were checked on 23 and 24 December
2026 against the papers listed in photos.json; the model tests are described the way the Politecnico di Milano paper does:
always one half of the slope at a time, never faster than about a minute."""

from ...narration import Line

SUMMARY = """In 1961 and 1962, engineers built the Vajont valley in miniature and tested what would happen if the mountain fell into the lake.
The tests said 700 metres was a level of “absolute safety”. On 9 October 1963, with the lake at 700 metres, 1,917 people died.
This film shows you the engineers' own results, and asks whether you can see what was missing.

A note on one number: published sources disagree on how much water went over the model dam in the worst test, 21,000 or 210,000 cubic metres. We drew the larger one."""
DRAWN = "The photographs are real. Water, lines, labels and the falling slope are drawn on top by us."
CHAPTERS = {
    "c1": "The test",
    "a1": "The dam",
    "m1": "The mountain made of gravel",
    "g1": "Your turn: what is missing?",
    "d1": "Back to the real valley",
    "n1": "9 October 1963",
    "p1": "The dam passed",
}  # line: chapter that starts there
LINES = [
    Line("c1", "See this valley? It isn't real.", 0.55),
    Line("c2", "It's a model. And that mountain? That's gravel.", 0.75),
    Line("c3", "Engineers used it to answer one question. If the mountain falls into the lake, how high can the water be?", 0.55),
    Line("c4", "They ran the test again and again, and they got an answer.", 0.55),
    Line("c4b", "Seven hundred metres.", 0.65, "700 metres."),
    Line("c4c", "They called it absolute safety.", 0.8, "They called it “absolute safety”."),
    Line("c5", "Fifteen months later, the lake was sitting almost exactly at that number.", 0.6),
    Line("c6", "And this is the town below it. Before. And after.", 1.5),
    Line("c7", "So what did they miss? It was hiding in their own results.", 0.5),
    Line("c8", "I'm going to show you the same results they had. And I want to see if you can spot it, before I tell you.", 1.3),
    Line(
        "a1",
        "This is northern Italy. A deep, narrow gorge called the Vah-yont.",
        0.45,
        "This is northern Italy. A deep, narrow gorge called the Vajont.",
    ),
    Line(
        "a2",
        "And then, they built this. Two hundred and sixty two metres of concrete. The tallest arch dam on the planet.",
        0.6,
        "And then, they built this. 262 metres of concrete. The tallest arch dam on the planet.",
    ),
    Line("a2b", "They were so proud of it, there was even a cake. That's the actual cake.", 0.6),
    Line("a3", "And honestly, the dam was brilliant. Hold on to that, because it matters at the end.", 0.7),
    Line("a4", "The problem was the mountain right next to it.", 0.6),
    Line(
        "a5",
        "When they started filling the lake, a crack opened up across the slope. Two kilometres long.",
        0.55,
        "When they started filling the lake, a crack opened up across the slope. 2 kilometres long.",
    ),
    Line(
        "a6",
        "Then, in November, a piece of the mountain just let go. Seven hundred thousand cubic metres, straight into the water.",
        0.6,
        "Then, in November, a piece of the mountain just let go. 700,000 cubic metres, straight into the water.",
    ),
    Line("a7", "And that was the small one.", 0.8),
    Line(
        "a8",
        "A specialist worked out how much was still up there, waiting. His answer was two hundred million.",
        0.5,
        "A specialist worked out how much was still up there, waiting. His answer was 200 million.",
    ),
    Line("a9", "Nearly three hundred times bigger.", 1.1, "Nearly 300 times bigger."),
    Line("m1", "So they built the whole valley again, in miniature. Bigger than a tennis court, with a lake in it.", 0.5),
    Line("m2", "And this is a real photo of it.", 0.9),
    Line("m3", "For the mountain, they used round gravel. Small stones, about the size of a pea, held back by a net.", 0.5),
    Line("m4", "Let them go, they slide into the water, and you measure the wave.", 0.6),
    Line("m5", "But in some of these tests, the gravel didn't just fall. They pulled it down, at a speed they had chosen.", 0.75),
    Line("m6", "Somebody had to pick the speed.", 1.2),
    Line("g1", "Right. Your turn.", 0.55),
    Line("g2", "Each line is one test. The height is the wave that reached the dam. And along the bottom, that's how long the slide took.", 0.6),
    Line("g3", "Nearly four minutes? A ten metre wave.", 0.4, "Nearly 4 minutes? A 10 metre wave."),
    Line("g4", "Two minutes? Seventeen.", 0.4, "2 minutes? 17."),
    Line("g5", "One minute? Twenty one.", 0.7, "1 minute? 21."),
    Line(
        "g6",
        "And this is the top of the dam. Twenty five metres. In all of that, only one test ever got over it. And only just.",
        0.7,
        "And this is the top of the dam. 25 metres. In all of that, only one test ever got over it. And only just.",
    ),
    Line("g7", "So. Something is missing from this chart.", 0.45),
    Line("g7b", "If you were standing there with them, what would you have tested next?", 0.5),
    Line("g8", "Take a guess. You've got five seconds.", 5.6, "Take a guess. You've got 5 seconds."),
    Line("g9", "Got one? Put it in the comments, so you can't change your mind.", 1.1),
    Line("d1", "Okay. Back to the real valley.", 0.5),
    Line(
        "d2",
        "The next summer, they let the lake rise. Past seven hundred. All the way to seven hundred and ten.",
        0.55,
        "The next summer, they let the lake rise. Past 700. All the way to 710.",
    ),
    Line("d3", "And the mountain started to speed up.", 0.7),
    Line(
        "d4",
        "There was a journalist, Teena Merleen, who had been warning people for years.",
        0.5,
        "There was a journalist, Tina Merlin, who had been warning people for years.",
    ),
    Line("d4b", "They took her to court for it.", 0.7),
    Line("d4c", "And she won.", 0.8),
    Line(
        "d5",
        "By October, the whole slope was sliding up to twenty centimetres a day. You could have measured it with a school ruler.",
        0.6,
        "By October, the whole slope was sliding up to 20 centimetres a day. You could have measured it with a school ruler.",
    ),
    Line("d6", "So they did the careful thing. They brought the lake back down. To the safe number.", 0.6),
    Line("d7", "Seven hundred metres.", 1.5, "700 metres."),
    Line("n1", "The ninth of October. Twenty to eleven at night.", 0.9, "The 9th of October. 10:39 at night."),
    Line(
        "n2",
        "And all of it went, at once. Two hundred and seventy million cubic metres.",
        0.8,
        "And all of it went, at once. 270 million cubic metres.",
    ),
    Line("n3", "So how long do you think it took?", 1.3),
    Line("n4", "About twenty five seconds.", 1.3, "About 25 seconds."),
    Line(
        "n5",
        "That's what was missing. They had only ever dropped the mountain in pieces, one half, and then the other. And the fastest piece took a full minute.",
        0.55,
    ),
    Line("n5b", "Nobody had tried the whole thing. All at once. That fast.", 0.7),
    Line("n6", "So if you said faster? Or all at once? You just found the test that nobody ran.", 1.0),
    Line(
        "n7",
        "The water climbed more than two hundred metres up the far side of the valley. And then it went over the dam.",
        0.7,
        "The water climbed more than 200 metres up the far side of the valley. And then it went over the dam.",
    ),
    Line("n8", "This is how much water spilled in their worst test.", 0.7),
    Line("n9", "And this is that night. More than a hundred times bigger.", 1.0),
    Line("n10", "Four minutes later, it reached a town called Longa-roh-neh.", 2.2, "4 minutes later, it reached a town called Longarone."),
    Line("n11", "One thousand, nine hundred and seventeen people died.", 3.2, "1,917 people died."),
    Line("p1", "And the dam? The brilliant one?", 0.6),
    Line(
        "p2",
        "It's still there. It took about eight times the force it was built for. And it held.",
        0.9,
        "It's still there. It took about 8 times the force it was built for. And it held.",
    ),
    Line("p3", "That's the part I can't get out of my head.", 0.55),
    Line("p3b", "The dam passed. It was the test that failed.", 1.2),
    Line(
        "p4",
        "Five years later, another team tried a gravel test. This time, at the right speed. And the water climbed more than two hundred metres.",
        0.8,
        "5 years later, another team tried a gravel test. This time, at the right speed. And the water climbed more than 200 metres.",
    ),
    Line(
        "p5",
        "So the gravel could have warned them. But somebody had to choose how fast it fell, before the first stone ever moved. And everything after that was only as good as that one choice.",
        1.1,
    ),
    Line("p6", "So next time someone hands you a result, and tells you it's safe, just ask them one thing.", 0.8),
    Line("p7", "What didn't you try?", 1.8),
    Line("p8", "Tell me what you guessed. And be honest.", 0.8),
    Line(
        "p9", "Next, an arena roof that sagged twice as much as the computer said it should. They wrote it down. And then they opened the doors.", 1.2
    ),
]
