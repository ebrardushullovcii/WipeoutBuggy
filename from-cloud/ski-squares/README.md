# The ski valley's tower squares, closer to the roads

**Files to fetch, not to merge.** They belong to the commit "Ten tower squares of the ski valley stand beside the roads", which is on this branch too, on top of the joint commit `93db722c`.

## Put it in

1. **The commit first.** It only changes the ski valley: ten rows of `map_sites.csv`, one of `map_roads.csv`, the walking grid and its check, the test drives, and the map's .blend, plan and README. No C++.
2. **The imported files:** unpack `ski-squares.tar` in `Game`, after the ski valley's own files. **It replaces three of them:** the level, its ground and its sky, see `ski-squares-files.txt`. Nothing else in the game changes.
3. **The tables:** copy `data/*.csv` and `data/ground-ski.bin.gz` to `Game/Content/Data`.

The level, the grid and the rows belong together. With only some of them, towers stand beside their squares.

## What's different

| Distance from the middle of the nearest road | Before | Now | Coast |
| --- | ---: | ---: | ---: |
| The middle square | 37 m | 29 m | 17 m |
| Squares within 20 m, of 35 | 2 | 11 | 24 |
| Squares within 30 m, of 35 | 10 | 19 | 35 |

| Squares | Road | Before | Now |
| --- | --- | --- | --- |
| 9, 10, 11 | Blue run | 53, 37 and 39 m | 33, 17 and 19 m |
| 16, 17, 19 | Red run | 35, 47 and 73 m | 19, 18 and 17 m |
| 21, 22 | Black run | 54 and 34 m | 17 m each |
| 30, 31 | The run nobody has named | 51 and 33 m | 17 m each |

Numbers and groups are the same, so everything that can merge still can.

## Checked in the cloud

- **Driving:** the map's own checks find no problem: roads, climbs, standing starts, the way of the snowman's head. In the game, 59 test drives over the squares, the roads and with the snow cannon went through without a crash into anything
- **Towers there reach the road:** in twelve robot rounds on Medium with the ski valley's own waves, the ten squares that moved did 48% of all tower damage. The robot built on them 105 times of 245
- **Tables:** `node sim/check-data.mjs` says they all fit together

The other maps, the race and the snow cannon are the same as before.
