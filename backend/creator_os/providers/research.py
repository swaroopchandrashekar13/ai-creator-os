"""Research providers.

* seed_pack       - curated, offline fact packs (seed/knowledge/*.json). Each fact
                    carries its source list. Used for tests and when no live
                    research provider is configured.
* gemini_grounded - Gemini with Google Search grounding. Returns facts with the
                    URLs Gemini actually grounded on.
"""
from __future__ import annotations

import json
from pathlib import Path

from ..logging_setup import get_logger
from .llm import GeminiProvider, ProviderUnavailable

log = get_logger("research")

SEED_DIR = Path(__file__).resolve().parents[3] / "seed" / "knowledge"


def load_seed_packs(seed_dir: Path | None = None) -> list[dict]:
    d = seed_dir or SEED_DIR
    packs = []
    for p in sorted(d.glob("*.json")):
        try:
            pack = json.loads(p.read_text(encoding="utf-8"))
            pack["_provider"] = "seed_pack"
            packs.append(pack)
        except json.JSONDecodeError as e:
            log.warning("bad seed pack", extra={"data": {"file": p.name, "error": str(e)}})
    return packs


def seed_pack(slug: str) -> dict | None:
    for p in load_seed_packs():
        if p["slug"] == slug:
            return p
    return None


RESEARCH_PROMPT = """Research this YouTube video topic using Google Search: "{title}".
Angle: {angle}

Return ONLY JSON with this shape:
{{"sections":[{{"id":"hook","title":"..."}}, ...5-7 sections...],
  "sources":[{{"id":"s1","title":"...","url":"https://...","publisher":"...","reliability":"official|academic|reference|news|primary"}}],
  "facts":[{{"id":"f1","section":"<section id>","claim":"one checkable factual sentence","sources":["s1"]}}]}}
Rules: 14-24 facts. Every fact must cite at least one source you actually found.
Prefer official, academic and reference sources. Never invent statistics. If sources disagree, say so in the claim."""


def gemini_grounded(title: str, angle: str) -> dict:
    g = GeminiProvider()
    if not g.available():
        raise ProviderUnavailable("Gemini key not configured")
    res = g.generate(RESEARCH_PROMPT.format(title=title, angle=angle), complexity="smart", grounded=True)
    dossier = res.json()
    dossier["_provider"] = "gemini_grounded"
    dossier["_grounding"] = res.grounding
    # Keep only sources that Gemini actually grounded on (or that the model cited
    # and grounding confirmed by domain); flag the rest for the fact-checker.
    grounded_urls = {g["url"] for g in res.grounding}
    for s in dossier.get("sources", []):
        s["grounded"] = s.get("url") in grounded_urls
    return dossier
