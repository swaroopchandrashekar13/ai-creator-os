"""Where things are in the finished pictures, in parts of their width and height: scenes/places.json. The film lays its signs, clock hands and water there."""
import json
from pathlib import Path

FILE = Path(__file__).resolve().parents[1] / "places.json"


def note(name: str, what: object) -> None:
    """Keep what other pictures have written."""
    d = json.loads(FILE.read_text()) if FILE.exists() else {}
    d[name] = what
    FILE.write_text(json.dumps(d, indent=1, sort_keys=True) + "\n")
