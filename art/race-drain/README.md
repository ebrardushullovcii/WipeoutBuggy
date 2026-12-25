# Down the Drain · the race from the dam to the cruise ship

The dam has let go of its water, and all of it wants to go to the sea. So do you. The flood does half of the driving, and the finish line floats away.

![The drain, with the finished look](renders/look-the-drain.jpg)

**The finished look is in [look](look/README.md)** and lies on top of the plain layout, which this page describes. **race-drain.blend** is the layout in plain gray shapes, for changing the road, the jumps and the shortcuts. Open it in Blender 5.3.1. It's a suggestion from the cloud, made on 23 December 2026.

![The route from above, with its jumps, shortcuts and heights](renders/0-map.jpg)

One unit is one metre, Z is up. The race starts at the origin along +X. The road is 2,178 m long and 20 to 30 m wide between its kerbs, more where cars land. Collections and marker names are the same as in [race-coast](../race-coast/README.md).

Colours only say what something does. Orange throws you into the air, yellow is a shortcut, red falls on you, blue is water.

## The best moments

| | |
| --- | --- |
| ![Start](renders/1-start.jpg) **Start.** On dry land, with the first water already running beside you | ![The weir](renders/2-weir.jpg) **Jump 1, the weir.** Onto the flood. From here to jump 3 you drive on water, and it pushes |
| ![Carpool Lane](renders/3-carpool-lane.jpg) **Carpool Lane, shortcut 1.** An old highway above the flood. Saves 49 m, but up there nothing pushes you | ![Waterfall](renders/4-waterfall.jpg) **Jump 2, the waterfall.** 21 m down |
| ![First finish](renders/5-first-finish.jpg) **The first finish.** It waits below the waterfall. When you get close, it floats away and stays about 60 m ahead of you | ![The drain](renders/6-the-drain.jpg) **The drain.** Somebody pulled the plug. Three quarters of a circle around it |
| ![Aqueduct](renders/7-aqueduct.jpg) **The aqueduct.** Over it before the drain, and under it after | ![Express Shipping](renders/8-express-shipping.jpg) **Express Shipping, shortcut 2.** Over a row of containers in the harbour, with two hops. Saves 48 m |
| ![All aboard](renders/9-all-aboard.jpg) **Jump 4.** Over the harbour onto the ship | ![Finish](renders/10-finish.jpg) **"Finish. Really."** This one stands still |

## Where everything is

Stations are metres along the road. `source/route.py` holds the whole route, with the same functions as the other two races.

| Thing | Station | Details |
| --- | ---: | --- |
| `DROP 1` | 232 | A load of red barrels, falls 7.5 m |
| Jump 1, the weir | 293 | 18 m gap, 8 m down |
| **The flood** | 311 to 1491 | 1,180 m, 55% of the race |
| Carpool Lane | 369 to 637 | 219 m instead of 268. 13 m wide, 24 at both ends |
| `DROP 2` | 701 | |
| Jump 2, the waterfall | 769 | 24 m gap, 21 m down |
| The first finish | 881 | Only a banner on two floats, without collision |
| Aqueduct, on top | 947 | Raised rims on both sides, 18 m above the other road. Invisible walls stand on both rims and along both sides of the landing before it, because the rims threw cars over the side. The railing of the finished look shows where they are |
| The drain | 1007 to 1290 | The bend leans in, like the side of a basin |
| Aqueduct, below | 1350 | |
| Jump 3, end of the river | 1491 | 16 m gap, 10 m down |
| Express Shipping | 1573 to 1833 | 212 m instead of 260. 13 m wide, 24 at both ends |
| `DROP 3` | 1859 | |
| Jump 4, onto the ship | 1971 | 18 m gap, 7 m down |
| Finish | 2163 | On the deck |

There are 21 crests to hop over between the jumps. On the flood they're standing waves with white foam. Six roofs of drowned houses stick out of the flood. They're 1.3 m high and all four sides are ramps, so you can drive over them from anywhere.

