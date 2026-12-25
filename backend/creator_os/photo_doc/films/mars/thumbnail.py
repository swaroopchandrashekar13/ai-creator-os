"""The real spacecraft in a round window over the real horizon of Mars: the place where one number was wrong."""
from ...thumbnail import grade, loupe, photo, shade

SOURCE = "Real photographs: Mars Climate Orbiter, 1998, and Mars, 1976. NASA"
WORDS = {"en": (("WRONG", (42, 128), 215), ("NUMBER", (42, 354), 200)), "hi": (("एक ग़लत", (42, 110), 205), ("नंबर", (42, 372), 285))}


def picture():
    near = grade(photo("mars", "arrival", -345, 134, 1800), 0.95, 1.12, 0, 0)
    return loupe(shade(grade(photo("mars", "limb", 60, 0, 1390), 1.0, 1.16, 6, 0.2), "l", 0.45, 0.6), near, 965, 366, 300)
