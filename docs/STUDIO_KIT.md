# Fatal Flaws Studio's rules in Creator OS

The **Fatal Flaws Studio** plugin (version 1.1.0, `plugins/fatal-flaws-studio-1.1.0.plugin` in the project folder) is the
channel's production playbook for Claude: nine skills plus a small local renderer. Creator OS already does what the
plugin's renderer does, at pipeline scale (narration per sentence, original music, Shorts, thumbnails), so it doesn't use
the renderer. It does use four of the skills' rules, in `backend/creator_os/studio_kit.py`, on every video.

| Plugin skill | What Creator OS does with it | Where |
|---|---|---|
| shorts-series | Each Short in the engineer's cut series opens with what happened and stands alone. Checked before voicing. | `episode.py`, script prompt and chat brief in `agents/content.py`, Shorts step in `agents/production.py` |
| research-pack | `evidence.md` and `assets.csv` in the run folder; single-source numbers reported by Compliance. | `agents/distribution.py` (Compliance) |
| check-film | Black frames, frozen picture and caption readability, as warnings in Video QA. | `agents/distribution.py` (Video QA) |
| thumbnail-lab | 320 and 160 px phone previews of each thumbnail; headline notes (1-5 words, 38 characters, no absolute claims). | `agents/production.py` (Thumbnails) |

## Standalone Shorts

On Fatal Flaws, Shorts that opened with the event kept 57% of viewers; ones that opened on a setup, a recap or a promise
kept 14% (docs/FATAL_FLAWS_28_DAYS.md). So with `CREATOR_OS_SHORTS_STYLE=standalone` (the default) every part:

- opens with what happened: the hook is a statement of the event, not a question, not "imagine" or "picture", and not a
  pointer to another video;
- gives the first answer within 18 words, then 2-4 short lines;
- ends on `payoff`, a statement that answers its own question (never an open question), with nothing added by the app;
- never refers to another part or video ("part 2", "previously", "as we saw", "tomorrow");
- has a title of the form "Story: Question?", with no part number.

The series still has three parts, the series hashtag, its own playlist and the release plan with Related video links;
the pinned comment lists the parts as "More from this story". `CREATOR_OS_SHORTS_STYLE=cliffhanger` brings back the earlier
format (recap, open question, "Part n tomorrow", "Story, Part n/3: Question?"). The style is stored on each series, so a
run already under way keeps the style it was written in.

## The warnings

Video QA's new checks carry `"severity": "warn"`. They are listed with the other checks on the video, but QA passes or
fails on the other checks alone, because a hold or a fade can be deliberate. Look at each one before approving.

## What the plugin does that Creator OS doesn't use

The plugin's own renderer (moving archive stills, original sound beds, captions timed from the take) is for making a film
by hand in a chat, outside the pipeline. Creator OS has its own renderer and its own music. Its captions are already
exact per sentence, because narration is made one sentence at a time.
