"""Fatal Flaws Studio's rules, used inside the pipeline.

The Fatal Flaws Studio plugin (1.1.0, plugins/fatal-flaws-studio-*.plugin in the project folder) carries the channel's
production playbook as skills. This module turns four of them into code the pipeline runs on every video:

* shorts-series: every Short opens with what happened and stands on its own. On Fatal Flaws, Shorts that opened with
  the event kept 57% of viewers against 14% for ones that opened on a setup, a recap or a promise
  (docs/FATAL_FLAWS_28_DAYS.md). `standalone_problems` checks a Short's plan before anything is voiced.
* research-pack: an evidence ledger per run (`evidence_ledger`), with single-source claims and claims that rest only
  on secondary sources marked, and a rights list of every asset (`rights_csv`).
* check-film: picture and caption checks on the rendered file (`film_checks`): black intervals, frozen holds, and
  captions that are too fast to read, flash by, overlap or run past the end. They warn; they don't block.
* thumbnail-lab: a headline of 1-5 words with no absolute claims (`headline_problems`), and phone-size previews at 320
  and 160 pixels wide (`phone_previews`) to judge each thumbnail where most viewers see it.

The style of the Shorts series is a setting (`shorts_style`): "standalone" (the default, the plugin's rule) or
"cliffhanger" (the earlier strategy v2 format: recap, an open question at the end and "Part n tomorrow").
"""
from __future__ import annotations

import csv
import io
import re
import subprocess
from pathlib import Path

from .config import get_settings

STANDALONE = "standalone"
CLIFFHANGER = "cliffhanger"
STYLES = (STANDALONE, CLIFFHANGER)


def shorts_style() -> str:
    style = str(get_settings().shorts_style or "").strip().lower()
    return style if style in STYLES else STANDALONE


def standalone(style: str | None = None) -> bool:
    """A series or Short keeps the style it was written in (its "style" field); new ones follow the setting."""
    return (style if style in STYLES else shorts_style()) == STANDALONE


# --------------------------------------------------------------------------- shorts-series
# A line that only makes sense after another video, or promises one.
REFERS_ELSEWHERE = re.compile(
    r"\b(part (one|two|three|1|2|3)\b|previously|last time|as (we|you) saw|in the (last|previous|next) (video|short|part|episode)"
    r"|next (part|time|short|episode)|tomorrow|stay tuned|to be continued|watch (part|the next))", re.I)
# An opening that sets up instead of saying what happened.
SETUP_OPENER = re.compile(
    r"^(picture (a|an|the|this)|imagine|to understand|let's go back|let me|before we|have you ever|what if|did you know"
    r"|ever wondered|here's (the|a|what|why|how)|this is the story|in this (video|short)|welcome)\b", re.I)


def opening_problem(line: str) -> str | None:
    """Why a Short's first spoken line doesn't say what happened, or None when it does."""
    line = " ".join(str(line or "").split())
    if not line:
        return "has no first line"
    if line.endswith("?"):
        return "opens with a question. Open with what happened instead, then ask"
    if SETUP_OPENER.match(line):
        return "opens with a setup. Open with what happened"
    if REFERS_ELSEWHERE.search(line):
        return "opens by pointing to another video. It has to stand alone"
    return None


def standalone_problems(part: dict) -> list[str]:
    """What keeps one Short from opening with what happened and standing on its own."""
    n = part.get("part") or ""
    tag = f"part {n} " if n else ""
    out = []
    first = part.get("hook") or ((part.get("lines") or [""])[0])
    if why := opening_problem(first):
        out.append(f"{tag}{why}")
    payoff = " ".join(str(part.get("payoff") or "").split())
    if not payoff:
        out.append(f"{tag}needs a closing line that answers its own question")
    elif payoff.endswith("?"):
        out.append(f"{tag}ends on an open question. End on the answer, so it stands alone")
    for line in [part.get("hook"), *(part.get("lines") or []), payoff]:
        if line and REFERS_ELSEWHERE.search(str(line)):
            out.append(f"{tag}refers to another video ({str(line)[:50]!r}). Each Short must make sense on its own")
            break
    return out


