# Tacoma Narrows Bridge, 7 November 1940

For the film "Your Physics Book Got This Bridge Wrong. So Did the Famous Video" (`films/tacoma`). Checked on 29 December 2026.

| Fact | Source |
| --- | --- |
| The film was shot by four men at about 16 pictures a second and copied as if at 24. The usual video is 1.5 times too fast: a twist in 3 1/3 seconds instead of 5 | Olson, Wolf, Hook, Physics Today, November 2015 |
| Farquharson counted 12 twists a minute with a stopwatch and published it in 1949 | the same |
| Halliday and Resnick, early 1960s: "wind produced a fluctuating resultant force in resonance with a natural frequency of the structure" | quoted there |
| Whirls about once a second at 42 miles an hour, the twist 0.2 a second: no resonance | Billah and Scanlan, 1991 |
| Opened 1 July 1940, 55 cents a car, up to 50 cars in line to "ride" it | University of Washington Libraries |
| It had stood 50 miles an hour in October | APS News, November 2016 |
| The cable band slipped shortly after 10, the bridge fell at about 11. Leonard Coatsworth crawled back; Tubby, his daughter's dog, died | WSDOT; APS News |
| Farquharson finished on 2 November: holes in the girders, or curved shields. The contract was being written on the 7th | WSDOT |
| The bridge of 1950: open trusses of 33 feet, grates in the road | APS News |

Careful: the bouncing of the summer may well have had to do with the whirls, and the state's own page uses the word resonance. The film only says what the two numbers rule out: the twist that broke the
bridge was not pushed in its own rhythm. Not found in a source we could read: the wind it was designed for, so the film doesn't say it. "NCERT class 11 has this bridge" is a memory, not checked: not in the film.

## The simulation (`scenes/src/tunnel.py`)

The cross-section of the real bridge: 11.9 m wide, girders of 2.44 m, 177,730 kg m² of inertia for every metre, one twist in 5 seconds, damping 0.5 %, a steady wind of 18.8 m/s. Nothing was adjusted to get a result.

| Run on 29 December, clean air | Peaks of the angle, one a twist |
| --- | --- |
| 1940, closed sides | 7.0 7.6 8.5 9.3 10.3 12.2 13.4 15.7 17.3 18.2 19.5 degrees |
| 1950, simplified: open sides, slots in the road | 7.0 6.9 6.8 6.7 6.5 6.4 6.3 6.3 6.2 6.2 6.1 5.9 degrees |

The air turns the fixed deck 0.86 to 0.88 times a second; the reports say about once. The first version had ripples of three cells in the air (an equilibrium of the second order at low viscosity); the numbers above are from
the corrected one. Limits: two dimensions, a coarse grid, the deck can only turn.

## Pictures

Photographs: `photos.json`. The moving film: `File:Tacoma Narrows Bridge destruction.ogv` on Wikimedia Commons (public domain, 640 x 480, 150 s, from the Internet Archive's SF121). It can't be downloaded from the film
chat's workspace; the owner has to allow `archive.org`, `*.archive.org` and `upload.wikimedia.org`, or put the file into the chat. It goes to `scenes/reel.mp4` at its true speed (slowed down by 1.5).
