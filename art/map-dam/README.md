# The giant dam

**The king steals the lake.** With every new road the lake drops 5 m and new land appears. The missing water stands at the north end as a wave that gets taller every time. In wave 15 the lake is empty, and the surfer king comes for your tank with all of it behind him.

Open **map-dam.blend** in Blender 5.3.1. It has the finished look, with the plants from **art/plants-dam**.

**Building `map-dam.blend` from its scripts again?** Then also run `python art/map-dam/source/level_gap.py write` afterwards. It levels the ground between the two middle houses at (−16, 104), where cars tipped over and got trapped. The file here has it already.

![The dam from above with its roads, tower squares and loot](renders/plan.jpg)

[The town square](renders/look-02-square.jpg) · [Where you arrive](renders/look-05-arrival.jpg) · [The lake bed](renders/look-08-lake-bed.jpg) · [The Plughole](renders/look-09-plughole.jpg) · [Kelvin on his road](renders/look-11-kings-road.jpg)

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
| **Sunken town** | Sixteen flat roofs in three rows that step down to the north. Race down the tongue of land and hop from row to row, whatever your speed. The ramp in front is as wide as the first row, and a chute through the gap leads down to the square. Behind the last western roof, a sandbar leads to the Lonely island, 0.9 m above the full lake. The streets are 12 m wide, bend in the middle and are open at both ends |
| **Town square** | Two jumps cross it: a hump on the first roof throws you over the fountain and out to the lake from 75 km/h on, and a boat stuck in a roof is a ramp to the roofs on the other side |
| **The Plughole** | A giant drain with a pink rim. Drive in from any side, and it shoots you 343 m across the map, 80 m high |
| **Stone waves** | The whole map rolls: long slopes up, sharp crests, 42 to 54 m apart |
| **6 stranded ferries** | Ramps on all four sides. They lie on the lake floor and appear one after the other |
| **6 lookout hills, 10 small ones** | Every side is a way up |
| **11 kickers, 6 round humps** | Ramps for every direction. The humps stand in the ring around the tank, at least 9 m from the nearest tower square, and wear an orange and cream ring |
| **Boat House, Fish Ladder** | Two landmarks that are ramps as well: up the back, over the roof or the steps, and off the front, across the landing places of roads 1 and 2 |

## Roads

| Road | From wave | Spawn X, Y | Length | At 4 m/s | Steepest over 4 m |
| --- | ---: | --- | ---: | ---: | ---: |
| 1 · Boat House | 1 | -220, 106 | 355.8 m | 89 s | 7.8% |
| 2 · Fish Ladder | 4 | 204, 132 | 336.2 m | 84 s | 9.5% |
| 3 · Sunken Town | 7 | -120, 182 | 306.4 m | 77 s | 13.3% |
| 4 · King's Road | 11 | 45, 275 | 341.8 m | 85 s | 12.1% |

The King's Road is level over the king's full 19 m, except for up to 2 m at a few bends. Nothing solid is closer than 18 m to its middle. At 2.4 m/s he needs about 2 minutes and 20 seconds to the tank.

There are 43 tower squares. Numbers 1 to 35 stand in 10 groups, with the same numbers and kinds as on the other maps. **Numbers 36 to 43 are extra,** eight single squares 40 to 56 m from the tank, for surfers who leave the roads. North and south of the tank there was no room for them, the roads and other squares are too close. Squares on the lake floor can't be used until the water is gone: 36 are dry from wave 1, 41 from wave 4 and all from wave 11. Each has its wave in `dry_from_wave`. `route` is the nearest road.

Squares that are dry when their road opens, measured to the middle of the road:

| Road | Within 20 m | Within 30 m | of those, in the last third before the tank |
| --- | ---: | ---: | ---: |
| 1 · Boat House | 7 | 10 | 4 |
| 2 · Fish Ladder | 6 | 10 | 6 |
| 3 · Sunken Town | 7 | 10 | 6 |
| 4 · King's Road | 7 | 9 | 7 |

