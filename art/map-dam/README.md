# The giant dam · the last map

**The king steals the lake.** With every new road the lake drops 5 m and new land appears. The missing water stands at the north end as a wave that gets taller every time. In wave 15 the lake is empty, and the surfer king comes for your tank with all of it behind him.

Open **map-dam.blend** in Blender 5.3.1. It is a layout in plain shapes and colors for the first test drive. The finished art comes once the layout is fun.

![The dam from above with its roads, tower squares and loot](renders/plan.jpg)

[Ten views from the driver's seat](renders/driver.jpg) · [The finale from above](renders/finale.jpg) · [The whole map](renders/overview.jpg)

One unit is one metre, +Y north, up is +Z. The ground covers X -392…392 and Y -336…344, a third more than Redwater.

## The lake

![The lake at waves 1, 4, 7, 11 and 15](renders/stages.jpg)

| From wave | Lake at Z | What appears | King's wave |
| ---: | ---: | --- | ---: |
| 1 | 20 | Only the town's roofs stick out of the water. Hills are islands | 14 m |
| 4 | 15 | Road 2 and its beach | 28 m |
| 7 | 10 | Road 3. The town's streets are dry | 46 m |
| 11 | 5 | Road 4 across the lake floor. One pool is left | 66 m |
| 15 | empty | Everything | 90 m |

Only one number changes, the height of the water. The ground stays the same, and every road starts just above the shore of its wave.

## The finale

1. **The dive.** The king rides down his wave and into the last pool. Only his crown is left, circling like a shark fin.
2. **The lake runs dry.** He rises from the pool, the water is sucked into the wave behind him, and he comes up the King's Road.
3. **The fight.** The whole lake floor is open now: stone waves, stranded ferries, the town and the Plughole.
4. **The last minute.** He plunges once too often and his bath plug pops. Nothing holds the 90 m wave anymore, so it breaks. Your car lands on his golden surfboard and rides it: round the Plughole, over the town's roofs, past the tank, up the dam and off the top. The king sits in a puddle.

The ride is the reward after the win, so nothing can go wrong on it, and it works for every car. **[finale.md](finale.md) has every step** of the falling lake, the last minute and what happens if the king wins, and [finale.json](finale.json) has the numbers.

## What there is to play with

| Place | What you do there |
| --- | --- |
| **The dam** | A smooth wall with a 24 m wide road on top, 900 m long, 44 m up, with 8 rollers. You can drive up from both sides anywhere. The top edge throws you off either way |
| **4 openings** | 60 m wide, with a bridge over each. Drive through below or across on top. From behind the dam, one is always near |
| **Sunken town** | Nineteen flat roofs in three rows that step down to the north. Race down the tongue of land and hop from row to row, whatever your speed. The ramp in front is as wide as the first row, and behind the last row a sandbar leads to the Lonely island. The streets are 12 m wide and open at both ends |
| **The Plughole** | A giant drain with a pink rim. Drive in from any side, and it shoots you 343 m across the map, 80 m high |
| **Stone waves** | The whole map rolls: long slopes up, sharp crests, 42 to 54 m apart |
| **6 stranded ferries** | Ramps on all four sides. They lie on the lake floor and appear one after the other |
| **6 lookout hills, 10 small ones** | Every side is a way up |
| **11 kickers, 10 round humps** | Ramps for every direction. Nine of the humps stand round the tank |

## Roads

| Road | From wave | Spawn X, Y | Length | At 4 m/s | Steepest over 4 m |
| --- | ---: | --- | ---: | ---: | ---: |
| 1 · Boat House | 1 | -220, 106 | 355.8 m | 89 s | 7.8% |
| 2 · Fish Ladder | 4 | 204, 132 | 336.2 m | 84 s | 9.5% |
| 3 · Sunken Town | 7 | -120, 182 | 306.4 m | 77 s | 13.3% |
| 4 · King's Road | 11 | 45, 275 | 341.8 m | 85 s | 12.1% |

The King's Road is level over the king's full 19 m, except for up to 1 m at a few bends. Nothing solid is closer than 18 m to its middle. At 2.4 m/s he needs about 2 minutes and 20 seconds to the tank.

There are 35 tower squares in 10 groups, with the same numbers and kinds as on the other maps. Squares on the lake floor can't be used until the water is gone: 28 are dry from wave 1, 33 from wave 4 and all from wave 11. Each has its wave in `dry_from_wave`. `route` is the nearest road.

Squares that are dry when their road opens, measured to the middle of the road:

| Road | Within 20 m | Within 30 m | of those, in the last third before the tank |
| --- | ---: | ---: | ---: |
| 1 · Boat House | 6 | 9 | 3 |
| 2 · Fish Ladder | 6 | 8 | 4 |
| 3 · Sunken Town | 6 | 8 | 4 |
| 4 · King's Road | 7 | 8 | 6 |

In the simulated rounds these distances decided more than anything else, so keep them when you move something. `source/ways.py safe` checks them. No square stands in the garage lane, or within 30 m of where surfers land.

## Loot

| Loot | Marker X, Y | Speeds that reach it, km/h |
| --- | --- | --- |
| 01 · West lookout | -325, 165 | 47, 60 |
| 02 · Drowned island | -236, 232 | 47, 60 |
| 03 · Lonely island | -38, 238 | 47, 60, 95 |
| 04 · First roof | -64, 98 | all |
| 05 · Last roof | -38, 146 | all |
| 06 · Plughole rim | 212, 238 | all |
| 07 · Under the bridge | 157, -172 | all |
| 08 · Over the bridge | -320, -71 | all |
| 09 · Plughole landing | 108, -96 | all |
| 10 · East lookout | 290, 62 | 47, 60 |
| 11 · Far shore | 302, 205 | 47, 60 |
| 12 · Long jump | 53, -243 | 95 |

Tested at 47, 60, 75, 76 and 95 km/h on the empty lake. 02, 03 and 06 are islands while the lake is full. A new car drives about 60, or 75 with boost.

## Shrines and the secret

| Marker | What is there |
| --- | --- |
| `Shrine_GoldenDuck`, `Shrine_DuckPond` | The duck waits in the west, its pond is in the east, about 540 m away. The way crosses the crowds of roads 1 and 2 |
| `Shrine_Wheel` | A flat wheel 16 m across, south of the tank |
| `Shrine_Sandcastle` | A hill with a flat top 28 m across. You can drive up from every side, and so can everyone else |
| `Shrine_LeapOfShame`, `Hoop_01` … `05` | Off the top of the dam. A new car gets all five hoops at 60 and at 75 km/h |
| `CartWheel_03` | On a small ledge on the back of the dam. You can't see it from the top |

## The finished look

**A golden autumn morning in the mountains: warm in the sun, cool in the shade, clear air.** So far one corner has it: the dam with sluice gate 2, the shore and the sunken town. The rest follows once the corner is approved, so **map-dam.blend** still has the plain shapes.

![The sunken town, the tank and the dam with its raised gate](renders/corner-1-town-and-dam.jpg)

[Town street](renders/corner-2-street.jpg) · [The gate, when you arrive](renders/corner-3-gate.jpg) · [The shore](renders/corner-4-shore.jpg) · [Guard house](renders/corner-5-guard-house.jpg)

| Where | Colors |
| --- | --- |
| Meadows | Gold in the sun, emerald moss in the shade, a little rusty bracken |
| Lake floor | Jade and blue-green, with a pale ring at every height where the water stood |
| Dam | Blue-grey concrete with dark water streaks, moss and rust |
| Gates, edges, signs | Bright orange and cream. Nothing else on the map is that orange |
| Trees | Red, orange and gold, a few dark firs, in small dense groups |
| Water and the king's wave | Jade green |

**The dam has a sense of humor.** "NO SURFING. THIS MEANS YOU, KELVIN" stands on its wall, the open gate says sorry, and its guard has been asleep since 1974. In the lake there's a giant wet floor sign.

- **The raised gates** are the landmark. They hang from posts on the bridge, high above every car. In the driving test, stops went from 5.6 to 6.0%.
- **Everything new is only to look at,** so the car drives as tested. Exceptions are the gate posts. The trees and the guard house still need to become solid and be tested.
- **The old water line** is at Z 20.4 on every wall and post. Above it colors are clean, below it there are algae, mussels and starfish.

**Plants are stand-ins.** The finished ones come as their own set in **art/plants-dam**, in the format of **art/plants**. The corner already places them by name, so only the meshes have to be swapped: `MapleRed_00–02`, `MapleGold_00–02`, `Birch_00–02`, `Fir_00–01`, `Reed_00–02`, `Tuft_00–02`, `Fern_00–02` and `Moss_00–02`, each with `_LOD0`. [plants-stand-in.blend](plants-stand-in.blend) shows all 23 in the right size. The weed on the lake bed and the houses belongs to the town and stays here.

`source/paint.py` paints the ground, `source/look.py` builds the corner with `look_town.py`, `look_shore.py` and `look_air.py`, and `source/corner_photo.py` takes the pictures.

## Import

The 12 collections and the coast's 121 markers have the same names. The settings are in [launch.json](launch.json): `geyser_launch_mps` is the Plughole, with a trigger radius of 4 m, and `water_level_m` is the full lake.

**Solid:** the ground, `Lake house 0–2`, `Roof wedge`, `Roof bridge`, `Buoy kicker`, `Stranded barge`, `Dam bridge • deck`, `Gate leg`, `Race post`, `Arch • gate`, `LOCK • rising barrier` and the tank, with their own meshes. Everything else is only to look at.

**For the first test drive** nothing new is needed. Import it with `water_level_m` 20 for wave 1, or -50 for the empty lake.

**New for the real game**

- **Lower the lake.** `LakeStage_01` … `05` hold the wave, the water level and the height of the king's wave. Move the sea and the car's water level together, slowly enough to watch.
- **Reset points under water must be skipped.** `Recovery_…` markers have `dry_from_wave`. In wave 1, 25 of the 30 are dry.
- **The king's wave** is `Ultimate wave 1`. The export only takes that one. Numbers 2 to 5 are hidden and show its shape at each stage. It isn't solid and stands past the edge of the map.
- **The king:** he is 19 m wide and 18 m long with his foam, and moves at 2.4 m/s.
  - `KingPath` starts on the face of the wave, falls at most 28 degrees, and runs through the pool to the tank. Tilt him with the ground.
  - `KingEntrance` is the pool, 2.4 m deep in wave 14 and level. Let him sink there until he is gone, then play `Entrance`. The ground hides him. Empty the lake when he shoots up, 1.9 seconds in.
  - When he is beaten, the plug pops 0.83 seconds into `Wipeout`. That is when the 90 m wave breaks. `VictoryRide` starts at 7.6 seconds.
  - His puddle and his things need 15 m around him. The King's Road is within 0.7 m of level for that everywhere, if he is tilted with it.
  - The wave he sends is not a ramp. You jump over it, or it hurts.

`RaceGate` is where the race from the canyon **arrives**, so its barrier always hangs open, 31 m up, and you drive in underneath. Nothing has to move it. `RaceGate` and `RaceTransfer` have `arrival` 1.

For the F1 menu: a slider for the lake, a button for each stage, and one that starts the last ride.

## What was checked

The coast's test car starts from 4,000 random open spots in random directions, on the shapes from the game's own export.

| Speed | Dam, empty lake: stopped | between stops | in the air | a jump every | Redwater: stopped | between stops | in the air | a jump every |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 60 km/h | 5.7% | 4853 m | 28% | 73 m | 10% | 2570 m | 30% | 65 m |
| 76 km/h | 5.0% | 6041 m | 42% | 66 m | 9% | 2966 m | 46% | 58 m |
| 95 km/h | 5.2% | 6205 m | 58% | 68 m | 9% | 3217 m | 64% | 60 m |

A drive lasts 25 seconds or until the car leaves the map, which 60 to 82% of them do. With the full lake, 27% end in the water. Then 4% are stopped at 60 km/h, and there is a jump every 77 m.

`source/ways.py` drives a new car with a weaker engine over all roads both ways, the way in from the race, the road on the dam, and every opening. It also tries the dam from both sides, all hills, kickers and ferries, the roofs, streets, loot, hoops, shrines and reset points. Result: 0 problems. It counts a few misses as fine:

- 7 of 400 drives straight back over the dam get stopped, 6 of them by the edge of a bridge.
- 7 of 1,800 starts from rest don't get 45 m far.
- Going back over the roofs from the north only works all the way at 95 km/h on the east side. Otherwise you land in a street.

These are checks on the shapes with a simple car. How it feels needs a drive in the game. `source/finale.py` checks the path of the last ride. The falling lake and the ride haven't been tried in the game either.

**Worth knowing:** the land behind the dam is as high as the full lake, because the game has only one water level for the whole map. Once the lake drops, nobody sees it.

## Rebuild

From this folder, with **map-coast**, **map-redwater** and **hero-buggy** next to it. Python needs NumPy, SciPy, Pillow and Numba.

```
python source/land.py && python source/finale.py && python source/parts.py && python source/atlas.py
blender -b --factory-startup --python-exit-code 1 -P source/build.py
blender -b map-dam.blend --python-exit-code 1 -P source/photo.py && python source/atlas.py seats
blender -b map-dam.blend --python-exit-code 1 -P ../../Game/Tools/export_art.py -- map work
python source/verify.py
python source/roll.py 16.7 5 work/collision-game.npz
python source/ways.py roads        # and places, loot, safe
```

`source/design.py` holds the plan: where everything stands. `land.py` shapes the ground, `parts.py` the houses, bridges, ferries and kickers. `atlas.py` draws the plan straight from the map.