## What the dam needs for this race

**The dam itself wasn't changed.** I tried its real ground, from the game's own export, with the test car (`source/gate.py`, numbers in **gate.json**).

| | The place from the plan | Better, about 10 m away |
| --- | --- | --- |
| Gate | (345, −250), facing east | **(354, −254), facing −107°**, down the valley |
| Cars that get out today, of 15 each, at 55 / 60 / 76 / 95 km/h | 15 / 15 / 14 / 5 | 15 / 15 / 15 / 15 |
| Height differences in the space of the gate, 60 × 28 m | 9.2 m | 7.2 m |
| Earth to move for a level 24 m road from the bridge | about 10,300 m³ | about 7,700 m³ |

So the suggested place works, but the gate should turn and look down the valley. The race is built for that. The dam then needs:

1. **A gate at (354, −254),** heading −107° (0 is east, counter-clockwise). The ground under it lies between 21 and 26 m, so it needs a level base.
2. **A road to it,** about 300 m from the bridge. The ground has to be cut by up to 7.9 m and filled by up to 2.5 m. Cars can already drive there without one.
3. **Nothing has to move out of the way.** The nearest things are `Recovery_27` at 43 m and the Duck Pond shrine at 56 m.
4. **Water beside the gate,** if the stream at the start should come from somewhere.

## How it fits between the maps

**The dam's map has to be turned here,** unlike in the other races: by 107° around its new gate, which then stands 45 m behind the start line. `from_dam()` in `source/route.py` does it. Heights go up by 55.4 m. The hills behind the start are the dam's own ground.

