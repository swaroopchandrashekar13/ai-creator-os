# Growth data (Phase 1 of the growth agent)

The growth agent learns from each video's results and feeds the lessons into the next videos. Phase 1 collects the
numbers it learns from, for all four channels (Fatal Flaws, Hard Light, The Unseen Years, Fortune and Folly). It reads
only: nothing here uploads, edits, comments or changes a setting on YouTube.

Later phases score videos against their channel's median, write post-mortems and the Monday report, keep a graded
lessons log, and put approved lessons into the briefs. They build on the tables below.

## What is collected, and when

| Data | API | When |
| --- | --- | --- |
| Uploads: title, publish time, length, Short or long (3 minutes or less), privacy | YouTube Data API | Daily |
| Channel days: views, engaged views, watch time, subscribers gained and lost | YouTube Analytics API | Daily, last 30 days |
| Video totals since publication: views, engaged views, watch time, average view duration and percentage, subscribers gained and lost, likes, comments, shares | YouTube Analytics API | Daily until a video is 28 days old, then Mondays |
| Traffic sources (Shorts feed, related video link, search, suggested, end screen, subscribers, ...) | YouTube Analytics API | At checkpoints and on Mondays |
| Retention curve | YouTube Analytics API | At checkpoints and on Mondays |
| New top-level comments, text only (no author names) | YouTube Data API | Daily, videos up to 28 days old |
| Thumbnail impressions and click-through rate | YouTube Reporting API (daily files) | Daily, as files arrive |
| Recipe: what went into a video (topic, series, part, format, title features) | This app's runs; the studio through the API | Daily |

**Checkpoints.** The reads nearest day 2, 7 and 28 after publication (up to 3 days late) are marked `day2`, `day7` and
`day28`, so videos can be compared at the same age.

**Things to know about the numbers.**
- YouTube's analytics lag by a day or two, so a day-2 checkpoint holds less than two full days.
- Since 31 March 2025 a Short's views count every start and replay. Use engaged views to compare Shorts.
- Per-video subscribers count only subscriptions from that video's watch page. Shorts are better judged by the channel's
  daily subscribers and by how many viewers they send to the full episode (traffic source `RELATED_VIDEO` on the episode).
- Retention curves and traffic sources can be empty for videos with very few views. Those reads are kept with what came
  back, and the problem is listed in the channel's last result.
- The Analytics API has no impressions or click-through rate. They come from the Reporting API, which this app asks once
  per channel to start a daily reach report; the first files arrive a day or two later.

## Read-only sign-ins

Each channel connects with its own sign-in that asks only for:

- `youtube.readonly`: view the channel's videos and comments
- `yt-analytics.readonly`: view its analytics and reports

A sign-in that comes back with any other YouTube permission is refused and not saved. These sign-ins are stored
encrypted (`growth_token:<channel id>`) and are separate from the upload sign-in in Settings > YouTube channel:
connecting or disconnecting one never touches the other. Fatal Flaws can be connected too, because nothing here writes.

They use the same OAuth client file and redirect URI as the upload sign-in, so nothing new is needed in Google Cloud
Console except turning on the Reporting API (below).

## Setting it up

1. In Google Cloud Console, in the project that holds your OAuth client: **APIs & Services → Library**, enable
   **YouTube Reporting API** (YouTube Data API v3 and YouTube Analytics API are already on from the upload setup).
2. If the consent screen is in *Testing*, the Google account of each channel must be listed under *Test users*.
3. Start Creator OS and open the dashboard: **Settings → Growth data (read only) → Connect a channel**. On Google's page
   pick the first channel's account and allow viewing. Repeat for each of the four channels.
4. Press **Collect now** once, or turn on the automation schedule (Settings → Automation schedule): the daily
   **Collect YouTube analytics** job reads every connected channel at 05:00 UTC.
5. From the command line: `python -m creator_os.cli growth-status` and `python -m creator_os.cli growth-collect`.

While the consent screen is in *Testing*, Google expires refresh tokens after about 7 days; reconnect, or move the app
to *In production*.

## Settings

| Variable | Default | Meaning |
| --- | --- | --- |
| `CREATOR_OS_GROWTH_DAILY_DAYS` | 28 | Read a video daily until it is this many days old |
| `CREATOR_OS_GROWTH_WEEKLY_WEEKDAY` | 0 | Then once a week on this weekday (0 = Monday, UTC) |
| `CREATOR_OS_GROWTH_MAX_VIDEOS` | 500 | Newest uploads read per channel |
| `CREATOR_OS_GROWTH_COMMENT_DAYS` | 28 | Read comments on videos up to this many days old |
| `CREATOR_OS_GROWTH_COMMENTS_PER_VIDEO` | 100 | Newest comments read per video per day |
| `CREATOR_OS_GROWTH_REACH_REPORTS` | true | Set up and read the Reporting API's daily reach report |

## Cost and quota

All three APIs are free. A daily pass for one channel with about 100 videos costs a few Data API units (uploads lists:
1 unit per 50 videos; comments: 1 unit per video up to 28 days old), well inside the default 10,000 a day. Analytics and
Reporting API reads have their own allowance.

## API

All need the owner token.

| Method and path | What it does |
| --- | --- |
| `GET /api/growth/status` | Connected channels, when each was last read, counts, last errors |
| `POST /api/growth/connect` | Google's sign-in page for one more channel (read only) |
| `POST /api/growth/channels/{id}/disconnect` | Revoke and delete that channel's read-only sign-in; collected numbers stay |
| `POST /api/growth/collect` | Read every connected channel now, in the background |
| `GET /api/growth/videos?channel_id=` | Each video's latest totals, checkpoints, reach and recipe, newest first |
| `GET /api/growth/channels/{id}/days` | The channel's daily numbers |
| `GET /api/growth/comments?channel_id=` | Collected comments, newest first |
| `POST /api/growth/recipes` | Recipes for videos made elsewhere: `{"recipes": [{"youtube_video_id": "...", "channel": "hard-light", "topic": "...", "series": "...", "hook": "..."}]}` |

Recipe fields kept: channel, title, kind, topic, angle, topic_format, episode_format, series, part, of, hook,
thumbnail_style, duration_s, source, story. Others are dropped. Title features (length, question, number, part label)
are added from the title.

## Code

- `creator_os/growth/signin.py`: the read-only sign-in
- `creator_os/growth/collect.py`: the daily pull and `video_cards()`
- `creator_os/growth/recipes.py`: recipes
- Tables: `growth_channels`, `growth_videos`, `growth_snapshots`, `growth_channel_days`, `growth_reach`,
  `growth_report_files`, `growth_comments`, `growth_recipes` (created on start; no migration needed)
- `AnalyticsAgent` (the daily analytics job) runs the pull after its own reads.
- Tests: `tests/test_growth.py` (stand-in Google services, no network)
