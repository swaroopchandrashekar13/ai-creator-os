# Growth tools (vidIQ, TubeAlfred, YouTube Analytics and Social Media skills)

Claude Code skills in `.claude/skills/` use the growth tools on your Claude account for the stages
that happen here:

- `/growth-topic <channel> <idea> | <idea>`: demand and competition. `topic-check` first (free),
  then TubeAlfred keyword ideas, then vidIQ keyword research for 1 to 3 finalists only after your yes.
- `/growth-angle <channel> <topic>`: what ranks now, what it skips, what viewers ask (TubeAlfred).
- `/growth-script <run> <channel>`: hook, structure and Short with the Social Media skills, using
  only verified facts, then `export-story`.

Packaging, render, upload and post-publish review happen in the studio. The full stage plan, the
credit budget and the one-time Windows setup are in yt-automation's
[GROWTH_TOOLS.md](https://github.com/swaroopchandrashekar13/yt-automation/blob/feature/video-pipeline/GROWTH_TOOLS.md).

For Fatal Flaws, which is made here and never in the studio, `/growth-topic` and `/growth-angle` work
the same way; the title and packaging rules stay in [GROWTH_STRATEGY.md](GROWTH_STRATEGY.md).

`.claude/settings.json` makes every vidIQ and TubeAlfred call ask first and blocks vidIQ tools that
change videos, comments or posts. Pipeline runs don't use any of this: their `claude -p` calls run
with no MCP servers and no tools beyond web search.

When working only in this repo (for example on Fatal Flaws), the same setup applies: a claude.ai
login in Claude Code, TubeAlfred signed in on claude.ai, and `/mcp` showing vidIQ.
