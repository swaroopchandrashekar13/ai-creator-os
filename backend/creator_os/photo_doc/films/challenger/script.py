"""The Challenger film, line by line: what she says, the pause after it, and the caption if it should read differently.

Checked on 24 December 2026 against the report of the Presidential Commission (1986) and its hearings. Temperatures are spoken
in Celsius and shown in both scales. Who said what in the closed room is known only from testimony, so the film names whose
memory it is. The chart is the Commission's own, drawn after the accident: the film never says it was on the table that night."""

from ...narration import Line

SUMMARY = """On the night of 27 January 1986, the company that built the shuttle's boosters told NASA not to launch Challenger: it was too cold. Thirty minutes later it said go. This film puts you in that room with the evidence they had, and asks you to vote.

Then it shows what was missing from that evidence. It took investigators to notice.

Out of respect for the crew and their families, the film does not show the moment the shuttle broke apart.

The chart is redrawn from figures 6 and 7 of the Commission's report. It was made after the accident. The comparison it shows, only the flights with damage, is the one the Commission says the managers made that night."""
DRAWN = "The photographs are real. Lines, labels, the fire inside the rocket and the soot are drawn on top by us. We blurred one screen."
CHAPTERS = {
    "o1": "The morning",
    "r1": "A rubber ring",
    "k1": "The phone call",
    "v1": "Your vote: launch or wait?",
    "h1": "Thirty minutes",
    "m1": "28 January 1986",
    "x1": "What was missing",
    "t1": "The question that got turned around",
}  # line: chapter that starts there
LINES = [
    Line("o1", "That's ice. On a launch pad.", 0.45),
    Line("o1b", "In Florida.", 0.8),
    Line("o2", "And right behind it, is Space Shuttle Challenger. This is the morning it launched.", 0.7, "And right behind it is Space Shuttle Challenger. This is the morning it launched."),
    Line("o3", "The night before, the people who built its rockets looked at the weather forecast. And they said, don't launch.", 0.7, "The night before, the people who built its rockets looked at the weather forecast. And they said: don't launch."),
    Line("o4", "Thirty minutes later, they said go.", 0.9, "30 minutes later, they said go."),
    Line("o5", "The forecast was the same. The rocket was the same.", 0.5),
    Line("o6", "So what happened in those thirty minutes?", 0.7, "So what happened in those 30 minutes?"),
    Line("o7", "I'm going to put you in that room, with the evidence they had. And you're going to vote.", 1.3),
    Line("r1", "See these two white rockets? They were built in Utah, sent by train in pieces, and joined together in Florida.", 0.6),
    Line("r2", "And every join needs a seal. Because the inside is about to be on fire.", 0.6),
    Line("r3", "The seal, is a rubber ring.", 0.5, "The seal is a rubber ring."),
    Line("r3b", "It goes all the way around the rocket. And it's about as thick as a pencil.", 0.8),
    Line("r4", "When the rocket lights, the pressure bends the metal. And for a moment, that gap opens up.", 0.5),
    Line("r5", "So the rubber has to spring back, and fill it. In a fraction of a second.", 0.7),
    Line("r6", "Warm rubber can do that. But cold rubber?", 1.4),
    Line("r7", "Five times slower.", 0.9, "5 times slower."),
    Line("r8", "And they knew. A year earlier, they had their coldest launch so far. And when they opened up the boosters, there was soot behind the ring.", 0.35),
    Line("r8b", "Black, like coal.", 0.7),
    Line(
        "r9",
        "So one of the engineers, Roger Bo-zha-lay, wrote a memo to his bosses. He said, if this joint fails, we lose the crew.",
        1.1,
        "So one of the engineers, Roger Boisjoly, wrote a memo to his bosses. He said: if this joint fails, we lose the crew.",
    ),
    Line("k1", "The twenty seventh of January. Quarter to nine at night.", 0.6, "The 27th of January. 8:45 at night."),
    Line("k2", "It's a phone call. The engineers are in Utah. NASA is in Alabama, and Florida.", 0.6),
    Line(
        "k3",
        "The forecast is minus eight. And the engineers say, the coldest we've ever flown is twelve. Don't launch below that.",
        0.8,
        "The forecast is minus 8. And the engineers say: the coldest we've ever flown is 12. Don't launch below that.",
    ),
    Line("k4", "NASA does not like it. One manager says he's appalled.", 0.6, "NASA does not like it. One manager says he's “appalled”."),
    Line("k5", "And then they make a really good point. That ring had been damaged on a warm day, too.", 0.8),
    Line("k6", "So the company asks for five minutes, to talk it over. And they put the call on mute.", 1.2, "So the company asks for 5 minutes, to talk it over. And they put the call on mute."),
    Line("v1", "And this is where you come in.", 0.6),
    Line("v2", "Every dot is a flight where that ring got damaged. The cold flights are on this side. The warm ones are over here. And the higher the dot, the more damage.", 0.7),
    Line("v3", "So here's the cold one. Twelve degrees. That's the worst.", 0.6, "So here's the cold one. 12 degrees. That's the worst."),
    Line("v4", "But look at this one. Twenty four degrees. A lovely warm day. And it's the second worst.", 0.7, "But look at this one. 24 degrees. A lovely warm day. And it's the second worst."),
    Line("v5", "So is it the cold? Or is it just bad luck?", 0.7),
    Line("v6", "The launch is in the morning. And everybody is waiting for your answer.", 0.6),
    Line("v7", "Launch? Or wait? You've got five seconds.", 5.6, "Launch? Or wait? You've got 5 seconds."),
    Line("v8", "Put your vote in the comments, before you see what they did.", 1.2),
    Line("h1", "The five minutes turned into thirty.", 0.7, "The 5 minutes turned into 30."),
    Line("h2", "Two engineers kept arguing. Roger Bo-zha-lay only stopped, when he could see that nobody was listening.", 0.7, "Two engineers kept arguing. Roger Boisjoly only stopped when he could see that nobody was listening."),
    Line("h3", "Then one of the bosses turned to the chief engineer, Bob Lund. And the way Bo-zha-lay remembered it, he said this.", 0.6, "Then one of the bosses turned to the chief engineer, Bob Lund. And the way Boisjoly remembered it, he said this."),
    Line("h4", "Take off your engineering hat. And put on your management hat.", 1.4, "“Take off your engineering hat. And put on your management hat.”"),
    Line("h5", "Four managers made the decision. The engineers were not asked again.", 0.6, "4 managers made the decision. The engineers were not asked again."),
    Line("h6", "They unmuted the phone. And they said go.", 0.8),
    Line("h7", "This is the actual fax. Temperature data, not conclusive. Recommends launch.", 0.8, "This is the actual fax. Temperature data: not conclusive. Recommends launch."),
    Line("h8", "Their own man in Florida thought he would have to sign it. And he said, I won't.", 1.2, "Their own man in Florida thought he would have to sign it. And he said: I won't."),
    Line("m1", "The next morning, it was two degrees. No shuttle had ever launched in that kind of cold.", 0.9, "The next morning, it was 2 degrees. No shuttle had ever launched in that kind of cold."),
    Line("m2", "Eleven thirty eight.", 1.7, "11:38."),
    Line("m3", "Less than a second later. There. That smoke is coming out of the joint.", 0.9),
    Line("m4", "And then, it stopped. The investigators thought the gap may have clogged up, with burnt fuel.", 0.6, "And then, it stopped. The investigators thought the gap may have clogged up with burnt fuel."),
    Line("m5", "For almost a minute, it held.", 1.3),
    Line("m6", "And then, a flame. Right next to the fuel tank.", 1.6),
    Line("m7", "Seventy three seconds.", 3.4, "73 seconds."),
    Line("m8", "There were seven people on board.", 7.6, "There were 7 people on board."),
    Line("x1", "I want to go back to that chart. The one you voted on.", 0.6),
    Line("x2", "Something is missing from it. And it took the investigators to notice.", 0.7),
    Line("x3", "These are only the flights with damage. So where are all the flights where nothing went wrong?", 1.6),
    Line("x4", "Here they are.", 2.2),
    Line("x5", "Every single one of them was warm.", 0.9),
    Line("x6", "Below eighteen degrees, there were four flights. And all four had damage.", 0.6, "Below 18 degrees, there were 4 flights. And all 4 had damage."),
    Line("x7", "Above it, twenty flights. Only three did.", 0.9, "Above it, 20 flights. Only 3 did."),
    Line("x8", "And that morning? The ring was all the way over here.", 1.8),
    Line("x9", "It was never bad luck.", 1.3),
    Line("t1", "But I don't think the chart is the worst part.", 0.5),
    Line("t2", "They asked Bob Lund why he changed his mind. And I can't stop thinking about his answer.", 0.7),
    Line("t3", "He was used to proving that it was safe to fly. But that night, he was trying to prove that it wasn't. And he couldn't.", 0.9),
    Line("t4", "Somebody had turned the question around. And he only noticed days later.", 1.0),
    Line("t5", "And the people at the very top, who gave the final go? They never knew the engineers had said no.", 1.1),
    Line("t6", "So if anyone ever asks you to prove that something isn't safe, turn it back around.", 0.6),
    Line("t7", "Ask them to prove that it is.", 1.8),
    Line("e1", "So. What was your vote? Launch, or wait? And be honest.", 0.8, "So. What was your vote? Launch or wait? And be honest."),
    Line("e2", "Next, a dam that started leaking at breakfast. And by lunchtime, it was gone.", 1.2),
]
