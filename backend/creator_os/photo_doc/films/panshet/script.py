"""The Panshet dam above Pune, 11 and 12 July 1961: the viewer stands on a dam that sinks a centimetre a minute, and has to choose. Fight for it, or wake the city.

It opens the way the owner asked for on 31 December 2026: what the accident was, what it did, then the choice, then the real pages and the experiment. That the dam breaks is no
secret any more. What stays open is whether the fight was worth anything (the handbook says "to no avail"), and who was never told.

Both choices are tested. The first one with a dam made of grains, the second one with the record: when did the radio station in the city hear of it? The film's turn is that
the hopeless fight was worth more than anybody thought, and that nobody told the city what it had won.

Checked on 30 December 2026. The engineering comes from Robert B. Jansen, Dams and Public Safety (US Department of the Interior, 1980, pages 95, 150, 168 and 169), which sums up
the official investigation:
- the monsoon came early, on 18 June 1961; 1,778 mm of rain until 12 July; the lake rose about 9 metres a day at first, later 24 metres in 12 days;
- not finished: the gates' hoists, the bridge to the gate tower ("only partly completed and therefore unusable"), the floor of the outlet tunnel;
- the gates hung on temporary chains, set to an opening of 0.6 metres, "a tragic error": half open they shook violently, the pulsating water broke up the stone arch of the
  tunnel, and the earth above it came down. Neither the spillway nor the foundation was to blame;
- cracks in the first days of July, two more on 6 July, about 30 metres apart, almost exactly above the sides of the tunnel's trench;
- 1.4 metres of sinking in one period of two and a half hours; at 5 in the morning of 11 July the top was about 0.6 metres above the lake; bags of earth were thrown in; the
  water went over at about 6:30 on 12 July. That is 25 and a half hours;
- the old Khadakwasla dam below: 2.7 metres of water over its top, almost 4 hours, broken at about 2 in the afternoon. About 5,000 homes damaged or gone. Lives lost: "Unknown".
The radio: written answer to question 3476, Lok Sabha, 19 June 1962. The soldiers, and what a break at night would have meant: Mr Goray, member for Poona, Lok Sabha, 28 August 1961.
The policeman: Gazette of India, 16 January 1965, page 20, Police Medal for gallantry. The villagers with sandbags: A. Gokhale in DNA, 2019, after a study of the Gokhale Institute.

What the film does not say. Who decided to finish the dam a year early: parliament spoke of allegations, and the film names nobody. How many people died: the numbers that go
around have no source that could be opened. That nobody in the city knew anything: some people had heard of it that morning. What is on record is the radio station."""

from ...narration import Line, passage

SUMMARY = """On 12 July 1961 the Panshet dam above Pune broke. The flood wrecked about 5,000 homes, and the record has no number for the dead, only the word “unknown”. The morning before, the dam was sinking by almost a centimetre a minute, and there were sixty centimetres left. You are standing on it. Do you fight for the dam, or do you wake the city?

We built the dam again, out of 20,000 grains, and tried it. And we looked up when the city's radio station heard about the danger."""
DRAWN = "The broken dam, the flooded street, the dam at night, the gate tower and the radio are computer reconstructions, and the film says so each time. We found no free photograph of the dam or the flood of 1961. The street is no real street: it stands for the 5,000 homes. The dam of sand (about 20,000 grains) and the gates are simulations: what happens is worked out, not drawn; simplified, not to scale. The photographs show the same places today, with their dates, and Pune about a hundred years ago. The documents are real. The narration is a synthetic voice. Rain, thunder, wind, water and the clock are recordings from freesound.org (CC0)."
CHAPTERS = {"o1": "The dam breaks", "e1": "A dam of 20,000 grains", "h1": "Three gates", "w1": "A tragic error", "m1": "One hour left", "b1": "The bags", "r1": "The radio", "s1": "The old wall", "l1": "A or B?"}
NARRATOR = "teller"
DIRECTION = {"o1": "serious", "o3": "quietly", "c1": "intrigued", "v1": "calm", "e1": "warmly", "g1": "quietly", "h1": "intrigued", "h3": "firmly", "h5": "friendly", "w1": "serious", "u1": "calm", "k1": "serious", "m1": "serious", "n1": "warmly",
             "b1": "intrigued", "d1": "serious", "d2": "calm", "r1": "serious", "r3": "quietly", "s1": "calm", "t1": "sad", "p1": "warmly", "l1": "thoughtfully", "l2": "firmly", "y1": "friendly"}
