# The engineer's cut (Fatal Flaws, from 28 Dec 2026)

Growth strategy v2 ("Four channels: subscriber growth strategy v2") moves Fatal Flaws from 4-6 minute videos with two
standalone Shorts to two 12-20 minute episodes a week, each cut into a three-part cliffhanger Shorts series that ends by
handing viewers to the full episode. This is the default for this app's own channel. Studio runs from yt-automation (Hard
Light, The Unseen Years, Fortune and Folly) get the same shape when their channel profile asks for it (see "Studio channels"
below); a profile without it keeps the classic format.

Switch back for one run with `"episode_format": "classic"` in `POST /api/runs`, or for every run with
`CREATOR_OS_EPISODE_FORMAT=classic`. The format is fixed on a run when it is created, so a settings change never changes a
run that is already under way.

## The episode

1,800 to 3,000 words of narration (12-20 minutes at 150 words a minute), in six parts:

1. **The decisive moment.** The number or decision that made the outcome inevitable, in the first 30 seconds.
2. **The mechanism.** The numbers worked through: a ratio, a margin, a speed, a comparison.
3. **The warnings.** Who saw it coming, what they said, how they were overruled; the last hours.
4. **What would you have done?** The viewer in the decision-maker's place, asked in so many words.
5. **What changed.** The rule, standard or practice that exists because of it.
6. **Sources.** Added by the app from the verified source list, said once and listed on screen.

The quality gate sends a script back (once) if it is short of 1,800 words or over 3,300, the parts are missing or out of
order, there is no figure in the first 75 words, the mechanism has no numbers, or the viewer is asked nothing. Live research
asks for at least 40 facts. Video QA fails a rendered episode under 10 minutes.

## The Shorts series

Three parts (two for a thin story), each 25-35 seconds, posted on three days in a row:

| Part | What it tells | Opens with | Ends with |
|---|---|---|---|
| 1 | The decisive moment, without the why | The most surprising fact as a question | Its question, then "Part 2 tomorrow." |
| 2 | The warnings | "PART 2 OF 3" on screen and a one-line recap | Its question, then "Part 3 tomorrow." |
| 3 | The last hours, stopping before the explanation | "PART 3 OF 3" and a recap | Its question, then "The full story is linked below." |

Titles read "Vajont Dam, Part 2/3: Who Saw the Mountain Moving?". Every part carries the series hashtag (Warned for Years:
Dams is #WarnedForYears; the other series' hashtags in `episode.SERIES` are suggestions) and the order of the series as the
comment to pin. A part that can't be made stops the run, because a missing part breaks the chain.

## Publishing by hand: the release plan

Uploads stay Private until the YouTube API audit, and YouTube has no API for a Short's Related video, so each run writes
`release_plan.md` (and `release_plan` in the episode's metadata) with the days and the steps, on the next Tuesday or Friday
at 8:30 PM IST (`CREATOR_OS_EPISODE_DAYS`, `_TIME`, `_TIMEZONE`):

- Day 1: publish the episode and Part 1; set Part 1's Related video to the episode; pin the comments.
- Day 2: publish Part 2, Related video to the episode; change Part 1's Related video to Part 2.
- Day 3: publish Part 3, Related video to the episode; change Part 2's Related video to Part 3.

Related video links are set in YouTube Studio on a desktop, need advanced features on the channel, and the target must be
public or unlisted.

## Not built yet

- Your own recorded narration in place of the AI voice (strategy v2 asks for a human voice before the YPP application).
- The teaser Short for the next episode.
- Per-episode diagram specs (for example a load calculation drawn as a diagram).
- Scheduling on the fixed days: the scheduler is off by default and its long-form job runs Monday and Thursday.

## The first episode: Vajont

`seed/knowledge/vajont-dam.json` holds 43 facts from Genevois and Ghirotti (2005), Italy's Civil Protection Department,
ASDSO's case study and Wikipedia, and the three-part series. Before it goes out, check every number against the Italian
parliamentary inquiry and the trial records, as the strategy asks. Make it with
`POST /api/runs {"topic_slug": "vajont-dam"}`.

## Studio channels: the series cut

A studio channel's profile in yt-automation (`channels/<slug>.yaml`) asks for this format with an `episode:` block, which the
studio sends with every script request:

```yaml
episode:
  format: series                  # or classic
  wedge: "the minutes that mattered: what one person knew at each moment and what they decided"
  parts:                          # the channel's own words for any of the six parts; the keys stay the same
    moment: "Inside the worst minute, with the clock time"
  series:                         # name, hashtag and the words that place a story in it; no match = the first
    - {name: "Out of Fuel, Out of Options", hashtag: "#OutOfFuel", words: [fuel, glider, engines]}
```

The script is then written in the channel's own voice (about, tone, opening, ending) with the six parts in place of its
classic structure, at 1,800-3,000 words, with a three-part Shorts series. Research asks for 40 facts with a brief that isn't
about engineering. The quality checks are the engineer's cut's. The studio export (`studio_export.py`) writes the parts into
story.yaml as `short_only` scenes with `part: 1`, `2` or `3`, and the series' titles and hashtag under `series:`; Parts 2
and 3 open on a "PART n OF 3" title card with the recap, and every part ends on its end line. If a part's line has no
source, the whole series is left out and the story says why in its header. The studio renders the parts and writes the
release plan.
