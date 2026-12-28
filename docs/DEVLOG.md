# Development log

## 2026-12-29: 76 seconds, and a bridge that really falls

- `films/keybridge` (5:40, David) and four Shorts. The first film in the new direction: something to watch, and the science while it happens.
- The bridge that falls is simulated, not animated: 130 bars, 65 joints, their weights, and a limit at which a bar breaks (`scenes/src/collapse.py`). One pillar is taken away and 103 bars break. The first version broke
  before the pillar was gone, because the model had not settled yet; it gets time to come to rest now. The sound of each crack is placed at the moment in which its bar broke.
- The night is rendered as light: one picture for the town, one for the lamps of the ship, one each for blue and red. The film adds them up, so the ship can go dark and its light goes from the water, too. `panel.pack` keeps 16 stops in
  eight bits; it needs WebP quality 97 for skies, at 88 the sky had stripes.
- The ship drifts through the picture as a cut-out. At first a pale copy of the bridge drifted with it, because the ship's lamps had shone on the bridge in the same picture. Only the ship and the water below it move now.
- Real time is real: the narrator says "28 seconds" 28 seconds after the order, and the screen goes black at 76. A test reads it from the finished cut. Another test makes sure that the phone can be read in every view from the car.
- Four samples a picture were as good as twelve for the model, and where only the ship glides every second picture is computed and the others come from the motion between them. That saved about three hours.
- Found on the way: `code_of` did not follow `g.car(...)` into a film's shared `board.py`, so a change there drew nothing again and the old pictures stayed. It follows attributes now. Older films will be drawn
  completely when they are made the next time.
- `test_photo_doc_parts.py` had been failing since 27 December for Titanic, Hudson and Charkhi Dadri without anybody running it. Two of its rules were narrower than what we do (a Short may open with what happened; an answer
  may be asked for without the word "comments"). The rules are wider now, and three Shorts that ask nothing are named as exceptions.
- The first version of the night was as dark as a night. On a telephone in daylight little of it would be left, so all lights are about half a stop to a stop brighter.
- Traps: a picture lit by one lamp contains everything that this lamp lights. `word(i, "so")` also finds "south".

## 2026-12-27: twenty private drafts, and a race with YouTube's own page

- Oroville, Titanic, Hudson and Charkhi Dadri with three Shorts each, and four Shorts with a new voice, are private drafts now, with everything filled in except the owner's three questions.
- One Short had no subtitles although the helper said "given": the page lists the file some seconds after the upload, and "Publish" was pressed before. `ffSubs` waits until the file is there.
- A helper that sets the Hindi thumbnail pressed the row's first button. Where a picture is already set, that button is Delete. Found by running it a second time, nothing was saved; it looks first now.
- What it says about the channel: 30 drafts wait for the owner, and the films that are public had 0 to 24 views. More films will not change that. More being shown will: Shorts, and publishing.

## 2026-12-27, midday: a film whose trick is in the sound

- `films/dadri` (5:28, Samayra), for viewers in India: the viewer looks for a plane outside the cockpit's window and hears the real words of 12 November 1996 on the radio. While the radio says
  his own height, the narrator talks to him; the height of the other plane comes when she is silent. Then the captain asks. Three Shorts, one of them the same trap at a railway station.
- New in the engine: a line can belong to another voice (`by`), come through a radio, a cockpit or a hall (`heard`), overlap the line before it (`over`) and be played again (`again`). George,
  Nishant and David speak the parts. All voices together cost 3,765 letters of the plan.
- The balance was found by measuring: how loud she is and how loud the radio is between 300 and 3,400 Hz at the very moment of the number. The first mix had the radio 6 dB louder than her there,
  because a pause of hers fell on it. Now it is 6 and 10 dB softer than she is.
- A radio with the band of a real one made "four" unintelligible for the recogniser. It is a little wider now.
- The cockpit is a photograph by day. Its windows are cut out, its light is taken away, the marks on its instruments glow, and outside there are stars, a layer of cloud and the lights of Delhi
  ahead. The first version was as dark as a real cockpit; on a telephone in daylight nothing of that would be left, so the shadows are lifted.
- The umbrella in Short 1 is drawn into a real photograph of a crowd. The first one could be seen at once. A search has to take longer than the announcement it covers.
- Traps: `word("d1", "you", 5)` counts every word that begins with "you", so "your" counts, too. Two pictures came at the wrong moment because of that. `look OUT film 0 0.1` means every
  tenth of a second and fills the memory; `0.1,0.2` means two stills.

## 2026-12-27, morning: the Shorts on four more networks

- Seven Shorts on Instagram, Facebook, Threads and LinkedIn, 28 posts, through the owner's own browser. New last card for them (no link stands under a video there), H.264 copies for LinkedIn.
- [social/soc.js](social/soc.js): one set of helpers for four sites. It looks at text, file, label and button before each "Post", and covers the page if something is wrong. The version in the
  repository is the tidied one; it ran on a test page of its own (right and wrong file, both ways of writing, a wrong text), the posts were made with the pieces it was put together from.
- Business Suite has no AI label. Instagram and Facebook have it in Edit of the finished post, so it was switched on there, seven times each, and read back.
- First planned for one a day at 7:30 pm; the owner wanted all of them at once. A planned post can be published early in the Planner, one by one; there is no button for several.

## 2026-12-27, night: two more films in which the viewer decides

- `films/titanic` (6:00, David): the viewer adds up the prices of a pile of telegrams, and the one without a price was the warning. `films/hudson` (4:19, David): the viewer sits in the captain's
  seat, later judges him, and learns at the end that his own decision took the 35 seconds that the simulator had left out. Three Shorts each. Both voices together: 6,723 letters of the plan.
- The 35 seconds had to be true and not only said. The film is cut around them: the length of the pause for the vote is what is left after the narrator's own speed, and a test measures it. The
  narrator was faster than planned, so one more true sentence went in.