SERIES_RULE = (
    "Every part is a complete Short on its own, and the first one a viewer sees could be any of them. On this channel, "
    "Shorts that open with what happened kept 57% of viewers; ones that open on a setup or recap kept 14%. So: the hook "
    "says what happened in plain words (an event, not a question, not 'imagine', no date card). lines[0] gives the "
    "first answer. Use at most 18 words for hook plus first answer. Cite its supporting fact FIRST. 'payoff' is the last "
    "spoken line: a statement that answers the part's own question, never a new question. No recap and no reference "
    "to another part or video ('part 2', 'previously', 'tomorrow', 'as we saw'). Part 1 shows what failed and how. "
    "Part 2 shows a documented warning or decision. Part 3 shows the final chain of events. "
    "'title' reads 'Story: Question?' (story first, then the question the part answers, under 70 characters, no channel "
    "name and no part number). 'hook' is at most 16 words; 'lines' are 2-4 short spoken sentences. The app adds no "
    "ending of its own."
)
SERIES_SCHEMA_PART = {"title": "Vajont Dam: How Did the Valley Flood If the Dam Held?", "hook": "What happened, in a few words.",
                      "lines": ["Spoken line."], "payoff": "The answer, as a statement.", "fact_ids": ["f1"]}


# --------------------------------------------------------------------------- research-pack
NUMBER = re.compile(r"\d")
STRONG = {"primary", "official", "academic", "peer-reviewed"}


def ledger_rows(verified: dict) -> list[dict]:
    """One row per verified claim: what it says, its sources, and how much weight it can carry."""
    srcs = {s["id"]: s for s in verified.get("sources", [])}
    rows = []
    for f in verified.get("facts", []):
        cited = [srcs[s] for s in f.get("sources", []) if s in srcs]
        kinds = sorted({str(s.get("reliability") or "unknown") for s in cited})
        if len(cited) >= 2:
            weight = "cross-checked"
        elif cited and cited[0].get("reliability") in STRONG:
            weight = "single source (primary)"
        else:
            weight = "single source"
        rows.append({"id": f["id"], "claim": f.get("claim", ""), "number": bool(NUMBER.search(f.get("claim", ""))),
                     "sources": [s.get("url") or s.get("id") for s in cited], "reliability": kinds, "weight": weight,
                     "section": f.get("section") or ""})
    return rows


def evidence_ledger(verified: dict) -> str:
    """evidence.md for the run: the research-pack ledger, single-source numbers listed first for the owner to check."""
    rows = ledger_rows(verified)
    risky = [r for r in rows if r["number"] and r["weight"] != "cross-checked"]
    out = [f"# Evidence ledger: {verified.get('title', '')}", "",
           f"{len(rows)} verified claims. {sum(r['weight'] == 'cross-checked' for r in rows)} rest on two or more sources. "
           f"{len(risky)} numbers rest on one source: check those against a second, independent record before release.", ""]
    if risky:
        out += ["## Numbers on one source", ""] + [f"- **{r['id']}** {r['claim']} ({', '.join(r['sources'])})" for r in risky] + [""]
    out += ["## All claims", "", "| id | claim | weight | sources |", "|---|---|---|---|"]
    for r in rows:
        claim = r["claim"].replace("|", "/")
        out.append(f"| {r['id']} | {claim} | {r['weight']} | {'<br>'.join(r['sources'])} |")
    method = (verified.get("fact_check") or {}).get("method")
    if method:
        out += ["", f"Fact-check method: {method}."]
    return "\n".join(out) + "\n"


def rights_csv(assets: list) -> str:
    """assets.csv: every file the run made or used, with its licence, as research-pack lists them."""
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["path", "kind", "provider", "licence", "commercial use", "proof"])
    for a in assets:
        lic = a.license or {}
        w.writerow([Path(a.path).name, a.kind, a.provider, lic.get("license", ""), lic.get("commercial_use", ""), lic.get("proof_url", "")])
    return buf.getvalue()


# --------------------------------------------------------------------------- check-film
def caption_problems(spans: list[tuple[float, float, str]], duration: float) -> list[str]:
    """Captions too fast to read, too brief to see, overlapping or running past the end, with their times."""
    out = []
    for i, (a, b, text) in enumerate(spans):
        span = b - a
        if span < 0.7:
            out.append(f"{a:.1f}s on screen under 0.7 s")
        elif len(text) / span > 21:
            out.append(f"{a:.1f}s {len(text) / span:.0f} characters a second")
        if i and a < spans[i - 1][1] - 0.001:
            out.append(f"{a:.1f}s overlaps the caption before")
        if b > duration + 0.05:
            out.append(f"{a:.1f}s runs past the end")
    return out


