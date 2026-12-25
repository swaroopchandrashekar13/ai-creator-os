# The Moon, the lander and the two laptops

Nobody filmed Vikram's way down, so the film shows it with a lander built after ISRO's photographs, over a Moon that is computed.

## The Moon

`moon.c` makes a square of ground that repeats, with craters in the numbers and shapes that real ones have, and flies a camera over it: one
shadow ray a point, the curve of the Moon, no other light. It needs a C compiler and nothing else.

```
cd backend/creator_os/photo_doc/films/chandrayaan/scenes/src
gcc -O3 -march=native -ffast-math -fopenmp moon.c -lm -o moon
./moon make 16384 0.8 11 low.tile         # 13 km of ground, a dot every 80 cm: for everything near the surface (1.3 GB)
./moon make 8192 12 7 high.tile            # 98 km of highlands, for the view from far up (340 MB)
cd - && PYTHONPATH=$PWD python creator_os/photo_doc/films/chandrayaan/scenes/src/flights.py            # from backend/, after the voice is recorded
```

A flight lasts exactly as long as its shot, so a new voice needs new flights (about an hour on two cores for all twelve; `--draft` makes small ones in two
minutes). Beside each film file lies an `.npz` with where the landing areas are on the screen in every picture. The tiles are not in the
repository, because they are large and come out the same every time.

## The lander and the table

```
python -m venv bl && bl/bin/pip install bpy scipy        # 400 MB; only needed to change a scene
export SCENES_WORK=/tmp/vikram && mkdir -p $SCENES_WORK/final/turn
bl/bin/python lander.py cruise final      # also rush, below, and turn (27 states, four degrees apart)
bl/bin/python laptops.py wide final
python pack.py
```

One to ten minutes each. `prep.py` straightens and cuts the captured pictures and lays the pictures from before and after the crash on each other to a fraction of a
pixel; nothing is painted in or taken out.

What is true and what is not: height, speed and the size of the two areas are the official numbers. The ground is no real place. The model has the
body, the legs, the panels and the five engines of the photographs and no instruments. The angles while it turns were never published, so the
film says that they are not measured. The flames would be almost invisible. What the table in Chennai looked like is not known. Nobody is
shown, and the film labels every one of these pictures "Reconstruction".