- `album.py`: one camera for all photographs of a film, in halves and quarters so that a wide view of a large picture doesn't flicker.
- `hudson/board.outside`: the ground through the cockpit's windows is one satellite picture, turned into perspective with a homography for every frame, with haze by distance and a few towers. The
  windows are a mask painted once over the photograph of a real cockpit. No 3D scene, about 0.2 seconds a picture.
- A page of a report fills the frame first, and then the camera goes to the words that count. A phone cannot read a whole page.
- The tests looked for labels in the shot itself. They now follow a shot's own helpers and the constants of its file, and found three pictures of the Titanic Shorts without a proper label and
  four of the cockpit that said "real words" but not "Reconstruction".
- Traps: two fans of flight paths between the same two places draw a heart; different sizes help. `lens()` had a light square around it until the picture was multiplied with its mask before it
  was laid on. A PDF in the cloud browser takes one key press a call.
- The test for YouTube's 5,000 characters had never counted the narrator's credit, because the class it asked for one has an empty one. The Titanic text was 25 characters too long and passed.
  It now takes the longest real credit, counts the Hindi text as well, and was seen to fail on the old text.

## 2026-12-26, night: Oroville, the first old film that is made again in the new way

- The owner wanted new narration and a new look for all the early films. The numbers of that evening: the 26 old films had been shown about 2,000 times and watched 84 times. Nobody left
  them because of the voice, nobody was there. So one is told again from the beginning, and the rest wait for the numbers of 22 January.
- `films/oroville` (5:15, David): the viewer sits in the meeting, gets four numbered cards and votes on three. The second one, the warning about the wall, is gone, as the people who had
  warned were gone from the real decision. The numbers 1, 3 and 4 and the gap can be seen all the time. Three Shorts, two that open on the event and one choice.
- `board.passage`: a sentence of a report is cut out of its page word by word and laid out again in short lines. The letters are the page's own, a phone can read them, and there is
  nothing to type wrong. A line is (row on the page, first word, last word).
- Two cuts through the ground out of Blender: a hole that walks up the hill to the wall in 19 states, a slab that is lifted in 9, about two minutes each. The water isn't rendered. Next to
  each picture lies a second one that says for every pixel of water how many metres down the stream it is; `board.Ground` pours moving streaks over it. A slower river costs one number.
- The workspace cannot reach Wikimedia Commons or the report. Pictures and pages came as screenshots of a cloud browser at up to twice the size, put together from tiles.
- Water is the film's only effect, and nobody could hear it: while he speaks everything else steps back, and his pauses were too short for it to return. Three pauses are longer now and belong
  to the water: before the lake comes over the wall, when it starts to dig, and when the gates open.
- Traps: `word("k5", "even")` finds "evening". `check.pauses` leaves out short pauses, so its numbers don't line up with the lines by themselves. The rule that finds rebuilt scenes by
  their names took "tallest" for one.

## 2026-12-26, afternoon: the viewer makes the mistake first

- The owner asked for two films that could break through, and for a new direction if it takes one. The channel's own numbers (10,277 views in its life, 34.8 % stayed
  to watch, 7 subscribers): Shorts whose first picture is a real event hold 52 to 72 % of the people, diagrams and roofs 12 to 31 %. Outside, new small channels
  get 300,000 to 2.6 million views with "last minutes of a crew" films of ten minutes, and attention tests have been watched for fifteen years. Nobody was
  found who lets the viewer make the mistake of an accident report.
- `films/tricks`, "Six Tricks" (6:15, David): five tests from five official reports, each of which does to the viewer what it did to the crew, and a sixth, the
  colour of the frame, that changes from the first second to the end. Four Shorts, numbers 2 to 5. `films/balloon` (about 4:10, Samayra): the decision about Challenger
  as a made-up story with the real numbers, then only the words change. Two Shorts.
- `panel.Panel`: a scene is one picture without any lamp and one picture for the light of each lamp, all in linear light, packed into eight bits with a
  logarithmic curve. A lamp is switched on by adding its picture. Six Tricks has 20 such pictures of 4 to 6 minutes each and nothing else out of Blender.
- `evidence.py`: a table, cards with two faces and a camera over them. The technician's chart is the Commission's own figure 6 with its words painted out, so
  nothing on it had to be invented and nothing moves when the words come back. The gas and the flame are the only things that are drawn live.
- A narrator reads in acts. `ACTS` in a script says where a new one may begin, because a last act of three sentences sounded like another day. A Short asks only
  for the lines that its film has not recorded yet (`performance.still_to_read`).
- `sound.voice_track` lifts a line that is more than 3.5 dB softer than the others: "Let's put them on" was 12 dB down and gone on a phone.
- A Short of such a film stands alone. It has no part number and no "next part"; what comes next is the film. `test_each_short_is_a_puzzle_and_leads_on` knows both kinds:
  a question or a task on the first picture, "full video" said, and the link shown. The first Short of the balloon opened with "This is YOUR balloon."; the test asked for a
  question, and "Would YOU fly?" is the better first picture.
- The seven older Shorts read again by David and Samayra. The four upright flights over the Moon were flown again to fit the new times (19 minutes).
- Twelve private drafts in 45 minutes through the owner's browser, with everything typed in, until YouTube's daily limit. The way is written down in `docs/studio-upload`.
- Traps: `word("b2", "so")` also finds "some", because the search is by the beginning of a word. Shots are cached by code and cues, not by the scene pictures, so
  nothing may be rendered with draft pictures. The NRC's page on Three Mile Island no longer says that half of the core melted; an archived copy does.

## 2026-12-26: a narrator who tells instead of reads

- The owner still heard a machine. Measured against seven volunteers who read books aloud: people mix short pauses with long ones (a third of a second to more
  than one), and our pauses were nearly all 0.6 s. The cause was `Narration.read`: each sentence by itself, a fixed gap, then pace, pitch and loudness evened out.
- `SupertonicVoice` and `Narration.tell`: a passage is said in one go, cut into lines afterwards, and left as he said it. Two of the engine's voices are
  blended into one of about 91 Hz (`NARRATOR_BLEND`), so he is not a copy of anybody. It is about twenty times faster than Pocket and got every line of the Mars
  film right on the first pass. UTMOS gives the whole film 4.4, the woman's version 2.5, and short clips of real readers 3.9 to 4.4.
