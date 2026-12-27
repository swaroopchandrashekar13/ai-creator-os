"""Charkhi Dadri, 12 November 1996: the viewer sits in the cockpit, listens to the radio, and is then asked the captain's own question.

The trick is in the sound. While the radio says the viewer's own height, the narrator talks to him about a light on the left; the height of the other
plane comes a little later, when she is silent. That is close to what happened: the two pilots were talking about the other plane while the radio
spoke. Then the captain asks "What level were we given?", and the viewer finds out what he has understood. Nothing before that question may
hint at it, and neither may the title, the description or a comment.

Checked on 27 December 2026. COURT is the Report of the Court of Inquiry (Justice R.C. Lahoti), Government of India, July 1997; times are UTC, five
and a half hours behind India:
- Saudia 763, a Boeing 747, HZ-AIH, took off for Dhahran at 13:03 with 312 people; Kazakhstan Airlines 1907, an Ilyushin 76 from Chimkent, had 37 on
  board, five of them in the cockpit: captain, second pilot, flight engineer, navigator, radio operator (COURT 1.1 to 1.3, 2.1, 2.2, 2.6.1);
- both on route G-452, one in, one out, at 15,000 and 14,000 feet. The court says that the shared route did not contribute (COURT 5.2(o)). It has had
  one direction since 14 August 1997, says the government's comment printed with the report;
- 13:08:59 radio operator: "Kazak-1907, now reached one five zero, four six miles from Delta Papa November, radial two seven zero." The recorder
  says 16,348 feet at that moment (COURT 4.21(c), Annexure I). It never stopped descending: 14,886 feet around 13:09:33, 14,495 around 13:09:44 (4.20);
- Delhi: "Roger, maintain FL 150. Identified traffic 12 O'Clock, reciprocal, Saudia Boeing 747 at ten miles, likely to cross in another five miles.
  Report if in sight." (4.21(c)) The two pilots talked about the traffic while the radio operator was on the radio (4.21(d));
- Delhi: "Traffic (reciprocal) is at eight miles, level 140."; 13:09:41 radio operator: "Now looking 1907." (4.21(e)). Some newspapers print 14 and 13
  miles; the film follows the court;
- 13:09:59, 18 seconds before the collision, the captain: "What level we were given?" Flight engineer: "maintain". Radio operator: "keep the 150th, don't
  descend" (4.21(g), (h)). Autopilot off 11 seconds before, and 4 seconds before, the radio operator once more: "get to 150" (4.21(l));
- everybody in the crew but the radio operator took "eight miles, level 140" for permission to descend (4.22(ii)); cloud kept each from seeing the other in
  time (4.22(vii)); no evasive action (5.1(n)); the cause: "the unauthorised descending by the Kazak aircraft to FL-140 and failure to maintain the assigned FL-150" (5.2(i));
- the controller: 1,000 feet were enough (4.32), the warning was not essential, and he gave it because this crew often didn't understand English well (4.34.1);
  what he did was right (4.34.3), his instructions "clear and proper" (5.2(l)). His radar showed no heights (5.2(n)). Both dots disappeared, and he called both
  planes again and again (2.2.6). The Boeing "kept FL140 precisely" (5.2(g));
- the court asked for one-way routes and for collision warning on board (6.6, 6.8). ICAO's Annex 6, 6.18, has made it a duty for large airliners since 1 January 2003;
- the worst collision in the air: Guinness World Records.
What the film does not claim: that the warning caused the accident, or that every viewer falls for it."""

from ...narration import Line, passage