In the simulated rounds these distances decided more than anything else, so keep them when you move something. `source/ways.py safe` checks them. No square stands in the garage lane, or within 30 m of where surfers land.

## Loot

| Loot | Marker X, Y | Speeds that reach it, km/h |
| --- | --- | --- |
| 01 · West lookout | -325, 165 | 47, 60 |
| 02 · Drowned island | -236, 232 | 47, 60 |
| 03 · Lonely island | -38, 238 | 47, 60, 95 |
| 04 · First roof | -64, 98 | all |
| 05 · Last roof | -58, 146 | all |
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

**A golden autumn morning in the mountains: warm in the sun, cool in the shade, clear air.**

![The sunken town, the tank and the dam with its raised gate](renders/look-01-town-and-dam.jpg)

[Boat House](renders/look-13-boat-house.jpg) · [Fish Ladder](renders/look-14-fish-ladder.jpg) · [Gift Shop](renders/look-15-gift-shop.jpg) · [Lake Gauge](renders/look-16-lake-gauge.jpg)

| Where | Colors |
| --- | --- |
| Meadows | Gold in the sun, emerald moss in the shade, a little rusty bracken |
| Lake floor | Jade and blue-green, with a pale ring at every height where the water stood |
| Dam | Blue-grey concrete with dark water streaks, moss and rust |
| Gates, edges, signs | Bright orange and cream. Nothing else that big is orange |
| Trees and bushes | Red, orange and gold, a few dark firs |
| Water and the king's wave | Jade green, with a white crest you see from everywhere |

**The dam has a sense of humor.** "NO SURFING. THIS MEANS YOU, KELVIN" stands on its wall, the open gate says sorry, and its guard is asleep. The six wrecked ferries are called UNSINKABLE, UNSINKABLE 2 and so on. The treasure chests are fish traps.

**The town** has a bend, a square that opens to the lake, and a fountain full of fish, because it holds the last water in town. Washing lines hang over the streets.

**The lake floor** is full of things people lost over the years: pianos, fridges, telephones, left boots. The plug of the Plughole lies there on its chain, 11 m across.

- **The raised gates** are the landmark. They hang from posts on the bridges, high above every car.
- **What is solid stays simple.** The plain shapes from the layout are still there, 2 to 10 cm under the painted ones. So the car drives exactly as tested.
- **The boards of the four landing stages follow the ground** and show 4 cm of themselves, because surfers and cars stand on the ground below them ([before and after](renders/landing-stages-before-after.jpg)). Keep puddles and other flat things away from them, or the two flicker.
- **Everything whose mesh is called `Drum • …`** (signs and lost things) stands on its own foot and flies away when the car hits it.
- **Signs about the missing lake stand low,** so they're under water until it is missing.
- **The old water line** is at Z 20.4 on every wall and post. Above it colors are clean, below it there are algae, mussels and starfish.
- **Slow ground:** a few patches of rusty ferny meadow, 0.2% of the map, count as mud in the import. None is within 12 m of a road.
- **Trees are the only plants that stop a car.** Many solid trees almost tripled the crashes, so only three small groves stand inside the map. The others line its edge. Bushes, reeds and grass you drive through.

**Plants** come from [art/plants-dam](../plants-dam/README.md), in the format of **art/plants**. The map places them by name: `MapleRed_00–02`, `MapleGold_00–02`, `Birch_00–02`, `Fir_00–01`, `Bush_00–02`, `Reed_00–02`, `Tuft_00–02`, `Fern_00–02` and `Moss_00–02`, each with `_LOD0`.

`source/paint.py` paints the ground. `source/look.py` builds the dam and runs `look_town.py`, `look_shore.py`, `look_lake.py` and `look_air.py`. `source/look_photo.py` takes the pictures.

## Landmarks

