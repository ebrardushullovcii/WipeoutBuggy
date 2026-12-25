# Pipe Dream · the race from Redwater to the dam

A giant brass tap stands in Redwater, and it has never dripped. This race follows its water pipe through the canyon and up into the mountains, to find out who has all the water.

Open **race-canyon.blend** in Blender 5.3.1. It is a **layout in plain shapes** for the first test drive. The finished art comes once the track is fun.

![The route from above, with its jumps, shortcuts and heights](renders/0-map.jpg)

One unit is one metre, Z is up. The race starts at the origin along +X. The road is 2,248 m long and 20 to 30 m wide between its kerbs, more where cars land. Collections and marker names are the same as in [race-coast](../race-coast/README.md).

## The best moments

| | |
| --- | --- |
| ![Start](renders/1-start.jpg) **Start.** Under the arch, past the tap and its waiting bathtub | ![Pool Roofs](renders/2-pool-roofs.jpg) **Pool Roofs, shortcut 1.** Straight over six houses, and off the last roof back onto the road. Saves 43 m. The picture has the finished pieces in it |
| ![The big step](renders/3-the-big-step.jpg) **Jump 2, the big step.** Over a dry river, and the road goes on 18 m lower | ![Rock arch](renders/4-rock-arch.jpg) **The rock arch.** Under it, three quarters of a circle, then over it |
| ![Open Pipe](renders/5-open-pipe.jpg) **Open Pipe, shortcut 2.** Through a dry water pipe with round sides. Saves 55 m | ![The leak](renders/6-the-leak.jpg) **Jump 3, the leak.** The pipe has burst, and its water falls into the gorge beside you |
| ![Last jump](renders/7-last-jump.jpg) **The last jump.** Over the dam's spillway, 20 m down, with the dam and the finish in view | ![Finish](renders/8-finish.jpg) **Finish.** The dam's own gate stands 40 m behind the line |

## Where everything is

Stations are metres along the road. `source/route.py` holds the whole route, with the same functions as the coast's.

| Thing | Station | Details |
| --- | ---: | --- |
| Pool Roofs | 95 to 329 | 191 m instead of 234. 13 m wide, 24 at the fork. Ends in a jump, 4 m above the road and 47 m before the join |
| Jump 1 | 446 | 18 m gap |
| `DROP 1` | 572 | Pipe section, falls 7.35 m |
| Jump 2, the big step | 804 | 18 m gap |
| Rock arch, below | 905 | 16 m of height between the two roads |
| `DROP 2` | 1100 | |
| Rock arch, on top | 1274 | Raised rims on both sides |
| Open Pipe | 1434 to 1701 | 212 m instead of 267. 13 m wide, 24 at both ends |
| Jump 3, the leak | 1745 | 16 m gap |
| `DROP 3` | 1912 | |
| Last jump | 2084 | 20 m gap |
| Finish | 2248 | |

There are 23 crests to hop over between the jumps, painted with a pale stripe.

## How it fits between the maps

Both maps only have to be moved, not turned. Add this to their coordinates to get race coordinates:

| Map | X | Y | Z |
| --- | ---: | ---: | ---: |
| Redwater | −286 | −14 | 3.7 |
| Dam | 1829.1 | −154.3 | 8.6 |

The ground at both ends is the maps' own ground, so the race looks like it leaves one and arrives in the other. This file has Redwater's and the dam's drivable hills. When their ground changes again, run everything under [Rebuild and test](#rebuild-and-test).

**The finish works with an open or a closed gate.** The line is 40 m before the dam's gate, and nothing after the gate belongs to the race. The dam map keeps its barrier hanging open, and so does this file: `LOCK • rising barrier`, about 10 m above the road. If it ever has to close, `closed_z` on it says how low.

## Test results

A simulated car drives on exactly the shapes that the game's race export makes solid (`source/pack.py`, all numbers in **drive-results.json**). Drivers weave and get shoved sideways five times per lap.

| Speed | New car, 62 km/h | Today's car, 76 km/h | Boost held all lap, 95 km/h |
| --- | ---: | ---: | ---: |
| Laps finished, of 100 | 99 | 100 | 44 |
| Lap time without shortcuts | 2:09 | 1:47 | 1:27 |

- **Both shortcuts:** 719 of 720 runs get through, from 55 to 104 km/h. At 104 km/h one car of 60 hits a house at the end of the roofs.
- **Jumps 1, 3 and 4**, from 45 lines and angles each, at six speeds from 55 to 104 km/h: all 810 get across and keep driving.
- **Jump 2:** all get across up to 76 km/h. With boost, 4 or 5 of 45 fly so far off line that they hit the canyon wall.
- **Slowest speed that still gets across:** 40, 49, 36 and 50 km/h.
- **Every crest at 95 and 104 km/h:** nobody leaves the road.
- **A car that holds full boost through every bend** often flies off, as on the coast. Boost lasts about three seconds, so nobody drives like that.
- **Space:** no ground, rock, building or end of a shortcut sticks into the road or the shortcuts (`source/clearance.py`).
- **The end of Pool Roofs with the game's own driving code:** all 11 cars, each with three levels of upgrades, in nine lanes on the road and nine on the roofs. Nobody touched the roofs' end in 891 runs on the shortcut. On the road, 4 of 891 cut the corner and hit the last house.