- Tried and left out: ZipVoice (unintelligible with these files), Supertonic 3 (as good, but every pause 0.38 s through sherpa-onnx), cloning a real reader
  (nobody asked them).
- sherpa-onnx fixes this engine's random numbers, so "another try" is another pace, a few hundredths away.
- `--voice` is now `supertonic` for every film. The flights of the Chandrayaan film were flown again for the new timing.
- New spellings: "Kulpana Chaavla" (at the end of a sentence "Kulpuhnah Chaavla"), "Teeton".

## 2026-12-25, late: a deep man's voice, and the first ten seconds

- The pitch of a voice was searched down to 110 Hz only. A deep man had no pitch at all or twice his own, and the step that keeps the passages at one
  height moved him up and down. It now goes down to 60 Hz and agrees with librosa's pYIN within 2 Hz on eleven voices.
- The voice chain cut everything below 85 Hz, which is where such a voice begins. For a voice below 140 Hz it now cuts at 48 and warms 85 to 260.
- The Mars film opens with what was lost and why, in four seconds, and asks the viewer to find the narrator's mistake at 0:11 instead of 0:30.

## 2026-12-25: Mars Climate Orbiter, the sixth film

- `films/mars`: 47 shots, no Short of its own. The first film in which the narrator makes the mistake herself: a number without a unit in the first
  seconds, a hint, and the answer at the end. `test_mars_leaves_out_the_unit_until_the_end` keeps it that way.
- `scenes/src/orbiter.py`: the spacecraft after NASA's line drawing, with the foil, the solar cells and the small shapes of `chandrayaan/scenes/src/lander.py`.
  Six and a half minutes of processor time for the still pictures, seven for the thirteen states in which sunlight turns it like a door.
- Mars is never invented: `disc` lights the real Viking mosaic from one side, and the horizon is a real photograph.
- The voice sometimes misses its own full stop and talks on for minutes ("A hundred and seventy what?"), and the listener breaks on that much
  sound with an error that says nothing. `continued` now skips such a take and asks again.
- NASA's site cannot be reached from the workspace, so the photographs were captured in the cloud browser at up to twice the screen's size.

## 2026-12-25: twelve private drafts on YouTube, and the words that go with them

- Uploaded with the owner's yes: Columbia, Chandrayaan and their six Shorts. The upload copies are HEVC, because the way into his browser takes
  3.8 MB at a time; they were compared with the originals (SSIM 0.975 to 0.986) and byte for byte after the upload.
- `publish.py` and `films/*/youtube.json`: title, question, hashtags, tags, playlists and Hindi texts, in one place and tested. Before this
  they lay in description files that nobody could compare with Studio. `--texts` writes them again without drawing.
- `thumbnail.py` and `--thumbnail`: the thumbnails can now be drawn from the repository, with Hindi words where there is a Hindi title.
- An archive with more than four pictures is named once in the credits, or two of the descriptions would have passed 5,000 characters.
- Found while checking: the subtitles of the drafts of Challenger and Teton Dam, and of the public Vajont film, had been uploaded and never
  switched on. The four drafts are put right. The public film waits for a yes.
- Also found: YouTube makes its Hindi voice from the subtitles that are switched on when it starts, about ten minutes after the upload. For
  the first Shorts that was too late. The order that works is in `PHOTO_DOCUMENTARIES.md`, "Words for YouTube".

## 2026-12-25: Chandrayaan-2 to 3, the fifth film, for viewers in India

- `films/chandrayaan`: 38 shots and three Shorts (6, 6 and 4 shots). A case without victims, so it may end well, and it ends with the real landing.
- The puzzle is a real pair of pictures: the Moon before and after the crash, laid on each other to a fraction of a pixel. The viewer looks for
  the change first; then the same two pictures are divided by each other, the way it can be done at home.
- `scenes/src/moon.c`: a renderer for one thing, a piece of the Moon with a low sun, because a still picture that slides is not a flight. Heights
  with craters in the numbers and shapes of real ones, shadows, the curve of the Moon; about a second and a half of processor time a picture.
- `scenes.Flight` plays such a flight, `put` places the lander in front of it and says where its engines are, `jet` draws the fire there.
  `parts.loupe` is a magnifying glass over a picture.
- Every flight comes with the position of the landing areas in each picture, so that a square on the ground stays on the ground.
- The tests check the speeds and areas against the numbers that parliament was given, and that the chairman's explanation names him.
- `creator-os photo-doc FILM --check` measures a finished film: loudness, pictures that stand still or are black, words that the recogniser no
  longer hears in the final sound, and how far everything else stays under the voice in the pauses. It was done by hand before.
- "Two" and "too" sound the same, and no take can make a listener choose the right one. `misheard` counted that as a mistake, so every line with
  "Chandrayaan two" was recorded twelve times. Such pairs now count as right (`SAME` in `narration.py`).

## 2026-12-25: Columbia, the fourth film, and the first with a series of three Shorts

- `films/columbia`: 44 shots, and Shorts of 6, 6 and 5. The evidence is the launch film itself (sixteen real frames, slowed down and lined
  up), the photograph of the test and the printed pages of the Accident Investigation Board. Reconstructions use NASA's own 3D models.
- A film can have several Shorts: `short_*.py`, `short2_*.py`, `short3_*.py`, drawn with `--short 2`. `vertical.py` holds what they share:
  captions, the band for a wide picture, and the last card (where the film is, then what the next part is about).
- Names. The recogniser accepts "chabla" for "Chawla", because nearly right is good enough for any other word. A line can now say how a
  name is spelled for the voice and how the recogniser writes it when it sounds right (`names=`). Such a sentence gets three times as
  many tries, and a take without the name is never the best one.
- `parts.Passage` cuts words out of a scanned page and sets them again in short lines, so that a phone can show them: the page's own
  words in the page's own order. `parts.Clipping` does the same with whole lines.
