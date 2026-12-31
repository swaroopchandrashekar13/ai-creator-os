"""From a script to a finished film, in steps that are skipped when nothing they depend on has changed.

    voice -> timeline -> sound -> shots -> film

Every shot is its own file, named by a fingerprint of the drawing code it uses and of the spoken words it hangs on,
measured from the start of the shot. So a new take of line 40 redraws the one shot that line belongs to: the shots after
it only move, they don't change. A run that is stopped leaves finished shots behind and carries on from there."""
from __future__ import annotations

import ast
import hashlib
import importlib
import inspect
import json
import multiprocessing as mp
import os
import re
import subprocess
import symtable
import time
from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from types import ModuleType

from ..config import get_settings
from ..logging_setup import get_logger
from . import narration as nar
from . import publish

log = get_logger("photo_doc.produce")
FPS = 30
ENCODE = ["-c:v", "libx264", "-preset", "faster", "-crf", "21", "-pix_fmt", "yuv420p", "-x264-params", "keyint=60:bframes=2",
          "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-video_track_timescale", "30000", "-threads", "1"]


@dataclass(frozen=True)
class Shot:
    name: str
    start: float  # in the film, seconds
    end: float
    draw: Callable

    @property
    def frames(self) -> int:
        return round((self.end - self.start) * FPS)


@dataclass
class Film:
    """One film folder: films/<name>/ with script.py, shots.py and score.py. Its vertical Shorts live beside them: short_*.py is the
    first (or only) one, short2_*.py the second, and so on."""

    name: str
    short: int = 0  # 0 is the film itself; True still means the first Short
    lang: str = "en"  # "hi": the same pictures with Hindi words on them, told in Hindi (see hindi.py)

    @property
    def suffix(self) -> str:
        return "" if not self.short else "-short" if self.short == 1 else f"-short{int(self.short)}"

    def module(self, part: str) -> ModuleType:
        return importlib.import_module(f"{__package__}.films.{self.name}.{self.suffix[1:] + '_' if self.short else ''}{part}")

    def module_of(self, part: str) -> ModuleType:
        """A file that the film and its Shorts share."""
        return importlib.import_module(f"{__package__}.films.{self.name}.{part}")

    @property
    def lines(self) -> list[nar.Line]:
        return self.module("script").LINES

    def open(self, tl: dict) -> ModuleType:
        """Set the picture size and the word times, then load the drawings."""
        from . import hindi, kit

        size = getattr(self.module("script"), "SIZE", (1920, 1080))
        fresh = kit.configure(*size)
        kit.use_timeline(tl)
        shots = self.module("shots")
        if self.lang == "hi":
            m = self.module_of("hindi")
            hindi.write_in(_words(self.name, m))
        else:
            hindi.write_in(None)
        return importlib.reload(shots) if fresh and getattr(shots, "W", size[0]) != size[0] else shots

    def plan(self, tl: dict) -> list[Shot]:
        """Cut the film: a shot starts a moment before the line it belongs to and lasts until the next one starts."""
        m = self.open(tl)
        first = {x["id"]: x["start"] for x in tl["lines"]}
        starts = [round(max(0.0, first[i] - lead) * FPS) / FPS for i, lead, _ in m.SHOTS]
        starts[0] = 0.0
        ends = [*starts[1:], round((tl["total"] + m.TAIL) * FPS) / FPS]
        return [Shot(f.__name__, a, b, f) for (_, _, f), a, b in zip(m.SHOTS, starts, ends)]


@lru_cache(maxsize=8)
def _words(name: str, m: ModuleType):
    from . import hindi

    return hindi.Words(m.SHOWN, m.PATTERNS, m.AS_IT_IS)


def shorts(name: str) -> list[int]:
    """The numbers of the Shorts that a film has."""
    found = (re.fullmatch(r"short(\d*)_script", p.stem) for p in (Path(__file__).parent / "films" / name).glob("short*_script.py"))
    return sorted(int(m[1] or 1) for m in found if m)


