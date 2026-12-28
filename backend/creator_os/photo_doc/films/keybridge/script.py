"""The Francis Scott Key Bridge in Baltimore, 26 March 2024: the viewer is the police officer at its north end.

From the order on the radio to the blow, the film lasts exactly as long as the real night: 76 seconds, 28 of them until both ends are closed. The narrator
offers two choices, drive out to the road crew or wait for the next police car. There was a third. The inspector out there had given the officer his
number, and it stands on the phone in the car in every picture of those 76 seconds. The film says so once, early on, and then no more: neither the
title nor the thumbnail nor a comment may mention a phone.

Checked on 27 and 28 December 2026. Pages are those of the accident report, NTSB MIR-25-40 (it blames no person):
- 0125:00 blackout, 0125:08 the engine stops, 0125:58 light again, 0125:59 a pilot phones his office, 0126:44 the office calls the bridge police, 0127:04
  the second blackout, 0127:53 the officers are told to stop the traffic (114 s after the first call), 0128:21 both directions blocked, 0129:09 the ship
  hits Pier 17, 0129:22 the pier gives way (pp. 35-49);
- on the bridge: seven highway workers, on a break in their vehicles on spans 18 and 20, and an inspector on foot on span 22, who ran north and was not
  hurt. Six died, one survived with serious injuries (pp. 47-49);
- the inspector had exchanged telephone numbers with the police at both ends before the work began. Nobody called him. The officer in the north planned to
  drive to the crew when another officer had come to relieve him (pp. 42, 47). Told together with the police they would have had 1 minute 16 seconds before
  the contact and "may have had sufficient time to drive to a portion of the bridge that did not collapse" (pp. 177-179);
- contributing to the loss of life: "the lack of effective and immediate communications to notify the highway workers to evacuate the bridge" (NTSB, page
  of the investigation DCA24MM031). The quick actions of pilots, dispatcher and police "prevented a greater loss of life" (finding 15);
- the radio: MDTA police, 26 March 2024, as printed by NPR on 29 March 2024 and by NBC News. The duty officer gives the order and asks about the crew.
  Two short parts are left out, and no word is changed;
- the wire: the sleeve of its label kept a signal wire from going all the way into Terminal Block 381; when the contact failed, breaker HR1 opened. There are
  thousands of such terminal blocks on board (pp. 126-140, footnote 115);
- the pier: in 1980 the Blue Nagoya, 390 feet long, hit the same bridge, minor damage; the Dali was ten times its size. The risk was almost 30 times
  the AASHTO threshold, and nobody had worked it out (NTSB, 20 March and 18 November 2025). The bridge's owner, the MDTA, says that the ship alone was
  to blame, and the film shows that.
What the film does not claim: that a call would have saved them. It says what the report says, "may have had". The place of the car on the shore is ours."""

from ...narration import Line, passage

