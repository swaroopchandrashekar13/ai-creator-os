"""The launch itself, before anything went wrong: no picture of the end is used anywhere."""
from ...thumbnail import grade, photo, shade

SOURCE = "Real photo: Challenger, 28 January 1986. NASA"
WORDS = {"en": (("ENGINEERS", (46, 60), 142), ("SAID NO", (46, 210), 142)), "hi": (("इंजीनियरों ने", (40, 76), 138), ("मना किया", (40, 214), 172))}


def picture():
    return shade(grade(photo("challenger", "launch", 4, 4, 1218), 0.86, 1.08, 0, 0.3), "l", 0.55, 0.55)
