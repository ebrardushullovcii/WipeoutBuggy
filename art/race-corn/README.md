# Short Cut

![The start of the finished race](renders/look-1-start.jpg)

It goes from the [corn field](../map-corn) to the airport and has two laps. **Whatever gets flattened in the first lap is a road in the second, for everyone.** The idea comes from [the plan for the next maps](../../docs/next-maps/corn.md), which the owner hasn't decided on.

- **race-corn-look.blend** is the finished race, which the game uses. [look](look) builds it on top of the plain one, with [all pictures](look/README.md).
- **race-corn.blend** is the same race in plain gray shapes. It decides everything about the course. The rest of this page is about it.

Open both in Blender 5.3.1.

![The race from above with jumps, shortcuts and hay drops, and its heights below](renders/plan.jpg)

| Lap 1: only corn | Lap 2: somebody has been here |
| --- | --- |
| ![The first shortcut with standing corn](renders/5-in-standing-corn.jpg) | ![The same place with a flat lane](renders/4-in-a-flat-lane.jpg) |

[Start](renders/1-start.jpg) · [First shortcut in lap 1](renders/2-shortcut-lap-1.jpg) and [in lap 2](renders/3-shortcut-lap-2.jpg) · [Barn](renders/6-barn.jpg) · [Tractor jump](renders/7-tractor-jump.jpg) · [Way out in lap 1](renders/8-way-out-lap-1.jpg) and [in lap 2](renders/9-way-out-lap-2.jpg) · [Finish](renders/10-finish.jpg)

## Is the second lap really better?

**Yes. A flat lane saves about 3 seconds at each shortcut, 6 in all.** Going through standing corn in lap 1 costs about as much time as the road, so it's an investment. That's with standing corn that leaves 55% of the speed.

**But with the rivals as they are today, your choice wouldn't matter.** They throw dice at every shortcut, and some always go in. When you come back in lap 2, both lanes are flat, even if you never left the road. So the rule is now: **a rival takes a shortcut only if at least half of its corn is flat.** Then the lanes are yours, and whoever is behind you gets them as a present.

480 simulated races per number, against staying on the road all the time:

| What you do | Rivals as today | Rivals only take flat lanes |
| --- | ---: | ---: |
| Both shortcuts in both laps | −7.0 s | **−5.6 s** |
| Shortcuts only in lap 2 | −6.6 s | −0.2 s |
| Shortcuts only in lap 1 | −0.2 s | +0.2 s |
| How flat the two lanes are in lap 2 if you stayed on the road | 99% and 93% | 0% |
| How flat they are if you went through | 100% and 98% | 83% and 82% |

If only Ria, the bravest one, goes into standing corn, that's already enough: the lanes are 82% flat without you, and waiting for them saves 5.8 s.

**How much should standing corn slow you down?** This decides how much of a gamble lap 1 is:

| Standing corn leaves | Shortcuts only in lap 1 | Both laps |
| ---: | ---: | ---: |
| 50% of the speed | costs 1.7 s | saves 4.1 s |
| **55%, suggested** | **costs 0.2 s** | **saves 5.6 s** |
| 60% | saves 1.0 s | saves 7.0 s |
| 70% | saves 3.0 s | saves 9.3 s |

These races (`source/race.py`) are simple: every car follows its line with the game's own speeds and catch-up rules, without items, ramming or spins. So trust the differences, not the lap times. All numbers are in [corn-results.json](data/corn-results.json).

## The course

2,464 m from start to finish, or 2,154 m with every shortcut. That's a bit more than the planned 2 km, and about as long to drive as the other two races. One lap has 1,193.8 m. The road is 20 m wide, up to 30 m before jumps and up to 48 m where you land.

| Place | Station, lap 1 | Lap 2 | |
| --- | ---: | ---: | --- |
| Start | 0 | | 62 m after the corn field's gate |
| Lap line | 128 | 1322 | |
| `DROP 1` | 178 | | A row of hay bales, 7.5 m up |
| **Straight Through** | 245 to 484 | 1438 to 1678 | 162 m instead of 240, through the corn |
| `DROP 2` | 551 | | |
| **Over the Barn** | 630 to 870 | 1824 to 2063 | 162 m instead of 240. A sunken barn is in the way, and its roof is a ramp |
| Jump: the tractor | 933 | 2126 | 18 m gap |
| Fork | 1024 | 2218 | Lap 1 goes left, lap 2 straight on |
| Jump: the hay ditch | 1149 | | 16 m gap |
| Jump: over the fence | | 2340 | 22 m gap |
| `DROP 3` | | 2434 | |
| Finish | | 2464 | The airport's fence stands 42 m behind it, with a hole shaped like you |

**The detours swing out to the right, the shortcuts go straight on.** Each has a sign and two flags at both ends.

**Where it lies:** add (−348, −6, 0) to the corn field's coordinates to get race coordinates. West of the start it's that map's own ground. The course ends heading west, as the airport's plan wants it. The two maps don't fit onto the race's ends exactly, the way the first two races do, because their places aren't final.

## What the tests say

The coast's test car drives on exactly the shapes that the game's own race export makes solid (`source/pack.py`, all numbers in [drive-results.json](data/drive-results.json)). Drivers weave and get shoved sideways five times per race.

| Speed | New car, 62 km/h | Today's car, 76 km/h | Boost held all the time, 95 km/h |
| --- | ---: | ---: | ---: |
| Races finished, of 100 | 99 | 100 | 55 |
| Time without shortcuts | 2:21 | 1:56 | 1:35 |

