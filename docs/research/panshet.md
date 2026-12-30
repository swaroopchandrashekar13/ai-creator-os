# Panshet dam, Pune, 11 and 12 July 1961

Everything the film and its three Shorts say, and where it stands. All pages were opened on 30 December 2026 unless noted.

## The dam

| What we say | Source |
| --- | --- |
| Earth dam, new, filled for the first time in the monsoon of 1961 | Robert B. Jansen, *Dams and Public Safety*, US Department of the Interior, 1980, pages 95 and 168 (`https://archive.org/details/micro_IA41152850_0073`). The book sums up the official investigation |
| Not finished: gates on temporary chains "pending delivery of essential parts", bridge to the tower partly built and unusable | the same, page 168 and 169 |
| 1,778 mm of rain from 18 June to 12 July | the same, page 168 |
| 6 July: two more cracks, about 30 m apart, almost directly over the sides of the outlet's trench | the same, page 169 |
| Up to 1.4 m of sinking in one period of two and a half hours, that is 0.93 cm a minute | the same |
| 5 a.m. on 11 July: the top about 0.6 m above the lake. Bags of earth were thrown in | the same |
| Over the top at about 6:30 a.m. on 12 July. That is 25 and a half hours | the same |
| Cause: gates set to an opening of 0.6 m, "a tragic error". Half open they shook violently, the flow pulsated and broke the masonry arch of the conduit, the earth above it came down. Not the spillway, not the foundation | the same |
| Villagers with bags of earth, later the army, through the night | Aneesh Gokhale, DNA, 2019 (`https://www.dnaindia.com/analysis/column-how-a-dam-disaster-led-to-urban-sprawl-2771702`); the army also in Mr Goray's speech |

## The city

| What we say | Source |
| --- | --- |
| The member for Poona, Mr N. G. Goray, thanked the army for putting off the burst by about five or six hours. At night, he did not know how many lives would have been lost | Lok Sabha Debates, 28 August 1961, from column 5320 (`https://archive.org/details/eparlib.nic.in.55607`) |
| The radio station had no information about any danger from any source on the morning of 12 July. First sign: a telephone call from an individual at about 10.10 a.m. First announcement at 12.30 p.m. | Written answer to question 3476, Lok Sabha Debates, 19 June 1962, columns 11642 and 11643 (`https://archive.org/details/eparlib.nic.in.2978`) |
| Khadakwasla, the old dam below: 2.7 m of water over its whole top, almost 4 hours, broken at about 2 p.m. | Jansen, page 150 |
| About 5,000 homes. Lives lost: "Unknown" | Jansen, pages 95 and 169 |
| Sub-Inspector Ramchandra Bandoba Gharal heard shouts from the direction of Karve Road, swam about 100 yards against the current and brought a woman back | Gazette of India, 16 January 1965, page 20, No. 8-Pres./65, Police Medal for gallantry (`https://archive.org/details/in.gazette.central.w.1965-01-16.78802`) |

## What we leave out, and why

- **Who decided to finish early.** Parliament spoke of allegations. The film names nobody.
- **How many people died.** The numbers that go around have no source that could be opened.
- **"Nobody in the city knew."** Some people had heard of it that morning. What is on record is the radio station, so the film speaks of the radio.
- **How many gates there were.** The passages that we read say "the gates".
- The number of 88,239 people affected and 4,421 houses in the city (newspaper report of 2011 on the Naik commission) is not used; the film stays with the handbook's "about 5,000 homes".
- Sulabha Brahme and Prakash Gole, *Deluge in Poona: aftermath and rehabilitation*, Gokhale Institute, 1967, was seen in search extracts only. The reports of the commission (Gokhale Institute, 10973/36919 and 10973/51988) were not opened.

## The two experiments

- **Sand** (`films/panshet/scenes/src/sand.py`). A flat slice along the crest: 20,229 discs that fall, roll and rub (discrete elements). A piece of the tunnel's roof falls out and the hole grows, in both runs at the same times. In the second run bags are thrown where the top is lowest, always equally many a minute. The numbers of both runs are in `scenes/runs.json`.
- **Water** (`films/panshet/scenes/src/gates.py`). A lattice Boltzmann fluid under a gate that hangs on a spring and rubs in its slots. Nobody tells it to shake. The film uses the first 9.3 seconds; after that the calculation broke down.
- Both are models: flat, simplified, not to scale. They show how it works, not how long the real dam had.

## Pictures

No free photograph of the dam or the flood of 1961 was found (Wikimedia Commons, Internet Archive, Flickr, 30 December 2026). A film on archive.org, "Panshet Dam Breach, Pune 1961", names no licence and is not used. Photographs with a share-alike licence are not used either. The satellite picture is the 2016 edition of EOxCloudless, which its map service offers under CC BY 4.0; later editions are not free for commercial use.
