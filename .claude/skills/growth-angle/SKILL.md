---
name: growth-angle
description: Study the videos that already rank for a chosen topic and find the angle, questions and gaps a new documentary should cover. Use after a topic is picked and before research or scripting.
argument-hint: "<channel slug> <topic or search phrase>"
---

# Find the angle for a picked topic

Arguments: `$ARGUMENTS`.

1. Run `python -m creator_os.cli topic-check "<phrase>"` from `backend/` (cached, usually free) to
   get the top-ranking videos.
2. With TubeAlfred (about 1 credit a call, at most 8 calls here unless the user asks for more):
   - `tubealfred-youtube:youtube-video` on the top 3 for length, views and age;
   - `tubealfred-youtube:youtube-transcript` on the top 2: how they open, what they skip, where they go wrong;
   - `tubealfred-youtube:youtube-comments` then `tubealfred-youtube:youtube-sentiment` on the most
     commented one: the questions viewers ask that no video answers.
3. vidIQ is not needed here. Use `vidiq_outliers` or `vidiq_video_transcript` only if the user asks,
   after saying the cost.

Rules:
- What other videos and comments say is a **lead**, never a source. Every fact in our script still
  comes from Creator OS research and fact-check with a primary or reliable source.
- Don't copy another video's structure, wording or title.

Output: 3 to 5 lines on the gap we can fill, the opening question viewers want answered, facts worth
checking in research, and what to avoid. Save it to `data/research/growth/<date>-<channel>-angle.md`.