def digest(*parts: object) -> str:
    return hashlib.sha256(json.dumps(parts, sort_keys=True, default=str).encode()).hexdigest()[:14]


def _outside(table: symtable.SymbolTable) -> set[str]:
    """Names a function uses that are not its own."""
    return {x.get_name() for x in table.get_symbols() if x.is_global()}.union(*(_outside(c) for c in table.get_children()))


@lru_cache(maxsize=16)
def _statements(source: str) -> list[tuple[set[str], set[str], str]]:
    """A file's top-level statements: the names each one makes or alters, the names it uses, and its text."""
    functions = {c.get_name(): _outside(c) for c in symtable.symtable(source, "shots", "exec").get_children()}
    named = lambda *nodes: {n.id for x in nodes for n in ast.walk(x) if isinstance(n, ast.Name)}
    through = lambda x: {n.attr for n in ast.walk(x) if isinstance(n, ast.Attribute)}  # `g.car(...)` leans on `car` of the shared board
    found = []
    for x in ast.parse(source).body:
        text = ast.get_source_segment(source, x) or ""
        if isinstance(x, ast.FunctionDef):
            found.append(({x.name}, functions[x.name] | named(x.args, *x.decorator_list) | through(x), text))
        elif isinstance(x, ast.ClassDef):  # it only makes itself; counted as altering what it mentions, a new class would redraw every film
            found.append(({x.name}, named(x) - {x.name}, text))
        elif isinstance(x, (ast.Assign, ast.AnnAssign, ast.AugAssign)):  # `a.b = c` alters a, so its targets count whole
            found.append((named(*(x.targets if isinstance(x, ast.Assign) else [x.target])), named(x), text))
        elif not isinstance(x, (ast.Import, ast.ImportFrom)):  # a loop or a call can alter anything it mentions
            found.append((named(x), named(x), text))
    return found


def code_of(name: str, *sources: str) -> list[str]:
    """The text of a function and of everything it leans on in these files, however indirectly. Nothing else in them can change what it draws."""
    parts = [p for s in sources for p in _statements(s)]
    wanted, used = {name}, set()
    while new := {i for i, (makes, _, _) in enumerate(parts) if i not in used and makes & wanted}:
        used |= new
        wanted = wanted.union(*(parts[i][1] for i in new))
    return [parts[i][2] for i in sorted(used)]


def fingerprint(film: Film, tl: dict, shot: Shot) -> str:
    """What this shot looks like: its own code, the code it leans on, and its cues relative to its first frame."""
    from . import kit

    m = film.module("shots")
    code = code_of(shot.name, *(inspect.getsource(b) for b in m.__dict__.get("BASED_ON", ())), inspect.getsource(m))
    ids = set(re.findall(r'"([a-z]+\d+[a-z]?)"', inspect.getsource(shot.draw)))
    cues = [[x["id"], round(x["start"] - shot.start, 2), round(x["end"] - shot.start, 2), x["words"]] for x in tl["lines"] if x["id"] in ids or
            (getattr(m, "CAPTIONED", False) and x["end"] > shot.start and x["start"] < shot.end)]
    if film.lang == "hi":
        from . import hindi

        words = film.module_of("hindi")
        seen = json.dumps(code, ensure_ascii=False, default=str)
        shown = {a: b for a, b in words.SHOWN.items() if a in seen}  # a new word draws only the shots again that show it
        code = [*code, "hi", shown, words.PATTERNS, [inspect.getsource(x) for x in (hindi.Words, hindi._sprite, hindi._fitting, hindi._width)]]
    return digest(code, inspect.getsource(kit), cues, shot.frames, kit.W, kit.H)


