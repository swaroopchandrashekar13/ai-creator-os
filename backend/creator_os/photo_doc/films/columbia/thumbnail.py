"""Columbia at the moment of its last launch. The email about it was written on day seven and never sent."""
from ...thumbnail import grade, photo, shade

SOURCE = "Real photo: Columbia, 16 January 2003. NASA"
WORDS = {"en": (("NEVER", (42, 150), 205), ("SENT", (42, 372), 235)), "hi": (("कभी नहीं", (40, 150), 215), ("भेजा", (40, 372), 280))}


def picture():
    return shade(grade(photo("columbia", "liftoff", 60, 250, 1190), 0.92, 1.14, -4, 0.3), "l", 0.80, 0.70)