- `scenes.Cut` and `Monitor`: a rendered thing that moves in front of anything, and a rendered screen that shows whatever is put on it.
- Credits are grouped by page (`produce._credits`). Twelve quoted passages of one report had taken the description past YouTube's
  5,000 characters, and what is cut off there is the end, which is the credits.
- A new class in a shared file no longer redraws every film. It counted as altering everything it mentions.
- The sounds of this film were two decibels louder in the pauses than those of the films before, measured, so they were turned down.

## 2026-12-24: Teton Dam, the third film on archive photographs

- `films/teton`: 41 shots and a Short of 8. Nine photographs by the US Bureau of Reclamation, three real pages of the government's
  audit, and reconstructions for what nobody photographed: the crack beside the soil, the wells, the drain.
- `scenes.Seep`: rock and soil are rendered once in 14 states; the water is painted into the gap while the film is drawn, because it
  never repeats. A narrow place runs faster, clear water turns brown where it touches the soil, and the soil only opens where the
  water has been.
- `parts.py`: labels, evidence cards, questions and small shapes, moved out of Challenger's `shots.py` so that every film shares them.
  Checked: 49 of 49 Challenger shots, film and Short, come out the same to the last bit. They read the picture size from the kit each
  time; otherwise a Short drawn after a film would have used the film's.
- The four photographs of the growing hole are aligned by matching points, so the camera stands still and only the hole moves.
- The tests for cues, labels, licences, sound and drawing now run on all three films. They found a photograph without a label and a
  missing import before anything was drawn. A new one checks the film's numbers against the audit's.

## 2026-12-24: Challenger again, after the owner's review

What he heard and saw, and where it came from in the code:

| Complaint | Cause | Change |
| --- | --- | --- |
| Unnatural pauses, changing emphasis | The voice engine cuts its text at every full stop and starts from nothing each time: a new mood, and often a missing first sound ("old rubber" for "cold rubber"). Each line also had its own seed, commas were used as pauses, and `breathe` stretched every full stop | `passage`: each sentence is spoken with the end of the previous one in front of it, which is cut off again. `steady`: no pause without punctuation. Calmer sampling, one pitch, one loudness |
| Effects compete with the voice; scratching and sweeping opening | A pen or whoosh sound on every drawn line | None left. `score.py` was rewritten; `warm` in `sound.py` is the only music |
| Theatrical countdown and delivery | Tick, thud and bell at once; sentences like "Black, like coal" | One soft tick a second; the script rewritten in plain sentences |
| Chart too complicated | Two axes, a damage scale, a moving camera | One line from cold to warm |
| Only photographs | – | `scenes.py` and `films/challenger/scenes`: the joint, the ring, the rocket pieces, the empty room |
| Weak first seconds | – | Voice from the first tenth of a second, fire at the seal, three questions in 15 seconds |
| The Short ended without leading anywhere | It looped | It solves the chart, then opens a question that only the film answers |

- `misheard` counts a missing first sound as an error and a missing plural not. The old score took "old" for "cold" as nearly right.

## 2026-12-24: Challenger, the second film on archive photographs

- `films/challenger`: 45 shots, its Short, music and sound. All pictures are NASA's or the Commission's.
- `photo_doc/colour.py`: photographs that keep their colour. It is a file of its own because every shot's fingerprint covers `kit.py`,
  and a change there would redraw Vajont too.
- The listener wrote "that's" and the script was compared as "thats", so every line with an apostrophe looked misread and was
  recorded up to six times. Fixed, with a test.
- The sentence in the description that says what we drew is now each film's own (`DRAWN` in its script).
- The tests for cues, labels, licences and drawing run on both films.

## 2026-12-24: films made from archive photographs (photo-doc), Vajont remade

The owner's verdict on the uploaded films: template pictures, a flat voice, "only the thumbnails look real". So the Vajont
film was made again from the start, by a new package that shares nothing with the automatic renderer. See
[PHOTO_DOCUMENTARIES.md](PHOTO_DOCUMENTARIES.md); where the work stands is in [HANDOFF.md](HANDOFF.md).

- `photo_doc/`: real public-domain photographs, slow cameras, marker ink on top, water added inside the pictures, and a
  label on every one that says what is real. Cues hang on spoken words, so a new take moves the drawing with it.
- `creator-os photo-doc`: the film, its Short, subtitles, a description with chapters, sources and photo credits.
  Finished takes and shots are kept; a rerun draws only what changed.
- Voices: Kyutai Pocket TTS (free, local), Kokoro, ElevenLabs (off, with a price before anything is sent) or the owner's
  own recordings, for the whole film or one line (`--swap g8=recorded`). A recogniser checks the words of every take.
- `ai_video.py` keeps scenes that show the disaster itself, or its victims, as drawings: footage of them made by a model
  could pass for a record. `CREATOR_OS_VIDEO_GEN_REAL_EVENTS` turns that off.
- `standard` GPU clips are planned at 450 GPU seconds, not 300: the Wan team's own table gives 535 s on one RTX 4090.
- Optional dependencies (`pip install -e '.[photo-doc]'`): OpenCV (a camera move costs 2.8 ms a frame, 30 ms with
  Pillow), cairo (smooth ink lines), SciPy (sound), sherpa-onnx (runs the voice and the recogniser without PyTorch).

## 2026-12-20: the engineer's cut and three-part Shorts series (growth strategy v2, Fatal Flaws)

Fatal Flaws' Shorts brought about 99% of its ~6,500 views but almost no subscribers, and its 4-minute videos can't earn
watch hours. Strategy v2 moves the channel to two 12-20 minute episodes a week, each cut into a three-part cliffhanger Shorts
series, from 28 Dec 2026. See docs/ENGINEERS_CUT.md.

- `episode.py`: the format, its six parts, the series rules, the release plan. `CREATOR_OS_EPISODE_FORMAT` (default
  `engineers_cut`) is fixed on each run when it is created; studio runs (yt-automation) keep their own format.