def draw(film: Film, tl: dict, shot: Shot, j: int):
    """Frame j of a shot, in the shot's own time, so where the shot sits in the film cannot change how it looks."""
    from . import kit

    kit.use_timeline(tl, shot.start)
    return shot.draw(j / FPS, 0.0, shot.end - shot.start, j)


def frames_in(video: Path) -> int:
    """How many pictures a finished file holds; 0 if it can't be read. A file that merely exists proves nothing."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(video)],
                       capture_output=True, text=True)
    return int(r.stdout.strip()) if r.stdout.strip().isdigit() else 0


def _render(job: tuple) -> dict:
    film, tl, k, out = job
    import cv2

    shot = film.plan(tl)[k]
    out = Path(out)
    part = out.with_name(f"{out.stem}.{os.getpid()}.part.mp4")  # its own name, so two runs can never write into one file
    h, w = draw(film, tl, shot, 0).shape[:2]
    t0, boss = time.time(), os.getppid()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv", *ENCODE, str(part)], stdin=subprocess.PIPE)
    for j in range(shot.frames):
        if os.getppid() != boss:  # the run was killed: don't go on drawing for nobody
            p.kill()
            part.unlink(missing_ok=True)
            raise SystemExit(1)
        p.stdin.write(cv2.cvtColor(draw(film, tl, shot, j), cv2.COLOR_BGR2RGB).data)
    p.stdin.close()
    if p.wait() or frames_in(part) != shot.frames:
        part.unlink(missing_ok=True)
        raise RuntimeError(f"{shot.name} came out incomplete")
    os.replace(part, out)
    return {"shot": shot.name, "frames": shot.frames, "seconds": round(time.time() - t0, 1)}


def shots(film: Film, tl: dict, folder: Path, workers: int = 0) -> list[Path]:
    """Draw whatever isn't on disk yet. A shot that fails is tried once more before the run gives up."""
    folder.mkdir(parents=True, exist_ok=True)
    plan = film.plan(tl)
    files = [folder / f"{s.name}-{fingerprint(film, tl, s)}.mp4" for s in plan]
    todo = sorted((k for k, f in enumerate(files) if not f.exists() or frames_in(f) != plan[k].frames), key=lambda k: -plan[k].frames)
    print(f"{len(plan) - len(todo)} of {len(plan)} shots are up to date, drawing {len(todo)}")
    for attempt in (1, 2):
        if not todo:
            break
        jobs = [(film, tl, k, str(files[k])) for k in todo]
        with mp.get_context("spawn").Pool(min(len(jobs), workers or max(1, os.cpu_count() or 1))) as pool:
            results = [(k, pool.apply_async(_render, (j,))) for k, j in zip(todo, jobs)]
            todo = []
            for k, r in results:
                try:
                    d = r.get()
                    print(f"  {d['shot']:12} {d['frames']:5} frames  {d['seconds'] / max(1, d['frames']):.3f} s each", flush=True)
                except Exception as e:  # noqa: BLE001  one bad shot must not throw away the good ones
                    log.warning("shot failed", extra={"data": {"shot": plan[k].name, "attempt": attempt, "error": str(e)[:400]}})
                    todo.append(k)
    if todo:
        raise RuntimeError("Could not draw: " + ", ".join(plan[k].name for k in todo))
    return files


def sound(film: Film, tl: dict, folder: Path) -> Path:
    from . import sound as snd

    film.open(tl)
    score = film.module("score")
    out = folder / f"mix-{digest(inspect.getsource(score), inspect.getsource(snd), tl)}.wav"
    if not out.exists():
        plan = film.plan(tl)
        snd.master(score.build({s.name: (s.start, s.end) for s in plan}, plan[-1].end), tl, plan[-1].end, out, getattr(score, "STEPS_BACK", 0.82))
    return out


