"""Six Tricks: five tests that the viewer fails the way trained people once failed, and a sixth that runs through the whole film.

The other films ask the viewer to judge a case. This one does to the viewer what the case did to the people in it, and only then says
where the trick comes from. So every test has to be fair: nothing may be hidden, only unnoticed. The altimeter falls in plain sight, the
radio says both numbers, the small needle stands at its end, and the colour around the picture changes from the first second to the last.

Checked on 26 December 2026.
1. NTSB report AAR-73-14 (Eastern 401): findings 3, 10, 11, 13, 16 and 17; the alarm at 2340:38 and the ground at 2342:12, pages 4 and 5. 99 people
   were killed and two died later, so 101. What the nose wheel was doing is not in the report, so the film does not say that it was down.
2. The radio calls as India's authorities released them on 13 November 1996 (UPI), and the root cause as Aviation Safety Network quotes it from
   the inquiry. The names are left out. The film shortens the pause between the two calls.
3. Report of the President's Commission on Three Mile Island (1979): "The PORV indicator light in the control room showed only that the signal
   had been sent to close the PORV"; open for over two hours. "About one-half of the core melted": NRC fact sheet, kept in UNT's web archive (the
   page of today only says "partially"); the US Department of Energy found at least 45%.
4. AAIB report 4/90 (Kegworth): the vibration indicator of engine 1 stood at maximum for about three minutes and neither pilot noticed; the shuddering
   stopped as soon as engine 2 was throttled back. Why it stopped is more complicated than a sentence, so the film says "for another reason".
5. BEA, final report on AF 447 (July 2012): 54 seconds without a break, silent below 60 knots, back whenever the numbers became valid again.
6. Changes that are slow enough are not seen: Simons, Franconeri and Reimer, Perception 29 (2000)."""

from ...narration import Line, passage

SUMMARY = """This video will trick you six times. Five times you find out right afterwards. The sixth, you have to find yourself.

None of the tricks are ours. Each of them comes out of an official accident report, and each of them worked on people who were very good at their jobs: a light that would not turn green, a number on the radio, a lamp that went out, an engine that stopped shaking, and an alarm that went quiet.

Keep count, and be honest in the comments: how many got you?"""
DRAWN = "The instrument panels are computer animation made by us, simplified, with the readings and the timing changed so that each test fits into a few seconds. The report pages, the drawing of the flight path and the photographs are real; lines and yellow marks are drawn on top by us. The radio calls are spoken by a synthetic voice, in the words of the published transcript."
CHAPTERS = {
    "o1": "Six tricks",
    "a0": "1: Watch",
    "b0": "2: Listen",
    "c0": "3: Trust",
    "d0": "4: Fix it",
    "e0": "5: The alarm",
    "f1": "6: The one you missed",
}  # line: chapter that starts there
NARRATOR = "david"  # chosen by the owner, 26 December 2026
DIRECTION = {  # for the narrator: how he starts a line; it holds until the next one
    "o1": "playfully", "o3": "serious", "o4": "playfully",
    "a0": "calm", "a1": "playfully, like a game with a friend", "a4": "amused", "a5": "quietly, tense", "a6": "pleased", "a7": "flat, quiet", "a8": "calm", "a9": "quietly", "a11": "serious, calm", "a13": "quietly", "a14": "warmly",
    "b0": "calm", "b2": "fast, urgent", "b3": "calm", "b4": "serious, calm", "b5": "quietly", "b7": "curious", "b8": "warmly",
    "c0": "calm", "c1": "lightly", "c3": "warmly", "c4": "intrigued", "c5": "serious, calm", "c7": "warmly",
    "d0": "calm", "d1": "tense", "d3": "calm", "d4": "flat, quiet", "d5": "intrigued", "d6": "serious, calm", "d7": "quietly", "d8": "warmly",
    "e0": "calm", "e1": "tense", "e3": "curious", "e4": "warmly", "e5": "quietly", "e6": "serious, calm", "e9": "quietly", "e10": "warmly",
    "f1": "playfully", "f2": "curious", "f3": "quietly", "f6": "amused", "f7": "serious, calm", "f8": "warmly", "f9": "warmly", "f10": "playfully",
}
ACTS = ("c0", "e0")  # where he takes a new breath: three acts of about the same length
LEAD = 0.10  # the voice starts at once
RADIO = 13.2  # seconds that the two calls from the ground need, after b1

