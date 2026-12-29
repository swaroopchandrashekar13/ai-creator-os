"""The Tacoma Narrows Bridge, 7 November 1940: the viewer gives the answer from the physics book, and two numbers show that it can't be right.

The mistake is his, and millions make it: "resonance". The film never calls him a fool. It lets him count two things, how fast the bridge twisted and how
fast the wind pushed, and then does the experiment that nobody could do in 1940 with a real bridge: the same deck in a wind that never changes.

Checked on 29 December 2026:
- the famous film was shot by four men at about 16 pictures a second and copied as if at 24, so the usual video is 1.5 times too fast. It shows a twist in 3 1/3 seconds;
  F. B. Farquharson, on the bridge that day, counted with a stopwatch 12 a minute, one in five seconds (Olson, Wolf, Hook, Physics Today, November 2015);
- Halliday and Resnick in the early 1960s: "wind produced a fluctuating resultant force in resonance with a natural frequency of the structure" (quoted there);
- the whirls behind the deck came about once a second, the twist once in five (Billah and Scanlan, American Journal of Physics, 1991, after the report of 1941);
- opened 1 July 1940, 55 cents a car, up to 50 cars in line to "ride" it (University of Washington Libraries); a main span of 853 metres, the third longest (WSDOT);
- in October it had stood 50 miles an hour, on 7 November it was 40 to 42 (APS News, November 2016; Olson; Live Science). A cable band slipped shortly after 10, the twist began, the fall was at 11;
- Leonard Coatsworth left his car and crawled back; the dog Tubby died, nobody else (WSDOT). Farquharson finished his tests on 2 November: holes in the girders or
  curved shields (WSDOT). The bridge of 1950 has open trusses of 33 feet and grates in the road (APS News) and still stands.
What the film does not claim: that the summer's bouncing had nothing to do with the whirls (it may have), nor that every detail of the twist is settled. The
state's own page also uses the word resonance. What nobody disputes is the two numbers."""

from ...narration import Line, passage

SUMMARY = """On 7 November 1940, the Tacoma Narrows Bridge in the United States twisted itself apart in a wind that it should have survived easily. Physics books have explained it with resonance ever since.

Check that answer yourself, with two numbers. Then watch the same bridge in a wind tunnel, in a wind that never changes."""
DRAWN = "The wind tunnel is a simulation made for this film: the cross-section of the real bridge with its real width, weight and stiffness, in a perfectly steady wind. How it moves is worked out, not drawn, and the whirls are the ones the simulation made. It is two-dimensional and simplified. The drive over the bridge, the swings and the strip of paper are computer reconstructions, and the film says so. The narration is a synthetic voice. The photographs and the film of 1940 are real."
CHAPTERS = {"o1": "The famous video", "r1": "A drive in 1940", "t1": "7 November", "v1": "What the books say", "n1": "Number one", "w1": "Number two", "e1": "The experiment", "f1": "The same wind", "x1": "One number"}
NARRATOR = "david"
DIRECTION = {"o1": "serious", "o3": "intrigued", "r1": "friendly", "t1": "serious", "t3": "intrigued", "v1": "warmly", "n1": "calm", "w1": "calm", "s1": "friendly", "e1": "intrigued", "e3": "calm", "e5": "firmly", "f1": "calm", "f3": "quietly", "x1": "thoughtfully", "y1": "friendly"}
ACTS = ("n1", "e1")
LEAD = 0.08
VOTE = 4.4   # the owner, 29 December 2026: a little less time for the answer. It was 5.6 in the film before
LINES = [
    *passage(
        Line("o1", "This bridge is tearing itself apart, in less than seventy kilometres an hour of wind. A month before, it had stood a stronger one.", 0.4, "This bridge is tearing itself apart, in less than 70 kilometres an hour of wind. A month before, it had stood a stronger one."),
        Line("o2", "Maybe you learned why at school. Most of us learned it wrong. And even this famous video is wrong.", 0.8),
    ),
    *passage(
        Line("r1", "First, let's drive across. It's the summer of nineteen forty, and you've paid your fifty-five cents.", 0.4, "First, let's drive across. It's the summer of 1940, and you've paid your 55 cents."),
        Line("r2", "Now watch the car in front of you.", 3.4),
        Line("r3", "People queued up for this. They called the bridge Galloping Gertie.", 1.4),
    ),
    *passage(
        Line("t1", "For four months, it only went up and down. Then, on the seventh of November, it began to twist.", 1.6, "For four months, it only went up and down. Then, on the 7th of November, it began to twist."),
        Line("t2", "A reporter left his car and crawled back on his hands and knees. An hour later, the bridge fell. His dog was the only one who died.", 1.4),
        Line("t3", "So what was it? A, the wind was simply too strong. B, it pushed in just the right rhythm, and the bridge swung higher and higher. Or C, neither of them.", VOTE,
             "So what was it? A: the wind was simply too strong. B: it pushed in just the right rhythm, and the bridge swung higher and higher. Or C: neither of them."),
    ),
    *passage(Line("v1", "If you said B, you're in good company. That's resonance, and it's what the physics books said. So let's check it. We only need two numbers.", 0.7)),
    # ---------------------------------------------------------------- number one
    *passage(
        Line("n1", "Number one. How long does the bridge take for one twist? In the famous video, about three seconds.", 3.2),
        Line("n2", "But that video is too fast. The film was shot at one speed, and copied at another. A professor stood there with a stopwatch, and he measured five.", 0.5),
        Line("n3", "This is what it really looked like.", 5.6),
    ),
    # ---------------------------------------------------------------- number two
    *passage(
        Line("w1", "Number two. How often did the wind push? Behind a deck like this, the air rolls up into whirls, one above, one below, and each of them gives a little push.", 1.0),
        Line("w2", "That's one push a second. For a bridge that needs one every five.", 0.9),
        Line("s1", "Try it on a swing. Push it once each time, and it goes higher and higher.", 2.0),
        Line("s2", "Push it five times as often, and it only rattles.", 2.4),
        Line("s3", "So it wasn't B.", 0.9),
    ),
    # ---------------------------------------------------------------- the experiment
    *passage(
        Line("e1", "Then what was it? This is the same bridge in a wind tunnel, in the computer. The wind is perfectly steady. No gusts, and no rhythm.", 0.5),
        Line("e2", "We tilt it a little, and let go.", 14.0),
        Line("e3", "Nobody's pushing. When the deck tilts, the air rolls along it, and pushes it further the way it's already going. The more it twists, the harder it gets twisted.", 0.7),
    ),
    *passage(
        Line("e4", "You can do that at home. Hold a strip of paper in front of your fan. The fan never changes, and the paper flutters anyway.", 1.2),
        Line("e5", "The wind didn't bring the rhythm. The bridge did.", 1.2),
    ),
    *passage(
        Line("f1", "And now the same wind, but with open sides, and slots in the road.", 5.0),
        Line("f2", "That's how they built the next one. It's still standing.", 0.6),
        Line("f3", "The professor had already found a cure, holes in the sides. That was on the second of November. Five days later, the bridge was gone.", 1.2, "The professor had already found a cure: holes in the sides. That was on the 2nd of November. Five days later, the bridge was gone."),
    ),
    *passage(
        Line("x1", "The wrong answer survived because it sounds right, and because there's a famous video to go with it.", 0.4),
        Line("x2", "So when everybody gives you the same explanation, ask for the one number that has to fit.", 1.4),
        Line("y1", "And now look it up. What does your physics book say about this bridge? Tell me in the comments.", 0.8),
    ),
]
