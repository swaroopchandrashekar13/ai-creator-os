"""The balloon: the viewer decides about Challenger without knowing it.

A made-up story with the real numbers. The viewer owns a hot-air balloon and has to say whether it flies on a freezing morning. Then only the
words change, and it was the evening before the launch of Challenger. Everything the viewer would have needed is said twice before the vote:
there were 24 flights, and the chart shows seven. The technician's chart is figure 6 of the Commission's report with other labels.

Checked on 26 December 2026 against the report of the Presidential Commission (1986):
- chapter II: "postponed three times and scrubbed once"; chapter IV: the ring at launch, 28 °F give or take five, and the coldest before, 53 °F;
- chapter V: the engineers' first answer, the thirty minutes, the managers' answer. Roger Boisjoly told the hearings that he could not put a
  number on his worry;
- chapter VI and figures 6 and 7: 24 flights, seven with a damaged ring in a field joint, at 53, 57, 58, 63, 70, 70 and 75 °F, and 17 without, none
  of them colder than 66. "The managers compared [...] the flights for which thermal distress of O-rings had been observed, not the frequency of
  occurrence based on all flights." That is the Commission's view. Others have argued that the engineers had more in front of them than one
  chart, so the film says whose words these are, and that it was not easy that evening.
The idea of hiding this decision inside another story comes from a business-school exercise, Carter Racing, by Jack Brittain and Sim Sitkin.
Theirs is about a racing car. Nothing is taken from its text."""

from ...narration import Line, passage

