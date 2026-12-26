"""The lake comes over the wall, and the words are the sheriff's. A real photograph of that Sunday."""
from ...thumbnail import grade, photo, shade

SOURCE = "Real photo: Oroville Dam, 12 February 2017. California Department of Water Resources"
WORDS = {"en": (("THIS IS", (46, 296), 150), ("NOT A DRILL", (46, 428), 192)), "hi": (("यह ड्रिल", (44, 232), 190), ("नहीं है", (44, 436), 210))}


def picture():
    return shade(grade(photo("oroville", "sunday", 470, 180, 1425), colour=1.0, contrast=1.14), "b", 0.55, 0.72)
