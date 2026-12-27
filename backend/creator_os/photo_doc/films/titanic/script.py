"""The Titanic's radio room, 14 April 1912: the viewer does the radio man's job and puts aside the message that had no price on it.

Six telegrams, five with a price. The viewer adds up the prices. The sixth is real: the ice warning of the Mesaba, which reached the ship two
hours before the collision and never left the radio room. Then the viewer gets all six warnings in the order in which they came, with their
positions, and has to say which one was about the place where the ship is now. The numbers stay on the table the whole time. Nobody sees it
without a map, and that is the point: nobody on the bridge had all six.

Checked on 26 and 27 December 2026. BR is the British report of 30 July 1912, Q the questions of the British inquiry, US the American one:
- Caronia, 9 am: "bergs, growlers and field ice in 42° N. from 49° to 51° W., 12th April", acknowledged by the captain (BR);
- Baltic, 1.42 pm: icebergs and large quantities of field ice, 41° 51' N., 49° 52' W.; the captain gave it to the head of the company and got it back
  at 7.15 pm (BR). The film gives no name, because it is not about him;
- Amerika, about 1.45 pm: two large icebergs, 41° 27' N., 50° 8' W., for the Hydrographic Office in Washington, "never handed to any officer" (BR).
  The telegram in the film is the one that arrived there;
- Californian, 7.30 pm: three large bergs, 42° 3' N., 49° 9' W.; taken to the bridge, he doesn't remember to whom he gave it (BR);
- Mesaba, 9.40 pm: "In latitude 42° N. to 41° 25' N., longitude 49° W. to longitude 50° 30' W., saw much heavy pack ice and great number large
  icebergs. Also field ice. Weather good, clear." Never delivered; the operator was very busy and is thought to have "put it aside until he should
  be less busy"; it would "perhaps have affected the navigation of the vessel" (BR);
- the set had been broken the night before, "nearly six hours' work" (US, day 14), and a very large pile of telegrams was waiting (Q 16692-16703);
- Californian, about 11 pm: stopped at 10.21 pm in 42° 5' N., 50° 7' W. (Q 6701-6704), ice to the north and south as far as could be seen (BR);
  "Say, old man, we are stopped and surrounded by ice" - "Shut up, shut up, I am busy; I am working Cape Race" (US, day 8); "you do not take it as an
  insult or anything like that" (Q 8998-8999); at 11.35 he put the telephones down and turned in (US, day 8);
- messages from ship to ship were free, the passengers' were paid for (Q 16640, 16688-16691). It was said at the inquiry that navigation messages had
  to go first. The operator who died could not be asked, and the film gives his name only for what he did afterwards;
- about 9 pm the captain and an officer talked about the ice; about 22 knots; "for a quarter of a century or more" liners had kept their course
  and speed in clear weather (BR). No negligence was found; in a future case it "would without doubt be negligence";
- 11.40 pm, 41° 46' N., 50° 14' W., the position that was sent out. The wreck lies about 13 miles from it, 41° 44' N., 49° 57' W. (US Coast Guard). Both are
  inside the area of the Mesaba's message, and none of the other five has either of them;
- "signals end very abruptly, as power suddenly switched off", 2.17 am ship's time; sank at 2.20; 2,201 on board, 711 saved (BR);
- Jack Phillips was born on 11 April 1887 (biographies; everything else about him in the film is from the reports);
- the ice patrol: since 1913, by treaty since 1914; a daily iceberg limit in the season; no ship that kept to it has hit an iceberg (the patrol).
The five telegrams with a price are ours, and so are the prices."""

from ...narration import Line, passage