SUMMARY = """In two minutes, you will have to decide something. The story is made up. The numbers are real.

You own a hot-air balloon. It has flown 24 times, and everybody has always come home. Tomorrow is the biggest flight you have ever done, there is a school teacher on board, and it is going to freeze. Your technician wants to wait, but he can't prove it. Do you fly?

Say your answer out loud before the clock runs out. Then find out what you have just decided, and what was missing from the evidence."""
DRAWN = "The balloon, its seals and the table are computer animation made by us, and that story is made up. Its numbers are those of the space shuttle's boosters. The photographs, the sentence from the report and the two charts of the Commission are real. Out of respect for the crew and their families, the film does not show the moment the shuttle broke apart. The idea of hiding this decision in another story comes from a business-school exercise, Carter Racing, by Jack Brittain and Sim Sitkin."
CHAPTERS = {"o1": "The story is made up", "a1": "Your balloon", "c1": "The technician", "d1": "Fly or wait?", "f1": "Only the words change", "g1": "What was missing", "i1": "Where you will see it again"}
NARRATOR = "samayra"
DIRECTION = {  # for the narrator: how she starts a line; it holds until the next one
    "o1": "intrigued", "o3": "calm", "a1": "warmly", "a2": "lightly", "a4": "calm", "b1": "excited", "b2": "a little tired", "b3": "calm, a little worried",
    "c1": "calm", "c3": "curious", "c5": "calm", "d1": "calm", "d2": "firmly",
    "e1": "warmly", "e2": "curious", "e3": "quietly", "f1": "quietly, serious", "f4": "serious, calm", "f6": "softly",
    "g1": "calm", "g2": "curious", "g3": "calm", "g5": "quietly", "g6": "calm", "g8": "quietly", "g9": "thoughtfully", "h1": "calm", "h2": "softly",
    "i1": "lightly", "i4": "warmly", "j1": "playfully",
}
ACTS = ("e1", "g1")
LEAD = 0.10
VOTE = 10.6  # seconds of clock after the question
LINES = [
    # ---------------------------------------------------------------- the decision
    *passage(
        Line("o1", "In two minutes, you're going to make a decision.", 0.30, "In 2 minutes, you're going to make a decision."),
        Line("o2", "The story is made up. But the numbers are real.", 0.45),
        Line("o3", "And the people who had to decide it in real life were very good at their jobs.", 0.8),
    ),
    *passage(
        Line("a1", "So, this is your balloon. It's flown twenty-four times, and everybody has always come home.", 0.5, "So, this is your balloon. It's flown 24 times, and everybody has always come home."),
        Line("a2", "There's just one little thing.", 0.2),
        Line("a3", "The gas for the flame goes through a joint, and a rubber seal keeps it in. And sometimes, after a flight, your technician finds that seal burnt.", 0.4),
        Line("a4", "It's happened on seven of your flights. But there's a second seal behind it, and nothing has ever got past that one.", 0.9, "It's happened on 7 of your flights. But there's a second seal behind it, and nothing has ever got past that one."),
    ),
    *passage(
        Line("b1", "Tomorrow morning is your biggest flight ever. It'll be on television. And there's a school teacher on board, so her whole class is going to watch.", 0.5),
        Line("b2", "You've already had to put it off four times.", 0.5, "You've already had to put it off 4 times."),
        Line("b3", "And tonight, it's freezing. By the morning, that seal will be at minus two. You've never flown with it colder than twelve.", 0.9, "And tonight, it's freezing. By the morning, that seal will be at −2 degrees. You've never flown with it colder than 12."),
    ),
    *passage(
        Line("c1", "Your technician doesn't like it. He thinks that rubber goes hard in the cold, and he wants to wait.", 0.4),
        Line("c2", "So you ask him if he can prove it. And he shows you this.", 1.1),
        Line("c3", "These are the flights with a burnt seal. The worst one was on a cold day.", 0.5),
        Line("c4", "But this one was on a warm day. And so were these two.", 0.7),
        Line("c5", "So it happens in the cold, and it happens in the warm. He can't prove it.", 1.0),
    ),
    *passage(
        Line("d1", "So. Twenty-four flights, and everybody has always come home. The teacher has packed her bag. The cameras are ready.", 0.6, "So. 24 flights, and everybody has always come home. The teacher has packed her bag. The cameras are ready."),
        Line("d2", "Do you fly, or do you wait? You have ten seconds. Say it out loud.", VOTE, "Do you fly, or do you wait? You have 10 seconds. Say it out loud."),
    ),
    # ---------------------------------------------------------------- only the words change
    *passage(
        Line("e1", "If you said fly, I get it. Nearly everything on this table tells you that it'll be fine.", 0.5),
        Line("e2", "And if you said wait, good. But could you have proved it? Because he couldn't.", 0.9),
        Line("e3", "Now I'm going to change the words. Only the words. The numbers stay exactly where they are.", 1.5),
    ),
    *passage(Line("f1", "It wasn't a balloon.", 1.2)),
    *passage(
        Line("f2", "The seal was a rubber ring in a rocket. The technician was an engineer, Roger Bo-zha-lay.", 0.4, "The seal was a rubber ring in a rocket. The technician was an engineer, Roger Boisjoly."),
        Line("f3", "And the teacher was Christa McAuliffe.", 0.9),
    ),
    *passage(Line("f4", "This was the evening of the twenty-seventh of January, nineteen eighty-six. The engineers said wait. Thirty minutes later, their managers said fly.", 1.0, "This was the evening of the 27th of January 1986. The engineers said wait. 30 minutes later, their managers said fly.")),
    *passage(
        Line("f5", "The next morning, the space shuttle Challenger took off.", 1.8),
        Line("f6", "Seventy-three seconds later, it was lost, with seven people on board.", 7.4, "73 seconds later, it was lost, with 7 people on board."),
    ),
    # ---------------------------------------------------------------- what was missing
    *passage(
        Line("g1", "So, what could you have seen? Look at the chart again.", 0.6),
        Line("g2", "There are seven flights on it. How many did I say there were?", 2.4, "There are 7 flights on it. How many did I say there were?"),
        Line("g3", "Twenty-four. I told you right at the start. And I told you again, just before you decided.", 0.8, "24. I told you right at the start. And I told you again, just before you decided."),
        Line("g4", "Seventeen flights had come back with nothing wrong. So nobody thought of putting them on the chart.", 0.6, "17 flights had come back with nothing wrong. So nobody thought of putting them on the chart."),
        Line("g5", "Let's put them on.", 2.2),
    ),
    *passage(
        Line("g6", "Every single one of them was warm.", 0.6),
        Line("g7", "Below eighteen degrees, there had never been a flight without damage. Not one.", 0.8, "Below 18 degrees, there had never been a flight without damage. Not one."),
        Line("g8", "And tomorrow is over here.", 2.0),
        Line("g9", "That was the proof. It was hiding in the flights that went well.", 1.1),
    ),
    *passage(
        Line("h1", "The commission that investigated it drew the same two charts. That night, they wrote, the managers had only compared the flights with damage.", 0.7),
        Line("h2", "It's easy to see now. It wasn't easy that evening.", 1.1),
    ),
    # ---------------------------------------------------------------- the lesson
    *passage(
        Line("i1", "But once you know this trick, you'll see it everywhere.", 0.5),
        Line("i2", "The coaching centre with ten toppers on its poster. How many students did it have?", 0.9, "The coaching centre with 10 toppers on its poster. How many students did it have?"),
        Line("i3", "The man who dropped out of college and became a billionaire. How many dropped out, and didn't?", 1.1),
        Line("i4", "So when somebody shows you their evidence, don't only look at what's there. Ask what's missing.", 1.4),
    ),
    *passage(Line("j1", "Now, be honest. Did you fly, or did you wait? Tell me in the comments.", 0.7)),
]
