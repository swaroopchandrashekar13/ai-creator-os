# The Challenger reconstructions

Blender scenes written in Python. They run without Blender's window and without a graphics card:

```
python -m venv bl && bl/bin/pip install bpy        # 400 MB; only needed to change a scene
cd backend/creator_os/photo_doc/films/challenger/scenes/src
../../bl/bin/python room.py wide /tmp/stills/wide.png 1760 990 24     # also mute, mute_off, hat, pencil, clock, phone, wide_muted
../../bl/bin/python room.py hat_tall /tmp/stills/hat_tall.png 810 1440 24   # also phone_tall: for the Short
../../bl/bin/python stack.py lower /tmp/stills/st_lower.png 1920 1080 32    # and upper
../../bl/bin/python joint.py /tmp/joint 1440 810 7 A00:0:1.07:0 ...   # states below
python pack.py /tmp/stills .. && python pack.py /tmp/joint ../joint
```

The joint has 29 states, each rendered twice (lamp light, fire light), so that the film can open the gap and let the fire flicker:

- `A00` to `A16`: the gap opens from 0 to 0.30 while the ring stays 1.07 high. `A{i}:{0.30*i/16}:1.07:0`
- `B01` to `B12`: the ring follows until it closes the gap. `B{i}:0.30:{1.07+0.30*i/12}:0`

On two processor cores: about 13 s for one light of one state, one to two minutes for a room.

What is true and what is simplified: the ring's size against a pencil (7 mm), the groove, and which side the fire is on follow the
drawings in the Commission's report. One ring is shown of two. The ring on the rocket piece is drawn thicker than it was. The
meeting room is invented: a table, a phone, the time on the clock. Nobody is shown in it, and the film labels every one of these
pictures "Reconstruction".
