"""The Chandrayaan film, line by line: what she says, the extra pause after it, and the caption if it should read differently.

The viewer is the investigator: a real picture with a crashed lander in it, four pieces of evidence, each with its source on the screen,
one decision, and then what India did. Nobody was hurt, so this film may end well, and it does: with the real landing.

Checked on 25 December 2026. Why it crashed is told only as far as the government told parliament (20 November 2019) and the chairman of
ISRO explained it (10 July 2023); nothing is added to it. ISRO's first statement put the last normal moment at 2.1 kilometres, the later
answer at 7.4; the film uses the later one, and 2.1 only for the moment the signal stopped. "Near the south pole" is 69 degrees south."""

from ...narration import Line, passage

SUMMARY = """What is left of India's first Moon lander is in this picture. NASA's team had looked for it and could not find it. Then an engineer in Chennai compared the pictures at home, and he did.

This film gives you the evidence one piece at a time, with its source on the screen: where Chandrayaan-2's lander came down, and why braking too well can crash a spacecraft. Then you are in charge of the next one: do you choose landing area A, or B?

The pictures of the Moon, the photographs of both landers, the text of the answer in parliament and the landing film of Chandrayaan-3 are real.

Shanmuga Subramanian, an engineer in Chennai, found the first piece of the lander in NASA's pictures, in his spare time. NASA confirmed it and gave him the credit."""
DRAWN = "Scenes marked “Reconstruction” are computer animation made by us: our own simplified model of the lander, built after ISRO's photographs, over a Moon surface that we made up. The two landing areas are drawn to scale. The flames of the engines are drawn much brighter than they would look. The pictures of the Moon are cropped and enlarged, and the landing film is shown as single pictures. Nothing in them was added or removed."
CHAPTERS = {
    "q1": "Three questions",
    "d1": "Evidence 1: the way down",
    "s1": "Evidence 2: the pictures",
    "a1": "Evidence 3: the answer in parliament",
    "t1": "Evidence 4: the target",
    "v1": "Your call: A or B?",
    "w1": "What India changed",
    "l1": "23 August 2023",
    "e1": "The one thing to keep",
}  # line: chapter that starts there
NARRATOR = "samayra"  # chosen by the owner, 26 December 2026
DIRECTION = {  # for the narrator: how she starts a line; it holds until the next one
    "o1": "curious", "o3": "intrigued", "q1": "curious", "q4": "calm", "s3": "softly", "s5": "warmly",
    "a1": "curious", "a3": "calm", "t5": "thoughtfully", "v1": "calm", "v4": "softly", "w1": "calm",
    "w5": "serious", "l1": "hopeful", "l2": "proudly", "e1": "calm", "e2": "thoughtfully", "e3": "curious",
    "e4": "softly",
}
LEAD = 0.10  # the voice starts at once: there is no slow opening
# spelled the way it sounds, and what the recogniser writes when it sounds right
MOONCRAFT = (("chundra-yaan", "chundrayan"),)
CHENNAI = (("chen-nigh", "chennai"),)
KALPANA = (("kulpuhnah", "kulpuna"), ("chaavla", "chavla"))
LINES = [
    *passage(
        Line("o1", "What's left of India's first Moon lander is in this picture. Can you see it?", 1.5),
        Line("o2", "NASA's team had looked for it, and they couldn't find it. Then an engineer in Chen-nigh compared the pictures at home, and he did.", 0.5,
             "NASA's team had looked for it, and they couldn't find it. Then an engineer in Chennai compared the pictures at home, and he did.", names=CHENNAI),
    ),
    *passage(
        Line("o3", "And it crashed for a strange reason. It braked too well.", 0.9),
    ),
    *passage(
        Line("q1", "So where is it?", 0.15),
        Line("q2", "How can good brakes crash a spacecraft?", 0.15),
        Line("q3", "And what did India change, so that the next one landed?", 0.7),
    ),
    *passage(Line("q4", "Here's the evidence, one piece at a time. And after that, you're in charge.", 1.0)),
    # ---------------------------------------------------------------- evidence 1: the way down
    *passage(
        Line("d1", "This is Vikram, the lander of Chundra-yaan two, before it left the Earth in July, two thousand and nineteen.", 0.4,
             "This is Vikram, the lander of Chandrayaan-2, before it left the Earth in July 2019.", names=MOONCRAFT),
        Line("d2", "There's no air on the Moon, so a parachute can't help you. You have to brake with your engines, all the way down.", 0.7),
    ),
    *passage(
        Line("d3", "On the seventh of September, it started down from thirty kilometres, at six thousand kilometres an hour.", 0.5,
             "On the 7th of September, it started down from 30 kilometres, at 6,000 kilometres an hour."),
        Line("d4", "Seven kilometres above the ground, it was down to five hundred and thirty. So far, that was exactly the plan.", 0.7,
             "7 kilometres above the ground, it was down to 530. So far, that was exactly the plan."),
    ),
    *passage(Line("d5", "Then, two kilometres above the ground, the signal stopped.", 2.6, "Then, 2 kilometres above the ground, the signal stopped.")),
    # ---------------------------------------------------------------- evidence 2: the pictures
    *passage(
        Line("s1", "Ten days later, a NASA spacecraft flew over that place and took pictures. But its team couldn't find the lander.", 0.5,
             "10 days later, a NASA spacecraft flew over that place and took pictures. But its team couldn't find the lander."),
        Line("s2", "In Chen-nigh, an engineer put the new picture on one laptop, and an old one on the other. And for four or five nights, he looked for a difference.", 0.6,
             "In Chennai, an engineer put the new picture on one laptop, and an old one on the other. And for 4 or 5 nights, he looked for a difference.", names=CHENNAI),
    ),
    *passage(
        Line("s3", "You can try it yourself. This is before the crash.", 1.6),
        Line("s4", "And this is after.", 4.4),
    ),
    *passage(
        Line("s5", "If you didn't see it, here's a trick. Divide one picture by the other, and everything that stayed the same turns grey.", 0.5),
        Line("s6", "This is what changed. It's the place where Vikram hit the ground.", 1.6),
    ),
    *passage(
        Line("s7", "And the first piece that he found was up here. It was one bright dot, seven hundred and fifty metres away.", 0.6,
             "And the first piece that he found was up here. It was one bright dot, 750 metres away."),
        Line("s8", "NASA checked it, and gave him the credit.", 1.2),
    ),
    # ---------------------------------------------------------------- evidence 3: the answer
    *passage(
        Line("a1", "So now we know where. But why did it crash?", 0.4),
        Line("a2", "In November, the government answered that in parliament. The reduction in velocity was more than the designed value.", 0.8,
             "In November, the government answered that in parliament. “The reduction in velocity was more than the designed value.”"),
        Line("a3", "In plain words, it braked too hard.", 1.0),
    ),
    *passage(
        Line("b1", "The lander had five engines, and they pushed harder than expected.", 0.4, "The lander had 5 engines, and they pushed harder than expected."),
        Line("b2", "That sounds like a good thing. But the lander was following an exact plan, and second by second, the errors added up.", 0.8),
    ),
    *passage(
        Line("b3", "To get back on its path, it had to turn, very fast. And the software didn't let it.", 0.5),
        Line("b4", "It had a limit, because nobody had expected that it would ever need to turn like that.", 1.1),
    ),
    # ---------------------------------------------------------------- evidence 4: the target
    *passage(
        Line("t1", "The last piece of evidence is the target.", 0.3),
        Line("t2", "It had been told to land inside this square. It's five hundred metres wide.", 0.7, "It had been told to land inside this square. It's 500 metres wide."),
    ),
    *passage(
        Line("t3", "It was almost at the ground, and the square was still too far away. So it did what it had been told to do. It sped up.", 1.0),
        Line("t4", "It hit the Moon less than five hundred metres from the right place.", 1.2, "It hit the Moon less than 500 metres from the right place."),
    ),
    *passage(Line("t5", "In that explanation, nothing was broken. Every step made sense, as long as everything went to plan.", 1.3)),
    # ---------------------------------------------------------------- the decision
    *passage(
        Line("v1", "Now it's your turn. You're in charge of the next lander, and you have one try. Where do you tell it to land?", 0.6),
        Line("v2", "Option A, the same small square. You can check that ground very well, but the lander has to hit it exactly.", 0.6),
        Line("v3", "Or option B, an area forty times as big. It's easy to reach, but the lander has to find a safe place by itself.", 0.6,
             "Or option B, an area 40 times as big. It's easy to reach, but the lander has to find a safe place by itself."),
    ),
    *passage(
        Line("v4", "So, A, or B?", 0.2),
        Line("v5", "You have five seconds.", 5.7, "You have 5 seconds."),
    ),
    *passage(Line("v6", "Write your letter in the comments, before you hear what India did.", 1.2)),
    # ---------------------------------------------------------------- what India did
    *passage(
        Line("w1", "India chose B. Four kilometres by two and a half.", 0.7, "India chose B. 4 kilometres by 2½."),
        Line("w2", "But the biggest change was a question. This is how the head of the space agency explained it.", 0.4),
        Line("w3", "Instead of a success-based design in Chundra-yaan two, we are doing a failure-based design in Chundra-yaan three.", 0.5,
             "“Instead of a success-based design in Chandrayaan-2, we are doing a failure-based design in Chandrayaan-3.”", names=MOONCRAFT),
        Line("w4", "What all can fail, and how to protect it.", 1.0, "“What all can fail, and how to protect it.”"),
    ),
    *passage(
        Line("w5", "What if a sensor fails? What if an engine fails? What if our own calculation is wrong?", 0.7),
        Line("w6", "So the new lander got more fuel. It was built to take a harder landing. And it got more solar panels, so that it would have power, no matter how it came down.", 1.2),
    ),
    # ---------------------------------------------------------------- 23 August 2023
    *passage(
        Line("l1", "On the twenty third of August, two thousand and twenty three, it went down. This is real. It's from the lander's own camera.", 9.5,
             "On the 23rd of August 2023, it went down. This is real. It's from the lander's own camera."),
    ),
    *passage(
        Line("l2", "It landed. India was the fourth country to do that, and the first one near the south pole of the Moon.", 0.9),
        Line("l3", "Its rover drove out, and took this picture.", 2.0),
    ),
    *passage(
        Line("l4", "And this one was taken from above. The bright dot is the new lander. Do you know who took the picture?", 1.4),
        Line("l5", "It was Chundra-yaan two. Its lander was lost, but its orbiter was still up there, and still working.", 1.8,
             "It was Chandrayaan-2. Its lander was lost, but its orbiter was still up there, and still working.", names=MOONCRAFT),
    ),
    # ---------------------------------------------------------------- the lesson
    *passage(
        Line("e1", "The first lander had a very good plan. The second one also had a plan for the day the plan goes wrong.", 0.8),
        Line("e2", "So before your next big day, don't only ask what has to go right. Ask, what will I do if it doesn't?", 1.7),
    ),
    *passage(Line("e3", "So tell me. What did you choose, A, or B?", 0.9)),
    *passage(Line("e4", "Our next film is about the last flight of Kulpuhnah Chaavla, and an email that was never sent.", 1.2,
             "Our next film is about the last flight of Kalpana Chawla, and an email that was never sent.", names=KALPANA)),
]
