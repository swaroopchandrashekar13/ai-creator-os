"""What YouTube asks for besides the film: the title, the question for the comments, hashtags, tags, playlists and the Hindi texts.

They stand in films/<film>/youtube.json, one entry for the film and one for each Short, so that a film has one place for its words and
what is typed into Studio can be compared with it. `photo-doc FILM --texts` puts everything that has to be pasted into one file."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .produce import Film

CASES = "https://www.youtube.com/playlist?list=PLK92hM3Q2yXI"  # the playlist Engineering Investigations: only films in which the viewer decides
SUBSCRIBE = "https://www.youtube.com/@fatalflawsdocs?sub_confirmation=1"
WORDS = {"en": ("More cases where you decide", "Subscribe for the next case", "."),
         "hi": ("ऐसे और केस, जिनमें फ़ैसला आपका है", "अगले केस के लिए सब्सक्राइब कीजिए", "।")}
TITLE, DESCRIPTION, TAGS = 100, 5000, 500  # what YouTube takes, in characters


def card(film: Film) -> dict:
    """The entry of this film or Short, or nothing for a film that has no youtube.json yet."""
    path = Path(__file__).parent / "films" / film.name / "youtube.json"
    return json.loads(path.read_text(encoding="utf-8")).get(film.suffix[1:] or "film", {}) if path.exists() else {}


def invitation(film: Film, entry: dict, language: str = "en") -> list[str]:
    """What the viewer can do now. It stands before the sources, because YouTube folds a description after its first lines.
    Links in the description of a Short cannot be tapped, so a Short gets none."""
    if not entry:
        return []
    more, subscribe, stop = WORDS[language]
    ask = entry["ask"] if language == "en" else entry[language]["ask"]
    return [ask, *([subscribe + stop] if film.short else [f"{more}: {CASES}", f"{subscribe}: {SUBSCRIBE}"]), ""]


def hashtags(entry: dict) -> list[str]:
    """YouTube shows the first three above the title."""
    return ["", " ".join("#" + h for h in entry["hashtags"])] if entry.get("hashtags") else []


def tag_room(tags: list[str]) -> int:
    """How much of the 500 characters the tags take: YouTube puts quote marks around a tag with a space and a comma between two tags."""
    return sum(len(t) + 2 * (" " in t) for t in tags) + max(0, len(tags) - 1)


def hindi(film: Film, entry: dict, description: str) -> dict:
    """The Hindi title and description. The sources and credits stay in English: they are names and addresses, and the licences ask for them
    under every version of the text."""
    words = entry["hi"]
    times = re.findall(r"^(\d+:\d\d) ", description, re.M)
    chapters = [f"{t} {name}" for t, name in zip(times, words.get("chapters", []), strict=True)]
    text = "\n".join([words["description"], "", *invitation(film, entry, "hi"), *([*chapters, ""] if chapters else []), description[description.index("Sources\n"):]])
    return {"title": words["title"], "description": text.strip()}


def sheet(film: Film, description: str) -> dict:
    """Everything that is typed into Studio for this film or Short."""
    entry = card(film)
    if not entry:
        raise ValueError(f"films/{film.name}/youtube.json has no entry for {film.suffix[1:] or 'the film'} yet.")
    return {"title": entry["title"], "description": description.strip(), "tags": entry["tags"], "playlists": entry.get("playlists", []),
            "hi": hindi(film, entry, description)}
