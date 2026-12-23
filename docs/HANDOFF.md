# Handoff: Fatal Flaws remakes

Read this first in a new chat. Updated 24 December 2026, branch `feature/vajont-flagship`.

## Where things stand

| What | State |
| --- | --- |
| Thumbnails of all 26 long videos | Live since 23 December 2026: real photographs, two to five words. Nothing else on the channel was changed. |
| Vajont remake, film and Short | Finished: 6:33 and 0:48, made by `creator_os/photo_doc` (see [PHOTO_DOCUMENTARIES.md](PHOTO_DOCUMENTARIES.md)). Sent to the owner in the chat on 24 December. Not uploaded. |
| Other 25 long videos | Not remade yet. Suggested order below. |
| GPU footage | Not used. Real photographs with drawing on top need none, and cost nothing. |

## What the owner asked for (keep to it)

- Real photographs and natural colour. "AI looking" pictures, strong colour and 3D models were rejected.
- A mix of real pictures and animation drawn on them.
- Narration that sounds like a person: a young woman's voice, calm, short sentences.
- A guess for the viewer in the middle of each film, answered later in the film.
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

## How to continue

1. `creator-os photo-doc vajont --stills 24`, look, change `films/vajont/shots.py`, run again. Only changed shots are drawn.
2. For a new film copy the folder and write the script first. Check every number against a source you can open.
3. Order by what the channel's numbers say works (openings with something already going wrong) and by free photographs:
   Quebec Bridge 1907, Tay Bridge 1879, Tacoma Narrows 1940, then the NASA films (Challenger, Columbia, Apollo 13, Hubble).
   Teton, Malpasset, Hartford, Kemper and Citicorp only have photographs under share-alike licences: find others or ask.

## Waiting for the owner

- Watch the film and the Short, then upload them as new videos. YouTube cannot swap the picture of a published one.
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
