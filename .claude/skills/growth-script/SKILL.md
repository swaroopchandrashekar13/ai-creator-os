---
name: growth-script
description: Sharpen a documentary script's hook, structure and Short using the social-media-skills plugin, without adding unchecked facts, then export it to the studio. Use on a Creator OS run or research pack before export-story.
argument-hint: "<run id | run folder | pack.json> <channel slug>"
---

# Hook, structure and Short for a script

Arguments: `$ARGUMENTS`.

1. Read the run's script and its verified facts (the run folder under `data/media/<run>` or the pack
   JSON), and the channel brief in `../yt-automation/channels/<slug>.yaml` (`script`, `length`, `wording`).
2. Use `social-media-skills:hook-writer` for three opening options (first 15 seconds). Each must use
   only facts that are already verified in the run, with their sources.
3. Use `social-media-skills:youtube-long-form` and `social-media-skills:storytelling-and-narrative`
   to check pacing against the channel's length and structure: a promise early, a turn in the middle,
   a payoff that answers the opening.
4. Use `social-media-skills:youtube-shorts` for the Short: one self-contained beat, 20 to 45 seconds.
5. Show the user the three openings and your pick. Change the script only after they choose.
6. Export with `python -m creator_os.cli export-story <source> --channel <slug>` from `backend/`.
   Claims that weren't verified are dropped and listed at the top of the story; never put them back.

No vidIQ or TubeAlfred calls in this skill.