- Script: a six-part prompt (1,800-3,000 words) and a `series` of three Shorts; the app adds the sources part itself.
  Quality: length, parts in order, a figure in the first 75 words, numbers in the mechanism, the viewer's question, and a
  series that chains. Research asks for 40+ facts. Chat-written scripts get the same brief and checks.
- Shorts: Part 2 and 3 open with "PART n OF 3" and the recap; every part ends on its question, then "Part n tomorrow" or
  "The full story is linked below"; 36 s at most; a missing part stops the run rather than break the chain.
- Packaging: part titles "Story, Part n/3: Question?", the series hashtag first, the order of the series as the comment to
  pin, and `release_plan.md` in the run folder with the Related video links to set by hand, day by day.
- QA: a rendered engineer's cut under 10 minutes fails.
- `seed/knowledge/vajont-dam.json`: the first episode (Vajont), 43 facts, used by `tests/test_engineers_cut.py` end to end.

## 2026-12-17: a plan's usage limit pauses a run instead of failing it

Two runs failed at research with "You've hit your 5-hour limit · resets 12:30pm (Asia/Kolkata)" and needed a manual
restart. `usage_limit.py` recognises the message and reads the reset time (with its time zone); the orchestrator pauses
the run with `_resume_after` (reset + 5 minutes, or an hour when no time is named), and the idle worker puts it back in the
queue after that, so it carries on from the step it was on.

## 2026-12-17: titles for strangers, and series playlists

- Long titles: 35-60 characters in one of two forms, "<name> <year>: <hook>" or one specific question that names the
  subject (the form of the niche's breakout videos from small channels). The " | Fatal Flaws" ending is off by default
  (CREATOR_OS_SEO_BRAND_SUFFIX): the channel name shows under every title, and the ending pushed the subject past where
  search (about 60 characters) and phones (about 40) cut titles. The yt-package linter scored the old titles 44/100.
- youtube/playlists.py: every public full video goes into its series playlist (Space Disasters, Dam Failures, Bridge
  Collapses, Aviation Disasters, Building Collapses, Deadly Machines and Software, Engineering Investigations), made on the
  channel when first needed. Ids and added videos are kept in settings, so nothing is added twice. Best effort after the
  uploads. The 20 public full videos were backfilled.

## 2026-12-17: animated openings (HyperFrames) and Shorts that hold viewers

The channel's own analytics: Shorts bring ~90% of views but are watched for 14 of ~50 seconds (30%); long videos get
almost none. A scan of the niche's breakouts from the last 120 days (YouTube data) showed small channels winning with one
striking question, Shorts that open on the action, and long videos of 10 to 19 minutes.

### Built
- `agents/opening.py`: the first narrated scene (the hook) is animated with HyperFrames
  (heygen-com/hyperframes, Apache-2.0, pinned with CREATOR_OS_HYPERFRAMES_VERSION). The model writes one composition timed
  to the recorded sentences from the verified facts; HyperFrames' check and the app's own (known numbers only, no media,
  no website names) feed fixes back up to three times; the CLI renders it locally and it replaces that scene. Usage
  reports to HeyGen are off. Any failure keeps the scene's motion graphics. CREATOR_OS_OPENING=off turns it off.
- Shorts: a question as the title, a hook of at most 14 words that starts in the striking moment, 1-3 short lines,
  20-35 seconds, a payoff that loops back. The first frame shows the drawing mid-action under the question, not a fade
  from black.
- Shorts link their full video: the link goes in the description (the full video is uploaded first) and in a comment from
  the channel after the uploads. The API can't pin comments.
- Sound: effects synthesised from noise and sine waves (impact, whoosh, rumble, crack, tick), timed from each scene's own
  events, at most five a scene; Shorts get a beat that builds to a hit on the payoff and an impact on the first frame.
  All original, so nothing for Content ID to claim. Trending songs were ruled out for that reason.
- Every mix ends in a limiter: the drum hit and an impact together pushed a Short over QA's -0.5 dBFS true peak.
- First full run (The Vajont Dam Disaster) passed with the opening, the new Shorts, sound and thumbnail, and was uploaded.

### Fixed
- The opening's output path was relative, so the CLI wrote it inside its project folder.

## 2026-12-16: a visual director that draws the subject

Researched topics came out as text cards: their facts carry no visual, so rules read one from the narration. Frames
of three finished videos showed almost no pictures, sentences cut at 60 to 120 characters, and a timeline that put
February 2003 before October 2002.

### Built
- `media/diagram.py`: a new `diagram` scene. A list of elements on a 1600x900 canvas (shapes in textured materials,
  water that rises, growing cracks, flowing particles, bursts, building fronts whose cells fall, people for scale,
  labels that never cover each other), each with its own entry, movement and exit. Wide, tall and thumbnail views.
- `agents/director.py`: the language model plans every beat, then draws 3 to 5 sets, three at a time. Beats on one set
  share the drawing, so the viewer watches something happen to it. No extra cost on a Claude or ChatGPT plan.
- Nothing it returns is trusted: specs must render, numbers must be in the script or facts, text must be complete.
  Beats it can't serve fall back to the rules in `visuals.py`.
- Shorts and thumbnails reuse the drawings.

### Fixed
- Dates without a year are placed only when the script makes the year clear; whole sentences on title cards.
- Shorts cut facts at 120 characters and spoke a beat twice when two of its facts were used.
- The narration may not name Wikipedia or a website (script prompt, chat-script check and quality gate).
- Rejecting a video marked its topic as produced for good. It now frees the topic, and the run ends as cancelled.

### Limits
- Drawings are simplified and not to scale, and a model can place a part wrongly: watch each video before approving.

## 2026-12-16: dashboard usability

- Runs, uploads and compliance reports show video titles instead of ids (`title` on runs; `title`, `kind`, `run_id`
  and `updated_at` on publications, newest first).
- Home leads with what needs the owner: a review banner, then runs in progress with a progress bar and plain step names.
- Navigation is grouped, shows how many videos wait for review, and works on a phone. Links meet contrast.
- Videos and Shorts have search, an "on YouTube" filter and paging; a player loads only when it is near the screen.
- Cancel asks first, "Make video" can't be sent twice, and messages replace the browser's alert boxes.
- The review form starts on "public" when CREATOR_OS_PUBLIC_PUBLISHING_ENABLED is true (else unlisted); the
  confirmation names the visibility.

## 2026-12-14: budget AI video on an hourly 24 GB GPU (branch feature/gpu-setup)

The serverless profiles cost about $5 to $9 a video; the owner expected ₹23 to ₹48 an hour.

### Built
- `budget` profile, now the default: LTX-Video 2B on an RTX 4090 from RunPod's Community Cloud ($0.34/h on
  2026-12-14; RTX 3090, A5000 and L4 as fallbacks). `budget_wan` runs Wan 2.2 5B on the same card with CPU offload.