It is a simple car, not the game's. How the landings feel has to be tried in the game.

## The forks

**Nothing of a shortcut hangs over the main road.** Until then both shortcuts rose right at the fork. Pool Roofs crossed the road up to 4.7 m above it, at stations 107 to 137, and Open Pipe up to 2.1 m, at 1443 to 1478. Where Open Pipe comes back, its planks lay flat on the road. In the game a floor stops a car only from above, so cars on the road came up through those floors, and the floor filled the driver's view.

Since 25 December a shortcut leaves and joins the road like a slip road. On the road its floor runs 25 cm under it, out of sight. It comes up through the road's edge, is level with it at the kerb, stays level for 2 m and has its own height farther out: 8 m on Pool Roofs and 22 m on Open Pipe, which lies in a cutting and rises less.

**Pool Roofs has six houses instead of eight,** and its roofs are as high as before. The ramp begins 24 m later, so the first two houses made way for it. The hop comes 24 m later as well, and the roofs begin to step down 6 m later. The jump off the last roof is where it was.

![Pool Roofs before and after, from the driver's camera in Unreal](renders/forks-pool-roofs.jpg)

![Open Pipe before and after, from the driver's camera in Unreal](renders/forks-open-pipe.jpg)

![The whole row of houses before and after](renders/row-before-after.jpg)

`deck()` in `source/route.py` does it, and `own()` is the shortcut away from the forks. `town` there is the row of houses, for `source/build.py` and `pieces/canyon/source/roadside.py`. The ground follows the floor across its whole width (`source/land.py`). Grass and rocks keep off the wedge between a slip road and the main road (`way()` in `pieces/track/build.py`). The game's export keeps the whole road solid on a course that has `DIP` (`Game/Tools/export_race.py`).

- **Room over the road,** on the shapes the game makes solid (`Game/Tools/road_room.py`): no shortcut floor is over it any more. Up to 9 m above the road there are only the trestles of the three falling pipes, 4.4 m up and more.
- **Time:** the driving test needs the same time as before on both shortcuts, at all six speeds.
- **In Unreal 5.9 on Linux,** with the test player and seven rivals, half with buggies and half with monster trucks, eight races on the old track and sixteen on the new one: 5 cars got stuck in the sixteen against 6 in the eight. One of the 5 stood on the road at the fork of Pool Roofs, at 124 m. Nothing solid and no steep face is there, and it didn't happen again in the eight races after. The rivals took a shortcut 42 times in eight races on the old track and 48 and 50 times on the new one. Two monster trucks fell off the side of Pool Roofs in the sixteen races, none in the eight.
- **Not checked:** how the forks look on the PC, where Unreal thins the pieces out with the distance. If the floor shows through the road's edge from far away, raise `DIP`.

## Solid or not

**Solid:** the ground, everything in collection 04, tree trunks, and in 07 everything with `Boathouse`, `trestle`, `quay`, `derby` or `lighthouse` in its name. The names follow the race import, so the houses are called `Boathouse` and the tap `The Drip • lighthouse`. The pipe on posts beside the road, signs, flags and kerb posts are only to look at.

**Losing a jump:** the gaps are dry river beds. `Jump n • catch volume` and **recovery.json** say who gets put back where, as on the coast.

## Still rough

- Everything is plain shapes. The houses, the tap, cacti and boats are finished pieces from Redwater. The rest is a stand-in.
- The dam in the distance is its layout, not its finished look.
- The ground is one mesh with 1.25 million triangles, a quarter more than the coast's. A split or a coarser far part would help.
- The mountain half has fewer surprises than the canyon half. Three more are modelled and wait for the game, see below.

## Three surprises for the mountain half

They stand beside the road or give way, so nobody loses speed, and the route and its widths stay as they are. They get built in this order, each in its own file.

| Surprise | Station | What happens |
| --- | ---: | --- |
| [**The bathtub gets its water**](pieces/bathtub/README.md), finished | 1745 | The tub that waits under the dry tap at the start shoots out of the burst pipe while you jump the leak. A surfer sits in it, waves, and drops into the gorge |
| [**The sneaking forest**](pieces/sneaking-forest/README.md), finished | 1560 to 1625 | Five firs have feet and board shorts. They tiptoe along the road, freeze when they see you, and run when you get near. Only drivers who skip Open Pipe meet them |
| [**The dam's toll booth**](pieces/toll-booth/README.md), finished | 1831 | The guard sleeps. When the first car comes, he jumps up and salutes the wrong way, the car smashes the paper barrier, and he nods off again |

Each one gets its own line in the F1 menu to set it off.

## Rebuild and test

Run in this folder with Blender's Python (`bpy` 5.3.1), numpy and scipy. Scratch files go to `work`, which stays out of Git.

```
python source/route.py          # prints the route and checks it
python source/neighbours.py     # reads the ground of both maps
python source/land.py           # the terrain
python source/build.py          # race-canyon.blend and recovery.json
python source/solids.py
python source/clearance.py
python source/pack.py           # the driving test, also needs numba
python source/verify.py         # markers, colours and names
python source/render.py         # pictures, then source/label.py for the map
```

`verify.py` and `pack.py` also take the output of the game's race export: `python source/verify.py <ArtCache>/race_track`, then `python source/pack.py work/collision-game.npz`.
