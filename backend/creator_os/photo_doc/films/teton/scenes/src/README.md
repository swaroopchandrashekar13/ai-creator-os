# The Teton Dam reconstructions

Blender scenes written in Python. They run without Blender's window and without a graphics card:

```
python -m venv bl && bl/bin/pip install bpy scipy        # 400 MB; only needed to change a scene
cd backend/creator_os/photo_doc/films/teton/scenes/src && mkdir -p /tmp/r/crack /tmp/r/stills
bl/bin/python crack.py /tmp/r/crack 1440 810 14 0 13                 # rock, soil, rock: 14 states of the tunnel
bl/bin/python still.py wells /tmp/r/stills/wells.png 1920 1080 24    # also glasses (56 samples), phone, folder, drain, tape at 1760 990
bl/bin/python still.py glasses_tall /tmp/r/stills/glasses_tall.png 1080 1400 48   # also phone_tall: for the Short
python pack.py /tmp/r ..
```

On two processor cores: about a minute a state, one to nine minutes a picture (glass is slow).

`crack.py` leaves the gap empty. The film paints the water into it (`scenes.Seep`), clear where it comes in and brown once it has
touched the soil; `pack.py` writes down where the gap is (`seep/gap.npz`) so that the water lands in it. `wells.webp` is cut out the
same way: the lake, the sky and the water in the wells are painted by `shots.ground`.

`align.py` and `prep.py` cut the borders off the scanned photographs and lay the four pictures of the hole on one another. They match
points on the untouched parts of the dam (850 to 1500 matches a pair); the first picture was taken from another place, so it is only
moved and scaled. Nothing is painted in or taken out.

What is true and what is simplified: the wells rose by 70, 118 and 151 feet and the lake by 60 (audit, pages 52 and 53), drawn to one
scale; their distances are not. The cut through rock and soil shows one of the ways the investigators considered:
water from the open cracks of the rock eats a tunnel into the soil beside it. The Interior Department's group thought a crack inside the
soil itself more likely. The size and shape are ours. The drain, the telephone, the tape machine, the folder and the
glasses are invented stand-ins. Nobody is shown, and the film labels every one of these pictures "Reconstruction".
