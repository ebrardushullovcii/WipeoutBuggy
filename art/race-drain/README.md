# Down the Drain · the race from the dam to the cruise ship

The dam has let go of its water, and all of it wants to go to the sea. So do you. The flood does half of the driving, and the finish line floats away.

Open **race-drain.blend** in Blender 5.3.1. It is a **layout in plain gray shapes** for the first test drive. **It isn't in the game yet, and nobody has driven it in Unreal.** It's a suggestion from the cloud, made on 23 December 2026.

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
| Aqueduct, on top | 947 | Raised rims on both sides, 18 m above the other road. Invisible walls stand on both rims and along both sides of the landing before it, because the rims threw cars over the side. A railing you can see is still missing |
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
| On still water | 100 | 96 | 46 |
| With the flood pushing | 98 | 80 | 28 |
| Lap time with the flood, without shortcuts | 1:52 | 1:34 | too few finished |

- **Both shortcuts:** 1,440 of 1,440 runs get through, from 55 to 104 km/h.
- **All four jumps,** from 45 lines and angles each, at six speeds from 55 to 104 km/h: all 2,160 get across and keep driving.
- **Crests at 95 and 104 km/h:** 1 of 21 lines leaves the road at station 417 and 1 or 2 at 1059, both in bends.
- **Space:** no ground or solid shape sticks into the road or the shortcuts, apart from the roofs, which are meant to (`source/clearance.py`).
- **A car that holds full boost through every bend** often flies off, as in the other two races. On still water it does a bit better here than on Pipe Dream (46 instead of 34).

**The flood makes the race harder.** Today's car does 95 km/h on it, and one driver in five who never brakes leaves the road in one of the bends. A real driver brakes, and so do the rivals. If it's still too wild, turn down "How hard the flood pushes" in the F1 menu.

It is a simple car, not the game's. How the landings and the water feel has to be tried in the game.

## The flood and the floating finish

`game/DrainFlood.h` and `.cpp` hold both, with their own page in the F1 menu. **They have never been compiled in Unreal,** only against small stand-ins. The rules themselves are in `game/DrainRules.h` and can be tried anywhere (`source/try_rules.cpp`).

- **The flood** pushes every car along the road, also the rivals. Today's car gets about 20 km/h faster on straights and 11 in bends. Whoever is last gets up to 30% more push. It stops pushing at 104 km/h.
- **The first finish** floats off when you're within 70 m, hops over the last load, and ends at the real finish. The race still ends at the same place as before, so nothing in the race code has to change.

**F1 page "Down the Drain":** how hard the flood pushes, the extra for whoever is last, the speed where it stops, whether the finish floats, how far ahead it stays, let it go now, put it back, and what the flood gives you at this spot.

## Putting it into the game

Other agents work on these files, so nothing here touched them.

1. **Rows for three tables** wait in `data/`: `race_tracks`, `race_places` and `unlocks`. Add them to the files of the same name in the main `data` folder. The race unlocks the ship, so the ship has to come first or together with it.
2. **Import the track:** `Import-Race.ps1 -Track DownTheDrain`, and add its level to `MapsToCook`. `Game/Tools/races/DownTheDrain.json` is already there and keeps its paints apart from the other races.
3. **Copy `game/DrainRules.h`, `DrainFlood.h` and `DrainFlood.cpp`** to `Game/Source/WipeoutBuggy`, and apply `game/hook-in.patch`. It adds one line to `FBuggySim::Step`: `git -c core.autocrlf=false apply --3way --ignore-whitespace art/race-drain/game/hook-in.patch`
4. **Add the page to [how-to-run.md](../../docs/how-to-run.md),** once it works.

## Still rough

- Everything is a plain shape, and the ship is only a deck, a hull and three funnels.
- **The water doesn't move.** The flood is a painted road. The import can already make rivers that run one way, but this one goes round bends, so that needs a try.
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
