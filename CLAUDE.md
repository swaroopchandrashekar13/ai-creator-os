# AI Creator OS

Researches, fact-checks and drafts YouTube documentaries, then exports them as studio stories
(`python -m creator_os.cli export-story ... --channel <slug>`) for The Unseen Years, Hard Light and
Fortune and Folly in `../yt-automation`. It also runs the Fatal Flaws channel by itself, by design;
leave that as it is. See README.md and docs/.

## Rules that always hold
- Uploads default to Private. Don't change defaults for privacy, made-for-kids or altered content.
- Only verified, sourced facts go into a script or an exported story.
- Never commit `.env`, `backend/.env`, `secrets/` or `data/`.
- The pipeline's own LLM steps run `claude -p` with no MCP servers (and no tools beyond web search in research), so growth tools are
  never used by automated runs. Keep it that way.

## Tests
From `backend/`: `pytest -q` (on the shared Windows venv: `..\..\yt-automation\.venv\Scripts\python -m pytest -q`).

## Growth tools
Topic, angle and script skills live in `.claude/skills/` here: `/growth-topic`, `/growth-angle`,
`/growth-script`. Packaging and post-publish review live in yt-automation. The plan for which tool
is used where, and the setup, are in docs/GROWTH_TOOLS.md. Never call a vidIQ tool without telling
the user the cost and getting their yes.
