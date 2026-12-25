# Black Run · the race from the ski valley to the moon

**The last run of the day, with its finished look.** It starts in the evening sun of the ski valley, climbs through pink clouds and ends on a moon made of cheese. The idea comes from [the plan for the next maps](../../docs/next-maps.md).

**Downhill over roofs, ice and a ski jump. Then the last 600 m go up through the sky, and you fly further the closer you get to the moon.**

**race-black-run.blend** holds the layout in plain grays, and stays that way. [The look](#the-look) goes over it when the race is exported or photographed.

![The route from above, with its jumps, shortcuts and heights](renders/plan.jpg)

One unit is one metre, Z is up. The race starts at the origin. The road is 2,156 m long and 20 to 30 m wide between its kerbs, wider where cars land. Collections and marker names are the same as in [race-coast](../race-coast/README.md). Orange throws you up.

What was tested, and how, is [below](#tests).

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
| ![Start](renders/1-start.jpg) **Start,** at the ski valley's gate | ![Chalet Roofs](renders/2-chalet-roofs.jpg) **Chalet Roofs, shortcut 1.** Straight over six houses where people were asleep, with two hops. Saves 43 m |
| ![Frozen waterfall](renders/3-frozen-waterfall.jpg) **Jump 2, the frozen waterfall.** Over the edge, and the road goes on lower | ![Loop](renders/4-ice-loop.jpg) **The ice bridge.** Over it, three quarters of a circle round a fondue pot, then under it |
| ![Bob Run](renders/5-bob-run.jpg) **Bob Run, shortcut 2.** Round sides, no walls. Saves 55 m | ![Ski jump](renders/6-ski-jump.jpg) **Jump 3, the ski jump.** The biggest one, down into the valley |
| ![Last 600 m](renders/7-last-600-m.jpg) **The last 600 m.** All up | ![In the sky](renders/8-in-the-sky.jpg) **In the sky.** A road of clouds with soft edges, and rings to fly through |
| ![Finish](renders/9-finish.jpg) **Finish,** on the moon | |

## The look

`look/place.py` puts it over the plain race, in memory. The game's export calls it (`"pieces"` in `Game/Tools/races/BlackRun.json`), and so does `look/photo.py`. Take that line out, and the race is gray again.

- **It finds every place by itself,** through `route.py` and the plain shapes. After a change of the layout nothing in it has to be moved.
- **Nothing you drive on changes.** `look/check.py` compares ground, road, solid shapes, drops and markers with the plain race, 415 things in all. A solid shape with a prettier skin keeps its old form, invisible, as `…_Solid`.
- **The ground's plain colours stay,** in a layer called `Kind`. The game reads from them what the car drives on.
- **Everything new stands beside the road and never stops a car:** snowmen, penguins, a surfer and a fish who didn't get out of the waterfall in time, people from a lost bobsled, a jury that has been waiting since 1974, and the last lift up. Nothing of it moves.

| File | What it has |
| --- | --- |
| `look/place.py` | Colours of ground and road, the clouds, the cheese from below, and where everything stands |
| `look/things.py` | The things themselves, made with the moon's tools (`../map-moon/look/pieces.py`) |
| `look/neighbours.py` | Reads colours and landmarks from both finished maps into `data/neighbours-look.npz` |
| `look/check.py` | Proves that the layout is the same and that nothing stands in the way |
| `look/photo.py` | The pictures |

**What it weighs:** 1.53 million triangles in 80 shapes and about 1,100 places, against 0.98 million for the plain race. Nothing is see-through. No clouds, chairs, arrows or far things cast a shadow, and only the three DROPs can move.

Sun, sky and haze are in the `look` part of `Game/Tools/races/BlackRun.json`. In the F1 menu the page "Black Run: what you see" switches nine groups of things on and off.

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

The ground comes from the layout of both maps and sits in `data/neighbours.npz`, its colours come from the finished ones and sit in `data/neighbours-look.npz`. When one of them changes, start at `neighbours.py` under [Rebuild and test](#rebuild-and-test).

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

**In Unreal, in the cloud:** the finished race goes in without errors, and the game's track comes out byte for byte the same as from the plain race. Four races with a simulated player and seven rivals: nobody got stuck, and 4 falls in 32 drives. The plain race had 1 to 5 falls per race.

**Not tested:** the look on a real graphics card, speed in frames, and how all of it feels.

## The forks

**Nothing of a shortcut hangs over the main road.** Until then Chalet Roofs rose right at both forks and crossed the road up to 2.2 m above it, at stations 107 to 127 and 277 to 313, and Bob Run did by up to 1.2 m where it joins, at 1301 to 1338. In the game a floor stops a car only from above, so cars on the road came up through those floors, and the floor filled the driver's view.

Since 25 December a shortcut leaves and joins the road like a slip road. On the road its floor runs 25 cm under it, out of sight. It comes up through the road's edge, is level with it at the kerb, stays level for 2 m and has its own height 8 m farther out at Chalet Roofs and 22 m at Bob Run. Chalet Roofs is as high as before. Its ramp begins 12 m later and ends 24 m earlier, and its second hop is 12 m nearer to the middle. Bob Run only changed at its two ends.

![Chalet Roofs' forks before and after, from the driver's camera in Unreal](renders/forks-before-after.jpg)

`deck()` in `source/route.py` does it, and `own()` is the shortcut away from the forks. The ground follows the floor across its whole width (`source/land.py`). The game's export keeps the whole road solid on a course that has `DIP` (`Game/Tools/export_race.py`); without that it lowered the outer 2.5 m of the road by up to 29 cm.

- **Room over the road,** on the shapes the game makes solid (`Game/Tools/road_room.py`): nothing between 0.25 and 4 m above it.
- **Time:** `source/pack.py` needs the same time for both shortcuts as before, within 0.1 s, and all 480 runs get through.
- **In Unreal 5.9 on Linux,** eight races with the test player and seven rivals, half with buggies and half with monster trucks: 5 cars got stuck against 7 on the old track, none at a fork, and the two shortcuts were used 53 times against 49.
- **Not run again:** `source/laps.py`, which no longer compiles against the game's code (`DrainFlood.h` needs Unreal's types). Its numbers above are from before.
- **Not checked:** how the forks look on the PC, where Unreal thins the pieces out with the distance. If the floor shows through the road's edge from far away, raise `DIP`.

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
python source/render.py         # pictures of the plain layout
python look/neighbours.py <finished ski valley .blend> ../map-moon/moon-look.blend      # only when their colours changed
python look/check.py            # the look changed nothing you drive on
python look/photo.py            # the pictures here
```
