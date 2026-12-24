# Handoff: Fatal Flaws remakes

Read this first in a new chat. Updated 24 December 2026. The Vajont film is on `feature/vajont-flagship`, Challenger on `film/challenger`,
Teton Dam on `film/teton`; each branch builds on the one before.

## Where things stand

| What | State |
| --- | --- |
| Thumbnails of all 26 long videos | Live since 23 December 2026: real photographs, two to five words. Nothing else on the channel was changed. |
| Vajont remake, film and Short | Finished: 6:33 and 0:48, made by `creator_os/photo_doc` (see [PHOTO_DOCUMENTARIES.md](PHOTO_DOCUMENTARIES.md)). Both are private drafts in YouTube Studio with title and description; the film also has its thumbnail and subtitles. The owner answers YouTube's questions and publishes. |
| Challenger remake, film and Short | Second version, rebuilt on 24 December after the owner's review of the first: `films/challenger`, 6:00 and 0:47. Since 24 December 2026, 10:32 PM IST, both are private drafts in YouTube Studio with title and description; the film also has its thumbnail ("ENGINEERS SAID NO") and subtitles. The owner answers YouTube's questions and schedules them: film 3 January 7:30 PM IST, Short 4 January 8 PM. |
| Teton Dam remake, film and Short | Made on 24 December 2026: `films/teton`, 6:04 and 0:46. Sent to him in the chat for review. Not uploaded. |
| Other 23 long videos | Not remade yet. Nine remakes at most, order below; two before the decision on 22 January 2027. |
| GPU footage | Not used. Real photographs with drawing on top need none, and cost nothing. |

## Who does what

| Who | Job | Branch |
| --- | --- | --- |
| Film chat (claude.ai) | Script, photographs, voice, drawing, checks, private drafts in YouTube Studio | `feature/vajont-flagship`, then `film/<name>` |
| Claude Code in VS Code | Code and tests on Windows, research packs in `docs/research/<film>.md`, the numbers in `docs/RESULTS.md` | one branch a job, for example `research/teton` |
| Owner | Watches, answers YouTube's questions, publishes, merges | `main` |

A research pack holds: what happened in order, with two linked sources for each number (or "one source"); 15 to 20 real
photographs with page link, photographer, date, licence as the page states it and what the picture shows; one question a viewer
could guess at halfway. The film chat checks all of it again.

## What the owner asked for (keep to it)

- What makes the channel different, in his words: the viewer becomes the investigator; the evidence comes from real historical
  records; every episode leaves a lesson that applies beyond the disaster.
- Real photographs and natural colour. "AI looking" pictures and strong colour were rejected.
- Selective cinematic reconstructions next to the real pictures, for what no photograph shows. Labelled, no people.
- Narration that sounds like a person: a young woman's voice, natural pauses, steady emphasis, nothing theatrical.
- Quiet sound. No scratching or sweeping, no music that asks for attention, a countdown that is only a clock.
- Two or three questions in the viewer's mind within the first seconds. A guess in the middle, answered later in the film.
- Simple charts. The Short has to lead into the film.
- The full rules are in [PHOTO_DOCUMENTARIES.md](PHOTO_DOCUMENTARIES.md), "House rules".
- One film at a time. Titles, descriptions, visibility and uploads only after a clear yes. No paid calls without a yes.

## First version and remake, measured the same way

| | First version | Remake |
| --- | --- | --- |
| Length | 3:46 | 6:33 |
| Real photographs | 0 | 14 |
| Cuts, and the longest time without one | 22, 26 s | 42, 37 s |
| Picture standing still | 47 % of the time | never |
| Speaking pace | 169 words a minute | about 130 |
| Loudness range | 1.8 LU | 5.8 LU |
| Cost | $0 | $0 |

These measure craft, not success. Whether people stay is only known after the upload: compare average view duration and
"stayed to watch" with the old videos (1:02 and 34.8 % from 24 November to 21 December 2026).

## Facts to know before touching Vajont

- The engineers' tests always dropped one half of the slope at a time, and none was quicker than about a minute. The film says
  both. An earlier script blamed the speed alone; the Politecnico di Milano paper does not support that.
- Commons dates the "after" photograph of Longarone to 1963 and the army, not to the next morning. Labels follow Commons.
- The 27 m result came from two slides, one after the other. The chart says so.
- Sources disagree on the water that went over the model dam in that test: 21,000 m³ (Politecnico di Milano) or 210,000 m³
  (a University of Padua thesis). The film draws the larger one, so it says "more than a hundred times bigger", not a thousand.
- No source gives the model's length, so the film shows its scale (200 times smaller) and no metres.

## Facts to know before touching Challenger

- The chart is redrawn from figures 6 and 7 of the Commission's report. It was made after the accident. The film never says it was
  on the table that night, only that the managers compared the flights with damage, which is what chapter VI says.
- What was said while the phone was muted is known from testimony only. "Take off your engineering hat" is Roger Boisjoly's memory,
  "appalled" is how the engineers remembered a NASA manager. The film says so.
- Temperatures: 36 °F in the air at launch; the joint about 28 °F, plus or minus 5 (chapter IV), 31 °F in the table of chapter VI.
  The film says "about −2 °C". The forecast was 18 °F for the night, and the engineers asked for 53 °F.
- No pictures of the breakup, and the monitor in the Mission Control photograph is blurred. Keep it that way.
- No portrait of Bob Lund, Allan McDonald or Roger Boisjoly is free, and a drawn face would be invented. The film shows a hard hat
  on an empty table.