SUMMARY = """On 12 November 1996, two planes collided in the sky west of Delhi, near Charkhi Dadri. Eighteen seconds before that, one of the captains had asked his crew a question.

In this film, you sit in that cockpit first. You look for the other plane, and you hear the real words from the radio. Then the captain asks you the same question. Can you answer it?"""
DRAWN = "The night outside the cockpit, the radar, the instruments and the small planes are drawn by us, and the film says so when they are there. The cockpit is a real one, of another Ilyushin 76. The words on the radio and in the cockpit are those in the court's report, read by synthetic voices. Two sentences from the cockpit, which the report translates from Russian, are put into smoother English. There is no original sound in this film."
CHAPTERS = {"o1": "You're one of the pilots", "d1": "The captain's question", "r1": "Listen again", "h1": "Charkhi Dadri, 1996", "c1": "You're the controller", "a1": "What the real controller did", "q1": "The last 18 seconds", "w1": "What the court said", "x1": "What to ask instead"}
NARRATOR = "samayra"
DIRECTION = {  # for the narrator: how she starts a line; it holds until the next one
    "o1": "calm, serious", "o2": "friendly", "o3": "a little quieter", "n1": "quietly, curious", "n3": "quietly, calm", "d1": "firmly", "r1": "friendly", "r3": "serious", "r4": "calm", "h1": "calm",
    "c1": "friendly", "c3": "firmly", "a1": "calm", "a3": "serious", "q1": "quietly", "q7": "calm", "w1": "calm", "x1": "thoughtfully", "x2": "warmly", "x3": "firmly", "y1": "friendly",
}
ACTS = ("r1", "c1", "w1")
LEAD = 0.08
VOTE = 6.2  # seconds of clock after the captain's question
WARN = 5.6  # and after the controller's decision
LINES = [
    # ---------------------------------------------------------------- in the cockpit
    *passage(
        Line("o1", "You're one of the pilots in this cockpit, and another plane is flying straight towards you.", 0.25),
        Line("o2", "It's a November evening, you're on your way down to Delhi, and it's already dark. Your job is to find that plane.", 0.3),
        Line("o3", "So keep your eyes on the window, and listen to the radio.", 0.55),
    ),
    # ---------------------------------------------------------------- the radio, and she talks over it
    Line("k1", "Kazakh one nine zero seven. Now reached one five zero. Four six miles from Delta Papa November, radial two seven zero.", 0.4,
         "[Radio] Kazak 1907, now reached one five zero, four six miles from Delta Papa November, radial two seven zero.", by="george", heard="radio"),
    Line("n1", "You're looking for a small light. From far away, it looks like a star. And if it's coming straight at you, that star doesn't move.", 0.5, over=0.6),
    Line("k2", "Roger. Maintain flight level one five zero.", 0.5, "[Radio] Roger, maintain flight level one five zero.", by="nishant", heard="radio"),
    Line("n2", "What about that one on the left? No, it's blinking, and it's moving away from you.", 0.4, over=1.2),
    Line("k3", "Identified traffic, twelve o'clock, reciprocal, Saudia Boeing seven four seven at ten miles, likely to cross in another five miles. Report if in sight.", 0.6,
         "[Radio] Identified traffic, 12 o'clock, reciprocal, Saudia Boeing 747 at ten miles, likely to cross in another five miles. Report if in sight.", by="nishant", heard="radio"),
    Line("n3", "That's the plane you're looking for, and twelve o'clock means straight ahead. Ten miles sounds far, but you're both so fast that it's only about a minute.", 0.9,
         "That's the plane you're looking for, and 12 o'clock means straight ahead. Ten miles sounds far, but you're both so fast that it's only about a minute."),
    Line("k4", "Traffic is at eight miles, level one four zero.", 0.8, "[Radio] Traffic is at eight miles, level one four zero.", by="nishant", heard="radio"),
    Line("k5", "Now looking, one nine zero seven.", 0.6, "[Radio] Now looking, 1907.", by="george", heard="radio"),
    Line("n4", "And now you're in a cloud, and you can't see anything at all.", 4.4),
    # ---------------------------------------------------------------- the captain's question
    Line("p1", "What level were we given?", 0.7, "[Captain] What level were we given?", by="david", heard="cockpit"),
    Line("d1", "That's the captain, and he's asking you. What level were you given? Say it out loud.", VOTE),
    # ---------------------------------------------------------------- listen again
    *passage(
        Line("r1", "If you said one four zero, that was the other plane.", 0.5, "If you said one four zero: that was the other plane."),
        Line("r2", "Your level was one five zero. The radio said it twice, and both times, I was talking to you. I did that on purpose. So listen to it again, without me.", 0.5),
    ),
    Line("j1", "Now reached one five zero.", 0.5, "[Radio] ...now reached one five zero...", by="george", heard="radio", again="k1"),
    Line("j2", "Roger. Maintain flight level one five zero.", 0.7, "[Radio] Roger, maintain flight level one five zero.", by="nishant", heard="radio", again="k2"),
    *passage(
        Line("r3", "Those are the real words from the twelfth of November, nineteen ninety-six. And in the real cockpit, the two pilots were talking about the other plane, too, while the radio was speaking.", 0.45,
             "Those are the real words from 12 November 1996. And in the real cockpit, the two pilots were talking about the other plane, too, while the radio was speaking."),
        Line("r4", "Five people were sitting there, and the court of inquiry says that only one of them understood the radio correctly. So if you said one five zero, you did better than most of them.", 0.8),
    ),
    # ---------------------------------------------------------------- two planes on one route
    *passage(
        Line("h1", "It happened west of Delhi, near Charkhi Dadri. The plane that you were in came from Kazakhstan. It was on its way down to Delhi, with thirty-seven people on board.", 0.4,
             "It happened west of Delhi, near Charkhi Dadri. The plane that you were in came from Kazakhstan. It was on its way down to Delhi, with 37 people on board."),
        Line("h2", "The other one was a Boeing 747 on its way to Saudi Arabia. It had taken off from Delhi only a few minutes before, with three hundred and twelve people.", 0.5,
             "The other one was a Boeing 747 on its way to Saudi Arabia. It had taken off from Delhi only a few minutes before, with 312 people."),
        Line("h3", "Both of them were on the same route, one coming in and one going out. That was normal, because there had to be a thousand feet of height between them. That's about three hundred metres.", 0.4,
             "Both of them were on the same route, one coming in and one going out. That was normal, because there had to be 1,000 feet of height between them. That's about 300 metres."),
        Line("h4", "And that's what the numbers are for. One five zero is fifteen thousand feet. One four zero is fourteen thousand.", 0.8,
             "And that's what the numbers are for. One five zero is 15,000 feet. One four zero is 14,000."),
    ),
    # ---------------------------------------------------------------- the controller
    *passage(
        Line("c1", "Now change seats. You're the controller in Delhi, and you see two dots on your radar. But this radar only shows you where they are. It can't show you how high they are.", 0.4),
        Line("c2", "You only know what the pilots tell you. One of them says that he's at one five zero, and the other one has promised to stay at one four zero.", 0.5),
        Line("c3", "By the rules, that's enough, and you don't have to say anything more. Do you still warn them about each other?", WARN),
    ),
    *passage(
        Line("a1", "The real controller did. The court says that he didn't have to, and that he did it because English was difficult for this crew.", 0.4),
        Line("a2", "And every word he said was right. Traffic is at eight miles, level one four zero. He meant, that's where the other plane is.", 0.5,
             "And every word he said was right. “Traffic is at eight miles, level one four zero.” He meant: that's where the other plane is."),
        Line("a3", "But the court believes that the pilots understood something else. They thought that they were allowed to go down to one four zero.", 0.9),
    ),
    # ---------------------------------------------------------------- the last seconds
    *passage(
        Line("q1", "So they went on down, past their own level. The altimeter showed it the whole time. It was in front of you, too.", 0.7),
        Line("q2", "Then the captain asked his question. It was eighteen seconds before the end.", 0.5, "Then the captain asked his question. It was 18 seconds before the end."),
    ),
    Line("p2", "What level were we given?", 0.5, "[Captain] What level were we given?", by="david", heard="cockpit", again="p1"),
    Line("q3", "And the radio operator gave him the right answer.", 0.45),
    Line("p3", "Keep the one-fifty. Don't descend.", 0.6, "[Radio operator] Keep the 150. Don't descend.", by="george", heard="cockpit"),
    Line("q4", "But by then, they were already too low.", 3.6),
    *passage(
        Line("q5", "In Delhi, both dots disappeared from the screen. The controller called the two planes again and again.", 1.0),
        Line("q6", "There were three hundred and forty-nine people on board, and nobody survived.", 3.0, "There were 349 people on board, and nobody survived."),
        Line("q7", "No collision in the air has ever killed more people. And neither crew saw the other plane in time, because both of them were in a cloud.", 0.8),
    ),
    # ---------------------------------------------------------------- what the court said
    *passage(
        Line("w1", "The court's answer was clear. The plane from Kazakhstan had left its level, and that was the cause. The controller had done his job properly, and the Boeing was exactly at the height it had been given.", 0.5),
        Line("w2", "After that, the route was split, with one for each direction. And the court asked for a device on board that warns the pilots all by itself. Today, every big airliner has to carry one.", 0.8),
    ),
    # ---------------------------------------------------------------- the lesson
    *passage(
        Line("x1", "The captain's question was exactly the right one. It only came too late.", 0.5),
        Line("x2", "And think about what happened to you. You were listening, and you probably thought that you'd understood everything. You only found out when somebody asked you.", 0.5),
        Line("x3", "So when something really matters, don't ask people if they've understood you. They'll say yes, and they'll mean it. Ask them to say it back to you.", 1.6),
    ),
    *passage(Line("y1", "Did you say the right level? Be honest, and tell me in the comments. And if you'd like another test, the next film is right here.", 0.6)),
]