- The app rents a fresh pod (no volume) when a run reaches its AI step and deletes it as soon as no run has clips
  on it, then after the idle window as a backstop. Billed from creation at the price RunPod quotes.
- The worker answers 503 on /health until its model is loaded, and deletes its own pod after an idle time or a
  maximum uptime (best effort: whether a pod's own key may delete it isn't documented).
- A clip limit per video: `max_clips` on a profile (15 for budget), `CREATOR_OS_VIDEO_GEN_MAX_AI_CLIPS`, and per run
  in the dashboard, API (`max_ai_clips`), CLI (`--max-ai-clips`) and MCP. Key scenes are picked first, as with the budget.
- `gpu-setup --profile budget`: rents one pod, makes the test clip, always deletes the pod, writes the measured time,
  the real hourly price and a new worker token; costs shown in dollars and rupees. Sets budget as the default profile
  when the old default has nothing to run on. `gpu-status` lists rented pods; `gpu-teardown --profile budget` deletes them.
- Estimates include the machine's start time (~15 min, billed).

### Estimates (not measured)
- About $0.17 (₹16) and 30 minutes for a 6-minute video with 15 AI clips on `budget`; about $0.34 (₹32) on `budget_wan`.
  LTX-Video 2B has no reliable published 4090 timing, so 60 s a clip is a planning figure.

### Not verified
- Nothing was rented or run on a real GPU; RunPod's REST API and the worker are faked in the tests.

## 2026-12-14: one-command GPU setup for AI video (branch feature/gpu-setup)

### Built
- Model and GPU picked together from a fresh look at open video models: Wan 2.2 TI2V-5B (Apache-2.0) on a 48 GB card
  for `fast` and `standard` (one shared endpoint), Wan 2.2 T2V-A14B on an 80 GB card for `high`. LTX-2.5 left the
  defaults (licence conditions). Profiles now carry their GPU list, disk size and the tier's price.
- `creator-os gpu-setup`: reads the RunPod key from backend/.env or Settings, checks the GHCR image can be pulled,
  shows the plan and the 6-minute estimate, asks, creates or updates the RunPod template and scale-to-zero endpoint,
  sends a test clip through the pipeline's own provider code, records its cost, and writes the endpoint, price and
  measured time into backend/.env without touching other lines. `gpu-status` and `gpu-teardown` too.
- A profile can have its own endpoint and price, so `high` runs on its own 80 GB endpoint.
- `CREATOR_OS_DEFAULT_VISUALS` (motion_graphics | ai_video) for runs that don't choose, scheduled runs included; the
  dashboard's Visuals select starts on it; `cli run --visuals`; the MCP tool passes an explicit choice through.
- Worker: uses RunPod's model cache when present, preloads the model while a worker starts, shares weights between
  the text and image pipelines, re-encodes clips too big to return, reports load and generation time separately.
- `.github/workflows/gpu-worker.yml` builds gpu-worker/ into ghcr.io/<owner>/ai-creator-os-gpu-worker.
- Tests no longer pick up gpu-setup's lines from backend/.env.

### Not verified
- Nothing was run on a real GPU or a real RunPod account; RunPod's REST API is faked in the tests.

## 2026-12-14: varied visuals without research specs; fair duplicate check

### Fixed
- "Apollo 13's Oxygen Tank" failed the quality gate twice ("visual variety too low"): live research gives facts no
  visual spec, and the old fallback only knew big_stat, text_reveal and quote. `agents/visuals.py` now reads each
  beat for what it can show (quotes, comparisons, several amounts, dates and mission times on a timeline, cause and
  effect, lists, one number) and plans the storyboard so neighbouring scenes differ, there are at least 4 types and
  there is a thumbnail hero. `graphics.spec_problems` rejects specs that wouldn't render; the old Apollo script now
  plans 9 scene types.
- The "too similar to an earlier script" check counted drafts from runs that failed or were cancelled before
  anything was uploaded (for example the two rejected Apollo drafts), so a re-queued topic could be rejected by its
  own failed attempts. Those drafts no longer count; a run that uploaded and then failed still does.

### Verified here
- 144 fast tests and the slow end-to-end runs pass on Windows; the new duplicate-check test fails on the old code.

## 2026-12-14: packaging for views, from peer research (docs/GROWTH_STRATEGY.md)

### Built
- Research: 10 peer channels' public data (about 100 uploads each) and 11 topics' YouTube search results, pulled
  through the Data API, plus published studies. Findings and tables are in GROWTH_STRATEGY.md.
- SEO step: hook-first titles ("<specific hook>: The <event>", then " | <channel>" when it fits), a keyword-first
  description with chapters, sources, a series line and 3 hashtags, 10-15 tags, 2-4 word thumbnail text with the
  thumbnails re-drawn, Shorts hook titles. It looks up what already ranks for the topic (cached 14 days) and tells
  the model to be clearly different, and shows the peers' best titles as format examples.
- `creator_os/competition.py`, `creator-os topic-check` and `creator-os peer-research`; settings
  `CREATOR_OS_SEO_COMPETITOR_CHECK` and `CREATOR_OS_SEO_BRAND_SUFFIX`.
