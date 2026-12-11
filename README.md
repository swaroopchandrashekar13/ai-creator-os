# AI Creator OS

A multi-agent system that researches, writes, produces and (after your approval)
uploads YouTube videos and Shorts. Python + LangGraph + FastAPI, React dashboard,
official YouTube Data API only.

**Status: first milestone prototype.** The pipeline goes from topic to a finished
long-form video, two Shorts, thumbnails and metadata, checked by QA and
compliance, and then stops for your approval. Upload code is written against the
official API and tested with Google's HTTP mocks; it has not yet run against a
real channel. See `docs/DEVLOG.md` for exactly what has and hasn't been verified.

## Quick start (your own machine)

```bash
# 1. system tools
#    macOS: brew install ffmpeg espeak-ng      Debian/Ubuntu: sudo apt install ffmpeg espeak-ng
# 2. backend
cd backend && python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
../scripts/download_models.sh            # Kokoro voice model (Apache-2.0), ~340 MB
cp ../.env.example .env                  # then fill in OWNER_TOKEN and ENCRYPTION_KEY (see the file)
# 3. dashboard
cd ../dashboard && npm ci && npm run build
# 4. run
cd ../backend && uvicorn creator_os.api.main:app --port 8000
# open http://localhost:8000, enter your owner token in Settings
```

Or with Docker: `docker compose up --build` (see docs/SETUP.md).

Command line: `python -m creator_os.cli run`, `status`, `approve <run_id>`, `reject <run_id>`, `agents`, `upload-sample <folder>` (see docs/OPERATIONS.md).

Claude Desktop: an MCP server (`python -m creator_os.mcp_server`) lets Claude write the scripts with your own Claude plan, no API key (see docs/SETUP.md, 3b).

## Docs

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md): agents, workflow, data model
- [docs/SETUP.md](docs/SETUP.md): Google Cloud / YouTube OAuth, Gemini key, deployment
- [docs/SECURITY.md](docs/SECURITY.md): secrets, auth, what the system will never do
- [docs/COSTS.md](docs/COSTS.md): free-first providers, budgets, auto-pause
- [docs/OPERATIONS.md](docs/OPERATIONS.md): running, approving, recovering, scheduling
- [docs/DEVLOG.md](docs/DEVLOG.md): what was built, tested and found

## Tests

```bash
cd backend && pytest            # 36 tests, ~1 minute (includes one small end-to-end render)
```