**The ship is a stand-in.** The [ship's gray draft](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/153) may still change, so this race only uses a flat deck with a square stern, 13.1 m above the sea. The draft's deck is at 12.6 m. The race comes aboard over the stern and drives towards the bow. Once the ship is final, its stern has to go where `STERN` in `route.py` is.

## Test results

A simulated car drives on exactly the shapes that the game's own race export makes solid (`source/pack.py`, all numbers in **drive-results.json**). Drivers weave and get shoved sideways five times per lap, and they never brake.

| Laps finished, of 100 | New car, 62 km/h | Today's car, 76 km/h | Boost held all lap, 95 km/h |
| --- | ---: | ---: | ---: |
| On still water | 99 | 98 | 52 |
| With the flood pushing | 99 | 81 | 34 |
| Lap time with the flood, without shortcuts | 1:51 | 1:34 | too few finished |

- **Both shortcuts:** 1,434 of 1,440 runs get through, from 55 to 104 km/h. At 95 km/h and more, four hit a post beside Carpool Lane's ramps and two leave the road behind Express Shipping.
- **All four jumps,** from 45 lines and angles each, at six speeds from 55 to 104 km/h: all 2,160 get across and keep driving.
- **Crests at 95 and 104 km/h:** 1 of 21 lines leaves the road at station 417 and 1 or 2 at 1059, both in bends.
- **Space:** no ground or solid shape sticks into the road or the shortcuts, apart from the roofs, which are meant to (`source/clearance.py`).
- **A car that holds full boost through every bend** often flies off, as in the other two races. On still water it does a bit better here than on Pipe Dream (52 instead of 34).

**The flood makes the race harder.** Today's car does 95 km/h on it, and one driver in five who never brakes leaves the road in one of the bends. A real driver brakes, and so do the rivals. If it's still too wild, turn down "How hard the flood pushes" in the F1 menu.

It is a simple car, not the game's. How the landings and the water feel has to be tried in the game.

## The forks

**Nothing of a shortcut hangs over the main road.** Until then all four ends rose right at the fork and crossed the road up to 3 m above it, at stations 384 to 414, 593 to 620, 1590 to 1617 and 1789 to 1816. In the game a floor stops a car only from above, so cars on the road came up through those floors, and the floor filled the driver's view.

Since 25 December a shortcut leaves and joins the road like a slip road. On the road its floor runs 25 cm under it, out of sight. It comes up through the road's edge, is level with it at the kerb, stays level for 2 m and has its own height 8 m farther out. Both shortcuts are as high as before. Their ramps begin 24 m later and end 24 m earlier, and the two hops of Express Shipping are 12 m nearer to the middle, clear of the ramps.

![Express Shipping's forks before and after, from the driver's camera in Unreal](renders/forks-before-after.jpg)

`deck()` in `source/route.py` does it, and `own()` is the shortcut away from the forks. The ground follows the floor across its whole width (`source/land.py`). The game's export keeps the whole road solid on a course that has `DIP` (`Game/Tools/export_race.py`); without that it lowered the outer 2.5 m of the road by up to 29 cm.

- **Room over the road,** on the shapes the game makes solid (`Game/Tools/road_room.py`): no shortcut floor is over it any more. The six roofs in the flood still are, as they should be.
- **Time:** the driving test needs 17.67 s for Carpool Lane and 15.85 s for Express Shipping on average, 0.03 and 0.02 s more than before.
- **In Unreal 5.9 on Linux,** eight races on the old and eight on the new track with the test player and seven rivals, half with buggies and half with monster trucks: 1 car got stuck on the new track against 7 on the old one, none at a fork. Rivals who wanted Express Shipping missed it 9 times on each track, by spinning or by leaving the road before the fork.
- **Not checked:** how the forks look on the PC, where Unreal thins the pieces out with the distance. If the floor shows through the road's edge from far away, raise `DIP`.

## The flood and the floating finish

`Game/Source/WipeoutBuggy/DrainFlood.h` and `.cpp` hold both, with their own page in the F1 menu. The rules themselves are in `DrainRules.h` beside them and can be tried anywhere (`source/try_rules.cpp`). The copies in `game/` are the first draft, before the finished look.

- **The flood** pushes every car along the road, also the rivals. Today's car gets about 20 km/h faster on straights and 11 in bends. Whoever is last gets up to 30% more push. It stops pushing at 104 km/h.
- **The first finish** floats off when you're within 70 m, hops over the last load, and ends at the real finish. The race still ends at the same place as before, so nothing in the race code has to change.

**F1 page "Down the Drain":** how hard the flood pushes, the extra for whoever is last, the speed where it stops, whether the finish floats, how far ahead it stays, let it go now, put it back, how fast, white and rough the water is, how fast the drain turns its toys, spray from the wheels, and what the flood gives you at this spot.

## Putting it into the game

The code, the rows in the tables and the level's place in the menu are in. After a change to the race, run `Import-Race.ps1 -Track DownTheDrain`. `Game/Tools/races/DownTheDrain.json` has what this race needs beyond the coast's, and keeps its paints apart from the other races.

## Still rough

- **The roofs stand still.** In the plan they float past as moving ramps. That needs its own code and a try in the game first.
- **The floating finish slides over dry land** after jump 3, and jumps gaps along the line of the road. Nobody has seen yet if that looks funny or wrong.
- The harbour after jump 3 has fewer surprises than the flood.
- The ground is one mesh with 600,000 triangles. That's about half of Pipe Dream's.

## Rebuild and test

Everything is made by the scripts in `source/`, in Blender 5.3.1 or its Python module `bpy`. Run them from this folder. The dam's export comes first: in `art/map-dam`, run `blender -b map-dam.blend -P ../../Game/Tools/export_art.py -- map work`.

```sh
python source/gate.py           # the two places for the dam's gate
python source/neighbour.py      # the dam's ground behind the start
python source/route.py          # prints the route's numbers and checks them
python source/land.py           # the ground
python source/build.py          # race-drain.blend and recovery.json
blender -b race-drain.blend -P ../../Game/Tools/export_race.py -- race_DownTheDrain work/export
python source/verify.py work/export/race_DownTheDrain    # markers, names and sizes, and what's solid
python source/clearance.py      # is the road free?
python source/pack.py           # the test drives
python source/render.py         # pictures, then source/label.py for the map
```