| Piece | Where, X, Y | What to know |
| --- | --- | --- |
| [Boat House](pieces/boat-house/README.md) | -212, 80 | Beside the start of road 1. Drive up the ramp at the back and jump across the road |
| [Fish Ladder](pieces/fish-ladder/README.md) | 206, 156 | North of the start of road 2, under water until wave 4 |
| [Gift Shop](pieces/gift-shop/README.md) | -282, -222 | The first thing on your left after the arrival gate |
| [Lake Gauge](pieces/lake-gauge/README.md) | 12, 293 | On the lake floor, at Z 3, so its marks fit the lake. It looks west-south-west |
| [Dam Horn](pieces/dam-horn/README.md) | 153, -160 | On the lake side of the bridge at gate 3 |

- **`Lake Gauge Duck` has to sink with the lake.** The map file has it at the full lake. Give it the lake's height all the time, but never less than 1.8 m above the marker `LakeGauge`, where it sits on the foot.
- **Shapes called `… Solid` stop the car and are never drawn.** `build_content.py` hides them. That is new and not tried in Unreal yet.
- `source/landmarks.py` puts the pieces on the map. Their places are in `source/design.py`.

## Import

The 12 collections and the coast's 121 markers have the same names. The settings are in [launch.json](launch.json): `geyser_launch_mps` is the Plughole, with a trigger radius of 4 m, and `water_level_m` is the full lake.

**Solid:** the ground, `Lake house 0–2`, `Roof wedge`, `Roof bridge`, `Buoy kicker`, `Stranded barge`, `Dam bridge • deck`, `Gate leg`, `Guard house`, `Roof boat`, `Town fountain`, `Giant plug`, the five landmark shapes, `Race post`, `Arch • gate`, `LOCK • rising barrier` and the tank, with their own meshes. Everything else is only to look at.

**For the first test drive** nothing new is needed. Import it with `water_level_m` 20 for wave 1, or -50 for the empty lake.

**New for the real game**

- **Lower the lake.** `LakeStage_01` … `05` hold the wave, the water level and the height of the king's wave. Move the sea and the car's water level together, slowly enough to watch.
- **Reset points under water must be skipped.** `Recovery_…` markers have `dry_from_wave`. In wave 1, 25 of the 30 are dry.
- **The king's wave** is `Ultimate wave 1`. The export only takes that one. Numbers 2 to 5 are hidden and show its shape at each stage. It isn't solid and stands past the edge of the map.
- **The king:** he is 19 m wide and 18 m long with his foam, and moves at 2.4 m/s.
  - `KingPath` starts on the face of the wave, falls at most 28 degrees, and runs through the pool to the tank. Tilt him with the ground.
  - `KingEntrance` is the pool, 2.4 m deep in wave 14 and level. Let him sink there until he is gone, then play `Entrance`. The ground hides him. Empty the lake when he shoots up, 1.9 seconds in.
  - When he is beaten, the plug pops 0.83 seconds into `Wipeout`. That is when the 90 m wave breaks. `VictoryRide` starts at 7.6 seconds.
  - His puddle and his things need 15 m around him. The King's Road is within 1.2 m of level for that everywhere, if he is tilted with it.
  - The wave he sends is not a ramp. You jump over it, or it hurts.

`RaceGate` is where the race from the canyon **arrives**, so its barrier always hangs open under the arch, 10 m above the road, and you drive in underneath. Nothing has to move it. `RaceGate` and `RaceTransfer` have `arrival` 1.

For the F1 menu: a slider for the lake, a button for each stage, and one that starts the last ride.

## What was checked

The coast's test car starts from 4,000 random open spots in random directions, on the solid shapes and tree trunks of the plan. `source/verify.py` checks that the game's own export has the same ones.

| Speed | Dam, empty lake: stopped | between stops | in the air | a jump every | Redwater: stopped | between stops | in the air | a jump every |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 60 km/h | 8.9% | 3040 m | 27% | 74 m | 11% | 2154 m | 28% | 69 m |
| 76 km/h | 8.7% | 3395 m | 41% | 67 m | 11% | 2343 m | 44% | 60 m |
| 95 km/h | 8.4% | 3757 m | 57% | 68 m | 12% | 2328 m | 62% | 61 m |

