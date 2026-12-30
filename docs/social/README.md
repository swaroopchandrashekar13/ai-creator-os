# Shorts on Instagram, Facebook, Threads and LinkedIn

The channel has an account called Fatal Flaws on each: Instagram and Threads `fatalflawsdocs`, a [Facebook page](https://www.facebook.com/profile.php?id=61598011204836) and a
[LinkedIn page](https://www.linkedin.com/company/144323034/). X is the owner's personal account and stays out of this. All four started with 0 followers on 27 December 2026.

**The owner's rule (27 December): only videos that are already public on YouTube, and only those with the good narration (David or Samayra).** He wants them out at once, not one a day.
On YouTube these seven are public with the first voice; what went out here is the same Short told again by David or Samayra.
Each round needs his yes. Nothing is boosted: that costs money, and the button stands right next to "Publish now".

## What is there

| Short | Instagram `/p/` | Facebook `/reel/` | Threads `/post/` | LinkedIn activity |
| --- | --- | --- | --- | --- |
| Chandrayaan 1, find the lander | `DhcCEn8o_gC` | `2498350097362998` | `DhcCQ-TgmMJ` | `7542812744362811392` |
| Chandrayaan 2, it braked too well | `DhcC4UmAZ_l` | `2465215647551679` | `DhcFglXAhXC` | `7542813140728823808` |
| Chandrayaan 3, A or B | `DhcElqBMVyD` | `41584795544469528` | `DhcFm8agqCd` | `7542813320647516160` |
| Columbia 1, what hits it | `DhcE07PsGQc` | `1182264258099323` | `DhcFsP3AueY` | `7542813730737176576` |
| Columbia 2, the email never sent | `DhcE8iHMTeJ` | `1176974424911316` | `DhcF2WHAjNa` | `7542813907053195264` |
| Columbia 3, what NASA told the crew | `DhcFF7ys5h-` | `29271887962513982` | `DhcF6wogpT1` | `7542814287703097344` |
| Teton Dam, which glass | `DhcFNyyBHNj` | `2632243907272296` | `DhcF-qpgvxY` | `7542814454053396480` |

All on 27 December 2026 between 9:37 and 10:21 am. A Flight 1549 Reel on Instagram and Facebook (2 am the same day) is from another tool.
Not yet there, because not yet public on YouTube: Six Tricks 2 to 5, Fly or Wait 1 and 2, Oroville, Titanic and Hudson.

## What differs from YouTube

- No link stands under a video there, so the last card says "Full film on YouTube: Fatal Flaws" and "Follow for part 2: ..." instead of "tap the link below".
- The text is the one under the same Short on YouTube, plus the picture credits and "Narration is a synthetic voice (David, ElevenLabs)". Threads takes 500 characters, so it gets a shorter one.
- The **AI label** is on: Instagram, Facebook and Threads ask for it when a voice sounds real and is not. LinkedIn has no such switch; there the sentence in the text does it.

## How

Files as in [studio-upload](../studio-upload/README.md): H.265 for Meta and Threads, H.264 at 3,000 kbit/s for LinkedIn, in pieces of 3,780,000 bytes. Paste [soc.js](soc.js) into the page, give the
"piece loader" the pieces (one a call), then `soJoin(key, pieces, sha, name)`. The pieces survive as long as the page is not loaded again, so one round of loading serves several videos.

| Place | File | Text | Publish | AI label |
| --- | --- | --- | --- | --- |
| Facebook and Instagram together: Meta Business Suite, "Create reel" | `soHold()`, press "Add video" by script, `soGive()` | `soPaste`, Escape | Next, Next, Share. A planned post goes out early with Planner, the post, "Publish Now", "Publish". | not here. Afterwards, on each site: the post, "...", Edit, "Add AI label". Facebook needs 10 to 20 seconds to save. |
| Threads, "What's new?" | the input in the dialog | `soPaste` | Post, wait for "Posted" | in the dialog first: "..." at the end of the row of icons |
| LinkedIn page, "Video" | the input `media-editor-file-selector__file-input` | `soType` | captions off (the video has its own), Apply, Next, Post, wait for "Post successful" | none |

- `soReady(key, words, [x, y], label)` looks at everything before the click on "Post". If something is wrong it lays a red sheet over the page, and the click hits nothing.
- In Instagram's menu "Delete" stands right above "Edit".
- On Facebook the switch "Boost post" stands right below "Add AI label".

## The evening of 27 December 2026

He made all YouTube videos public at 8 pm and asked for the rest on the other accounts, long films cut into Shorts, and every setting that helps. Done and looked at afterwards:

- **Instagram and Facebook: 23 more Reels**, among them two films cut into upright parts (Mars in five, Chandrayaan in four, `cut.py`: title above, film in the middle, the last card says what the next part answers).
  Two were scheduled: Chandrayaan 4 for 28 December and "Watch this light" for 29 December, both 7:30 pm. **The AI label can only be set after they are out.**
- **LinkedIn page: six Shorts scheduled**, 10 am each day from 28 December to 2 January: Hudson 1, Oroville 3, Charkhi Dadri 2, Titanic 2, Chandrayaan 4, "Watch this light". Its date field takes no typing when the page is slow; set it by script and read it back.
- **Settings.** Instagram: text of the profile, category "Science, technology and engineering", embedding on. Facebook: category. YouTube: the Home tab, trailer Six Tricks, highlighted film Charkhi Dadri, links, description, watermark,
  end screens (Oroville to Six Tricks, Titanic to Hudson, Hudson to Charkhi Dadri, Charkhi Dadri to Six Tricks), and on 15 Shorts the film's address and the related video.
- Facebook lets a page put a link into only eight posts a month. Don't get around it; the last card and the text name the channel instead.
- Numbers at 9:27 pm: the morning's seven Reels had 5,005 views on Instagram, the 23 new ones 2,660 after an hour or so, and nobody had followed yet.

Helpers: `instagram-edit.js` and `facebook-edit.js` (text and AI label on the finished post), `business-suite-edit.js`, `last_card.py` (the last card without "tap the link below"), `cut.py`. The paths in the two Python files are those of the film chat's workspace.

## 30 December 2026: the cooker

"Cooker ki seeti block ho jaaye?", 27 seconds, Hindi, 3D version, made with another tool ("The Hidden Flaw" series): Instagram `DhkHLzpAlSl`, at the owner's direct wish and before it is on YouTube.
Posted straight on instagram.com ("Create", 9:16, own cover, AI label already there before sharing), which worked at the first press; Business Suite had lost two Reels the day before. The flat version was not posted.