- **Jumps:** all 810 runs get across and keep driving, from 55 to 104 km/h, from 45 lines and angles each.
- **Shortcuts:** all 480 runs get through up to 95 km/h.
- **Weak: leaving the first shortcut with full boost.** It meets the road at 45 degrees. At 99 km/h 10 of 60 cars miss the bend, at 104 km/h 50 of 60. The test car never brakes, though, and boost lasts about three seconds.
- **The ground never stopped a car.** What did at high speed were the posts of the hay stands, and bends that the test car couldn't take without braking.
- **Too steep anywhere?** No. The steepest ground has 34.5 degrees, the road and its hops at most 22% outside the jumps.
- **Nothing sticks into the road or the shortcuts,** and where two roads meet, their surfaces are at most 19 cm apart.
- **The game's own export** reads the file. All 176 parts come back the same size, and the marker names match race-coast.

**In Unreal,** eight cars finished ten test races and nobody fell off. **Not tried:** how it feels to a person, and the frame rate.

**Seeing the lane is the weak spot.** From the road, a flat lane is a pale stripe between the flags. That's why the minimap shows it.

## What the game needs

**The code for it is written:** laps, the corn, and rivals who only take flat lanes. It's in the game, and eight cars finish test races with it.

**Data**

1. Add the rows from [race_tracks.csv](data/race_tracks.csv) and [race_places.csv](data/race_places.csv) to the tables with the same names. The race opens `Airport`, so that map has to exist first. The corn field's `RaceGate` still says `race-redwater` and should lead here.
2. The corn needs `"Corn": {"seen_m": 0, "shadow": false}` and `"CornFlat": {"seen_m": 200, "shadow": false}` under `plants` in `map_settings.json`. **Without them the import stops.** The plants come from [../map-corn/plants](../map-corn/plants).
3. `Import-Race.ps1 -Only track,map -Track ShortCut`.
4. Copy [corn-cells.bin.gz](data/corn-cells.bin.gz) to `data/corn-shortcut.bin.gz`. Without that file the game thinks the race has no corn, and rivals throw dice at every shortcut as before.

**Written: two laps.** `source/route.py` writes both laps out as one line with 2,464 m, so progress, places, finish, shortcuts and jumps need no change. The export passes on how long a lap is, and stations `s` and `s + 1193.8` then count as the same spot. So rivals find item boxes in lap 2, hay can be dropped in either lap, the row of hay on the way out hides in lap 2, the minimap starts over and says "Lap 1 of 2", and "LAST LAP!" comes up. The shortcuts are grass instead of a wooden pier. Races without laps stay as they are.

**Written: rivals only take flat lanes.** All eight cars lay corn flat within 3 m, and it stays flat until the race starts again. A rival takes a shortcut only if at least half of its corn is flat. Then their courage decides as it does today, so some still stay on the road. The code uses the same corn as the corn field, `CornField` and `CornLanes`. `source/test-corn.cpp` runs the rule on this race's corn: one car through the middle opens a lane completely. **A car that stays 2 m beside the middle all the way only opens 49% and 64%, so the first shortcut would just miss the limit.** If that feels wrong, lower the limit in F1.

**Written: the robot in test races opens lanes.** The robot that drives for the player in `-RaceTest` goes into standing corn too, as often as its courage says, because otherwise no lane ever opens in a test race and the shortcuts stay untested. A spin from a hit near the fork doesn't end its try any more: it picks the shortcut up again once it's straight, up to 20 m past the fork. Rivals are as before. Asked to take every shortcut, the robot got in 38 times in 80 tries before and 76 times after.

**Written: standing corn.** It stands in the race and lies flat where a car has been. It leaves 55% of top speed and push, also with boost, for you and the rivals. The game looks for it 5.2 m ahead of the car, 1 m to the left and right, because the patches under the car are already flat. Nothing slows down in the air. On the minimap a shortcut has small green dots where corn stands and big yellow ones where it's flat. The plants are the corn field's, so that map has to be imported first. Without them green blocks stand there.

**Not there:** sounds and flying straw.

**In the F1 menu,** on the page "Race corn":

| Line | Starts at |
| --- | ---: |
| **Rivals open lanes, too.** On brings back the old dice | off |
| Rivals take a lane that is flat by | 50% |
| Lane width | 6 m |
| Speed that standing corn leaves | 55% |
| Corn height | 1.5 m |
| Show corn | on |
| Flat corn shows combed straw | on |
| Show gates, signs, plants and the land around | on |
| Flatten all shortcuts, stand all corn up | |

To start in lap 2, pick a place on the page "Race".

## Rebuild

From this folder, with **map-corn**, **map-coast**, **race-coast**, **hero-buggy** and **screens** next to it. Python needs `bpy` 5.3.1, NumPy, SciPy, Numba, Matplotlib and Pillow.

```
python source/route.py && python source/land.py && python source/build.py      # the line, the ground and the corn, then race-corn.blend and recovery.json
python source/solids.py && python source/clearance.py
blender -b race-corn.blend --python-exit-code 1 -P ../../Game/Tools/export_race.py -- race_ShortCut work
python source/verify.py work/race_ShortCut && python source/pack.py work/collision-game.npz
python source/race.py                                                             # and source/test-corn.cpp, see its first lines
python source/render.py && python source/label.py renders/map.jpg renders/plan.jpg
```
