# Uploading private drafts through the owner's browser

For the film chat, after the owner's yes for these videos. The helpers in `fflib.js` press the page's own buttons and fill its own fields; nothing is sent anywhere else.
They never touch the questions about children, paid promotion and altered content, and never the visibility: those are the owner's.
On 26 December 2026 twelve videos went up this way in 45 minutes.

## Before

1. Make a small, good copy of each video: H.265, crf 21 for a film and 22 for a Short, sound copied or AAC. A minute of film is about 10 to 14 MB.
2. Cut each copy into pieces of 3,780,000 bytes, `KEY.00.bin`, `KEY.01.bin` and so on, and note its SHA-256. The browser tool carries 3.8 MB a call.
3. Write `ffmeta.json`: for every key `title`, `description`, `tags`, `playlists`, `hi` {title, description} and `srt`, the text of the subtitle file. All of it is in
   `backend/data/photo-doc/FILM/youtube.json` and `FILM.srt` after `photo-doc FILM --texts`.

## In two tabs of Studio

Tab A is `/channel/ID/videos/upload` and stays open. Tab B walks from one `/video/ID/translations` to the next.

1. Tab A: add a file input called "piece loader" by script (see `ffLoader`), find it, and give it `fflib.js` and `ffmeta.json`; keep both in `sessionStorage` (`ffLib`, `ffMeta`)
   and, for tab B, in `localStorage`. Load the library with a script element and a Trusted Types policy; `eval` is not allowed on the page.
2. Tab A, for each video: give the loader its pieces, several calls at once, one file a call. Then in one batch: `await ffGo(KEY, PIECES, SHA)`, the Return key (it turns the typed
   tags into tags), two seconds, `await ffEnd(KEY)`. Inside a batch use `ffSure` instead of `ffGo`: it stops the batch when a piece is missing. For a film `await ffPicture('KEY-en.jpg')` and `await ffPl(ffM[KEY].playlists)` come between. The answer holds the new address.
3. Tab B, for each video, in one batch: open its translations page, wait six seconds, load the library, `await ffSubs(KEY)` (gives the subtitles, waits until they are there, publishes them),
   `await ffHindi(KEY)`, and for a film `await ffHindiPic(KEY)`. Four Shorts fit into one batch. The Hindi thumbnails wait in the browser's cache `ff` as `/ff/KEY-hi.jpg`.
4. Look at the content list, empty the `ff...` keys in `localStorage` and `sessionStorage`, `caches.delete('ff')`, close both tabs.

## What to know

- YouTube stops with "Daily upload limit reached" and lets you go on after 24 hours. On 26 December that came after 14 uploads through Studio; another tool had put up 87 the same day,
  so about 100 in all. When they went up can be read in the content list: `document.querySelector('ytcp-video-row').video.timeCreatedSeconds`. A refused upload leaves no draft.
- Don't press Return when `ffGo` said that a piece is missing: the focus is then on the file input, and Return opens a file window on the owner's screen.
- One script call may take 45 seconds and return strings of 1,000 characters. A list of strings is not cut.
- The browser tool refuses pieces that are hard links. Copy them.
- Right after the upload the subtitle file is not on the page yet. "Publish" pressed too early finds nothing (27 December, one Short), so `ffSubs` looks first.
- YouTube makes dubs in about 20 languages by itself. They stay drafts until somebody publishes them.
- 27 December 2026: 20 videos in 20 minutes, their subtitles and Hindi texts in another 25.
- The first three hashtags of a description stand above the title. They must not give away a test: "#Challenger" had to go from the balloon film.

## A new version of a video that is online

YouTube cannot exchange the file of a video, so a new version is a new address. `swap.js` moves everything else over. After the owner's yes, for the videos he named:

1. Keep in `localStorage`: `swLib` (the file), `swMap` ({old address: new address}), `swFilm` ({address: title} of the public films) and `swOldT` ({title of a film that is gone: address of
   the new one}); the thumbnails in the cache `sw` as `/sw/OLD.jpg`. Load `swLib` on every page with a script element and a Trusted Types policy.
2. On the page of the old video: `await sw.read()`. On the page of the new one: `await sw.write(OLD, true)` (without `true` for a Short), the Return key, `await sw.finish(OLD, 'Public')`
   or, for a Short, `await sw.done(OLD, FILM)`. It saves only when the page holds exactly what was meant.
3. Films first, then the Shorts: a Short that stays gets `await sw.relink(FILM)`. Without it viewers see no link, because its film is private now.
4. **Look at Languages.** YouTube translates a title once, about when it is uploaded, and does not do it again: the videos that were uploaded as "Voice review ..." were still called that in up to
   20 languages, Hindi among them. `await sw.wipe()` on `/video/ID/translations` takes these away; three videos in one go, more makes the browser tool give up.
5. The old ones to private in the content list: tick, Edit, Visibility, Update videos. The list changes its order afterwards, so read it again before the next round.
6. The end screen: `await sw.end(SOURCE, 'words of its title')`, `await sw.endFilm(NEXT)`, Save.

23 films and 28 Shorts took two hours on 27 December 2026.