def read_srt(path: str | Path) -> list[tuple[float, float, str]]:
    def sec(x: str) -> float:
        h, m, s = x.replace(",", ".").split(":")
        return int(h) * 3600 + int(m) * 60 + float(s)

    blocks = re.split(r"\n\s*\n", Path(path).read_text(encoding="utf-8").strip())
    out = []
    for b in blocks:
        m = re.search(r"(\d\d:\d\d:\d\d,\d\d\d) --> (\d\d:\d\d:\d\d,\d\d\d)\s*\n(.*)", b, re.S)
        if m:
            out.append((sec(m.group(1)), sec(m.group(2)), " ".join(m.group(3).split())))
    return out


def picture_problems(video: str | Path, ffmpeg: str = "ffmpeg") -> dict:
    """Black intervals over 0.4 s and frozen holds over 2 s, decoded at a small size so it stays quick."""
    proc = subprocess.run([ffmpeg, "-hide_banner", "-nostats", "-i", str(video), "-map", "0:v:0", "-an",
                           "-vf", "scale=256:-2,blackdetect=d=0.4:pix_th=0.07,freezedetect=n=0.0005:d=2", "-f", "null", "-"],
                          capture_output=True, text=True, errors="replace")
    s = proc.stderr
    return {"black": [float(x) for x in re.findall(r"black_start:([\d.]+)", s)],
            "frozen": [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", s)], "decoded": proc.returncode == 0}


def film_checks(video: str | Path, captions: str | Path | None, duration: float, kind: str) -> list[dict]:
    """check-film's measured checks, as warnings: a hold or a fade can be deliberate, so a person decides."""
    pic = picture_problems(video)
    checks = [{"check": "black_frames", "passed": not pic["black"], "severity": "warn",
               "detail": "none" if not pic["black"] else f"black from {', '.join(f'{t:.1f}s' for t in pic['black'][:6])}"},
              {"check": "frozen_picture", "passed": not pic["frozen"], "severity": "warn",
               "detail": "none" if not pic["frozen"] else f"picture holds still from {', '.join(f'{t:.1f}s' for t in pic['frozen'][:6])}"
               + (" (diagrams may hold on purpose)" if kind == "long" else "")}]
    if captions and Path(captions).exists():
        issues = caption_problems(read_srt(captions), duration)
        checks.append({"check": "caption_readability", "passed": not issues, "severity": "warn",
                       "detail": "every caption readable" if not issues else f"{len(issues)} to look at: " + "; ".join(issues[:6])})
    return checks


# --------------------------------------------------------------------------- thumbnail-lab
ABSOLUTE = re.compile(r"\b(never|always|everyone|nobody|100%|proven|proof|guaranteed|shocking|insane|unbelievable)\b", re.I)


def headline_problems(text: str) -> list[str]:
    words = str(text or "").split()
    out = []
    if not 1 <= len(words) <= 5:
        out.append(f"use 1-5 words (has {len(words)})")
    if len(text or "") > 38:
        out.append(f"use at most 38 characters (has {len(text)})")
    if m := ABSOLUTE.search(text or ""):
        out.append(f"'{m.group(0)}' is an absolute claim the evidence may not support")
    return out


def phone_previews(paths: list[str]) -> list[str]:
    """320 and 160 pixel wide copies of each thumbnail, the sizes a phone shows them at, in a phone/ folder beside them
    (so they never show up as thumbnails to choose from)."""
    from PIL import Image

    out = []
    for p in paths:
        src = Path(p)
        (src.parent / "phone").mkdir(exist_ok=True)
        with Image.open(src) as im:
            for w in (320, 160):
                dest = src.parent / "phone" / f"{src.stem}-{w}.jpg"
                im.convert("RGB").resize((w, w * 9 // 16), Image.Resampling.LANCZOS).save(dest, quality=90)
                out.append(str(dest))
    return out