- `POST /api/runs/<id>/refresh-seo` re-packages a run waiting for approval.
- Scripts open with the consequence and the flaw the title promises (no greeting) and end with what changed afterwards.
- Thumbnails drop long captions from number visuals.
- Tests no longer pick up the owner's Claude Code / Codex model choices from backend/.env.

### Verified here
- 131 fast tests pass on Windows, plus the slow end-to-end runs. `peer-research` and `topic-check` ran against the
  real API. Hubble's metadata was re-packaged before upload.

## 2026-12-12: AI video spending fixes (branch feature/subscription-llm-mcp)

### Fixed
- Reaching the per-video cap, a monthly budget, a provider refusal or the time limit dropped clips already on the GPU:
  they were never collected, cancelled or recorded. Now only clips not yet sent fall back; jobs in flight are
  collected and charged, and finished clips are collected before the time limit cancels the rest.
- Spending counts what the provider bills: RunPod Serverless adds the wait before a clip ran (`delayTime`, which holds
  the cold start) and the endpoint's idle window to the run time; a pod the app starts is charged for its running time,
  start to stop; jobs the app cancels are charged for the time they ran. Details in AI_VIDEO.md.
- A budget too small for every clip ran out partway through: AI footage for the first scenes, motion graphics for the
  end of the video and every Short. Now the clips are picked before anything is sent: picture scenes first, then whole
  Shorts, then data scenes, each scene or Short whole, spread through the video. With paid calls off nothing is planned,
  so the GPU (or an hourly pod) is never contacted; before, a pod was started and then nothing was sent.
- A pod's own RunPod stop time was set only when the app started it, so a second run on a pod that was still on could
  be stopped partway through. Now the stop time is a lease (`VIDEO_GEN_POD_LEASE_MINUTES`, 30) moved forward with
  `PATCH /v2/pods/{id}` while the pod is used (each pass, and from the poller while a queued run has clips on it), and
  a pod started by hand gets one too. A pod the app loses track of stops within one lease.

### Verified here
- On Windows: 96 tests pass and 21 are skipped (the sign-in tests need Linux or macOS), plus the slow end-to-end AI
  run. The 12 new tests and the strengthened paid-calls test each fail on the code before these fixes.

### Not yet verified
- The counts against a real RunPod invoice, and the stop-time calls against a real RunPod pod (written from RunPod's
  API reference and pod lifecycle guide).

## 2026-12-12: optional AI video clips on rented GPUs (opt-in, branch feature/subscription-llm-mcp)

