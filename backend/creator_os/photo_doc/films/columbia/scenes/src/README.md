# The Columbia reconstructions

Blender scenes written in Python. They run without Blender's window and without a graphics card. The shuttle, its tank and its boosters are
NASA's own 3D models from [nasa/NASA-3D-Resources](https://github.com/nasa/NASA-3D-Resources) (public domain), put together at the
positions of the flight coordinates.

```
python -m venv bl && bl/bin/pip install bpy scipy        # 400 MB; only needed to change a scene
export SCENES_WORK=/tmp/columbia && mkdir -p $SCENES_WORK/m $SCENES_WORK/final/foam     # the .glb models go into m/, "Earth (A).jpg" beside it
cd backend/creator_os/photo_doc/films/columbia/scenes/src
bl/bin/python shuttle.py strike final     # also orbit_fg, orbit_bg, rescue_fg, size, entry, chunk (24 states of the foam), and *_tall for the Shorts
bl/bin/python desk.py desk final          # also desk_tall: the office with an empty white screen
python mail.py && python pack.py          # what stands on the screen, and everything into scenes/
```

On two processor cores: one to nine minutes a picture. `pack.py` also writes down where things are in the pictures (`places.json`): the
corners of the screen, the path of the foam, the points on the wing.

What is true and what is not: the shuttle's shape and size are NASA's, and so are the size and the speed of the foam (Board report, pages 34
and 143). The path is a straight line between the two places the Board names. The office, the screen and the look of the mail program are
ours; the words in the email are not, they are printed on page 157. Two shuttles close together follow the drawing on page 174; it never
happened. The glow on the way home shows heat, not what a camera would have seen. Nobody is shown, and the film labels every one of these
pictures "Reconstruction".