A drive lasts 25 seconds or until the car leaves the map, which 58 to 80% of them do. With the full lake, 27% end in the water. Then 6% are stopped at 60 km/h, and there is a jump every 78 m.

**All ground is drivable, the lake floor too.** Nothing open is steeper than 40 degrees, and no foot turns up too sharply. That holds for every water level, because the check looks at all the ground down to the bottom of the lake. It was 80 places before and is none now, without a single exception. 4% of the ground changed, by about 30 cm on average. In 8,600 test drives at those 80 places, the ground itself stopped the car 51 times before and never now.

![The chute beside the first row of houses](renders/drivable-1-town.jpg)
![The rim around a kicker](renders/drivable-2-kicker.jpg)
![A bank on the lake floor](renders/drivable-3-lake-floor.jpg)

`source/land.py` does this in its last step, with `drivable.py` from the coast. Its list `keep` holds what must not move: roads, tower squares, kickers, ferries, landmarks, the last metres before a roof, and the passages and shoulders of the bridges. `../map-coast/source/steep.py` measures the result.

`source/ways.py` drives a new car with a weaker engine over all roads both ways, the way in from the race, the road on the dam, and every opening. It also tries the dam from both sides, all hills, kickers and ferries, the roofs, streets, loot, hoops, shrines and reset points. Result: 0 problems. It counts a few misses as fine:

- 10 of 400 drives straight back over the dam get stopped, 9 of them by the edge of a bridge. Where the ground falls away into an opening, the end of the deck is in the way. **Planned for later:** rounded ends on the four bridge decks, so a car slides past instead of stopping.
- 14 of 1,800 starts from rest don't get 45 m far.
- Going back over the roofs from the north only works all the way at 95 km/h on the west side. Otherwise you land in a street.
- At 60 km/h the boat ramp is too slow for the roof on the other side. You land in the square, with a house ahead.

These are checks on the shapes with a simple car. How it feels needs a drive in the game. `source/finale.py` checks the path of the last ride. The falling lake and the ride haven't been tried in the game either.

**Worth knowing:** the land behind the dam is as high as the full lake, because the game has only one water level for the whole map. Once the lake drops, nobody sees it.

## Rebuild

From this folder, with **map-coast**, **map-redwater** and **plants-dam** next to it. The pictures also need **hero-buggy**, **water-tank** and **bosses**. Python needs NumPy, SciPy, Pillow and Numba.

```
blender -b --factory-startup --python-exit-code 1 -P source/landmarks.py  # the solid shapes of the landmarks
python source/land.py && python source/finale.py && python source/parts.py && python source/atlas.py
python source/paint.py
blender -b --factory-startup --python-exit-code 1 -P source/build.py      # the plain shapes, work/base.blend
blender -b work/base.blend --python-exit-code 1 -P source/look.py         # the finished look, map-dam.blend
blender -b map-dam.blend --python-exit-code 1 -P source/look_photo.py && python source/atlas.py look
blender -b map-dam.blend --python-exit-code 1 -P ../../Game/Tools/export_art.py -- map work
python source/verify.py
python ../map-coast/source/steep.py work/collision.npz      # is all the ground drivable?
python source/roll.py 16.7 5
python source/ways.py roads        # and places, loot, safe
```

After a change of the layout, bring the game's tables up to date as well:

```
blender -b --factory-startup -P ../../sim/read-map.py -- map-dam.blend markers.json && node ../../sim/import-map.mjs markers.json Dam
python ../map-coast/source/grid.py Dam work/collision.npz work/map.json      # where surfers can walk, data/ground-dam.bin.gz
```

`source/design.py` holds the plan: where everything stands. `land.py` shapes the ground, `parts.py` the houses, bridges, ferries and kickers. `atlas.py` draws the plan straight from the map.
