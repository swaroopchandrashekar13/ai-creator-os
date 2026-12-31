# Documentaries on archive photographs

`creator_os/photo_doc` makes a film from real photographs with a pen drawing on top. It exists because the automatic
films looked like templates: one ruler and one dam in every scene, and a voice that read. Here every film has its own
script, its own shots and its own sound, and only the tools are shared.

## Make the film

```bash
cd backend
pip install -e '.[photo-doc]'
creator-os photo-doc --get-models        # the narrators and the listener, about 600 MB to download, once
creator-os photo-doc vajont --stills 24  # a contact sheet, to look at first
creator-os photo-doc vajont              # the film:  data/photo-doc/vajont/vajont.mp4, .srt and .txt (description)
creator-os photo-doc vajont --short      # the vertical Short
creator-os photo-doc columbia --short 2  # the second one of a series
creator-os photo-doc vajont --check      # measures the finished film: loudness, still or black pictures, lost words, background
creator-os photo-doc columbia --texts    # only the words for YouTube: columbia.txt and youtube.json next to the film, nothing is drawn
creator-os photo-doc columbia --thumbnail  # thumbnail.jpg and thumbnail-hi.jpg
```

It needs ffmpeg and the cairo library: `sudo apt install ffmpeg libcairo2`. These steps were run in an empty environment on
Linux only. On the owner's Windows laptop, WSL (Ubuntu) with the same line is the likely way; neither that nor plain Windows
nor a Mac has been tried. Install with `-e` as shown: the narrator's reference clip lives in the repository (`seed/voices`), not in
the package.

Everything runs on your CPU and costs nothing. Stop it whenever you like: finished takes and shots stay, and the next run
carries on.

## Change the voice

```bash
creator-os photo-doc vajont --swap g8=recorded             # you say line g8, he says the rest
creator-os photo-doc vajont --voice recorded               # you say everything
creator-os photo-doc vajont --voice elevenlabs --estimate  # what that would cost, in dollars and rupees; sends nothing
```

Your own takes go in `data/photo-doc/vajont/recordings/`, one file a line (`g8.wav`, `g8.m4a`). The line names and the
words are in `films/vajont/script.py`. A take is stored under the voice that made it, so switching back is free.

