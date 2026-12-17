# Growth strategy: getting Fatal Flaws videos found

> **Update 2026-12-17.** The channel's first week: Shorts brought ~90% of views but were watched 14 of ~50 seconds; full
> videos got almost none. A scan of the niche's breakouts (last 120 days) showed small channels winning with a name and
> year up front or one specific question, Shorts that open on the action, and full videos of 10-19 minutes. Titles now
> follow those two forms without the " | Fatal Flaws" ending (see DEVLOG). The "hook: name" form below remains allowed.

This is a plan to test, not a promise. YouTube doesn't publish how it weighs its signals, and no title,
thumbnail or tag guarantees views or beats another channel. The plan below is built from real data
(peer channels' public numbers, pulled through the YouTube Data API on 2026-12-14) plus published research,
and most of it now runs automatically in the app.

## 0. Blockers

1. **Visibility.** Uploads were unlisted until 2026-12-14; public publishing is now on and new approvals go out
   public. The 13 videos uploaded before that stay unlisted until switched in YouTube Studio (Content → select →
   Edit → Visibility). Unlisted videos never appear in search, suggested videos or the Shorts feed.
2. **Phone verification.** Every custom thumbnail upload has failed because the channel isn't verified, so
   YouTube shows an automatic frame. Verify at youtube.com/verify.

## 1. What the peers do (real data)

Ten channels in or next to the niche, about 100 recent uploads each. Long videos are over 3 minutes;
"hook + name" means titles like "Hook: Event" or "Hook | Event".

| Channel | Subscribers | Long videos / month | Typical length | Median views | Shorts share | Title length | Hook + name titles |
|---|---|---|---|---|---|---|---|
| Plainly Difficult | 1.1M | 4.0 | 12 min | 239K | 4% | 69 chars | 98% |
| Fascinating Horror | 1.47M | 4.7 | 11 min | 456K | 10% | 65 chars | 100% |
| Brick Immortar | 403K | 0.5 | 31 min | 776K | 19% | 54 chars | 97% |
| Disaster Breakdown | 263K | 1.0 | 36 min | 328K | 6% | 81 chars | 87% |
| Practical Engineering | 4.86M | 2.1 | 18 min | 1.37M | 0% | 34 chars | 0% |
| Real Engineering | 5.13M | 1.3 | 23 min | 1.01M | 52% | 36 chars | 21% |
| Mustard | 2.4M | 0.4 | 12 min | 7.06M | 12% | 39 chars | 30% |
| Mentour Pilot | 2.55M | 3.9 | 44 min | 950K | 60% | 68 chars | 90% |
| Kyle Hill | 2.83M | 2.6 | 17 min | 466K | 47% | 38 chars | 26% |
| The B1M | 4.1M | 7.0 | 17 min | 1.30M | 54% | 44 chars | 2% |

What this shows:

- **Two winning formats.** Disaster-documentary channels (Plainly Difficult, Fascinating Horror, Brick Immortar,
  Disaster Breakdown) nearly always title as *hook, then the event's name*, often with the channel's name at the
  end. Their best videos: "Joints Stuffed With Newspaper: The Ronan Point Disaster" (2.9M), "This Led To The
  Sterile Cockpit Rule: Eastern Airlines 212" (2.4M, 5.4x the channel median), "Ego in Engineering: The Quebec
  Bridge Collapse", "Every Corner Cut Led to 27 Lives Lost". Engineering explainers (Practical Engineering,
  Mustard, Real Engineering) use short curiosity titles instead: "Why Are Beach Holes So Deadly?", "What Happened
  To The Nautilus?", "All Dams Are Temporary". Fatal Flaws sits with the first group, so it uses the hook-first
  format; the curiosity format is worth testing on everyday-engineering topics.
- **Depth wins in this niche.** The closest peers make 11 to 36 minute videos, 1 to 5 a month. Brick Immortar
  posts one every two months and gets a median 776K views at 403K subscribers. Fatal Flaws videos are 4 to 6
  minutes; that's a deliberate difference (one flaw, fast), but longer "deep dive" episodes on the biggest
  stories should be tested.