SUMMARY = """On 26 March 2024, at half past one in the morning, a container ship without power drifts towards the Francis Scott Key Bridge in Baltimore. Eight men are up there, repairing the road.

You're the police officer at the north end of that bridge. You hear the real words from the radio, and you get exactly the time that the real officer had: 76 seconds. What would you do?"""
DRAWN = "The model that falls has the spans of the real bridge and fewer bars; how it falls is worked out from the weights, not drawn by hand. The bridge at night, the ship, the police car and the wire are computer reconstructions, simplified, and the film says so whenever they are there. The real police car stood on the approach itself; ours stands on the shore, so that you can see the bridge. The words on the radio are real, read by synthetic voices. There is no original sound in this film. The photographs are real."
CHAPTERS = {"o1": "You're the officer", "s1": "The ship goes dark", "w1": "114 seconds", "k1": "76 seconds", "z1": "The blow", "t1": "Your third choice", "b1": "Why the ship went dark", "c1": "The experiment", "x1": "What else do you have?"}
NARRATOR = "david"
DIRECTION = {  # for the narrator: how he starts a line; it holds until the next one
    "o1": "serious", "o3": "intrigued", "h1": "calm", "h3": "friendly, in passing", "s1": "calm", "s2": "serious", "w1": "firmly", "w5": "quietly", "n1": "firmly", "n2": "calm", "n3": "firmly", "n4": "quietly", "n5": "quietly",
    "z1": "quietly", "t1": "calm", "t3": "quietly", "t4": "calm", "a1": "quietly", "b1": "intrigued", "c1": "intrigued", "c3": "serious", "c4": "calm", "x1": "thoughtfully", "x3": "warmly", "y1": "friendly",
}
ACTS = ("t1",)
LEAD = 0.08
CLOSED, HIT = 28.0, 76.0  # seconds after the order: both ends closed, and the blow. tests/test_photo_doc.py measures both in the finished cut
VOTE = 5.6
LINES = [
    # ---------------------------------------------------------------- what this is
    *passage(
        Line("o1", "In four minutes, this bridge is going to fall. And you're the police officer who has to get everybody off it.", 0.4),
        Line("o2", "All of this really happened. You'll hear the real words from the radio, and you'll get the time that the real officer had.", 0.4),
        Line("o3", "And later, we'll let a model of it fall, to find out why.", 0.8),
    ),
    # ---------------------------------------------------------------- what you have
    *passage(
        Line("h1", "It's half past one at night, in Baltimore, and your car is parked at the north end of the bridge.", 0.35),
        Line("h2", "Eight men are up there tonight. Seven of them are repairing the road, and the eighth is an inspector.", 0.35),
        Line("h3", "Before they started, he gave you his phone number, and you gave him yours. Then he walked out onto the bridge.", 0.4),
        Line("h4", "Now the workers are having a break. They're sitting in their cars, high above the water.", 0.8),
    ),
    # ---------------------------------------------------------------- the ship
    *passage(
        Line("s1", "And this is the Dali. She's three hundred metres long, and in a few minutes, she'll pass under your bridge.", 0.4, "And this is the Dali. She's 300 metres long, and in a few minutes, she'll pass under your bridge.",
             names=(("dali", "dolly"),)),
        Line("s2", "At one twenty-five, all her lights go out. And without power, the engine stops, too.", 1.3, "At 1:25, all her lights go out. And without power, the engine stops, too."),
        Line("s3", "The crew gets the lights back after fifty-eight seconds. But the engine doesn't start again, and then the ship goes dark for the second time.", 0.4,
             "The crew gets the lights back after 58 seconds. But the engine doesn't start again, and then the ship goes dark for the second time."),
        Line("s4", "She weighs more than a hundred thousand tonnes, and she's drifting towards a pillar of the bridge.", 0.8, "She weighs more than 100,000 tonnes, and she's drifting towards a pillar of the bridge."),
    ),
    # ---------------------------------------------------------------- how the warning gets to you
    *passage(
        Line("w1", "One of the pilots phones his office. They have to close the bridge.", 0.3),
        Line("w2", "The office phones the bridge police.", 0.3),
        Line("w3", "And the police call you, on the radio.", 0.4),
        Line("w4", "The investigators say that everybody was quick. But by the time you hear it, a hundred and fourteen seconds are gone.", 0.5, "The investigators say that everybody was quick. But by the time you hear it, 114 seconds are gone."),
        Line("w5", "From now on, this is real time. You have seventy-six seconds.", 0.7, "From now on, this is real time. You have 76 seconds."),
    ),
    # ---------------------------------------------------------------- 76 seconds
    Line("k1", "I need one of you guys on the south side, one of you guys on the north side, hold all traffic on the Key Bridge. There's a ship approaching that just lost their steering. So until they get that under control, we've got to stop all traffic.", 0.6,
         "[Radio] I need one of you guys on the south side, one of you guys on the north side, hold all traffic on the Key Bridge. There's a ship approaching that just lost their steering. So until they get that under control, we've got to stop all traffic.", by="eric", heard="radio"),
    *passage(Line("n1", "That's you. You drive your car across the road, and from now on, nobody gets past you.", 4.4)),
    Line("k2", "I'm holding traffic now.", 5.0, "[Radio] I'm holding traffic now.", by="roger", heard="radio"),
    *passage(Line("n2", "Twenty-eight seconds, and both ends are closed.", 0.5, "28 seconds, and both ends are closed.")),
    Line("k3", "Is there a crew working on the bridge right now? You might want to notify whoever the foreman is, see if we can get them off the bridge temporarily.", 0.5,
         "[Radio] Is there a crew working on the bridge right now? You might want to notify whoever the foreman is, see if we can get them off the bridge temporarily.", by="eric", heard="radio"),
    *passage(Line("n3", "The next police car isn't here yet. If you drive out to the crew, nobody is holding the traffic. So what do you do? Go, or wait?", VOTE)),
    Line("k4", "Ten four. Once the other unit gets here, I'll ride up on the bridge.", 0.5, "[Radio] 10-4. Once the other unit gets here, I'll ride up on the bridge.", by="chris", heard="radio"),
    *passage(Line("n4", "That was the real officer. He wanted to go, but he waited.", 4.0)),
    *passage(Line("n5", "Nobody has told the men on the bridge.", 14.7)),
    # ---------------------------------------------------------------- afterwards
    *passage(
        Line("z1", "Thirteen seconds after the blow, the pillar gave way, and most of the bridge fell with it.", 0.9, "13 seconds after the blow, the pillar gave way, and most of the bridge fell with it."),
        Line("z2", "The inspector had run, and he reached a part that stayed up. One of the workers was pulled out of the water, badly hurt.", 0.7),
        Line("z3", "Six of them died.", 2.4),
    ),
    # ---------------------------------------------------------------- the third choice
    *passage(
        Line("t1", "So did you go, or did you wait? I can understand both. But I only gave you two choices, and you had three.", 0.6),
        Line("t2", "Look at your dashboard.", 2.2),
        Line("t3", "The inspector's number. It was there the whole time.", 1.6),
        Line("t4", "I didn't make that up. The report says that he and the officers had exchanged their numbers that night, before the work began. And nobody called him.", 0.6),
        Line("t5", "The report doesn't blame the officer for that. There was no plan for warning the crew, and he had less than a minute.", 0.5),
        Line("t6", "But if they'd been warned at the same moment as the police, it says, they may have had enough time to drive to a part of the bridge that didn't fall.", 0.5),
        Line("t7", "And it says something else, too. Closing the bridge that quickly saved lives.", 1.0),
    ),
    *passage(Line("a1", "These are the men who died that night.", 10.0)),
    # ---------------------------------------------------------------- the wire
    *passage(
        Line("b1", "But why did the ship go dark at all? The investigators went through all of its wiring, and this is what they found.", 0.4),
        Line("b2", "It's one loose wire. There's a small label on it, with its number. And because that label sat too far down, the wire never went all the way in.", 0.5),
        Line("b3", "When the contact failed, a breaker opened, and the power was gone. There are thousands of connections like this on board.", 0.8),
    ),
    # ---------------------------------------------------------------- the experiment
    *passage(
        Line("c1", "And why did the whole bridge come down? Let's try it with a model.", 0.5),
        Line("c2", "In nineteen eighty, a ship hit the real bridge, and there was hardly any damage.", 1.6, "In 1980, a ship hit the real bridge, and there was hardly any damage."),
        Line("c3", "The Dali was ten times as big. And ten times the weight means ten times the energy, all of it against one pillar.", 6.6, names=(("dali", "dolly"),)),
    ),
    *passage(
        Line("c4", "The long part of this bridge was one single piece of steel on four pillars. Take one away, and the others can't carry it.", 0.6),
        Line("c5", "Nobody had worked out what a ship like that could do. The risk was almost thirty times higher than it should have been.", 1.0, "Nobody had worked out what a ship like that could do. The risk was almost 30 times higher than it should have been."),
    ),
    # ---------------------------------------------------------------- the lesson
    *passage(
        Line("x1", "When everything has to go fast, we choose between the things that somebody puts in front of us. I said, go or wait. And you probably picked one of them.", 0.5,
             "When everything has to go fast, we choose between the things that somebody puts in front of us. I said: go or wait. And you probably picked one of them."),
        Line("x2", "So the next time it sounds as if there are only two ways, take one more second, and ask yourself a third question.", 0.5),
        Line("x3", "What else do I have?", 2.0),
    ),
    *passage(Line("y1", "Did you think of the phone? Be honest, and tell me in the comments. And if you'd like another test, the next film is right here.", 0.6)),
]
