# Architecture

## Overview

```
 React dashboard (13 pages)  ──HTTPS + owner token──►  FastAPI (api/main.py)
                                                          │
                          run queue (runs table) ◄────────┤──► APScheduler (off by default)
                                   │
                           Worker thread (one run at a time; rendering is CPU-bound)
                                   │
                    LangGraph StateGraph  "CEO Orchestrator"  (orchestrator/graph.py)
                    SQLite checkpoint after every step  ·  pause/cancel gate before every step
                                   │
 discover_topic → research → fact_check → write_script → storyboard → quality_gate ─┬─► voice → keyframes
      → render_scenes → edit_video → shorts → thumbnails → seo → register_videos      └─► (retry script once, LLM only)
      → video_qa → compliance → await_approval (interrupt) ─► publish (YouTube Data API)
                                                       └────► END (rejected)
```

Every step is an **Agent** (`agents/base.py`) with: a responsibility, a system
prompt, Pydantic input and output schemas, a permission set, a retry policy with
exponential backoff, a timeout, an `agent_runs` row per attempt (input, output,
error, provider calls, duration), and key/value memory. `NonRetryable`, budget and
permission errors stop immediately; everything else is retried.

## The 22 agents

| Spec agent | Module / class | Status |
|---|---|---|
| CEO Orchestrator | orchestrator/graph.py | active |
| Topic Discovery | content.TopicDiscoveryAgent | active |
| Research | content.ResearchAgent | active (seed packs offline; Gemini + Google Search grounding when a key is set) |
| Fact Checking | content.FactCheckingAgent | active (citation audit offline; grounded re-check with Gemini) |
| Scriptwriting | content.ScriptwritingAgent | active (LLM, or composes from verified narration offline) |
| Storyboard | content.StoryboardAgent | active |
| Content Quality | content.ContentQualityAgent + distribution.VideoQAAgent | active |
| Image Generation | production.ImageGenerationAgent | active (procedural key frames) |
| Video Generation | production.VideoGenerationAgent | active (motion-graphics renderer) |
| Voice Generation | production.VoiceGenerationAgent | active (Kokoro-82M, espeak-ng fallback) |
| Video Editing | production.VideoEditingAgent | active |
| Shorts Generation | production.ShortsGenerationAgent | active |
| Thumbnail Generation | production.ThumbnailGenerationAgent | active |
| SEO | distribution.SEOAgent | active |
| Compliance | distribution.ComplianceAgent | active |
| YouTube Publishing | distribution.YouTubePublishingAgent | partial: mock-tested, not yet live |
| Analytics | distribution.AnalyticsAgent | partial: needs uploads |
| Growth Optimization | distribution.GrowthOptimizationAgent | partial: rules only |
| Niche Discovery | – | planned |
| Market Research | – | planned |
| Competitor Intelligence | – | planned |
| Content Strategy | – | planned |

## Providers (fallback chains, `providers/`)

- **LLM**: Gemini (REST, JSON mode, Google Search grounding) → OpenRouter → Bedrock (Converse) → offline composer.
- **Voice**: Kokoro-82M ONNX on CPU (Apache-2.0) → espeak-ng.
- **Images/video**: original procedural motion graphics (PIL + ffmpeg): title, chapter, big stat, timeline, compare, flow, bars, quote, dot map, wave, orbit scenes. No stock or third-party footage.
- **Music**: procedural score generated per video (original work).

Every asset gets a licence record (`assets.license`) that Compliance checks.

## Media pipeline

Narration is synthesised per sentence, so caption timings are exact. Scenes render
in parallel processes (`render_workers`), are concatenated losslessly, then mixed
with music (sidechain ducking) and normalised to −14 LUFS (target true peak −1.5 dBTP; QA rejects anything above −0.5).
Shorts are vertical 1080×1920 with word-by-word captions in a safe area below the
visuals, and are written to stand alone. QA checks resolution, frame rate, duration,
loudness, peak, dead air and caption sync on the rendered files.

## Data

SQLAlchemy models (`db.py`), SQLite by default, PostgreSQL by URL:
channels, niches, competitors, runs, topics, research_sources, scripts, assets,
videos, publications, agent_runs, cost_entries, compliance_reports,
analytics_snapshots, secrets (encrypted), settings. Media goes to the local data
directory or S3 (`storage.py`).

## Reliability

- Checkpoint after every step; a crashed or paused run resumes where it stopped.
- On restart, runs that were `running` are re-queued and resume from the checkpoint.
- Uploads are idempotent: a `publications` row with key `upload:<video_id>` is
  written before the upload; a retry of an uploaded video returns the existing
  YouTube id; a retry of an interrupted upload first looks for the video on the
  channel and stops rather than risk a duplicate if it can't check.
- Resumable uploads retry 5xx and network errors with backoff.