After a voice change, only the shots whose cues moved are drawn again, and after a change to the drawings only the shots
that use the changed code. That works because a cue is tied to a word ("when
she says *crack*"), never to a second on a clock, and because a shot is drawn in its own time, not the film's.

| Voice | Cost | Notes |
| --- | --- | --- |
| `david`, `samayra` | ElevenLabs Starter plan | The narrators since 26 December 2026. They read the whole script outside and are cut into lines (`performance.py`). `NARRATOR` in `script.py` says who tells the film, `DIRECTION` how lines begin. |
| `george`, `nishant` | the same plan | Never the narrator. They play parts: a radio operator, a controller, a loudspeaker. |
| `teller`, `teller-hi` | free | The deep storyteller since 30 December 2026, the same man in English and in Hindi (Supertonic 3, `TellerVoice`). For whole films when no ElevenLabs letters are left. |
| `supertonic` | free | For drafts: a man of about 91 Hz, two voices of Supertonic blended (`NARRATOR_BLEND` in `models.py`). Says a whole passage in one go. |
| `pocket` | free | **Not for anything the owner hears** (30 December 2026: "worst"). The young woman of the first films. Starts again at every full stop. Copies the pace of a reference clip. Up to six tries a line; a speech recogniser picks the take that says the right words. Put a clean minute of your own voice in `backend/models/narrator.wav` and it narrates as you. |
| `recorded` | free | You. The only one that is not a synthetic voice. |
| `kokoro` | free | The app's older voice. |
| `elevenlabs` | paid | Off until `CREATOR_OS_ALLOW_PAID_CALLS`, a budget, a voice ID and a price per 1,000 characters are set. A request that breaks off is never repeated by itself. |

### More than one voice

A `Line` can belong to somebody else than the narrator:

- `by`: who says it. Every voice reads its own part: `--voice nishant --script-for-narrator`, then `--voice nishant --performance FOLDER`.
- `heard`: what it comes through, `radio`, `cockpit` or `hall`. The recording stays clean, `heard_through` in `sound.py` does it in the mix. The radio is wider than a real one: with less than
  about 250 to 3,800 Hz the recogniser took "one four zero" for "one point zero".
- `over`: starts so many seconds after the line before it has started, while that one is still being said. While the narrator talks the other voice steps back (`UNDER`), and the film goes on
  when both have finished.
- `again`: an earlier line's own recording once more, or the part of it that says `text`. "Listen again" must not be another reading.

## Make another film

Copy `films/vajont` and replace the content:

- `script.py`: one `Line` each: name, words, the pause after it. No fixed parts and no fixed length: let the story decide.
- `photos.json` and `photos/`: every picture needs its page, author and licence. The tests refuse one without.
- `shots.py`: `SHOTS` lists which line each shot starts with. A shot is one function that draws frame `T`.
- `score.py`: the sound, tied to the same words.
- `youtube.json`: the words for YouTube, one entry for the film and one for each Short (see "Words for YouTube").
- `thumbnail.py`: the photograph, the part of it, and two to four words in English and Hindi. The tools are in `photo_doc/thumbnail.py`.
- `scenes/`: reconstructions, if the film needs any (see below). The Blender scripts are in `scenes/src`.

Lines that belong together go into one `passage(...)`. The narrator says a passage in one go (up to about 260 letters, longer ones in two) and
it is cut into its lines afterwards. A line recorded alone starts and ends like a speech of its own, and ten of them in a row sound like ten
moods. Punctuate the way it should be said, and no comma just for effect.

### What makes it sound like a person

Measured on 26 December 2026: seven volunteers of LibriVox reading for three minutes each (the pauses and the pitch) and six short clips of others
(the score), against our narrators. "Natural" is what UTMOS, a program trained on
people's opinions, gives out of 5. It is a guide, not an ear.

| | People reading aloud | The woman (Pocket) | The first deep samples (Pocket) | The narrator now |
| --- | --- | --- | --- | --- |
| Natural | 3.9 to 4.4 | 2.5 | 3.3 to 3.8 | 4.4 |
| A short pause, a middling one, a long one | 0.3 / 0.5 / 0.8 s | 0.5 / 0.5 / 1.0 s | 0.6 / 0.6 / 0.7 s | 0.5 / 0.8 / 1.1 s |
| How far the pitch moves (standard deviation, semitones) | 2.7 to 5.4 | 3.0 | 2.5 to 3.3 | 3.1 |

What had made it a machine was our own code: every sentence spoken by itself, the same 0.42 s after each, then speed, pitch and loudness evened
out. `Narration.tell` leaves all of that alone. It only touches a pause that is far too short or too long, and says a passage of a few words a little slower,
because it stands alone for a reason. His pauses are still longer than a book reader's, because the scripts add time to look at the pictures. If a film feels slow,
shorten the pauses in `script.py` first.

A name that the voice gets wrong is spelled the way it sounds, with the real spelling in the caption, and `names=` says what the
recogniser writes when it is right: `("chaavla", "chavla")`. Find both by trying a few spellings on one sentence.

## Sounds are recorded, not made of noise

Rain, sand and water made from filtered noise sound like a radio between two stations. The owner heard it at once (30 December 2026: "audio is worst"). `recorded.py` has fifteen real recordings, all CC0: `real("rain", seconds)` lays pieces of one over each
other for as long as a scene lasts, `once("thunder")` plays one from beginning to end. `films/panshet/score.py` is the pattern: few sounds, each from something in the picture, quiet chords under the telling, one low note at a turn, and `STEPS_BACK` at 0.60.

## The film in Hindi

`creator-os photo-doc FILM --hindi` makes a second video from the same pictures, told in Hindi, with Hindi words on them. It needs `films/FILM/hindi.py` (Panshet's is the pattern): `SAID`, one entry a line, told anew and not translated word for word, with the Hindi word that each cue
hangs on; `SHOWN`, the Hindi for every text on the pictures; `PATTERNS` for numbers with units. Keep the order of the thoughts, or a picture comes before its words. `hindi.py` in the engine records the lines, checks them with a recogniser that knows Hindi and tries again when more than 6
letters of 100 came out differently. English names, sources and licences stay English.

## A series of Shorts

A film can have several: `short_script.py`, `short2_script.py`, `short3_script.py`, each with its shots and its sound. They share the
film's takes, photographs and reconstructions. What every one of them needs is in `vertical.py`.

- Each part is a puzzle of its own, with the question on the first picture and the answer inside. Nobody has to have seen part 1.
- **The first second is a real picture**, a photograph or film from the event, over the whole frame, with the question's first words on it. The reconstruction or the model comes after it. The owner on
  29 December 2026: "real image should come in begining itself that's how we can keep the audience". The channel's own numbers say the same: Shorts that open on a real event kept 52 to 72 % of the people, diagrams 12 to 31 %.
- A guess gets three to three and a half seconds, a search five, a vote in a film four and a half. Until 29 December it was about a quarter more.
- The last card (`finish`) says where the film is, then what the next part is about. That line is the reason to subscribe.
- The number of the part is small. On this channel the titles that began with a number got the fewest views, and questions the most.
- Nothing to read below 80 % of the height: YouTube puts its own title and buttons there.

## Reconstructions

`photo_doc/scenes.py` moves and lights pictures that were rendered in 3D beforehand. A room is rendered once, with a picture of
how far away everything is, and the camera moves a hand's width through it. What really changes, like the joint that opens, is a
row of states. Fire is drawn while the film is drawn. It costs nothing and needs no graphics card: about a minute or two for a
room, 13 seconds for one light of one state of the joint, on two processor cores.

Use one only for what no photograph shows and words explain badly: how the part fails, or a room nobody photographed.

`tests/test_photo_doc.py` checks a new film without being told about it if you add it to `FILMS`.

`photo_doc/parts.py` holds what every film shares: source labels, evidence cards, numbered questions, dots and arrows. Import it in a
new film's `shots.py` and put `_parts` into `BASED_ON`. Ways to use a 3D scene, all in `scenes.py`: `Still` (one picture, the camera moves a
hand's width through it), `Joint` (a row of states, with fire drawn in), `Seep` (a row of states with a gap, with water drawn in), `Cut` (a
thing on nothing, that moves in front of whatever is behind it), `Monitor` (a screen in a room, that shows what you put on it) and `Flight`
(a camera flight that was computed beforehand; `films/chandrayaan/scenes/src` makes one over the Moon). A flight lasts as long as its shot,
so make flights after the voice, and again when the voice changes (the Chandrayaan film: about 45 minutes on two cores). `put` and `jet` place a rocket in front of it with its fire.

To show a sentence of a report, cut the passage out of the page as a picture and use `Passage`: it sets the page's own words in short lines
that can be read on a phone, and `read` runs the highlighter over them while she says them.

## Films that test the viewer

Since 26 December 2026. The film does to the viewer what the flaw did to the experts, and only then says whose accident it was.

1. **The mechanism comes from a report.** A test is only worth making if an official report says that this very thing got past trained people. The report's own words
   stand on the screen afterwards.
2. **Nothing is hidden, only unnoticed.** Whatever the viewer needed was visible or audible the whole time, at a readable size, and the film shows where. Before a render,
   check that no caption covers it.
3. **Made-up is called made-up.** A story, a panel or a timing that is ours carries its label from the first picture to the last. Numbers are real or absent.
4. **The viewer is never the fool.** "You're in good company", then who else fell for it. The dead are not a punchline: black, silence, the number, and on.
5. **One sentence to take home for each test**, and it has to work in an office, a kitchen or a class.
6. **The evidence stays where it is.** In the balloon film the cards are turned over and the chart gets its words back, but nothing on the table moves. That is the proof
   that the film did not cheat.
7. **What is talked over can still be heard.** In the Charkhi Dadri film the narrator speaks while the radio says the number that the viewer is asked for later. Measured between 300 and
   3,400 Hz, the number is 6 dB softer than she is the first time and 10 dB the second time. Softer would be a cheat, louder would give it away. Her words must lie on the number and
   not a pause between them, so `over` is set by measuring and not by ear.
8. **A thing to search for has to take a while.** The red umbrella of its first Short was drawn three times, each time darker and further behind other people. Whoever has it in the first second has
   his ears free again, and then the Short is over.

## Science that is fun to watch

The owner on 28 December 2026: "we should go with entertainment plus science not just science". So every film from the Key Bridge on is worth watching with the sound off, and the science is said
while something happens.

1. **One experiment a film, and it is the biggest thing in it.** Something moves, breaks, falls or races, and the viewer guesses first. It is a real experiment or a real simulation: in
   `films/keybridge` nobody drew how the model falls, `scenes/src/collapse.py` works it out from the weights, and each crack in the sound is one bar at the moment in which it broke. If we have
   to push it to get the result we want, it is not an experiment and does not go in.
2. **The first ten seconds promise it.** Three seconds of the experiment, stopped before the end, with "later".
3. **Something moves in every picture.** The camera, a ship, the traffic, a clock. A map is alive: cars drive on it and stop where the police car stands.
4. **The explanation is one plain sentence, said while it happens.** Not before, as a lesson, and not after, as a summary. A number becomes something to see: ten times as heavy is a bar ten times as long.
5. **The viewer plays a part.** He is somebody with a decision to make and the time that this person really had. If the film says "real time", it is, and a test measures it.
6. **The dead stay out of the fun.** The model is a model, on a table. Where the real people are concerned there is no game, no joke and no effect: black, silence, the names. The night of the
   accident and the experiment are two different places and never cut into each other.
7. **Short 1 is the experiment**, upright, rendered for a telephone and not cut out of the film.

## The first 90 seconds

**The order of every opening, the owner's rule since 31 December 2026:** "opening should start with good relevant picture what is the accident and what is the impact that will hold the audience till the end and
also narration should start with the is the accident and what was the impact then start with the real evidences and video".

| When | What | In the Panshet film |
|---|---|---|
| 0:00 | The accident: its strongest picture, moving, with its words on it from the first frame | the dam torn open; "On the twelfth of July, 1961, the dam above Pune broke." |
| by 0:08 | The impact: one picture, one number, one thing that stays open | a flooded street, 5,000 homes; the dead: "Unknown" (the real line of the handbook) |
| by 0:17 | The choice: back to the moment before, the viewer stands there | "The day before, you're standing on that dam. A or B?" |
| right after | The first real record, with its source | "Earth-filled bags were dumped ... to no avail" |
| by 0:45 | What the start promised | the dam of 20,000 grains |

`OPENING` names the four lines (event, impact, task, payoff) and a test measures them. Which picture opens a film: real film or a real photograph of the accident that may be used; if none is free, a labelled
reconstruction without people, and a real record at most fifteen seconds later. If a photograph exists but isn't free (Sakal and others have pictures of Pune in 1961), Swaroop can ask for it, and it takes the
reconstruction's place. Shorts open the same way: what happened, what it did by second 5, the question by second 9.

**Behind the opening: TRAP** (the owner, 31 December 2026, 23:58; the accident and its impact stay first). For the next film; Panshet was made before it.

- **Tease**, by 0:13, right behind the impact: one sentence on what he will know if he stays ("By the end, you'll know when the city was warned."). The choice may then come by 0:20.
- **Rehook**, every 15 to 20 seconds: a contradiction, a clue, a result, a new question. It says something new, or it isn't one.
- **Answer late:** the big question of the tease in the last third. Small answers on the way, and the experiment by 0:45 as before: that part is measured on our own channel.
- **Push to the next:** at most 15 seconds behind the answer, one sentence to take home, then the next film by its own accident, on the end screen while it is said. It has to be public. The question for the comments moves to the choice and into the pinned comment.

The plugin (3.6.0) measures it with `TRAP = {"tease": ..., "rehooks": [...], "answer": ..., "next": ...}`; `cinema/opening.py` there is the code to bring over when the next film is made here.

**A flood in one still picture.** `films/panshet/scenes/src/breach.py` and `street.py` render one picture each, and beside it where every pixel lies in the scene and which pixels are water (`wet.py`).
`board.torrent` draws foam that runs over that shape, half a second to a second a frame, without Blender.

What was known before:

From YouTube's own curve of the Chandrayaan-2 film, 27 to 30 December 2026: 97 % at the start, 66 % at 0:30, 50 % at 0:50, 33 % at 1:40, and then flat to the end. The curve moves in steps of 3.3
points, so it rests on about 30 viewers. That is few, but the falls sit on sentences:

| Seconds | Lost | What was said |
|---|---|---|
| 0:14 to 0:20 | 13 points | the hook is over; "So where is it? How can ... And what did India change ..." |
| 0:27 to 0:37 | 16 points | "Here's the evidence, one piece at a time." "This is Vikram, the lander of Chandrayaan-2, before it left the Earth in July 2019." |
| 0:44 to 0:47 | 7 points | "On the 7th of September, it started down from 30 kilometres" |

The first sentence had asked "Can you see it?", and the viewer could try it only at 1:23. So the film is not too long. It stops being what he pressed on.

1. **The first picture is the thumbnail's promise, the first sentence is the title's.** Citicorp's thumbnail is a photograph ("NO COLUMN HERE"). Its first 38 seconds are blue slides with text, and
   the columns come at 0:37. Average view: 21 seconds (about 12 viewers).
2. **One question, not a list,** and no sentence about the film itself ("here's the evidence, one piece at a time").
3. **Something to do by 0:15 (0:17 where the accident and its impact come first), and what the start promised by 0:45.** `OPENING` in the film's `script.py` names both lines, and a test measures them.
4. **No background before that.** Who, when, where, what it was built for: later, when the viewer already wants to know, or never.
5. **After that, something new every 15 to 20 seconds until 1:30:** a result, a turn, a new thing to try.
6. **One thing stays open to the end.** In the Tacoma film: "five days earlier, a professor had found the cure".

`films/tacoma` was the first to be turned round after this: the experiment moved from 2:19 to 0:41, the drive of 1940 from 0:17 to 2:25. Compare it with Chandrayaan-2 at 0:30 and 1:30 when both have
at least 100 viewers in the curve; before that a difference of ten points can be chance.

## Words for YouTube

`youtube.json` holds what is typed into Studio: title, the question for the comments, three hashtags, tags, playlists, and title, text,
question and chapter names in Hindi. `publish.py` puts them together with what the film knows by itself: chapters with their times, sources,
photo credits, what was drawn or rendered by us. The tests check the lengths that YouTube takes (100, 5,000 and 500 characters).

- The description begins with what happened, not with the channel. After it: the question, the playlist and the subscribe link. YouTube
  folds the rest away. In a Short nobody can tap a link, so it gets none.
- A Short is in no playlist. It would play between two films.
- The first three hashtags stand above the title. In a film that tests the viewer they must not name the accident.
- The sources and credits stay in English in the Hindi text. They are names and addresses, and the licences ask for them.

What to do in Studio, in the order that worked on 25 December 2026:

1. Upload as a private draft.
2. At once: Languages, "Upload manual", the `.srt`. Then the pencil next to "Video language", "Manual subtitles", "Publish", "Update".
   Until that second step the subtitles are only a draft and viewers get what YouTube heard. YouTube also makes the translated voices from
   the subtitles that are switched on when it starts, some ten minutes after the upload. Six Shorts were too late: YouTube had heard
   "breaked" for "braked" and "Colombia" for "Columbia".
3. Title, description, tags, category and playlists in the draft window (`Edit draft`). It saves by itself. The page "Details" cannot
   save anything while the question about children is open.
4. Languages, Hindi: title, description and, for a film, a thumbnail with Hindi words. "Update".
5. Editor, End screen: works on a draft, and a private film can be chosen. YouTube shows another one until that film is public.
6. The owner answers the questions about children, paid promotion and altered content, listens to the Hindi voice before he publishes it,
   and sets the Short's related video, which needs the answer about children first.

Never delete a translated voice to get a better one: YouTube does not make it again. The way to a new one is in `HANDOFF.md`, "Viewers in India".

Two things in Studio that were left alone. "Quizzes" in the editor needs one right answer and tells the viewer at once, which would give away
the decision that a film answers minutes later. "Experiments" compares up to three titles or thumbnails, and with the few times the channel
is shown now it could not tell which one is better.

## House rules

1. A black-and-white picture is a real photograph and says so, with what we added ("Water drawn in by hand").
2. Nothing drawn may pass for footage. That is also why `ai_video.py` no longer asks a video model for the disaster itself.
3. On-screen dates come from the photograph's own record. If the record is unsure, the label is too ("early 1960s").
4. The person who died is never the punchline: no music, no drawing, no text effect on that shot.
5. No effect may hide a word. The mix pushes everything 10 dB under the voice while he speaks (`make_room` in `sound.py`). In the pauses
   the rest stays about 20 dB under him; `--check` measures it, and the end of `score.py` is the place to turn it down.
6. No empty board and no chart for more than about half a minute: cut to a photograph.
7. The viewer is the investigator. He sees what happened and what it did, gets one question and something to do within 17 seconds, and what the film promised within 45 (see "The first 90 seconds").
   Evidence comes with its source, he decides, and the film answers every question it opened. Until 30 December 2026 this rule asked for two or three questions at the start.
8. One lesson at the end that is useful outside the disaster, and only one.
9. Nothing in the sound scratches, sweeps or hits. Sounds come from things on the screen; music is one quiet chord or nothing. A
   countdown is a clock. (From the owner's review of the first Challenger version; a test checks it.)
10. The narrator says it plainly. No sentence is there for effect, and what happened is not made more dramatic than it was.
11. A chart is one line with dots. If it needs explaining for longer than one sentence, it is too much.
12. A reconstruction says "Reconstruction" on the screen for as long as it is there, and shows no person. A test checks the label. That goes for a real photograph, too, if we have turned
    its day into night: "Reconstruction: a real Ilyushin 76 cockpit, but another plane. Night added by us". People in a crowd who never asked to be in a film get their faces blurred.
13. Quote marks only around words that somebody is on record as having said.
14. If a document is the evidence, show the real page and mark the sentence on it. If the investigators did not agree, or did not blame
    something the film shows, the film or its description says so.
15. Nobody is blamed by name. The reports blame the way decisions were made, and so do the films. Whoever did something well is named.
16. A film never says that one thing would have saved everybody unless the investigators said so. If it is close, the description explains it.
17. The first ten seconds decide whether anybody sees the rest (the owner's note of 25 December). First sentence: what was lost, and to what, in
    under four seconds, with its words already on the first frame. By second ten: the thing that does not add up. By second fifteen: something
    the viewer has to do. The first picture moves at once and shows the same thing as the thumbnail. No date, no place, no greeting before that.
18. The thumbnail is made with the first sentence, not after the film. One real thing that everybody recognises at the size of a stamp, two to
    four words that the title does not repeat. Draw two and let YouTube test them against each other.
