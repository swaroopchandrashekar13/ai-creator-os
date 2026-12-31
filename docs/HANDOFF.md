# Handoff: Fatal Flaws remakes

Read this first in a new chat. Updated 31 December 2026. Each branch builds on the one before, so the last one has everything:
`feature/vajont-flagship`, `film/challenger`, `film/teton`, `film/columbia`, `film/chandrayaan`, `film/mars`, `film/tricks`, `film/oroville`, `film/titanic`, `film/hudson`, `film/dadri`, `film/keybridge`, `film/panshet`.

## Panshet dam, 1961: in English and in Hindi, waits for his review

**Recut on the evening of 31 December with a new opening** (the owner: "opening should start with good relevant picture what is the accident and what is the impact ... then start with the real evidences and video"): the dam breaks, 5,000 homes, the
dead "Unknown", the choice, the page of the handbook, the experiment. The rule for every next film is under "The first 90 seconds" in [PHOTO_DOCUMENTARIES.md](PHOTO_DOCUMENTARIES.md); **Tacoma's opening has to be turned to it before its voice is recorded.** By "previous production" this film with its Shorts was
understood, not the older public ones. The two opening pictures are reconstructions (`scenes/src/breach.py`, `street.py`, the water runs in `board.torrent`), because no photograph of 1961 is free. Real ones exist: Sakal shows some in a web story
(esakal.com, "panshet-dam-burst-1961-pune-flood-history-rare-photos"); a yes from there would replace them. The thumbnails show the broken dam: "WARNED 6 HOURS LATE", "चेतावनी 6 घंटे बाद".

Branch `film/panshet`, 31 December. English: film 4:50, Shorts 46, 43 and 41 s. Hindi, with Hindi words on every picture: film 5:26, Shorts 50, 49 and 44 s. Thumbnails and texts in both languages. Facts and sources:
[research/panshet.md](research/panshet.md). Nothing is uploaded.

- Story: 11 July 1961, 5 a.m., the dam sinks a centimetre a minute, 60 cm are left. **A, fight for the dam, or B, wake the city?** Both choices are tested: A by two dams of 20,000 grains (with bags it stands 1.9 times as long), B by a written answer in parliament (the radio
  station had no information; the first call came at 10.10 a.m., the first announcement at 12.30 p.m.). Shorts: do bags help, which of three gates destroys the dam, when did the radio know.
- **The first version was sent back at once** (30 December, 22:41): "audio is worst and even the narration. Use male deep voice with story telling narration and also add best Hindi narration as well". It had the draft voice `pocket` (2.4 to 3.2 of 5 in UTMOS) and rain, sand and water
  made from filtered noise. Never send him `pocket` again, not even as a draft.
- **Voice now: `teller`** (free), Supertonic 3, "warm" and "deep" blended, 89 Hz, 4.45 of 5; `teller-hi` is the deep one alone in Hindi (a recogniser that knows Hindi wrote 95 to 99 letters of 100 as they stood in the script). He got a comparison with David and with Niraj, a
  Hindi documentary voice of the ElevenLabs library (`zgqefOY5FPQ3bB7OZTVR`); his answer decides. ElevenLabs has 17 credits left until 26 January 2027. Through its connector v4 costs half a credit a letter: this film with its Shorts about 2,320 in English (4,625 letters) and 2,220 in Hindi (4,430 letters).
- **Sound now: `recorded.py`**, fifteen recordings from freesound.org (all CC0): rain, thunder, wind, sea, an old clock, gravel. Fewer sounds, quiet chords under the telling, one low piano note at a turn. `STEPS_BACK` in the score says how far they go down while he speaks; at the old 0.82 the rain
  breathed in and out with every sentence. Use it for the next film too.
- **Hindi: `creator-os photo-doc panshet --hindi [--short N]`.** `films/panshet/hindi.py` has what is said, which Hindi word each cue of the drawings belongs to, and the Hindi for every text on the pictures. The film gets its own times. The tests refuse a picture with an English
  text that has no Hindi. A next film needs only its own `hindi.py`. It is a second video, not a dub, and carries the Hindi title and text from `youtube.json`.
- What the parliament's answer says word for word is "on the morning of 12th July"; that nothing had come earlier follows from the question it answers (when did the station first hear of the danger). The film says "the radio never knew", not "nobody knew".
- `scenes/src/` makes every scene again: `grains.py` the dam, `gates.py` the water (only the first 280 pictures of "half" and 40 to 118 of "open" are used), `crest.py` the top of the dam, `radio.py`, `tap.py`, `cut.py`.
- Learned: a page that stands still counts as a frozen picture, so the camera always creeps closer; labels under satellite pictures have to stay under about 125 letters; in the Shorts the background needs 0.65 to 0.75 of its level in the film to stay 18 dB under the voice.

On hold, facts only, nothing written or drawn:
- **Silkyara tunnel, 2023** (working title "41 Men, 17 Days, and the Exit Nobody Built", Samayra). 41 workers, 17 days, all saved; an escape passage was part of the project and was never built (thewire.in, Newslaundry 20 November 2023); the state's panel found no escape route and no alarm, NHIDCL
  rejects that; a panel of the road ministry spoke of "profound negligence" (theprint.in, 20 September 2024); 21 earlier cavities (Deccan Herald); Rajya Sabha, 7 February 2024 (`rsdebate.nic.in`, 747750). Keep away from the Bengal mine of December 2026.
- **Gotthard Base Tunnel, 2023** (working title "Every Sensor Said This Train Was Safe", David). Swiss final report 2023081002: a piece of the wheel disc of wagon 11 broke off, about 7 km derailed, the checkpoints gave no alarm (load 1.01 to 1, the alarm comes at 1.7 to 1), nobody hurt, CHF 150 million, all trains again in September 2024.