### Built
- `providers/video_gen.py`: the only GPU-aware module. Stand-in `mock` (ffmpeg test clips, $0), `runpod_serverless`
  (pay per second) and `http_worker` (an hourly machine running `gpu-worker/`, with optional RunPod Pod start/stop and
  RunPod's own stop time as a backstop). Quality profiles `fast` (LTX-2.5), `standard` (Wan 2.2 TI2V-5B, default) and
  `high` (Wan 2.2 A14B), overridable in `.env`.
- `ai_clips` step between keyframes and scene rendering, only for runs started with `visuals=ai_video`. Jobs are kept
  in a per-run manifest (never resubmitted or paid twice); the run waits in `awaiting_gpu` without holding the worker,
  and a poller re-queues it. Per-clip retries and timeouts, a whole-step time limit, a per-video cap, a monthly GPU
  budget and the global paid-call guard; every failure falls back to motion graphics for that clip.
- Renderer: AI clip as the scene background (conformed to exact frames), with captions, and the data graphics on top
  for data scenes. Shorts get vertical clips.
- Disclosure: description says the visuals include AI-generated footage; compliance blocks AI footage without it.
- API (`visuals`, `video_profile`, `video_start_from`, `/api/video-gen`, connection check, GPU keys as write-only
  secrets), MCP `start_video` options, dashboard (Command options and estimate, Settings card, approval summary).
- `gpu-worker/` (diffusers generator, RunPod handler, HTTP server, Dockerfile) and docs/AI_VIDEO.md.

### Verified here
- 109 tests pass (85 existing + 24 new), including one small end-to-end AI run on the stand-in GPU through QA,
  compliance and approval. The dashboard builds.

### Not yet verified
- The GPU worker on a real GPU and a real RunPod account (no account, no spending). GPU seconds per clip in the
  cost estimate are planning figures from model cards, not measurements.

## 2026-12-12: LLM steps on the owner's Claude or ChatGPT plan (branch feature/subscription-llm-mcp)

### Built
- **CLI providers** (`providers/cli_llm.py`): `claude_code` runs Claude Code headless (`claude -p --output-format json`)
  and `codex` runs `codex exec --json`, each signed in with the owner's own plan. Every call runs in an empty temp
  folder with no MCP servers and no file/shell tools; research and fact-checks get web search only. API-key variables
  are stripped from the CLI's environment (`CREATOR_OS_SUBSCRIPTION_ONLY`), so the CLIs can't silently bill an API key.
- **Chat-assistant provider** (`providers/assistant.py`, `llm_tasks` table, `/api/llm-tasks`): a pipeline step's LLM call
  is handed to the chat connected over MCP, which answers it on its own plan; unanswered tasks expire and the chain
  falls back. "Connected" comes from the MCP server's calls (`X-Creator-OS-Client` header, owner token still required).
- **MCP server** grown from 7 script tools to 15 tools plus a `make_video` prompt: system status with recommendations,
  any-topic runs, a per-run preferred provider with the rest of the chain as fallback, LLM tasks (get/answer/decline),
  pause/resume/cancel, a sign-in test, and a read-only video package. Optional run ids default to the latest run; API
  calls retry while the server restarts (reads only for timeouts, so a write is never sent twice). Still no approve or
  upload tool.
- Pausing or cancelling while a step waits for the chat now pauses the run instead of falling back to the next provider.
- **Any topic**: `start_video(topic_title=...)` / `POST /api/runs {"topic_title"}` creates an owner-requested topic that
  is researched live by the first web-search-capable provider. Sources without Gemini grounding metadata are probed;
  dead links (404/410, unknown host) are dropped, and the fact-checker rejects claims left without a working source.
- Grounded calls now skip providers that can't search (OpenRouter, Bedrock) instead of letting them "verify" from memory.
- `creator-os llm-check [--web]`, `/api/llm/providers`, `/api/llm/test`, and a Settings card with per-provider tests;
  the Command page takes a free-text topic.
- Docs: SUBSCRIPTION_LLM.md (Claude Desktop, Claude Code, Codex config snippets), CLAUDE_CODE_SETUP_PROMPT.md.

### Verified here
- 85 tests pass (63 existing + 22 new). The CLIs are faked with small executables that record their arguments,
  stdin and environment; one slow test renders a full video with (fake) Claude Code writing the script and SEO.
- The real `claude` 2.1.346 and `codex` 0.177.3 CLIs accept every flag used; neither is signed in in this
  environment, and `llm-check` reports that with the sign-in command.

### Not yet verified
- A real call through a signed-in Claude Code or Codex (needs the owner's own sign-in), and how the plan's usage
  limits hold up over a full run (research + fact-check + script + SEO is about 4 to 8 calls per video).
- Claude Desktop / Codex following the LLM-task loop in a live chat; the tool flow is tested with the MCP client
  in-process.
- Windows paths for the CLIs (`claude.exe`, npm `.cmd` shims): handled by `shutil.which` and stdin prompts, not run here.

## 2026-12-11: first milestone prototype

### Environment found
- Python 3.13, Node 22, ffmpeg 6.1, 4 CPU cores, no GPU.
- Reachable: PyPI, npm, Google Gemini API, YouTube Data API, Google OAuth, GitHub releases.
- Blocked by the build environment's network policy: Wikipedia, Hugging Face, OpenRouter, Debian package mirrors.
  So: research ran from curated seed packs, the Kokoro voice model came from its GitHub release,
  and the Docker image could not be built here.
- No YouTube channel connected and no LLM key provided, so everything ran on free/offline providers.

### Decisions
- **LangGraph** state machine as the CEO Orchestrator, SQLite checkpoints, interrupt for owner approval.
- **Original visuals only**: a procedural motion-graphics renderer instead of stock footage or
  image-generation APIs. Zero licensing risk and zero cost; the style is clean infographic, not cinematic.
- **Kokoro-82M** (Apache-2.0) for narration on CPU; espeak-ng as a fallback.
- **Per-sentence narration** so captions and chapter times are exact.
- **Citation audit** fact-check offline (a numeric claim needs a primary/official/academic source or two
  sources); live grounded re-checking when Gemini is configured.
- **Calibration mode** enforced in the publisher, not just the UI.

### Runs
| Run | Topic | Output | Result |
|---|---|---|---|
| run_758e8dc6 | John Snow's cholera map | 6:02 video, 2 Shorts (49 s, 50 s), 2 thumbnails | QA and compliance passed; fact-checker rejected 1 of 20 claims (single secondary source for a numeric claim) |
| run_eefa4d7b | Tacoma Narrows Bridge | 2:48 video, 2 Shorts (48 s, 37 s), 2 thumbnails | QA and compliance passed |
| run_33ab323c | Mars Climate Orbiter | – | used to test pause → resume → cancel through the API; cancelled as intended |

Measured on all finished videos: −14.7 LUFS integrated, true peak about −1.3 dBTP, 0 % dead air,
1920×1080 / 1080×1920 at 30 fps, captions in sync. Both runs are waiting at the approval step.

### Bugs found and fixed
- Shorts step crashed on a duplicated keyword argument; fixed and the run **resumed from its checkpoint**.
- Pause/cancel status was rolled back because the exception was raised inside the DB transaction (found by tests).
- Agent timeouts waited for the stuck call to finish; now the call is abandoned.
- Publisher read a detached DB object after the session closed.
- Vertical layouts: captions overlapped visuals in Shorts; visuals now render in a content box above captions.
- Weak offline tags (truncated titles, months, lone words); replaced with phrase-based tags.
- 130 MB of intermediate audio per run; now deleted after mixing.
- OAuth: plain-http loopback redirect and scope widening would have failed with oauthlib; handled.

### Tests (37, all passing, ~1 minute)
- Cost guard (disabled by default, daily/monthly limits, estimate labelled), encrypted secrets.
- Agent base: retries with backoff, non-retryable errors, timeouts, input validation, per-attempt logs.
- Each content agent on its own; fact-checker rejects weak/unsourced claims and thin dossiers; quality gate rejects repetitive scripts.
- QA rejects a wrong-size silent video; compliance rejects uncertain licences, unsourced claims, missing disclosure and clickbait titles.
- YouTube (Google's HttpMockSequence): resumable upload with 503 retries, dedupe of a second upload,
  recovery of an interrupted upload without re-uploading, permanent-error handling, scheduled-publish body,
  calibration privacy override, approval/QA/compliance requirements, OAuth round trip with single-use state and revoke.
- Orchestrator: pause → cancel, budget auto-pause before production, and a **full end-to-end run**
  (small render size, espeak voice) through approval and a mocked upload.
- API: auth, run lifecycle controls, approval needs a connected channel, write-only secrets, schedule validation.

### Not yet verified
- A real upload to YouTube (needs the owner's channel and approval).
- Gemini, OpenRouter and Bedrock calls (no keys in this environment).
- The Docker image (package mirrors blocked here) and PostgreSQL/S3 backends.
- The dashboard was built and exercised through its API, but not viewed in a browser here.
- Seed-pack facts were written from general knowledge with cited sources; the sources were not
  re-fetched in this environment. Review them, or add a Gemini key so claims are re-checked live.

### Next
1. Owner connects the channel; first calibration upload (unlisted).
2. Gemini key → live research for any topic.
3. Phase 2: niche discovery, market research, competitor intelligence (public API stats), content strategy.
4. Analytics loop and growth recommendations from real retention data.