LINES = [
    *passage(
        Line("o1", "This video is going to trick you six times.", 0.25, "This video is going to trick you 6 times."),
        Line("o2", "Five times, I'll tell you right afterwards. The sixth, you'll have to find yourself.", 0.6, "5 times, I'll tell you right afterwards. The 6th, you'll have to find yourself."),
    ),
    *passage(Line("o3", "And none of these tricks are mine. They all come out of real accident reports, and each of them worked on people who were very good at their jobs.", 0.5)),
    *passage(Line("o4", "So keep count. Let's see how many get you.", 1.1)),
    # ---------------------------------------------------------------- 1: watch
    *passage(Line("a0", "Number one.", 0.75, "Number 1.")),
    *passage(
        Line("a1", "Watch this light.", 0.15),
        Line("a2", "The moment it turns green, say \"green\".", 0.35, "The moment it turns green, say “green”."),
        Line("a3", "Ready?", 1.75),
    ),
    *passage(Line("a4", "No, that wasn't it. Keep watching.", 2.0)),
    *passage(Line("a5", "Almost.", 1.75)),
    *passage(Line("a6", "Good! That was quick.", 0.95)),
    *passage(Line("a7", "And you've just crashed.", 0.75)),
    *passage(Line("a8", "You were two thousand feet up when I started talking. And you've been going down the whole time.", 0.6, "You were 2,000 feet up when I started talking. And you've been going down the whole time.")),
    *passage(
        Line("a9", "And that sound?", 1.35),
        Line("a10", "That was the alarm.", 2.2),
    ),
    *passage(
        Line("a11", "On the twenty-ninth of December, nineteen seventy-two, this is how a new jumbo jet came down near Miami.", 0.4, "On the 29th of December 1972, this is how a new jumbo jet came down near Miami."),
        Line("a12", "One light didn't turn green. Four people were busy with it. And nobody was watching the altitude.", 0.5, "One light didn't turn green. 4 people were busy with it. And nobody was watching the altitude."),
    ),
    *passage(Line("a13", "A hundred and one people died. And all that was broken were two small light bulbs.", 0.9, "101 people died. And all that was broken were 2 small light bulbs.")),
    *passage(Line("a14", "When something breaks, everybody looks at it. That's the trap. Somebody has to keep flying the plane.", 1.1)),
    # ---------------------------------------------------------------- 2: listen
    *passage(Line("b0", "Number two.", 0.75, "Number 2.")),
    *passage(Line("b1", "This time, just listen. You're flying towards Delhi, it's dark, and the controller is calling you.", RADIO)),
    *passage(Line("b2", "Quick! How high should you be flying? One five zero, or one four zero?", 3.9)),
    *passage(Line("b3", "It's one five zero. One four zero was the other plane. And if that's what you picked, you've just flown into it.", 0.8)),
    *passage(
        Line("b4", "Those were the words on the real tape. It was the twelfth of November, nineteen ninety-six. The crew had already reached one five zero. And then they went down to one four zero.", 0.5, "Those were the words on the real tape. It was the 12th of November 1996. The crew had already reached one five zero. And then they went down to one four zero."),
        Line("b5", "Three hundred and forty-nine people died near Charkhi Dadri. There has never been a worse collision in the air.", 0.7, "349 people died near Charkhi Dadri. There has never been a worse collision in the air."),
    ),
    *passage(Line("b6", "The inquiry said that the crew's English was too weak for what they were told.", 0.5)),
    *passage(Line("b7", "But you understood every word. So why did one four zero feel right? Because it was the last number you heard.", 0.5)),
    *passage(Line("b8", "So before you act on a number, say it back.", 1.1)),
    # ---------------------------------------------------------------- 3: trust
    *passage(Line("c0", "Number three.", 0.75, "Number 3.")),
    *passage(
        Line("c1", "This one is easy. The light is on, because a valve is open. I press close.", 0.75),
        Line("c2", "The light goes off. So, is the valve open, or closed?", 3.7),
    ),
    *passage(Line("c3", "If you said closed, you're in good company. That's what they thought in this control room, too.", 0.5)),
    *passage(Line("c4", "But the light never knew anything about the valve. It only showed that the order had been sent.", 0.8)),
    *passage(
        Line("c5", "And the valve was stuck open. For more than two hours, the cooling water ran out of a nuclear reactor, and half of its core melted.", 0.4),
        Line("c6", "That was Three Mile Island, on the twenty-eighth of March, nineteen seventy-nine. Nobody was killed. But no nuclear plant in America has ever had a worse accident.", 0.7, "That was Three Mile Island, on the 28th of March 1979. Nobody was killed. But no nuclear plant in America has ever had a worse accident."),
    ),
    *passage(Line("c7", "It's like a message on your phone. Sent doesn't mean read. And done only means that somebody pressed done.", 1.1)),
    # ---------------------------------------------------------------- 4: fix it
    *passage(Line("d0", "Number four.", 0.75, "Number 4.")),
    *passage(
        Line("d1", "You're flying again, and one of your two engines is coming apart. The whole plane is shaking, and there's smoke.", 0.35),
        Line("d2", "You know one thing. The air in the cabin comes mostly from the right engine. So which one do you shut down? Left, or right?", 4.0),
    ),
    *passage(Line("d3", "Let's say you took the right one. And look, the shaking stops. The smoke gets thinner. So, were you right?", 1.7)),
    *passage(Line("d4", "No. You've just shut down the good one.", 0.8)),
    *passage(Line("d5", "It was the left engine all along. And it was on the panel the whole time. Down here. The needle of the left engine stood at its maximum for about three minutes. And neither pilot noticed it.", 0.6, "It was the left engine all along. And it was on the panel the whole time. Down here. The needle of the left engine stood at its maximum for about 3 minutes. And neither pilot noticed it.")),
    *passage(
        Line("d6", "That was a nearly new Boeing, over England, on the eighth of January, nineteen eighty-nine. When they closed the right engine, the shaking really did stop, for another reason. And just before the runway, the left engine gave up.", 0.5, "That was a nearly new Boeing, over England, on the 8th of January 1989. When they closed the right engine, the shaking really did stop, for another reason. And just before the runway, the left engine gave up."),
        Line("d7", "Forty-seven people died.", 0.9, "47 people died."),
    ),
    *passage(Line("d8", "\"It stopped\" doesn't mean \"I fixed it\".", 1.1, "“It stopped” doesn't mean “I fixed it”.")),
    # ---------------------------------------------------------------- 5: the alarm
    *passage(Line("e0", "Number five. The last one.", 0.75, "Number 5. The last one.")),
    *passage(
        Line("e1", "An alarm is shouting at you.", 2.4),
        Line("e2", "You push the stick forward, and it goes on shouting. You pull it back, and it stops.", 1.3),
        Line("e3", "So, what do you do?", 3.2),
    ),
    *passage(Line("e4", "You pull, of course. Everybody wants it to stop.", 0.7)),
    *passage(Line("e5", "Now look at your altitude.", 2.6)),
    *passage(
        Line("e6", "That alarm means that the wings don't carry the plane any more. Pushing is the only way out.", 0.4),
        Line("e7", "But you're flying so slowly now that the computer doesn't believe its own sensors. So it goes quiet. And each time you do the right thing, it starts to shout again.", 0.8),
    ),
    *passage(
        Line("e8", "That's what happened on Air France four four seven, on the first of June, two thousand and nine. The alarm shouted for fifty-four seconds. Then it stopped, and the plane kept falling.", 0.5, "That's what happened on Air France 447, on the 1st of June 2009. The alarm shouted for 54 seconds. Then it stopped, and the plane kept falling."),
        Line("e9", "Two hundred and twenty-eight people died.", 0.9, "228 people died."),
    ),
    *passage(Line("e10", "Silence isn't the same as safety.", 1.2)),
    # ---------------------------------------------------------------- 6: the one that ran all the time
    *passage(Line("f1", "That was five. So, how many got you?", 1.1, "That was 5. So, how many got you?")),
    *passage(Line("f2", "And did you find the sixth one?", 1.3, "And did you find the 6th one?")),
    *passage(Line("f3", "It was never hidden. It's been all around you since the first second.", 0.9)),
    *passage(
        Line("f4", "This is the colour this video had when it started.", 1.1),
        Line("f5", "And this is the colour it has now.", 2.4),
    ),
    *passage(Line("f6", "You even knew that there was a sixth trick. But it changed so slowly that there was never a moment to catch it.", 0.7, "You even knew that there was a 6th trick. But it changed so slowly that there was never a moment to catch it.")),
    *passage(
        Line("f7", "And that's how a lot of things break. A crack gets a little longer every year. A leak gets a little worse every day. And everybody compares it with yesterday.", 0.5),
        Line("f8", "So compare it with the first day.", 1.2),
    ),
    *passage(Line("f9", "None of the people in this video were stupid. They were you, for ten seconds.", 1.1, "None of the people in this video were stupid. They were you, for 10 seconds.")),
    *passage(Line("f10", "Now go back to the beginning, and look at the edge. And then tell me, honestly. How many got you?", 1.0)),
]
