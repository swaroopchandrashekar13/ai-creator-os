"""Documentaries made from real archive photographs with hand-drawn animation on top.

Why this exists: the channel's automatic films looked like templates (the same ruler and the same dam in every scene,
one flat voice). Here a film is a folder under films/ with its own script, its own shots and its own score. The parts
that every film shares are:

  kit.py        the camera that moves over a photograph, the pen that draws on it, water that moves in it
  narration.py  one take per line, any voice per line, cached, with word times
  sound.py      instruments built from scratch, so there is nothing to license
  produce.py    voice -> timeline -> sound -> shots -> film, each step skipped when nothing it depends on has changed

House rules, checked by tests/test_photo_doc.py: every photograph has a source and a free licence on file, and every
shot that shows one says on screen what it is and what we added to it."""
