"""The place on the Moon, and in the round window the picture in which Shanmuga Subramanian found the lander."""
from ...thumbnail import grade, loupe, photo, shade

SOURCE = "Real pictures of the Moon: NASA/GSFC/Arizona State University"
WORDS = {"en": (("FIND", (42, 130), 210), ("VIKRAM", (42, 352), 215)), "hi": (("विक्रम", (42, 66), 262), ("कहाँ है?", (42, 392), 235))}


def picture():
    near = grade(photo("chandrayaan", "ratio", 696, 871, 800), 0.1, 1.25, -6, 0)
    return loupe(shade(grade(photo("chandrayaan", "region", 560, 80, 1330), 0.2, 1.3, 4, 0.25), "l", 0.55, 0.6), near, 948, 372, 268)