def _credits(photos: list[dict]) -> list[str]:
    """One line for everything that comes from one page. A film that quotes twelve passages of a report, or shows four pictures from one
    article, would otherwise need more room than YouTube gives, and the credits, which come last, would be what gets cut off."""
    pages: dict[tuple, list[str]] = {}
    leaves: dict[tuple, set[int]] = {}
    for p in photos:
        document, _, leaf = p["page"].partition("#page=")
        if leaf and p.get("passage", True):
            leaves.setdefault((document, p["author"], p["licence"]), set()).add(int(leaf))
        else:
            pages.setdefault((p["page"], p["author"], p["licence"]), []).append(p["shows"])
    count: dict[tuple, int] = {}
    for _, author, licence in pages:
        count[author, licence] = count.get((author, licence), 0) + 1
    shared = sorted(who for who, n in count.items() if n > 4)  # nine photographs from one archive: its name once, above them, and last in the list
    lines = [f"- {'; '.join(shows)}: {author}, {licence}, {page}" for (page, author, licence), shows in pages.items() if (author, licence) not in shared]
    for (document, author, licence), found in leaves.items():
        n = [str(k) for k in sorted(found)]
        lines.append(f"- What is printed on page{'s' if len(n) > 1 else ''} {' and '.join([', '.join(n[:-1]), n[-1]] if len(n) > 1 else n)}, enlarged: {author}, {licence}, {document}")
    for who in shared:
        lines += [f"{', '.join(who)}:", *(f"- {'; '.join(shows)}: {page}" for (page, *whose), shows in pages.items() if tuple(whose) == who)]
    return lines


def pictures(film: Film) -> set[str]:
    """The names of the pictures that the film's own code asks for, with or without their ending."""
    m = film.module("shots")
    return set(re.findall(r'"([a-z0-9]+)(?:\.jpg)?"', inspect.getsource(m) + "".join(inspect.getsource(b) for b in m.__dict__.get("BASED_ON", ()))))


def description(film: Film, takes: list[nar.Take], voices: dict[str, nar.Voice], tl: dict) -> str:
    """The text that has to go with the film: chapters, sources, photographs, voice, and what we added."""
    here = Path(__file__).parent / "films" / film.name
    info = json.loads((here / "photos.json").read_text(encoding="utf-8"))
    used = pictures(film)
    photos = _credits([p for k, p in info["photos"].items() if k in used])
    names = sorted({t.voice for t in takes})
    credit = [voices[n].credit or f"Voice: {n}." for n in names]
    ai = ["Narration is a synthetic voice."] if any(voices[n].synthetic for n in names) else []
    first = {x["id"]: x["start"] for x in tl["lines"]}
    chapters = [f"{int(first[i] if k else 0) // 60}:{int(first[i] if k else 0) % 60:02d} {name}"
                for k, (i, name) in enumerate(getattr(film.module("script"), "CHAPTERS", {}).items())]
    entry = publish.card(film)
    return "\n".join([film.module("script").SUMMARY, "", *publish.invitation(film, entry), *([*chapters, ""] if chapters else []),
                      "Sources", *(f"- {s}" for s in info["sources"]), "", "Photographs", *photos, "",
                      getattr(film.module("script"), "DRAWN", "The photographs are real. Lines and labels are drawn on top by us."), *ai, *credit,
                      *publish.hashtags(entry)]) + "\n"


def _in_its_language(film: Film, text: str) -> str:
    """What goes under the video: for the Hindi one the Hindi text, with the times of the Hindi film."""
    entry = publish.card(film) if film.lang == "hi" else None
    return publish.hindi(film, entry, text)["description"] + "\n" if entry else text


def home(film: Film) -> Path:
    p = get_settings().data_dir / "photo-doc" / (film.name + film.suffix + ("" if film.lang == "en" else f"-{film.lang}"))
    p.mkdir(parents=True, exist_ok=True)
    return p