## Since 30 December: the first 90 seconds

The owner, 30 December: viewers leave at the start, most of them in the first 90 seconds (all long films: 375 views, 1:37 on average). What the curve of Chandrayaan-2 shows, second by second, and the six rules
that follow are under "The first 90 seconds" in [PHOTO_DOCUMENTARIES.md](PHOTO_DOCUMENTARIES.md); `OPENING` in a film's `script.py` and one test hold them. In short: one question, something to do by 0:15,
what the start promised by 0:45, no background before that. The Tacoma script was turned round for it.

Not done, only with his yes: cutting 0:19 to 1:06 out of the public Chandrayaan-2 film in Studio's editor (tried on our own file: "It braked too well." goes straight to "10 days later, a NASA spacecraft flew
over that place", the before-and-after game comes at 0:36 instead of 1:23, a card says "Evidence 2" without a 1; chapters and subtitles after 0:19 move by 47.4 s; a saved cut can probably not be undone).
The old films with blue text slides behind a photographic thumbnail (Citicorp `pG1rH-9DGyU` and its kind) can't be saved by cutting. They need remaking, or a rest.

## Another place makes videos too: the plugin Video Studio

Since 30 December the owner has a plugin `video-studio` (3.0.0 came from another chat, 3.1.0 from this one on the same day). It holds a strategy agreed that day for the pilot: ten Shorts in two formats, "Spot It" and "The Hidden Flaw",
half of them in Hindi, no hashtags, one action after the proof, 18:00 IST. Its list of stories (`profiles/fatal-flaws/PILOT.md`) contains the pressure cooker (on Instagram, `DhkHLzpAlSl`) and Tacoma (made here). One story is
made in one place only: ask before you begin one that is on that list. 3.1.0 knows our films and their secrets (`FILMS.md`) and measures the opening of every plan as our test does.

3.2.0 (the same afternoon; the owner: "I want videos how you build Key Bridge film I want output like that") carries a copy of our engine as `cinema/` with the command `scripts/film.py`, the whole Key Bridge film as its example (45 of 45 shots bit for bit as here), a starter film and the recipe `references/KEY-BRIDGE.md`. It adds two things this repo doesn't have: `house/footage.py` (video clips with their own sound) and `by="original"` (a real recording speaks a line of the script). The owner: radio voices and sounds are optional, "any audio or video related to that documentary". Films of this channel are still made here; a repair of the engine has to go to both places.

