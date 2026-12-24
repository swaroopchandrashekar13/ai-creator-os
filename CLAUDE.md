# AI Creator OS

Researches, fact-checks and makes YouTube documentaries. It runs the Fatal Flaws channel itself, and exports stories to
`../yt-automation` for The Unseen Years, Hard Light and Fortune and Folly.

**Working on Fatal Flaws? Read [docs/HANDOFF.md](docs/HANDOFF.md) first.** It has the current plan, the order of the films and who
does what. Where another document disagrees with it, HANDOFF.md is right.

## Who works where

- The film chat (Claude on claude.ai) makes and edits the videos: `backend/creator_os/photo_doc/` and the branches
  `feature/vajont-flagship` and `film/*`. Don't edit those from here, and don't render or edit videos here.
- Claude Code in VS Code does the rest: code, tests, research packs, numbers. Each job gets its own branch.
- Work passes between the two through GitHub: commit, push, say so in HANDOFF.md.

## Rules that always hold

- Swaroop publishes. Don't upload, publish, schedule, rename, unlist or delete a video, and don't approve a run for him.
- Don't merge into `main`, spend money or turn on paid calls without his yes for that one thing.
- Only checked facts with a source go into a script. Say plainly what a picture shows, and never pass off an AI picture as a record.
- Never commit `.env`, `backend/.env`, `secrets/` or `data/`. This repository is public: no private contact details either.
- Never say code works unless you ran it. Show the output.

## Tests

From `backend/`: `python -m pytest -q` (on the shared Windows environment:
`..\..\yt-automation\.venv\Scripts\python -m pytest -q`). The photo-doc tests skip themselves when their packages are missing.
