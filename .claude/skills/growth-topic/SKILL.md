---
name: growth-topic
description: Pick the next video topic for a channel by checking search demand and competition, free checks first and vidIQ only for finalists after the user says yes. Use when choosing or comparing video ideas.
argument-hint: "<channel slug> <idea 1> | <idea 2> | ..."
---

# Pick a topic: demand and competition

Arguments: `$ARGUMENTS` (a channel slug, then ideas separated by `|`).

Channels: `the-unseen-years`, `hard-light` and `fortune-and-folly` have profiles in
`../yt-automation/channels/<slug>.yaml` (read its `topics`, `script` and `length`). Fatal Flaws
(@fatalflawsdocs) is made in Creator OS only and follows `docs/GROWTH_STRATEGY.md`; never send a
Fatal Flaws topic to the studio.

Work in this order and stop as soon as the answer is clear. Cheaper steps first.

1. **Free, always:** turn each idea into the phrase a viewer would type, then run from `backend/`:
   `python -m creator_os.cli topic-check "<phrase 1>" "<phrase 2>"`
   (YouTube Data API quota, 100 units a phrase, cached 14 days in `data/research/`; add `--refresh` only if asked).
2. **TubeAlfred (about 1 credit a call):** for the best three phrases use the
   `tubealfred-youtube:youtube-keyword-ideas` skill to see autocomplete variants and what ranks now.
   At most 5 TubeAlfred calls in this skill unless the user asks for more.
3. **vidIQ (credits, ask first):** only for 1 to 3 finalists, and only after the user says yes in
   their own message. Before asking, say which call and its cost: `vidiq_keyword_research` is about
   5 credits a phrase. Checking the balance with `vidiq_balance` is free; do it first. Never use any
   other vidIQ tool here.

Output, short:
- a table: phrase, demand, competition, what already ranks, room to stand out;
- one recommendation with the reason, and the search phrase the title should be written for;
- what was spent (YouTube quota units, TubeAlfred calls, vidIQ credits).

Save the table to `data/research/growth/<date>-<channel>-topics.md` (git-ignored). Add a topic to
a channel file in yt-automation only when the user asks.