def narrate(film: Film, voices: list[nar.Voice], voice: str, swap: dict[str, str] | None, listen: Callable | None) -> tuple:
    """The takes and their timeline. The film and its Shorts share one drawer of takes, so a line used in both is made once."""
    out = home(film)
    n = nar.Narration(out.parent / film.name / "takes", voices, listen)
    if film.lang == "hi":
        from . import hindi

        takes = hindi.tell(film, n.voice(voice), listen, n.folder / voice)
        tl = nar.timeline(takes, getattr(film.module("script"), "LEAD", 0.35))
        (out / "timeline.json").write_text(json.dumps(tl, indent=1, ensure_ascii=False), encoding="utf-8")
        return n, {"to_make": 0, "usd": 0, "inr": 0.0}, takes, tl
    before = n.estimate(film.lines, voice, swap)
    takes = n.takes(film.lines, voice, swap)
    tl = nar.timeline(takes, getattr(film.module("script"), "LEAD", 0.35))
    (out / "timeline.json").write_text(json.dumps(tl, indent=1), encoding="utf-8")
    return n, before, takes, tl


def texts(film: Film, voices: list[nar.Voice], voice: str, swap: dict[str, str] | None = None, listen: Callable | None = None) -> Path:
    """Write only the words that go with a finished film: its description, and one file with everything that is typed into Studio."""
    n, _, takes, tl = narrate(film, voices, voice, swap, listen)
    text = description(film, takes, n.voices, tl)
    out = home(film)
    (out / f"{out.name}.txt").write_text(_in_its_language(film, text), encoding="utf-8")
    sheet = out / "youtube.json"
    sheet.write_text(json.dumps(publish.sheet(film, text), indent=1, ensure_ascii=False), encoding="utf-8")
    return sheet


def stills(film: Film, voices: list[nar.Voice], voice: str, swap: dict[str, str] | None = None, listen: Callable | None = None,
           count: int = 16) -> Path:
    """A contact sheet of the film, to look at before drawing all of it."""
    import cv2
    import numpy as np

    _, _, _, tl = narrate(film, voices, voice, swap, listen)
    plan, cells = film.plan(tl), []
    end = plan[-1].end
    for k in range(count):
        t = end * (k + 0.5) / count
        shot = next(s for s in plan if s.start <= t < s.end)
        f = draw(film, tl, shot, int((t - shot.start) * FPS))
        cells.append(cv2.resize(f, (f.shape[1] // 3, f.shape[0] // 3), interpolation=cv2.INTER_AREA))
    cols = 4 if cells[0].shape[1] > cells[0].shape[0] else 8
    cells += [np.zeros_like(cells[0])] * (-len(cells) % cols)
    out = home(film) / "stills.jpg"
    cv2.imwrite(str(out), np.concatenate([np.concatenate(cells[k : k + cols], 1) for k in range(0, len(cells), cols)], 0))
    return out


def make(film: Film, voices: list[nar.Voice], voice: str, swap: dict[str, str] | None = None, listen: Callable | None = None,
         workers: int = 0) -> dict:
    """Make the film, or finish one that was stopped, or change one that exists."""
    out = home(film)
    n, before, takes, tl = narrate(film, voices, voice, swap, listen)
    mix = sound(film, tl, out)
    files = shots(film, tl, out / "shots", workers)
    title = out / f"{out.name}.mp4"
    listing = out / "shots.txt"
    listing.write_text("".join(f"file '{f.resolve()}'\n" for f in files))
    part = title.with_name(title.stem + ".part.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(listing), "-i", str(mix), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(part)], check=True)
    os.replace(part, title)
    title.with_suffix(".srt").write_text(nar.subtitles(tl), encoding="utf-8")
    title.with_suffix(".txt").write_text(_in_its_language(film, description(film, takes, n.voices, tl)), encoding="utf-8")
    report = {"film": str(title), "seconds": round(film.plan(tl)[-1].end, 1), "takes_made": before["to_make"], "usd": before["usd"], "inr": before["inr"]}
    (out / "report.json").write_text(json.dumps(report, indent=1))
    return report
