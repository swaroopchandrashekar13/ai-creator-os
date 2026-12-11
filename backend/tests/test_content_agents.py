"""Content agents, each run on its own with the offline providers."""
import json

import pytest

from creator_os.agents import content
from creator_os.agents.common import load_json
from creator_os.db import Topic, session


def _topic(slug="tacoma-narrows-flutter"):
    return content.TopicDiscoveryAgent().run({"preferred_slug": slug}, "t-run")


def test_topic_discovery_scores_and_skips_produced():
    first = content.TopicDiscoveryAgent().run({}, "t-run")
    assert first.score > 0 and first.slug
    with session() as s:
        s.query(Topic).filter_by(slug=first.slug).one().status = "produced"
    second = content.TopicDiscoveryAgent().run({}, "t-run")
    assert second.slug != first.slug


def test_research_fact_check_script_storyboard_quality():
    t = _topic()
    r = content.ResearchAgent().run({"topic_id": t.topic_id, "slug": t.slug, "title": t.title, "angle": t.angle}, "t-run")
    assert r.provider == "seed_pack" and r.n_sources >= 3
    fc = content.FactCheckingAgent().run({"dossier_path": r.dossier_path}, "t-run")
    assert fc.method == "citation_audit" and fc.verified >= 6
    assert all(f["verification"]["sources"] for f in load_json(fc.verified_path)["facts"])
    sc = content.ScriptwritingAgent().run({"topic_id": t.topic_id, "verified_path": fc.verified_path}, "t-run")
    assert sc.word_count >= 250 and sc.provider == "offline_composer"
    sb = content.StoryboardAgent().run({"script_path": sc.script_path, "verified_path": fc.verified_path}, "t-run")
    assert sb.scenes > 5
    q = content.ContentQualityAgent().run({"script_path": sc.script_path, "storyboard_path": sb.storyboard_path}, "t-run")
    assert q.passed, q.issues


def test_fact_check_rejects_weakly_sourced_numbers(tmp_path):
    dossier = {
        "sources": [{"id": "s1", "url": "https://example.org/a", "reliability": "reference"},
                    {"id": "s2", "url": "https://example.gov/b", "reliability": "official"},
                    {"id": "s3", "url": "https://blog.example/c", "reliability": "unreliable"}],
        "facts": [{"id": "ok1", "claim": "The bridge opened in 1940.", "sources": ["s2"]},
                  {"id": "weak", "claim": "It cost 6 million dollars.", "sources": ["s1"]},
                  {"id": "blog", "claim": "Engineers were surprised.", "sources": ["s3"]},
                  {"id": "none", "claim": "Nobody saw it coming.", "sources": []}]
                 + [{"id": f"f{i}", "claim": f"Plain fact {chr(65+i)}.", "sources": ["s1"]} for i in range(6)],
        "_provider": "seed_pack",
    }
    p = tmp_path / "dossier.json"
    p.write_text(json.dumps(dossier))
    out = content.FactCheckingAgent().run({"dossier_path": str(p)}, "t-run")
    assert {r["id"] for r in out.rejected} == {"weak", "blog", "none"}
    assert out.verified == 7


def test_fact_check_refuses_thin_dossier(tmp_path):
    p = tmp_path / "dossier.json"
    p.write_text(json.dumps({"sources": [], "facts": [{"id": "a", "claim": "x", "sources": []}], "_provider": "seed_pack"}))
    with pytest.raises(Exception, match="survived fact-checking"):
        content.FactCheckingAgent().run({"dossier_path": str(p)}, "t-run")


def test_quality_gate_flags_copied_script(tmp_path):
    t = _topic()
    r = content.ResearchAgent().run({"topic_id": t.topic_id, "slug": t.slug, "title": t.title, "angle": t.angle}, "t-run")
    fc = content.FactCheckingAgent().run({"dossier_path": r.dossier_path}, "t-run")
    sc = content.ScriptwritingAgent().run({"topic_id": t.topic_id, "verified_path": fc.verified_path}, "t-run")
    sb = content.StoryboardAgent().run({"script_path": sc.script_path, "verified_path": fc.verified_path}, "t-run")
    script = load_json(sc.script_path)
    for sec in script["sections"]:  # every beat says the same thing: repetitive padding
        for b in sec["beats"]:
            b["text"] = "This is the same sentence said again and again for no reason."
    bad = tmp_path / "script.json"
    bad.write_text(json.dumps(script))
    q = content.ContentQualityAgent().run({"script_path": str(bad), "storyboard_path": sb.storyboard_path}, "t-run")
    assert not q.passed and q.issues