- The meeting room, the phone and the clock are invented and labelled "Reconstruction". Only the time is on record: the engineers
  and managers in Utah left the call at about 8:30 pm their time, for about half an hour.

## Facts to know before touching Teton Dam

- Main source: the audit CED-77-85 of the US General Accounting Office (June 1977), read page by page. "It arrived the day after the
  failure" is on page 51, the map and chart of the wells on pages 52 and 53, the morning on pages 66 to 68.
- What arrived late were the readings of the wells beside the dam. The auditors say the designers would "probably" have checked them
  and that this "could have led to" opening the drain. The film says could, not would.
- Muddy water was seen between 7 and 8 am. Sources differ on the minute, so the film gives the hour.
- 10:43 for the call and 11:57 for the end are the Bureau of Reclamation's times. The audit says "10:30 to 10:45".
- "The dam was not in immediate danger" is what one sheriff remembered the engineer saying. The film says so.
- The two investigations agree on the soil being washed out from inside and not on how it began. Neither names the fast filling as
  the cause. Both are in the description, and the second is on the screen.
- 11 deaths is the government's count; some sources say 14. The description says both.
- A geologist's warning of 1972 ("motion-picture cameras") was left out: only a book quotes it, and no original was found.
- The four photographs of the hole are laid on one another by the computer (`scenes/src/align.py`). No minute is known for them, so
  the film gives none. The two yellow machines in the first are "probably" the bulldozers.
- The photographs by Eunice Olson and those from WaterArchives.org (CC BY-SA) are not used.

## How to continue

1. `creator-os photo-doc vajont --stills 24`, look, change `films/vajont/shots.py`, run again. Only changed shots are drawn.
2. For a new film copy the folder and write the script first. Check every number against a source you can open.
3. Then the next film in the table. Look for its pack in `docs/research/` or on a `research/*` branch, and check
   its facts and licences again before using them.

## Next films

Chosen on 24 December 2026 from the views of each topic's Shorts and from a search of Wikimedia Commons for photographs that are
public domain, CC0 or CC BY. The film goes out on a Sunday at 7:30 PM IST, its Short on Monday at 8 PM.

| Film | Its Shorts' views | Free photographs found | Date |
| --- | --- | --- | --- |
| Challenger 1986 | 1,000 and 25 | NASA: launch, crew, recovered wreckage | 3 January |
| Teton Dam 1976 (made, waiting for review) | 826 and 699 | 9 used, all by the Bureau of Reclamation | 10 January |
| Columbia 2003 | 335 and 144 | NASA | 24 January |
| Sayano-Shushenskaya 2009 | 1 | at least 12 of the accident, CC BY | 31 January |
| Oroville Dam 2017 | 113, 90 and 47 | at least 9 of the damage | 7 February |
| Apollo 13 1970 | 50 and 25 | NASA | 14 February |
| Tay Bridge 1879 | 54 and 21 | at least 12 of the bridge and wreckage | 21 February |
| Tacoma Narrows 1940 | 4 | 9, with frames of the film | 28 February |
| Hubble 1990 | 39 and 6 | 7 of the mirror | 7 March |

- From Columbia down only if the numbers of 22 January say go on (goals: average time watched 2:30, 2 % clicked when shown).
- The well-known minute-by-minute Teton pictures are by Eunice Olson, a private person: not free. Use the government's own.
- Kemper Arena, Hartford and Malpasset have good Shorts (up to 1,200 views) but no free photograph of the disaster was found.
  Their owners have to be asked.
- Quebec Bridge was first in an earlier list. Only three free photographs of it turned up, so it stays as it is, like the
  remaining twelve.
- Twelve Shorts were released within two minutes on 14 December and got almost no views, so a low number says little.

## Waiting for the owner

- Watch the Vajont drafts, answer YouTube's two questions, schedule them (film 27 December 7:30 PM IST, Short 28 December
  8 PM). Afterwards link the Short to the film. YouTube cannot swap the picture of a published video, so remakes are new uploads.
- The same for the Challenger drafts: film 3 January 7:30 PM IST, Short 4 January 8 PM.
- Watch Teton Dam and say whether it may be uploaded as a private draft.
- Vajont still has the older voice and pen sounds that he asked to have out of Challenger. A rebuild with the new voice and sound is
  free; it would replace the two drafts, which needs his yes.
- Decide what happens to the old Vajont video.
- Photo credits for eleven of the new thumbnails belong in those videos' descriptions, because the licences ask for it:

  | Video | Photograph | Licence |
  | --- | --- | --- |
  | Teton Dam | WaterArchives.org | CC BY-SA 2.0 |
  | Malpasset Dam | Eolefr | CC BY-SA 3.0 |
  | Ronan Point | Derek Voller | CC BY-SA 2.0 |
  | Citicorp Center | Epicgenius | CC BY-SA 4.0 |
  | Therac-25 | Jason Scott | CC BY 2.0 |
  | London cholera (the pump) | Whispyhistory | CC BY-SA 4.0 |
  | Hartford Civic Center | Enterprise8875 | CC BY-SA 4.0 |
  | Kemper Arena | GorianEmpathy | CC BY-SA 4.0 |
  | Millennium Bridge | Duncan Harris | CC BY 2.0 |
  | Apollo | NASA, processed by Kevin M. Gill | CC BY 2.0 |
  | Comet | HMSO, 1955 | CC BY-SA 4.0 as listed on Commons |

- Merge this branch. GitHub's test run skips `tests/test_photo_doc.py`, because it installs `requirements.txt` only. To run them
  there too, add `libcairo2` to the apt line and `pip install -e ".[photo-doc]"` after the packages in `.github/workflows/tests.yml`.