- **Everyone uses tags and hashtags** (Plainly Difficult, Fascinating Horror: 100%), and the descriptions open
  with a consistent, keyword-rich sentence ("This short documentary tells the story of the 2003 Tangara train
  crash...").
- **Shorts are optional.** The disaster channels barely use them (4 to 19%); the engineering ones lean on them
  (47 to 60%). Shorts here are a cheap way to test hooks and send people to the long video, not the main engine.

### The new competition: other AI channels

Searching the topics turned up brand-new channels ("Collapse Files", "Incident Zero", "Collapse Report",
"Technically True", "The Root Cause", 0 to 67 subscribers) posting the same kind of automated engineering-failure
explainers with titles like "The 47% Calculation Error That Sank A Giant Oil Platform", getting a few hundred
views. Fatal Flaws must not look like them. The difference has to be visible: official sources, a specific flaw
explained properly, a consistent series look, and videos that are watched to the end.

## 2. Picking topics: demand versus competition

`creator-os topic-check "<topic>"` searches YouTube (100 quota units, cached 14 days) and reports the top
results, their views, age and channel size, plus a plain verdict. Results for the current queue and some
candidates:

| Topic | Top video | Median of top 10 | Videos over 1M | Verdict |
|---|---|---|---|---|
| Citicorp Center crisis | 26.6M (Veritasium) | 577K | 4 | proven demand, crowded |
| Silver Bridge collapse | 10.8M | 74K | 3 | proven demand, crowded |
| Apollo 13 oxygen tank | 7.9M (film clips) | 352K | 3 | proven demand, crowded (few real explainers) |
| Ronan Point collapse | 2.9M (Fascinating Horror) | 38K | 3 | proven demand, crowded |
| Challenger O-rings | 1.8M | 72K | 1 | proven demand, room to stand out |
| Tay Bridge disaster | 1.6M | 113K | 1 | proven demand, room to stand out |
| Millennium Bridge wobble | 1.1M (19-year-old clip) | 58K | 1 | proven demand, room to stand out |
| Quebec Bridge collapse | 686K (Brick Immortar) | 14K | 0 | proven demand, room to stand out |
| Teton Dam failure | 1.4M | 85K | 2 | proven demand, crowded by peers |
| Sleipner A platform | 684 | 72 | 0 | little demand (only AI channels) |
| Hartford Civic Center roof | 46K (15 years old) | 99 | 0 | little demand |

Rule of thumb: prefer *proven demand, room to stand out*. Take crowded topics only with a sharply different
angle (one specific flaw nobody else leads with), and skip topics with little demand unless they connect to a
famous one.

## 3. Packaging rules (automatic for every video)

| Part | Rule |
|---|---|
| Title | `<specific hook>: The <event>` in 45 to 68 characters, then " \| Fatal Flaws" when it fits in 80. The hook names the flaw or its consequence; the event name is what people search. At most one acronym in capitals, no clickbait. |
| Competition-aware | Before writing the title, the app looks up the videos already ranking for the topic and tells the model to be clearly different and never reuse their wording. The competing titles are saved with the video's metadata. |
| Format examples | The model sees the peers' best-performing titles (2x or more their channel median, no shouting) as format examples. Refresh with `creator-os peer-research`. |
| Description | First sentence under 150 characters with what happened and the flaw (it shows in search); a second on what the viewer will understand; chapters; official sources; a one-line series pitch; the AI disclosure; 3 hashtags. |
| Hashtags | 2 specific ones and #FatalFlaws. YouTube shows up to 3 and ignores all of them past 60. |
| Tags | 10 to 15 search phrases, including "<event> explained", place, year, field, the channel name. |
| Thumbnail | 2 to 4 big words naming the flaw, one hero visual, no small text; two variants for Test & Compare. |
| Shorts | Hook title under 55 characters + #Shorts; description points to the full video. |
| Script opening | The first two sentences state the consequence and name the flaw the title promised: no greeting, no channel intro. Most viewers who leave do so in the first 30 seconds, and they leave fastest when the opening doesn't match the title and thumbnail. |
| Script ending | What changed afterwards because of the failure (the lesson), which gives viewers something to comment on. |

Videos made before a rule change can be re-packaged while they wait for approval:
`POST /api/runs/<run id>/refresh-seo`.

## 4. Cadence and quality

- A 2026 study of about 10 million channels found more frequent uploads go with faster growth, with no drop at
  the highest rates (correlation, not proof). Daily uploads aren't the risk; weak or repetitive videos are.
- The channel's limit is 10 uploads in 24 hours (about 3 videos with their Shorts). The API quota hasn't been
  the bottleneck.
- YouTube refuses monetization to channels whose videos are mass-produced or repetitive, judging the channel as a
  whole (policy updated July 2025, clarified July 2026). Watch every video before approving, vary openings and
  visuals, keep the original analysis, and consider a human voice later.

## 5. Weekly routine in YouTube Studio (about 20 minutes)

1. Set each Short's **Related video** to its full video (the API can't, and links in Shorts descriptions aren't
   clickable).
2. Once verified: *Test & Compare* thumb_a against thumb_b on new videos; expect slow results at low impressions.
3. Put videos into series playlists (*Bridges*, *Spaceflight*, *Software*, *Buildings*).
4. Pin a comment asking a real question about the lesson.
5. Check Analytics: click-through rate, average view duration, and where retention drops in the first 30 seconds.
   Make more of what holds viewers.
6. Run `creator-os topic-check` on the next ideas and `creator-os peer-research` about once a month.

## What's automated and what isn't

Automated: section 3 (titles, competition check, descriptions, hashtags, tags, thumbnails, Shorts titles,
script openings and endings), approval and upload scheduling within the daily limit, and the two research commands.

Manual: making old videos public, phone verification, Related video links, Test & Compare, playlists, pinned
comments, the channel page, and deciding which topics to make.

## Sources

- Peer and topic data: YouTube Data API, public channel and video statistics, pulled 2026-12-14.
- [vidIQ: YouTube algorithm](https://vidiq.com/blog/post/youtube-algorithm/),
  [AIR Media-Tech: 2026 algorithm changes](https://air.io/en/trending/youtube-algorithm-in-2026-month-by-month-changes-that-affect-your-views)
- [vidIQ: upload frequency study (2026)](https://vidiq.com/research/youtube-upload-frequency-study/),
  [OverseerOS: does posting more help](https://www.overseeros.com/blog/does-posting-more-on-youtube-help)
- [vidIQ: audience retention](https://vidiq.com/blog/post/increase-audience-retention-youtube/),
  [Uppbeat: audience retention](https://uppbeat.io/blog/youtube-growth/youtube-analytics/youtube-audience-retention)
- [TechCrunch: inauthentic content](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/),
  [Tubefilter](https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/)
- [YouTube Help: hashtags](https://support.google.com/youtube/answer/6390658),
  [YouTube Help: Related video for Shorts](https://support.google.com/youtube/answer/14075157),
  [YouTube blog: related-video traffic](https://blog.youtube/creator-and-artist-stories/youtube-related-videos-traffic-guide/)
- [Influencer Marketing Hub: Test & Compare](https://influencermarketinghub.com/youtube-test-compare/)
- [YouTube Data API: quota costs](https://developers.google.com/youtube/v3/determine_quota_cost)