ACTS = ("m1", "r1")
LEAD = 0.08
VOTE = 3.5
OPENING = {"event": "o1", "impact": "o2", "task": "c1", "payoff": "e2"}
LINES = [
    *passage(
        Line("o1", "On the twelfth of July, 1961, the dam above Pune broke.", 0.2, "On the 12th of July, 1961, the dam above Pune broke."),
        Line("o2", "The flood wrecked about five thousand homes. And the dead? The record has one word. Unknown.", 0.4, "The flood wrecked about 5,000 homes. And the dead? The record has one word: unknown."),
        Line("o3", "The day before, you're standing on that dam, and it's sinking.", 0.2, "The day before, you’re standing on that dam, and it’s sinking."),
        Line("c1", "There are sixty centimetres left. A, you fight for the dam. Or B, you go and wake the city.", VOTE, "There are 60 centimetres left. A: you fight for the dam. Or B: you go and wake the city."),
    ),
    # ---------------------------------------------------------------- what the record says about A
    *passage(
        Line("v1", "Keep your answer. The handbook of dam failures has one too. Bags of earth were thrown in, it says, but to no avail.", 0.5),
    ),
    # ---------------------------------------------------------------- the experiment
    *passage(
        Line("e1", "Is that true? Let's look inside. We built this dam again, out of twenty thousand grains, with the tunnel that runs under it.", 0.3, "Is that true? Let’s look inside. We built this dam again, out of 20,000 grains, with the tunnel that runs under it."),
        Line("e2", "Now a stone falls out of the tunnel's roof.", 7.0),
        Line("g1", "It's an hourglass. The sand runs out below, the top goes down, and behind it, the lake is waiting.", 0.8),
    ),
    # ---------------------------------------------------------------- the clue
    *passage(
        Line("h1", "So who breaks the roof of a new tunnel? At its mouth hung the steel gates. On chains, because the parts to move them hadn't come yet.", 0.4),
        Line("h2", "Closed, half open, or wide open. Which one destroys the dam?", 3.2),
        Line("h3", "The half-open one.", 3.4),
        Line("h4", "Closed, the water stands still. Wide open, it just runs. Half open, the gate shakes, and the water hammers on the roof, until the stones let go.", 0.7),
        Line("h5", "You know that from an old tap. Half open, it howls. Open it all the way, and it's quiet.", 0.8),
    ),
    # ---------------------------------------------------------------- not finished
    *passage(
        Line("w1", "On the real dam, the gates hung at sixty centimetres. The handbook calls that a tragic error.", 0.5, "On the real dam, the gates hung at 60 centimetres. The handbook calls that a tragic error."),
        Line("u1", "And the bridge to them was only half built. The whole dam was nearly finished, when the monsoon came early.", 0.5),
        Line("u2", "In three and a half weeks, one metre seventy-eight of rain. That's as deep as a tall man stands.", 0.7, "In three and a half weeks, 1.78 metres of rain. That’s as deep as a tall man stands."),
        Line("k1", "On the sixth of July, two cracks ran across the dam. Thirty metres apart, almost exactly above the two sides of the tunnel.", 1.0, "On the 6th of July, two cracks ran across the dam. 30 metres apart, almost exactly above the two sides of the tunnel."),
    ),
    # ---------------------------------------------------------------- one hour
    *passage(
        Line("m1", "Then it went fast. A metre forty, in two and a half hours. At five in the morning, on the eleventh of July, sixty centimetres were left.", 0.4, "Then it went fast. 1.40 metres, in two and a half hours. At five in the morning, on the 11th of July, 60 centimetres were left."),
        Line("m2", "At that speed, the dam had one hour.", 1.0),
        Line("n1", "It held for twenty-five. Because people chose A.", 0.5, "It held for 25. Because people chose A."),
        Line("n2", "Villagers, and then soldiers, filled that hole with bags of earth. All day, and all night.", 0.9),
    ),
    # ---------------------------------------------------------------- does it help?
    *passage(
        Line("b1", "Does that help at all? We tried it. The same dam, twice. Nobody touches the first one. Into the second one, we throw bags.", 9.0),
        Line("b2", "It can't stop the sinking. But look how much later it goes over.", 1.6),
        Line("d1", "At half past six the next morning, the water went over the top.", 2.4),
        Line("d2", "But it was morning. The city's member of parliament thanked the soldiers for that. Had it come at night, he said, nobody knows how many would have died.", 0.7),
        Line("d3", "So A was right. Wasn't it?", 1.2),
    ),
    # ---------------------------------------------------------------- the radio
    *passage(
        Line("r1", "Now look at this. The government had to say when the city's radio station heard about the danger.", 0.4),
        Line("r2", "No information, from any source.", 1.0),
        Line("r3", "At ten past ten, somebody rang up. The river was rising.", 0.8, "At 10:10, somebody rang up. The river was rising."),
        Line("r4", "The first warning went out at half past twelve. By then, the dam had been gone for six hours.", 1.2, "The first warning went out at 12:30. By then, the dam had been gone for six hours."),
    ),
    # ---------------------------------------------------------------- the old wall
    *passage(
        Line("s1", "One thing still stood between the water and the city. A second dam, an old one, of stone. The flood went over its top, two metres seventy deep.", 0.5, "One thing still stood between the water and the city. A second dam, an old one, of stone. The flood went over its top, 2.70 metres deep."),
        Line("s2", "It held for almost four hours. At two in the afternoon, it broke.", 1.6),
    ),
    *passage(
        Line("t1", "About five thousand homes. And in the handbook, in the column for the lives lost, there is no number. Only that word, unknown.", 2.4, "About 5,000 homes. And in the handbook, in the column for the lives lost, there is no number. Only that word: unknown."),
        Line("p1", "We do know one of the saved. Somebody screamed for help on Karve Road. Sub-inspector Ramchandra Gharal jumped in, swam a hundred yards against the flood, and came back with her.", 1.4, "We do know one of the saved. Somebody screamed for help on Karve Road. Sub-Inspector Ramchandra Gharal jumped in, swam 100 yards against the flood, and came back with her."),
    ),
    # ---------------------------------------------------------------- both
    *passage(
        Line("l1", "So, A or B? They needed both. They had won a whole day for the city. And the radio never knew.", 1.0),
        Line("l2", "When you're fighting to save something, tell the people who'll pay if you lose. Not when it's over. While you're still fighting.", 1.4),
        Line("y1", "What did you choose? And if your family is from Pune, ask them tonight about the twelfth of July, 1961. Then tell me what they said.", 0.8, "What did you choose? And if your family is from Pune, ask them tonight about the 12th of July, 1961. Then tell me what they said."),
    ),
]
