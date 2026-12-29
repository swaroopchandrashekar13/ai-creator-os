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
CHAPTERS = {"o1": "What was it?", "e1": "The experiment", "n1": "Number one", "w1": "Number two", "h1": "How it really works", "r1": "A drive in 1940", "t1": "7 November", "f3": "The cure", "x1": "One number"}
NARRATOR = "david"
DIRECTION = {"o1": "serious", "c1": "intrigued", "v1": "warmly", "e1": "intrigued", "g1": "quietly", "v2": "intrigued", "n1": "calm", "w1": "calm", "s1": "friendly", "h1": "calm", "e5": "firmly", "r1": "friendly", "t1": "serious", "f3": "quietly", "f1": "calm", "x1": "thoughtfully", "y1": "friendly"}
ACTS = ("n1", "r1")
LEAD = 0.08
VOTE = 3.5   # it comes ten seconds after the start, where a viewer is lost most easily
OPENING = {"task": "c1", "payoff": "e2"}   # what the viewer has to do first, and where he gets what the start promised. tests/test_photo_doc.py measures both
# The order is that of 30 December 2026. In the films before, most viewers left where a list of questions was followed by background, between 0:14 and 1:30. So nothing here
# explains, introduces or remembers before the experiment has run. The summer of 1940 comes when the viewer already knows what he is looking at.
LINES = [
    *passage(
        Line("o1", "This bridge is tearing itself apart, in less than seventy kilometres an hour of wind. And five days earlier, a professor had found the cure.", 0.3, "This bridge is tearing itself apart, in less than 70 kilometres an hour of wind. And five days earlier, a professor had found the cure."),
        Line("c1", "So what was it? A, the wind was too strong. B, it pushed in just the right rhythm. Or C, neither of them.", VOTE, "So what was it? A: the wind was too strong. B: it pushed in just the right rhythm. Or C: neither of them."),
    ),
    # ---------------------------------------------------------------- the experiment
    *passage(
        Line("v1", "Not A. A month before, it had stood a stronger wind. And B is resonance, the answer in the physics books. So let's take the rhythm away.", 0.3),
        Line("e1", "The same bridge, in a wind tunnel in the computer. The wind is perfectly steady. No gusts, and no rhythm.", 0.3),
        Line("e2", "We tilt it a little, and let go.", 7.5),
        Line("g1", "Nobody's pushing. And it twists more and more.", 3.0),
    ),
    # ---------------------------------------------------------------- number one
    *passage(
        Line("v2", "So where does the rhythm come from? Not from the wind. Two numbers show you that.", 0.4),
        Line("n1", "Number one. How long does the bridge take for one twist? In the famous video, about three seconds.", 3.0),
        Line("n2", "But that video is too fast. The film was shot at one speed, and copied at another. A professor stood there with a stopwatch, and he measured five.", 0.4),
        Line("n3", "This is what it really looked like.", 4.6),
    ),
    # ---------------------------------------------------------------- number two
    *passage(
        Line("w1", "Number two. How often did the wind push? Behind a deck like this, the air rolls up into whirls, one above, one below, and each of them gives a little push.", 0.8),
        Line("w2", "That's one push a second. For a bridge that needs one every five.", 0.7),
        Line("s1", "Try it on a swing. Push it once each time, and it goes higher and higher.", 1.8),
        Line("s2", "Push it five times as often, and it only rattles.", 2.2),
        Line("s3", "So it wasn't B.", 0.7),
    ),
    # ---------------------------------------------------------------- how it works
    *passage(
        Line("h1", "So how can a steady wind do it? When the deck tilts, the air rolls along it, and pushes it further the way it's already going. The more it twists, the harder it gets twisted.", 0.7),
        Line("e4", "You can do that at home. Hold a strip of paper in front of your fan. The fan never changes, and the paper flutters anyway.", 1.0),
        Line("e5", "The wind didn't bring the rhythm. The bridge did.", 1.0),
    ),
    # ---------------------------------------------------------------- 1940
    *passage(
        Line("r1", "People had felt it move all summer. You paid your fifty-five cents, and watched the car in front of you.", 3.4, "People had felt it move all summer. You paid your 55 cents, and watched the car in front of you."),
        Line("r3", "They queued up for this. They called the bridge Galloping Gertie.", 1.0),
    ),
    *passage(
        Line("t1", "But it only went up and down. Then, on the seventh of November, it began to twist.", 1.4, "But it only went up and down. Then, on the 7th of November, it began to twist."),
        Line("t2", "A reporter left his car and crawled back on his hands and knees. An hour later, the bridge fell. His dog was the only one who died.", 1.4),
    ),
    *passage(
        Line("f3", "And the cure? Holes in the sides. The professor finished his tests on the second of November. Five days later, the bridge was gone.", 0.9, "And the cure? Holes in the sides. The professor finished his tests on the 2nd of November. Five days later, the bridge was gone."),
        Line("f1", "The next one got open sides, and slots in the road. Now the same wind again.", 4.8),
        Line("f2", "It's still standing.", 0.7),
    ),
    *passage(
        Line("x1", "The wrong answer survived because it sounds right, and because there's a famous video to go with it.", 0.4),
        Line("x2", "So when everybody gives you the same explanation, ask for the one number that has to fit.", 1.2),
        Line("y1", "And now look it up. What does your physics book say about this bridge? Tell me in the comments.", 0.8),
    ),
]