SUMMARY = """On Sunday, 14 April 1912, the radio room of the Titanic picked up at least six messages about ice. The one that described the ship's place that night came in two hours before the iceberg. It never left the radio room.

In this film you get the job in that room. First you add up the prices of a few telegrams. Then you get all six warnings, in the order in which they came in, and one question to answer. After that they go on one map, and you see what nobody on the bridge could see."""
DRAWN = "The desk, the telegrams with a price, their prices, the map and the night at sea are made by us. The film says \"Reconstruction\" or \"Drawn by us\" whenever they are there. The photographs, the telegram that arrived in Washington, the words of the six warnings and their positions are real. The desk is not a copy of the one on the ship."
CHAPTERS = {"o1": "Your job in the radio room", "a1": "Six warnings", "h1": "What the captain knew", "k1": "Which one was it?", "l1": "The map", "p1": "That night", "q1": "The same map, every day", "r1": "Before you stop for the day"}
NARRATOR = "david"
DIRECTION = {  # for the narrator: how he starts a line; it holds until the next one
    "o1": "friendly, a little faster", "o3": "casually", "o4": "calm", "o5": "playfully", "o6": "curious", "o7": "serious", "o8": "quietly",
    "a1": "calm", "a3": "firmly", "b1": "calm", "c2": "casually", "d2": "intrigued", "e1": "calm", "f1": "quietly", "f3": "calm", "g1": "calm", "g2": "matter-of-fact", "g3": "warmly",
    "h1": "calm", "k1": "tense", "k2": "firmly", "l1": "quietly", "l2": "calm", "m3": "serious", "n1": "calm", "n2": "thoughtfully",
    "p1": "serious, calm", "p2": "quietly", "p5": "quietly", "q1": "warmly", "q3": "calm", "r1": "warmly", "r3": "quietly", "s1": "friendly",
}
ACTS = ("b1", "k1")
LEAD = 0.08
SLIP = 2.45  # seconds for each telegram that the viewer adds up alone
VOTE = 6.9  # seconds of clock after the question
LINES = [
    # ---------------------------------------------------------------- the job
    *passage(
        Line("o1", "You're the radio man on the Titanic. It's Sunday evening, and your desk is full of telegrams.", 0.3),
        Line("o2", "The passengers pay for every single one. So here's your job. Add up the prices.", 0.55),
    ),
    *passage(Line("o3", "Twelve shillings. Plus fourteen. And the rest is yours.", 4 * SLIP + 0.1, "12 shillings. Plus 14. And the rest is yours.")),
    *passage(
        Line("o4", "That's all of them. What did you get?", 1.0),
        Line("o5", "Sixty-six shillings? Then you're good at this job.", 0.45, "66 shillings? Then you're good at this job."),
        Line("o6", "But there were six telegrams, and only five of them had a price. What did the other one say?", 2.9, "But there were 6 telegrams, and only 5 of them had a price. What did the other one say?"),
    ),
    *passage(
        Line("o7", "It was a warning about ice. If you saw it, well done. But be fair, you knew which ship this is.", 0.5),
        Line("o8", "And that message is real. It reached the Titanic two hours before the iceberg, and it never left the radio room.", 0.9, "And that message is real. It reached the Titanic 2 hours before the iceberg, and it never left the radio room."),
    ),
    # ---------------------------------------------------------------- six warnings
    *passage(
        Line("a1", "It wasn't the only one. That Sunday, the ship's radio picked up at least six messages about ice.", 0.35, "It wasn't the only one. That Sunday, the ship's radio picked up at least 6 messages about ice."),
        Line("a2", "Nobody on the bridge ever saw all of them. But you will, one by one, in the order they came in.", 0.35),
        Line("a3", "Each one says where the ice is. Remember that, because at the end, I'll ask you one question.", 0.9),
    ),
    *passage(Line("b1", "At nine in the morning, the Caronia reports icebergs and field ice, at forty-two degrees north, from forty-nine to fifty-one west. The captain answers that he's got it.", 0.8, "At 9 in the morning, the Caronia reports icebergs and field ice, at 42° north, from 49 to 51° west. The captain answers that he's got it.")),
    *passage(
        Line("c1", "Shortly before two, the Baltic reports icebergs and a lot of field ice, at forty-one fifty-one north, forty-nine fifty-two west.", 0.3, "Shortly before 2, the Baltic reports icebergs and a lot of field ice, at 41°51' north, 49°52' west."),
        Line("c2", "The captain hands that message to the head of the shipping company. He gets it back at a quarter past seven.", 0.8, "The captain hands that message to the head of the shipping company. He gets it back at 7:15."),
    ),
    *passage(
        Line("d1", "At about the same time, the Amerika reports two large icebergs, at forty-one twenty-seven north, fifty degrees eight west. But this message is for an office in Washington. The Titanic only passes it on.", 0.35, "At about the same time, the Amerika reports 2 large icebergs, at 41°27' north, 50°8' west. But this message is for an office in Washington. The Titanic only passes it on."),
        Line("d2", "This is the real telegram. And there it is, in the first line. Via S S Titanic. No officer on the ship ever saw it.", 0.8, "This is the real telegram. And there it is, in the first line: “via S S Titanic”. No officer on the ship ever saw it."),
    ),
    *passage(
        Line("e1", "At half past seven, the Californian reports three large icebergs, at forty-two degrees three north, forty-nine degrees nine west.", 0.3, "At 7:30, the Californian reports 3 large icebergs, at 42°3' north, 49°9' west."),
        Line("e2", "That one is carried up to the bridge. But the man who took it there couldn't remember who he gave it to.", 0.8),
    ),
    *passage(
        Line("f1", "At twenty to ten, the Mesaba. You know this one already. It had no price, because messages between ships were free.", 0.3, "At 9:40, the Mesaba. You know this one already. It had no price, because messages between ships were free."),
        Line("f2", "It reports heavy pack ice and a great number of large icebergs, from forty-two down to forty-one twenty-five north, and from forty-nine to fifty thirty west.", 0.35, "It reports heavy pack ice and a great number of large icebergs, from 42° down to 41°25' north, and from 49° to 50°30' west."),
        Line("f3", "The radio had been broken the night before, and there's a huge pile of passengers' telegrams to send. The investigators think he put this one aside for later.", 0.8),
    ),
    *passage(
        Line("g1", "And at eleven, it's the Californian again. It has stopped for the night, because there's ice as far as they can see.", 0.35, "And at 11, it's the Californian again. It has stopped for the night, because there's ice as far as they can see."),
        Line("g2", "Its radio man calls over. Say, old man, we are stopped and surrounded by ice. And the answer is, shut up, I am busy.", 0.45, "Its radio man calls over: “Say, old man, we are stopped and surrounded by ice.” And the answer is: “Shut up, I am busy.”"),
        Line("g3", "He didn't mind. Radio men talked like that. Half an hour later, he took off his headphones and went to bed.", 0.9),
    ),
    # ---------------------------------------------------------------- the captain
    *passage(
        Line("h1", "And the captain? He knew there was ice ahead. At nine that evening, he stood on the bridge and talked about it with one of his officers.", 0.35, "And the captain? He knew there was ice ahead. At 9 that evening, he stood on the bridge and talked about it with one of his officers."),
        Line("h2", "But the night was clear, so he kept his speed. That wasn't his own idea. The big liners had been doing it that way for twenty-five years.", 0.9, "But the night was clear, so he kept his speed. That wasn't his own idea. The big liners had been doing it that way for 25 years."),
    ),
    # ---------------------------------------------------------------- the question
    *passage(
        Line("k1", "Now it's twenty to twelve, and this is where the ship is. Forty-one forty-six north, fifty fourteen west.", 0.4, "Now it's 11:40, and this is where the ship is: 41°46' north, 50°14' west."),
        Line("k2", "You've had six messages. One of them told you about the ice in exactly this place. Which one?", VOTE, "You've had 6 messages. One of them told you about the ice in exactly this place. Which one?"),
    ),
    # ---------------------------------------------------------------- the map
    *passage(
        Line("l1", "It's number five. The one without a price.", 0.55, "It's number 5. The one without a price."),
        Line("l2", "You can't see that on six pieces of paper. You need a map. So let's put them on one.", 0.4, "You can't see that on 6 pieces of paper. You need a map. So let's put them on one."),
    ),
    *passage(
        Line("m1", "This is the way the Titanic was going. And here is number one. Number two. Number three. And number four.", 0.35, "This is the way the Titanic was going. And here is number 1. Number 2. Number 3. And number 4."),
        Line("m2", "Number six is where the Californian had stopped. And all of this is number five.", 0.55, "Number 6 is where the Californian had stopped. And all of this is number 5."),
        Line("m3", "So the ice wasn't somewhere near the route. It was right across it. The Titanic hit the iceberg inside that box, and that's where it lies today.", 0.8),
    ),
    *passage(
        Line("n1", "You had all of that in front of you, and so did the ship. But two of the six never reached the bridge, and one was cut off. So nobody there could have drawn this map.", 0.45, "You had all of that in front of you, and so did the ship. But 2 of the 6 never reached the bridge, and one was cut off. So nobody there could have drawn this map."),
        Line("n2", "Would number five have changed anything? The investigators chose a careful word. Perhaps.", 1.0, "Would number 5 have changed anything? The investigators chose a careful word: “perhaps”."),
    ),
    # ---------------------------------------------------------------- that night
    *passage(Line("p1", "At eleven forty, the Titanic hit an iceberg. It may have been this one. It was photographed the next morning, a few miles away, by a man who saw red paint on it.", 0.8, "At 11:40, the Titanic hit an iceberg. It may have been this one. It was photographed the next morning, a few miles away, by a man who saw red paint on it.")),
    *passage(
        Line("p2", "The radio man was called Jack Phillips. He was twenty-five. Now he had only one message left, and he kept sending it until the power went out.", 0.45, "The radio man was called Jack Phillips. He was 25. Now he had only one message left, and he kept sending it until the power went out."),
        Line("p3", "His signals stopped at seventeen minutes past two. Three minutes later, the ship was gone.", 0.7, "His signals stopped at 2:17. Three minutes later, the ship was gone."),
    ),
    *passage(
        Line("p4", "The Carpathia had heard him, and came. Seven hundred and eleven people were saved. About fifteen hundred were not, and he was one of them.", 1.5, "The Carpathia had heard him, and came. 711 people were saved. About 1,500 were not, and he was one of them."),
        Line("p5", "The Californian was closer. But its radio man was asleep.", 1.1),
    ),
    # ---------------------------------------------------------------- the same map, every day
    *passage(
        Line("q1", "After that, the shipping nations did something very simple. They had that map drawn.", 0.35),
        Line("q2", "It's called the International Ice Patrol. Planes fly out and look for icebergs. And in the ice season, all of them go on one map, every single day.", 0.4),
        Line("q3", "The patrol says that no ship that stayed outside its line has ever hit an iceberg.", 0.9),
    ),
    # ---------------------------------------------------------------- the lesson
    *passage(
        Line("r1", "So this is the thing to take with you. A warning doesn't look important. It has no price on it, and it always comes when you're busy.", 0.5),
        Line("r2", "So before you stop for the day, take everything you put aside, and lay it side by side.", 0.5),
        Line("r3", "One piece of paper is easy to put away. Six of them are a map.", 1.3, "One piece of paper is easy to put away. 6 of them are a map."),
    ),
    *passage(Line("s1", "Which number did you pick? Tell me in the comments. And if you'd like to be tested again, the next film is right here.", 0.6)),
]