3.3.0 (the same day; the owner: "if i tell start it will take bridges only I want real entertaining documentaries across different classes bro", "don't hardcode any topics and picking of a case should be very smart by understanding latest trend and demand you should pick a topic from different class"): no topic is stored any more. `pick-idea` listens (Google Trends India, Wikipedia's most read, YouTube, the calendar, the channel), `scripts/pick.py` ranks the measured candidates; a class of the last five films is out. All our films since Titanic are one class, `structures`. The pictures of Key Bridge are out of the plugin, its code is there to read. The same rule holds for the next film made here. Seen on 30 December: five small channels told the Bangladesh Bank story this year and got 2,000 to 7,000 views each, while one had 1.4 million: what comes to every chat's mind first is used up.

3.4.0 (the same day; the owner about 3.3: "it is picking the case's generally they are nowhere related my channel or its niche", and "youtube studio will give trendy topics based on the channel niche, just by searching in youtube we will end up in same duplicate idea"): **the niche is the first gate, and the owner chooses.** Each profile has `niche.json` (four doors: something people built or ran, one hidden flaw, an official record, a clue in time; 14 classes; the classes of the last three films rest) and `made.json` (everything on the channel with class and views; put a new film on top as soon as work begins). It listens to YouTube Studio's Research page (`/analytics/hub_research`) and Ask Studio first, then vidIQ (20 free credits a day: small breakout channels, Reddit, rising searches), new official reports, Google Trends for YouTube, Wikipedia; YouTube's search only says who has told a case already. A trend gives the pull, never the topic. `pick.py` shows three cards. What 3.3.0 said about animals, art, sport and money is gone. `film.py make --minutes 0.7` draws in short runs for places that stop a program after a minute. The same method exists as one skill for ChatGPT (`video-studio-chatgpt.zip`).

3.5.0 (31 December): the opening in its new order (accident, impact, choice, first real record, experiment; `film.py opening` measures it), the storyteller `teller` / `teller-hi` instead of the draft voice, films in Hindi (`--hindi`), the fifteen recorded sounds, `house/water.py` for floods in one still picture with two Blender scenes to start from. The starter film has the new order and a Hindi version. Panshet is in `made.json`.

3.6.0 (the night to 1 January): TRAP, the owner's formula, behind the opening: tease by 0:13, a turn every 15 to 20 seconds, the big answer in the last third, the next film within 15 seconds. The rule stands in [PHOTO_DOCUMENTARIES.md](PHOTO_DOCUMENTARIES.md). Panshet has no tease and ends on a question for the comments instead of the next film; he was offered to have both changed.

Measured on 30 December: our dam videos did better than 75% of all our videos, space 53%, structures 49%, ships 39%, aircraft 27%; trains, mines, software, chemistry, lifts and roads were never tried. He took all three cards on 30 December ("all three one after the other"), then the same evening: "lets hold next two complete the first one". So Panshet is made, Silkyara and Gotthard are **on hold until he says go**. After one more film without an aircraft: airBaltic A220, both engines off on touchdown, final report TSB A21F0092 of 16 December 2026.

## The direction since 28 December: entertainment and science

The owner, 28 December, 11:25 pm: "we should go with entertainment plus science not just science I think this will attract more views for a video should contain best entertaining visuals and animation
and along with scientific explaination". So each film gets one experiment that is fun to watch, something moves in every picture, and the explanation is one plain sentence said while it happens. The rules are under
"Science that is fun to watch" in [PHOTO_DOCUMENTARIES.md](PHOTO_DOCUMENTARIES.md). The test of the viewer stays, the dead stay out of the fun. Whether it brings more views nobody knows yet.

`films/keybridge` is the first one: "76 Seconds to Clear the Key Bridge. What Would You Do?", David, with three other voices reading the real words of the police radio. The viewer is the officer at the north end of the bridge in Baltimore,
26 March 2024. From the order on the radio to the blow it is real time, 76 seconds, and a test measures it. He is offered two choices. The third, the inspector's telephone number, stands on the phone in the car in every
picture. **Neither a title nor a thumbnail nor a comment may mention the phone.** Later a model of the bridge falls, worked out by a simulation. Four Shorts: the falling model, the wrong wire among 70, the 20 Indian sailors
(Samayra), 114 seconds.

**State on 29 December 2026, 3 pm:** he liked it ("go ahead and post it"). All five are private drafts with title, description, tags, English subtitles, Hindi title and description; the film also has both thumbnails and
the playlist Engineering Investigations. The three questions of YouTube are open, they are his, and so is publishing: **the film first, then the Shorts**, because their descriptions link to the film.

| Draft | Address |
| --- | --- |
| Film, 5:44 | `3UUwA2N4NeQ` |
| Short 1, the falling model | `LShmqMqcch8` (first version `Xz2dI8MhW0U`) |
| Short 2, the wrong wire | `D9BVemOjC94` (first version `XOXf4WT7CvA`) |
| Short 3, 20 Indian sailors | `AbRnijeEcrw` (first version `8rOSbRrj2xU`) |
| Short 4, how long until the police know | `Mwxb5zMblWk` (first version `CcxcZnzEb1g`) |

The Shorts were made again an hour later: a real photograph in the first second and clocks a quarter shorter, both his wish (29 December). He published everything on 29 December, the film and **both versions of all four Shorts**, so each Short is public twice (seen at half past midnight; the film had 29 views). Set the first versions to private after his yes.

Still to do when the film is public: the film as related video of the four Shorts (`docs/studio-upload/related.js`), and an end screen for its last nine seconds ("The Simulator Reached the Runway 8 Times", the other film with a decision).
The dubs that YouTube makes by itself speak over the real radio words: look at them before one goes public. The falling model, the wall of wires and the night are in `scenes/`, how they were made in `scenes/src/`.
Two real recordings could still go into a later version if he says yes to a download with his Chrome (addresses in [research/key-bridge.md](research/key-bridge.md)). The film works without them.
ElevenLabs: about 3,070 letters are left until 26 January.

## The direction since 26 December: the viewer makes the mistake first

The owner asked for something that could break through, and for a new direction if it takes one. The new films do to the viewer what a flaw did to trained people, and
only then say whose accident it was. Rules: "Films that test the viewer" in [PHOTO_DOCUMENTARIES.md](PHOTO_DOCUMENTARIES.md). It is a bet, not a result: nobody outside
has seen one yet. What it rests on is under "What people watch".

| Film | Length, voice | On YouTube |
| --- | --- | --- |
| `films/tricks`, "This Video Will Trick You 6 Times. Can You Find the 6th?" | 6:15, David | film `fX4uT0n_xac`, public since 27 December; Shorts 1 to 5, private drafts: `1IqRmpFXtFw`, `JQ7agmFBkGc`, `BvDqcFNfCQc`, `5itcpliIL3A`, `p9xVvC1auzw` |
| `films/balloon`, "Fly or Wait? Decide Before I Tell You What This Really Is" | 4:11, Samayra | film `KuezANA9_kI`, public since 27 December; Shorts, private drafts: `dKnr6sp5ukQ` ("You Have 5 Seconds") and `mtiu_qejsXU` ("10 Toppers on a Poster", for viewers in India) |
| `films/oroville`, "Nobody in the Room Disagreed. Then 188,000 People Had to Leave" | 5:15, David | private drafts since 27 December: film `f9krc-0Sf9c`, Shorts `ODoMCVCAU5E`, `xr1wR7kBzvM`, `IApeWfxa9PI`. The first of the old films that is made again in the new way. "This looks good" (27 December, 1:25 am) |
| `films/titanic`, "The Titanic Got 6 Ice Warnings. Would You Have Noticed This One?" | 6:00, David | private drafts since 27 December: film `YLG6wnF_QXg`, Shorts `ziCZe30ltGg`, `-vS4CniqbsM`, `gNUsO2Ll_Fc` |
| `films/hudson`, "The Simulator Reached the Runway 8 Times. Was Sully Wrong?" | 4:19, David | private drafts since 27 December: film `8tXrKMrSaQQ`, Shorts `wjN3sZLiBYo`, `eT4edTgCPFE`, `vRxKZ67kVbw` |
| `films/dadri`, "Charkhi Dadri 1996: Can You Answer the Captain's Question?" | 5:28, Samayra, and three other voices on the radio | private drafts since 27 December: film `huKUenAvFj0`, Shorts `Qr4e0iOlYMI`, `VZmEUnljqjU`, `GWvme7gYJXo`. For viewers in India: the worst collision in the air happened near Delhi. **Never publish a dub of the film or of the red umbrella Short:** the test is hearing the radio under the narrator, and a dub speaks over it |

All with title, text, tags, subtitles switched on and Hindi title and text, the films with thumbnail and playlists. The owner answers YouTube's three questions; after that the
end screens and the related videos can be set. 26 Shorts and 4 films wait for that since 27 December. Number 1 of the Six Tricks Shorts, "Watch this light" (Eastern 401), was made first, as an experiment outside this repository;
only its finished file exists. How the uploads are done: [studio-upload/README.md](studio-upload/README.md).

Short 1 of Six Tricks belongs on 29 December, the day of the accident in 1972.

## The second voice is public since 27 December 2026, 4 am

The owner liked the "Voice review" copies (another synthetic voice, uploaded by another tool on 26 December; which voice it is, nobody has written down) and asked to make them the public ones, with
proper titles, the old ones private and the Shorts linked to the right films. Done, nothing was deleted:

- **23 films** have a new address. Title, text, tags, thumbnail and playlists moved over, the old voice's name taken out, the thumbnail's photographer named where the licence asks for it. Old and new:
  Hubble `x3_P3fWtgb8` `ZEdBwBi_c1A`, cholera map `fKt5EdzU4jw` `yxP25mEhPWw`, Tacoma `DMuV-zKTnL4` `DwBmdUFqGaA`, Hyatt `8eYZsgEY8zk` `pzGt890cRWg`, Ariane `yhH-MhNlWA0` `Yp-P0ZezmqI`,
  Comet `pS9NV5J7rk8` `fzXF20GSAL4`, Therac `LQWD6m0d6Jg` `JIyzGdKRcP4`, Silver Bridge `OkRfiHvIOPY` `nvFkyVUNfB8`, Quebec `_xpwrgW2ZYU` `CO18u0glujs`, Citicorp `9t4VBsC2P4A` `pG1rH-9DGyU`,
  Tay `ZACkpoklaxk` `1Bqhegnsxpk`, Millennium `WoxNulTCRhY` `cRGZ0XZRklY`, Apollo 13 `IXCxfYBLiRw` `9pVJNax6drg`, Ronan Point `fPZEulTCYFM` `JaYGaLTP9rs`, Malpasset `feV8iiduglk` `GUOVe3NiRdo`,
  Sayano `aDmX8t6gJKY` `nQFJfoHk0Q8`, Kemper `jQ8YyBvjIN8` `aqndl04--zA`, Hartford `LC2cdGefTMk` `51w8YJfOHXg`, Banqiao `aWnkuQhoyCE` `lP8f0j_sAAY`, Vajont `yiAnnlA5X2k` `JrHSO1DsGlc`,
  Challenger `FL0K81I4Mto` `8XzJ6cpzU80`, Teton `RlOphvlWxuI` `GgzDIgePA48`, Columbia `ATXt0eTjt10` `6J0bYhsmdX4`.
- **28 Shorts** too: the three he had already published, and all that had fewer than ten views. The other 33 public Shorts still have the first voice. They hold about 10,200 of the channel's views,
  and views of private videos do not count towards earning money, so they stay until he says otherwise. All public Shorts link to the new film, except the first three about Oroville, whose film is not up yet.
- Private without a copy, because a newer film replaces them: the first Mars film `BltM7zp8qdM` and the first Chandrayaan voice `9pu0jFMjTfs`.
- Seven copies stay private and unused, their films were made again: `UcsfP-MnIWg`, `dcxvavXdDts`, `cZ_ZONrMibM`, `KcxqQJ0CjzM`, `73zYW0z0zsY`, `LVm8dnD439M`, `2ipRwR6IHbM`.
- End screens with the next film are on Mars, Chandrayaan, Six Tricks, Fly or Wait, Vajont, Challenger, Teton Dam and Columbia. "Hartford" is now in "Building Collapses".
- The other tool answered "altered content: yes" on all its uploads. The four remakes had no answer before; that answer is the owner's to check.
- Public now: 27 films and 61 Shorts. How it was done: [studio-upload/README.md](studio-upload/README.md), "A new version of a video that is online".

## Instagram, Facebook, Threads and LinkedIn since 27 December 2026

The seven public Shorts with the good narration (Chandrayaan 1 to 3, Columbia 1 to 3, Teton Dam) are on the four Fatal Flaws accounts, with the AI label where the site has one. The owner's rule: only
what is already public on YouTube, only David's and Samayra's narration, and out at once instead of one a day. Addresses, texts and method: [social/README.md](social/README.md).

## Where things stand

| What | State |
| --- | --- |
| Thumbnails | All 26 old long videos have real photographs since 23 December 2026. Looked at again on 25 December next to the biggest videos on the same topics: seven were changed (Sayano, Quebec, Millennium, Columbia, Hartford, Challenger and the new Vajont film). |
| Vajont remake, film and Short | Published by the owner on 24 December: 6:33 (`yiAnnlA5X2k`) and 0:48 (`t2L3QnHuzKk`). |
| Challenger, Teton Dam, Columbia, Chandrayaan, the films | Published by the owner on 25 December: `FL0K81I4Mto` (6:00), `RlOphvlWxuI` (6:04), `ATXt0eTjt10` (6:28), `9pu0jFMjTfs` (6:37). |
| Their Shorts | Public since 25 December, with the first voice, 475 views together a day later: Challenger `73aqYRAKezY`, Teton Dam `BDJD8M3jLvU`, Columbia `I20tHxBftmI` (128), `gpAZ66E_A5g`, `lbRf9Si-f8Y` (225), Chandrayaan `rvjCK2XcI6U`, `_LoR9cR15Yw`, `pBAyuzW0WUA`. Told again on 26 December by David (Teton Dam) and Samayra, same pictures and facts, private drafts: Teton Dam `nrWpMlEgmjc`, Columbia 1 `XAJZYzIvbIs` and 2 `ccmYIx7CuNw`. Columbia 3 and Chandrayaan 1 to 3 wait for the daily limit. If the owner publishes one, its first version has to go private first, or the Short is there twice. The Challenger Short was not made again, "10 Toppers on a Poster" tells the same case better. |
| Set to private with his yes on the evening of 26 December, nothing deleted | The first versions of Vajont `uS53TSRMxJw`, Columbia `dhXmfYppk-M`, Teton Dam `igAQs6w8vFw` and Challenger `5HJ48qk9wUU`, and the second copy of "The Map That Stopped an Epidemic" `yqLeonpcANg`. On 27 December the first Oroville film `kywZXr2SIhU`: 5 views in six days, 23 seconds on average. 25 long videos are public. Fifteen older Shorts point to the new films. |
| Mars Climate Orbiter, Shorts | None of its own. The owner has a series of three from another tool: "Signal Lost" (`PpTAsrMAs8Y`, private draft), "Thruster Error" and "Last Correction" (files not found yet). |
| Narrators | Chosen by the owner on 26 December: **David** and **Samayra**, two voices of the ElevenLabs library, on his Starter plan (about 35,600 letters a month; a film is about 4,700, and until the launch discount ends half of that is charged). She tells the films about India, he the others. How: `--script-for-narrator`, each act through the connector with `eleven_v4`, download, `--performance FOLDER`, make the film. |
| Mars told by David (5:37), Chandrayaan told by Samayra (5:37) | `gim8p88T7eA` and `rBJAzPwBjbo`, public since 27 December, with end screens. Open: the Mars Short `PpTAsrMAs8Y` (a private draft) has to point to the new film instead of `BltM7zp8qdM`. |
| New versions of films that are online | Chandrayaan, Columbia, Teton Dam and Challenger were told by Supertonic on 26 December and sent to him; not used. The public videos still have the first woman's voice. YouTube cannot exchange the file or the voice of a video, so a new version is a new upload with a new address, and what happens to the old one is the owner's decision. On 26 December at 3 am they had 0, 0, 0 and 1 views, so exchanging them costs nothing. |
| Words of every video | Title, description with chapters and sources, tags, hashtags, thumbnail, subtitles switched on, Hindi title and description. They are in `films/<film>/youtube.json`. The owner answers YouTube's three questions and publishes. |
| The other old long videos | Not remade, apart from Oroville. The owner wanted to exchange voice and template in all of them. The numbers say no: the 26 together were shown about 2,000 times and watched 84 times, so nobody left because of the voice. One of them is made again from the beginning, the numbers of 22 January 2027 decide about the rest. Order below. |
| GPU footage | Not used. Real photographs, and 3D pictures made on the processor, cost nothing. |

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
- Narration that sounds like a person: natural pauses, steady emphasis, nothing theatrical. A man with a deep voice, "not too deep" (25 December): about 91 Hz.
  What makes him sound like a person is measured in [PHOTO_DOCUMENTARIES.md](PHOTO_DOCUMENTARIES.md), "What makes it sound like a person".
- The thumbnail and the first ten seconds decide (25 December): rules 17 and 18 in [PHOTO_DOCUMENTARIES.md](PHOTO_DOCUMENTARIES.md).
- Quiet sound. No scratching or sweeping, no music that asks for attention, a countdown that is only a clock.
- Two or three questions in the viewer's mind within the first seconds. A guess in the middle, answered later in the film.
- Simple charts. The Short has to lead into the film.
- The full rules are in [PHOTO_DOCUMENTARIES.md](PHOTO_DOCUMENTARIES.md), "House rules".
- A series of Shorts for each film, so that people subscribe for the next part or go on to the film (25 December).
- Films that people in India want to see, too (25 December).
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

## Facts to know before touching Charkhi Dadri

- Main source: the report of the Court of Inquiry (Justice Lahoti), July 1997. The paragraph of every fact stands at the top of `films/dadri/script.py`. Some newspapers print other distances
  in the controller's messages; the film follows the court.
- The trick is in the sound, so nothing may give it away: no number and no words from the radio on the screen before the captain asks, none in the title, the thumbnail, the description, a
  chapter or a comment. The altimeter is in every picture of the window with the recorder's real heights, and nobody points at it until the film does.
- The court says that the route which both planes shared did not contribute, and that the controller's instructions were "clear and proper". The film says so. It does not say that the
  warning caused the accident.
- "What level we were given?" and "keep the 150th, don't descend" are the report's translation. The voices say them in smoother English, the screen shows them as printed.
- What happened after the last radio message is not shown: two dots on a radar, then none.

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

## Facts to know before touching Columbia

- Main source: the report of the Columbia Accident Investigation Board, volume I (August 2003), read page by page; the pages are in the
  film's description. The words of both emails are read as pages 157 and 159 print them.
- The email was written on day seven, and the Board says that a rescue needed proof before day seven. So the film never says that
  sending it would have saved the crew. It says that the first request for a picture was made on day two.
- The people who said no are not named. Rodney Rocha is, because the words are his. The report quotes them with his name.
- The "no" that the engineers heard was partly an answer to another request, by the Kennedy Space Center (page 157). It is in the film.
- "About four hundred times bigger" compares with the pieces that the program Crater was made for (page 143). The size and speed are the
  ones the engineers worked out in January 2003.
- The launch film is sixteen frames of camera ET208, slowed down and lined up on the tank. It is a real record; the ring is ours.
- How the crew died is not shown and not described. Nobody speaks while the seven names stand there. Keep it that way.
- No photograph of the crew is in the film. The owner can add NASA's own crew portrait (public domain) if he wants it.

## Facts to know before touching Chandrayaan

- Why it crashed is told only as far as the government told parliament (Press Information Bureau, 20 November 2019) and the chairman of
  ISRO, S. Somanath, explained it (10 July 2023). ISRO has not published the full report, and the film says "in that explanation".
- ISRO's first statement put the last normal moment at 2.1 km; the answer in parliament put it at 7.4 km. The film uses the later one, and
  2.1 km only for the moment when the signal stopped.
- Speeds are turned from metres a second into kilometres an hour: 1,683 is 6,059 and 146 is 526. A test checks them.
- Shanmuga Subramanian of Chennai found one bright dot about 750 m from the place of the crash; the place itself and the other pieces
  were found by NASA's team after he wrote to them. Both are in the film.
- 69 degrees south is "near the south pole". The government says "on the south pole".
- The Moon under the lander is computed (`scenes/src/moon.c`) and labelled as a reconstruction. So is our model of the lander, built after
  ISRO's photographs; the flames are brighter than real ones. The areas A and B are drawn to scale.
- NASA's pictures are public domain. ISRO's photographs are under India's licence for government data (GODL-India), which asks for the
  credit that is in the description. The landing film is CC BY 2.0 on Commons.

## Facts to know before touching Mars

- Main source: the Phase I report of the investigation board (10 November 1999); the page is on the screen each time.
- The film makes the mistake it is about: "a hundred and seventy too low", without a unit, in the first seconds, and "I've just made the same
  mistake myself". It is solved at the end. A test keeps every unit out of the opening. 170 is 226 planned minus 57 flown.
- The vote is set on the day before, when the calculations said 150 to 170 km. 110 km came about an hour before the engine started, and then
  there was no time. The board never says that the last correction would have saved it, and neither does the film.
- Nobody knows what happened to the spacecraft: burned in the air, or on its way around the Sun. The film says so.
- The "10" in the file is an example and labelled as one. The exact units are pound-force seconds and newton seconds (on the screen).
- "Noted but only informally reported", emails instead of the tracking system, and the spacecraft's own numbers that nobody compared: pages 13
  and 21. Edward Weiler is named because he is quoted. Nobody who worked on it is.
- India's test firing (22 September 2014, 3.968 seconds, after about 300 days) is from the Planetary Society and Universe Today; that it
  "asked" the engine is our way of saying it. No source says that ISRO took it from this accident, and the film does not either.
- Mars is always a real picture: the horizon from Viking 1 (1976) and the Viking mosaic PIA00407. Our spacecraft is modelled after NASA's drawing.

## Facts to know before touching Six Tricks

- Each test comes from one official report; the sentences are on the screen and the pages are in the first lines of `films/tricks/script.py`.
- Eastern 401: 99 people were killed and two died later, so 101. The report does not say what the nose wheel was doing; the film does not say that it was down.
- Charkhi Dadri (1996): the radio calls are the ones India's authorities released. The names of the crew who misheard are left out. 349 people died.
- Three Mile Island: "more than 2 hours", because the exact minutes could not be checked. "About half of the core" is the NRC's own fact sheet in the archive of
  the University of North Texas; the page of today only says "partially".
- Kegworth: why the shaking stopped is longer than a sentence, so the film says "for another reason".
- Air France 447: 54 seconds without a break, quiet below 60 knots, back whenever the numbers became valid again (BEA, July 2012).
- The sixth trick is the colour around the picture. It changes from the first second to the last and the film shows both at the end. Don't write about it in the title,
  the description, a Short or a comment.

## Facts to know before touching Fly or Wait

- Every number in the balloon story is a number of the shuttle's boosters: 24 flights, 7 with damage at a field joint, 53 °F as the coldest before, 28 °F estimated for the
  ring that morning, four delays (22, 23, 26 and 27 January 1986), seventeen flights without damage and all of them at 66 °F or warmer.
- The chart that the technician shows is the Commission's figure 6 with its words painted out and ours written in. The film says so when the words come back. The Commission
  drew it after the accident; nobody had it that evening, and the film says "drew the same two charts" about the Commission, not about the engineers.
- "The managers had only compared the flights with damage" is the Commission's finding (chapter VI).
- The idea of hiding this decision in another story is from Carter Racing, a business-school exercise by Jack Brittain and Sim Sitkin. It is credited; nothing is taken from it.
- The picture stops before anything happens to the shuttle. Then two seconds of black and the seven names in silence. `--check` reports those seconds; they are meant.

## Facts to know before touching Oroville

- Main source: the report of the Independent Forensic Team (5 January 2018, 584 pages). The pages are in the first lines of `films/oroville/script.py`, and the sentences
  on the screen are cut out of its pages; only the line breaks are ours (`board.passage`).
- The trick: four numbered cards, and before the vote number 2, the wall, is gone from the table. The numbers 1, 3 and 4 and the gap can be seen the whole time. A test
  keeps it that way. Don't write about it in the title, the description, a Short or a comment.
- The report says that those who had warned "were not part of the decision", and it calls what remained "silence rather than explicit agreement". It also says "This is not a matter
  of placing blame", so nobody is named and the film says that nobody in the room wanted this.
- "Would likely not have overtopped" is the report's, and it adds "in hindsight". The film says "probably".
- The river at the power plant had been falling for eleven hours when they decided (page 58 and L-12). Some of those who had been there heard it from the investigators.
- How the slab was lifted: the forensic report says water through cracks and joints, the federal panel thinks that the slab sank a little first. Both say that water
  under pressure lifted it, and that is all the film says.
- The hole that arrives at the wall is what they were afraid of. It did not happen, and the picture says so.
- No source was found for deaths or injuries in the evacuation; the film says nothing about it.
- The sheriff's sentence is written the way he wrote it: "This is NOT A Drill."

## Facts to know before touching Titanic

- Main sources: the British report of 30 July 1912 and the questions of both inquiries; the links are in `films/titanic/photos.json`, the pages in the first lines of
  `films/titanic/script.py`.
- The trick: the viewer adds up prices, and the one telegram without a price is the ice warning. The words on that paper are the Mesaba's real ones, the paper is ours. The prices
  and the other telegrams are examples and labelled as ours; no source for real prices was good enough.
- Which slip never left the radio room is the report's finding. It says that the message would "perhaps have affected the navigation of the vessel", and the film keeps the "perhaps".
- The captain knew that there was ice ahead. Nobody is blamed: Jack Phillips had been told what to send first by the rules of his company, had repaired the set the night before, and stayed.
- "Shut up, shut up, I am busy" is Cyril Evans's memory before the US Senate. He also said that nobody would take it as an insult. Both are in Short 3.
- Short 1 must not name the ship before he says it, not in the title, the description or the first picture.
- The chart is drawn from the positions in the report. The wreck lies about 13 miles from the position in the SOS; the film shows the one that was sent.

## Facts to know before touching Hudson

- Main source: accident report NTSB/AAR-10/03 with the transcript of the cockpit voice recorder. Everything with its page is in the first lines of `films/hudson/script.py`.
- The trick: from the thud to "Time's up" exactly 35 seconds pass, and the clock in the panel runs in every picture. Nothing in the film, the title, the description or a comment may point at it
  before the end. Another reading of the first act changes that time: `test_the_viewer_of_the_hudson_film_gets_exactly_35_seconds` looks at the takes on this machine.
- The words in the cockpit appear at their real second after the thud (`seat.SAID`), and so do the chimes. Quotes are written the way the transcript has them.
- 8 of 15: 20 attempts were flown, 5 thrown out for bad data. 5 of 7 on runway 13, 2 of 6 on runway 22, 1 of 2 at Teterboro. A test checks the drawing. The flight paths are made up, and the
  picture says so.
- Only one attempt was made with a delay of 35 seconds, towards runway 13. It failed. The film says "one attempt" and never that the airport was impossible for everybody.
- The report's own verdict is on page 89: the river gave "the highest probability that the accident would be survivable".
- The cockpit is a photograph of another A320 (PR-AVP); the view outside is computed from a satellite picture of December 2017 and labelled as a reconstruction. No portrait of the crew: no
  free one was used, and a drawn face would be invented.

## What people watch (looked at on 26 December 2026)

- The channel in its whole life: 10,277 views, of which 3,666 stayed past the first moment, 34.8 % stayed to watch, 7 subscribers.
- Its Shorts whose first picture is a real event kept 52 to 72 % of the people. Diagrams and roofs kept 12 to 31 %.
- Small new channels get 300,000 to 2.6 million views with films of ten to twelve minutes about the last minutes of a crew. Tests of attention have been watched for
  fifteen years. Nobody was found who lets the viewer make the mistake out of the report.
- Left alone on purpose: the mine accident in the news in West Bengal, and Air India 171. Both are too close to people who are still grieving.

## Viewers in India

- They already are half of the audience (50 % of the views to 23 December), but they stay 13 seconds on average and Americans 28.
- What gets millions of views there on these topics is in Hindi: Columbia and Kalpana Chawla 72, 24 and 11 million, the search for Vikram
  2.8 million. The best English ones had 10,000 to 179,000. So an Indian topic is right, and the language decides how far it goes.
- YouTube translates the sound of English videos into Hindi, Tamil, Telugu, Bengali and more by itself, free, and for every channel since
  February 2026. With the owner's yes it is on since 25 December, with "Manually review automatic dubs before publishing". Each voice waits as
  a draft under "Languages" in Studio until the owner publishes it. Nobody has listened to one yet.
- Titles and descriptions in Hindi are in all twelve drafts, and Hindi thumbnails in the Columbia and Chandrayaan films. For Challenger and
  Teton Dam `--thumbnail` draws one; add it when they have a Hindi voice, or the picture promises something the film does not do.

  | Hindi voice | Videos |
  | --- | --- |
  | made from our own subtitles | Columbia and Chandrayaan: both films and all six Shorts. Not yet seen after the change of 16:15 on 25 December: `lbRf9Si-f8Y` and `rvjCK2XcI6U`, because his Chrome no longer answered |
  | none | Challenger and Teton Dam, films and Shorts, uploaded before it was on. YouTube says it may add voices to older videos by itself. The sure way is a new upload |

- Four Shorts first had voices made from words that YouTube misheard. How to have them made again: set the video language to Hindi, wait until
  the new rows under "Languages" have settled (within 40 minutes), then set it back to English. The new voices were there 25 to 35 minutes later. Going
  back too early, or by way of "Not applicable", did nothing, and so did all of it for a video that never had a voice.

## How to continue

1. `creator-os photo-doc vajont --stills 24`, look, change `films/vajont/shots.py`, run again. Only changed shots are drawn.
2. For a new film copy the folder and write the script first. Check every number against a source you can open.
3. Then the next film in the table. Look for its pack in `docs/research/` or on a `research/*` branch, and check
   its facts and licences again before using them.

## Dates

A film goes out on a Sunday at 7:30 PM IST. Its Shorts follow at 8 PM: one on Monday, or a series of three on Monday, Wednesday and Friday,
each with the film as its related video (set by hand in Studio).

| Film | Date | Why then |
| --- | --- | --- |
| Challenger 1986 | 3 January, Short on the 4th | |
| Teton Dam 1976 | 10 January, Short on the 11th | |
| Chandrayaan-2 to 3 | 24 January, Shorts on 25, 27 and 29 January | two days before Republic Day; ends with "next: Kalpana Chawla" |
| Columbia 2003 | 31 January, Shorts on 1, 3 and 5 February | 1 February is the anniversary; ends with "next: Challenger" |

The owner published all four on 25 December instead. The dates of the Shorts can stay: one a day at most. Mars: Sunday 17 January, its Shorts
on 18, 20 and 22 January, if he agrees.

The first twelve hours of the new Vajont film: YouTube showed it five times, four people watched it, on average to the end. Its Short: 13
views, 34 % watched. That is far too little to judge the film by. What is missing is being shown, and Shorts and search do that, not more films.

Look at the numbers on 22 January, before the two space films: average time watched (goal 2:30), clicks when shown (goal 2 %), and how
many people a Short sends to its film. If a series of three does not bring more subscribers than one Short, go back to one.

Candidates after that, chosen on 24 December from the views of each topic's Shorts and the free photographs on Wikimedia Commons:

| Film | Its Shorts' views | Free photographs found |
| --- | --- | --- |
| Apollo 13 1970 | 50 and 25 | NASA |
| Tay Bridge 1879 | 54 and 21 | at least 12 of the bridge and wreckage |
| Sayano-Shushenskaya 2009 | 1 | at least 12 of the accident, CC BY |
| Hubble 1990 | 39 and 6 | 7 of the mirror |
| Tacoma Narrows 1940 | 4 | 9, with frames of the film |

- The well-known minute-by-minute Teton pictures are by Eunice Olson, a private person: not free. Use the government's own.
- Kemper Arena, Hartford and Malpasset have good Shorts (up to 1,200 views) but no free photograph of the disaster was found.
  Their owners have to be asked.
- Quebec Bridge: only three free photographs turned up, so it stays as it is.
- Twelve Shorts were released within two minutes on 14 December and got almost no views, so a low number says little.

## Next film: the Tacoma Narrows Bridge

"Your Physics Book Got This Bridge Wrong. So Did the Famous Video", about 4 minutes, David. The viewer answers "resonance", sees the bridge twist itself apart in a wind tunnel, in a wind that
never changes, and then counts two numbers that rule his answer out. Branch `film/tacoma`; facts, simulation and the words of the three Shorts in [research/tacoma-narrows.md](research/tacoma-narrows.md).

**State on 30 December 2026, 1 am:** new order (the experiment at 0:41, it was 2:28; the drive and the day itself after 2:25). Script, photographs, wind tunnel, swings, paper, drive, all 25 shots, sound, texts and thumbnail are there. A rough cut with the free draft voice exists. Two things are missing:

1. **The voice.** ElevenLabs shows 35,326 of 35,644 letters used, so 318 are left until 26 January, 11 am. The evening before there were about 3,070; this chat has not used any since. The film needs 2,519 letters, the three Shorts 941.
2. **The moving film of 1940** (public domain). This workspace can't reach the archive. It goes to `films/tacoma/scenes/reel.mp4`, 30 pictures a second, slowed down by 1.5 to its true speed; until then `reel()` in `shots.py` shows a photograph and writes
   "ROUGH CUT" on it. When it is there, choose the seconds in `shots.py` (third argument of `reel`), so that the twist is seen where he counts it.

After that: `--script-for-narrator`, record, `--performance`, look at every shot again, write the Shorts.

## Waiting for the owner

- **30 private drafts: 4 films and 26 Shorts.** On each: made for children, paid promotion, altered content, then publish. This is what holds the channel up now, not the number of films.
  Everything else is filled in: title, text, tags, subtitles switched on, Hindi title and text, for the films English and Hindi thumbnail and playlists.
- Four of these Shorts are spare copies with Samayra's voice of Shorts that are public with another voice: Columbia 3 `Lftkz_IDFB4`, Chandrayaan `_AnJfa95vcw`, `zu_eZmou4Ew`, `z4q1i7hOMIU`; and
  Teton Dam `nrWpMlEgmjc`, Columbia `XAJZYzIvbIs` and `ccmYIx7CuNw` likewise. Publish one only after its public twin went private, and not without a reason: a new copy starts from nothing.
- "What Did NASA Tell Kalpana Chawla's Crew?" had 261 views in a day and a half with the first voice (`lbRf9Si-f8Y`), the best Short of those days. It went private with the exchange of
  27 December; its successor `wbjPP5h-LkI` had 10 views twelve hours later. Putting the first one back is his decision.
- Posts on Reddit: the texts are in his Claude project. This chat cannot open Reddit; he posts them himself, one group at a time, saying that it is his own video.
- The new versions of the older Shorts: use them instead of the public ones or not.
- Which voice the other tool used for the copies that are public now: some voices ask for a credit.
- Whether the 33 Shorts with ten and more views get their new voice too.
- Parts 2 and 3 of the Mars Shorts, as MP4 files.
- On each draft: made for children, paid promotion, altered content. Then publish.
- Listen to the eight Hindi voices (Studio, the video, Languages, Hindi), and publish the good ones there.
- When a Short's question about children is answered, set its film as "Related video" (this chat can do it).
- The public Vajont film: its subtitles are uploaded but were never switched on, and its Short has only YouTube's own. Both can be put right
  without a new upload. It is public, so it needs a yes.
- The playlist "kannada hit" is public on the channel. Nothing was changed.
- Oroville ends with "the next film will trick you six more times". That film, "This Video Will Trick You 6 Times", is public, so Oroville can go out; its end screen has to show it.
- Three older Oroville Shorts are public: `x6cJxkBFrQ8` (116 views), `nuQND7v9T2c`, `rgckArAdcW0`. Their related video is the private film, so
  viewers see no link. When the new film is public: set it as their related video, and put its title and address into the line "From our full video: ..." of their descriptions.
- The photographers of nine thumbnails are named in the descriptions since 27 December (Malpasset, Ronan Point, Citicorp, Therac-25, Hartford, Kemper, Sayano, Apollo 13, Comet).
- Merge the newest branch. GitHub's test run skips `tests/test_photo_doc*.py`, because it installs `requirements.txt` only. To run them
  there too, add `libcairo2` to the apt line and `pip install -e ".[photo-doc]"` after the packages in `.github/workflows/tests.yml`.
