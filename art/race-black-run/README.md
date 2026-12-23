# Black Run · the race from the ski valley to the moon, in plain shapes

**A first version to drive on, not a finished race.** Everything is a plain gray shape. The idea comes from [the plan for the next maps](../../docs/next-maps.md).

**Downhill over roofs, ice and a ski jump. Then the last 600 m go up through the sky, and you fly further the closer you get to the moon.**

Open **race-black-run.blend** in Blender 5.3.1.

![The route from above, with its jumps, shortcuts and heights](renders/plan.jpg)

One unit is one metre, Z is up. The race starts at the origin. The road is 2,156 m long and 20 to 30 m wide between its kerbs, wider where cars land. Collections and marker names are the same as in [race-coast](../race-coast/README.md). Orange throws you up, blue-gray is a shortcut.

**Nothing here has been tried in Unreal.** What was tested, and how, is [below](#tests).

## The question for the test drive

**Is it fun when gravity fades on the way up?** On the last 600 m it goes from normal to 0.4, the same as on the moon. The road has six hops there, each longer than the one before.

It's coded, but [needs a patch](#what-the-game-needs). The track works at normal gravity too. Both ways in simulation, with today's car and some boost, on the last 600 m:

| | Normal gravity | Fading gravity |
| --- | ---: | ---: |
| Time in the air | 38% | 59% |
| A usual flight | 37 m | 41 m |
| The longest flight | 61 m | 131 m |
| Time for the 600 m | 28.8 s | 29.1 s |
| Finished | 16 of 16 | 16 of 16 |

So it gives much more air and costs no time. Whether it feels good, only a drive can say. **Watch out for one thing:** with every upgrade and boost, 9% of the landings up there tip the car onto its side. At normal gravity it's 2%.

## The best moments

| | |
| --- | --- |
| ![Start](renders/1-start.jpg) **Start,** at the ski valley's gate | ![Chalet Roofs](renders/2-chalet-roofs.jpg) **Chalet Roofs, shortcut 1.** Straight over six houses, with two hops. Saves 43 m |
| ![Frozen waterfall](renders/3-frozen-waterfall.jpg) **Jump 2, the frozen waterfall.** Over the edge, and the road goes on lower | ![Loop](renders/4-ice-loop.jpg) **The ice bridge.** Over it, three quarters of a circle, then under it |
| ![Bob Run](renders/5-bob-run.jpg) **Bob Run, shortcut 2.** Round sides, no walls. Saves 55 m | ![Ski jump](renders/6-ski-jump.jpg) **Jump 3, the ski jump.** The biggest one, down into the valley |
| ![Last 600 m](renders/7-last-600-m.jpg) **The last 600 m.** All up | ![In the sky](renders/8-in-the-sky.jpg) **In the sky.** A road of clouds with soft edges, and rings to fly through |
| ![Finish](renders/9-finish.jpg) **Finish,** on the moon | |

## Where everything is

Stations are metres along the road. `source/route.py` holds the whole route, with the same functions as the other races.

| Thing | Station | Details |
| --- | ---: | --- |
| Chalet Roofs | 85 to 319 | 191 m instead of 234 |
| Jump 1 | 365 | 18 m gap |
| `DROP 1`, a gondola | 478 | |
| Jump 2, the frozen waterfall | 551 | 24 m gap |
| Ice bridge, on top | 692 | 19.75 m between the two roads |
| `DROP 2`, a snow cannon | 892 | |
| Ice bridge, below | 1028 | |
| Bob Run | 1078 to 1345 | 212 m instead of 267 |
| Jump 3, the ski jump | 1435 | 23 m gap |
| `DROP 3`, a satellite | 1555 | |
| The climb | 1549 to 2156 | Take-offs at 1583, 1651, 1726, 1811, 1909 and 2022 |
| Finish | 2156 | 78 m above the start of the climb |

There are 13 rows of item boxes, 8 starting places, 18 checkpoints and 37 places to put a car back.

Neither map has to be turned. Add this to their coordinates to get race coordinates:

| Map | X | Y | Z |
| --- | ---: | ---: | ---: |
| Ski valley | −190.2 | −298.6 | 81.7 |
| Moon | 864.5 | −815.9 | 75.8 |

Their ground comes from the gray versions of both maps and sits in `data/neighbours.npz`. When one of them changes, start at `neighbours.py` under [Rebuild and test](#rebuild-and-test).

## What's weak

- **The slowest car clears the ski jump with little to spare.** It needs 50 km/h at the edge and arrives with 58. Whoever brakes there falls short and gets put back.
- **At 104 km/h all lap long, 8 of 60 drives got stopped** by the ground beside the road. At 95 km/h, 2 of 60 fell into the gap of jump 1. Nobody can hold boost that long.
- **The far land is coarse.** You can see a step where the detailed ground ends, well away from the road.
- **The run through the ice loop is long and calm.** It has a few small crests and a DROP, but no big moment.

## Tests

All numbers are in **drive-results.json**.

**The game's own driving code** (`BuggySim.cpp`, compiled without Unreal, `source/laps.py`) drove the road as a height map, without houses or gates. 16 drives for each case:

| Car | Whole race | With some boost |
| --- | ---: | ---: |
| New | 2:07 | 1:57 |
| Today's | 1:44 | 1:31 |
| Every upgrade | 1:40 | 1:26 |

Every drive finished, with normal and with fading gravity, and through both shortcuts. The times add up two halves, because a height map can't hold a bridge.

**The coast's simple test car** (`source/pack.py`) drove on exactly the shapes the game's import makes solid, with five shoves to the side per lap:

- **Laps:** all 60 of 60 finish at 62 and 76 km/h.
- **Both shortcuts:** 480 of 480 get through, from 62 to 104 km/h.
- **The three jumps,** from 45 lines and angles each: all get across from 54 to 95 km/h. At 104 km/h one of 135 hits a post.
- **Slowest speed at the edge that clears the gap,** with the game's driving code: 48, 54 and 50 km/h.

**The game's import script** (`export_race.py`) ran through without changes. `source/check.py` compared what came out: every part has the right size, nothing solid stands in the road or up to 5 m above it, and no ground sticks through.

**The fading gravity's code** was read by a normal compiler with the game's real headers and stand-ins for Unreal's, with and without the patch, and it found nothing wrong. The drives above gave the same numbers through the moon's hook.

**Not tested:** Unreal itself, the F1 page, the rivals' driving, how the rivals and the DROPs play together, speed in frames, and how all of it feels.

## What the game needs

1. **The rows from `data/`,** each added to the table of the same name: `race_tracks.csv` and `race_places.csv`. The race opens the map `Moon`.
2. **`Game/Tools/races/BlackRun.json`,** which is part of this pull request. The race brings no plants, so it needs none imported.
3. **For the fading gravity: a patch.** The code is in `FadingAir.cpp` and builds without it, but does nothing until then. It uses the hook for the moon's gravity, so [the new maps' tricks](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/175) and their `hooks.patch` come first. Then, from the top folder: `git -c core.autocrlf=false apply --3way --ignore-whitespace art/race-black-run/game/fading-gravity.patch`. It lets rivals feel the gravity too, and adds three rows to `race_rules.csv`.

**In the F1 menu** the page Black Run then shows up during this race: fading gravity on and off, how much is left at the top, where it starts, where it's down to the lowest, and a race from just before the climb. All of it works while you drive and has a reset. The places from `race_places.csv` appear on the race page by themselves.

**Every other race and map drives as before.** The new code only starts on Black Run. The patch only adds a way to tell a rival about gravity, and nothing else calls it.

**Markers that only this race has:** `Ring 00` to `Ring 02` are the middles of the rings on the climb, with their `radius_m`. Nothing in the game uses them yet. `RaceGate` holds the moon's offset. There's no gate that closes.

**Solid or not:** the ground, the ice bridge, both gates and the posts of the DROPs stop a car. Each piece in collection 07 says so itself with `solid`. Houses, clouds, trees, signs and flags are only to look at.

**Falling:** beside the climb there's nothing but air. The road has soft raised edges there, and whoever still goes over gets put back, as everywhere. `Jump n • catch volume` and **recovery.json** say who goes where.

## Rebuild and test

Run in this folder with Blender's Python (`bpy` 5.3.1), numpy, scipy, numba and pillow. The driving test needs g++. Scratch files go to `work`, which stays out of Git.

```
python source/neighbours.py <map-ski.blend> <map-moon.blend>      # only when one of the maps changed
python source/route.py          # prints the route and checks it
python source/land.py           # the ground
python source/build.py          # race-black-run.blend and recovery.json
blender -b race-black-run.blend --python-exit-code 1 -P ../../Game/Tools/export_race.py -- race_BlackRun work/cache
python source/check.py work/cache/race_BlackRun
python source/pack.py           # the simple car
python source/laps.py           # the game's driving code
python source/render.py         # the pictures
```
