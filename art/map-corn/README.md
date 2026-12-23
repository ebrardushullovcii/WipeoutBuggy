# Crop Circle County, in plain shapes

**A first version to drive on, not a finished map.** Only the ground, the ways, the jumps and the corn are here, all in plain grays. Nothing is modeled or painted yet. The idea comes from [the plan for the next maps](../../docs/next-maps/corn.md), which the owner hasn't decided on.

**Corn stands nearly everywhere, and wherever you drive you flatten a lane. Surfers follow the lanes, so you draw the roads.**

Open **map-corn.blend** in Blender 5.3.1.

![The map from above with entrances, roads, barns, tower squares and loot](renders/plan.jpg)

[From the side](renders/overview.jpg) · [A lane that surfers follow](renders/lane-from-above.jpg) · [Start](renders/1-start.jpg) · [Barn roof](renders/4-barn-roof.jpg) · [Greenhouses](renders/5-greenhouses.jpg) · [Ditch](renders/6-ditch.jpg) · [Big ramp](renders/7-big-ramp.jpg) · [Stranded bow](renders/8-stranded-bow.jpg) · [Silo](renders/9-silo.jpg)

One unit is one metre, +Y north, up is +Z. The ground covers X -340…340 and Y -290…290, the playground is an oval of 600 × 510 m. Orange shapes throw you up, turquoise squares are for towers.

## What works, what's weak

| | |
| --- | --- |
| **Works** | You can drive over everything. The ground never stopped the test car, only posts and walls did. Every roof is a ramp from all sides, and surfers reach the tank from everywhere |
| **Weak: seeing things in the corn** | At 2.6 m the corn hides surfers and lanes from the driver. **Agents suggest 1.5 m,** see below |
| **Weak: straight lanes** | Surfers come from all sides, so a lane straight to the tank catches almost nobody. A lane across their way works |
| **Unknown until someone drives it** | How it feels, and whether 21,000 patches of corn run smoothly |

## Places

| Place | X, Y | What you do there |
| --- | --- | --- |
| **Three sunken barns** | -146, 8 · 62, -76 · -46, -164 | Roofs 6.6 to 7.2 m high that reach the ground on all four sides. Drive up anywhere |
| **Four greenhouses** | 22, 138 | Four round roofs in a row, 4.7 m high. Hop from one to the next |
| **Big ramp** | 4, 214 | 10.5 m high. A new car flies 36 m at 60 km/h and 44 m with boost |
| **Dry ditch** | from west to east | A half-pipe 4.2 m deep. Drive along it or jump across |
| **Popcorn silo** | -196, -92 | Drive under it from any side. It shoots you 379 m across the map, 53 m high, into the crop circle at 166, 20 |
| **15 kickers** | all over | Ramps for every direction, 2.3 m high |
| **Three crop circles** | -134, 200 · 166, 20 · -206, -178 | Flat from the start, so everyone sees what the corn does |
| **Scarecrow, stranded bow** | 112, -168 · -326, 64 | Landmarks you see from everywhere |

## Entrances and roads

| Road | Spawn X, Y | Length | At 4 m/s | Steepest over 4 m |
| --- | --- | ---: | ---: | ---: |
| 1 · Stranded Bow | -262, 40 | 314.7 m | 79 s | 20.9% |
| 2 · Bus Stop | 212, -150 | 289.0 m | 72 s | 12.2% |
| 3 · County Fair | -96, 236 | 276.0 m | 69 s | 17.5% |
| 4 · Barn Dance | 196, 176 | 263.9 m | 66 s | 19.4% |

The roads start under corn, too. There are 35 tower squares in the same 10 groups and with the same numbers as on the other maps, and 12 places for loot. About 37% of the playground has room for an 8 m tower square that's level enough. On the coast it's 42%, at the dam 24% and on Redwater 14%.

**The Harvest** has two lanes, 24 m wide: one north of the tank from west to east, one back along the south. Nothing solid stands within 16 m of their middle, and they tilt 12 degrees at most.

## The corn

It covers 78% of the playground, in 20,929 patches of 3 × 3 m. None stands within 60 m of the tank, on roofs, ramps, tower squares or in the ditch.

**How much a player flattens** in 12 simulated rounds, if it stays flat for two waves: 2% of all corn in wave 2 and 5% in wave 15. Within 150 m of the tank it's 2% and 13%. So the field stays a field.

**Do surfers follow?** 240 surfers from all sides, one tower with 36 m of range, on each of the 25 squares away from the tank:

| | Surfers who come past the tower |
| --- | ---: |
| No lane | 9% |
| A lane straight in from the edge, past the tower | 9% |
| **A quarter of a circle across their way, then in past the tower** | **25%** |
| The same, but they refuse a way that's more than 1.6 times as long as their own | 14% |

The rule for the 25%: whoever comes within 10 m of flat corn gets on it and stays, if it leads to the tank and is at most 2.5 times as long as the rest of their own way. If corn only slows surfers down, it has to cost four times as much to get the same, and then everyone walks 40% further.

**Flattening everything doesn't pay off.** Then nothing leads them anywhere, and it's 10%. The tracks of normal driving in wave 15 change nothing either, 9%. So the trick only works on purpose, and the game has to show it once: the first crop circle and an early hint could do that.

**How high should it be?** This is what you can see from the owner's camera, 8.4 m behind the car and 4.7 m up, 20 to 40 m away:

| Corn | A surfer's head | The tip of a board | A flat lane |
| ---: | ---: | ---: | ---: |
| 2.6 m, as planned and as built | 17% | 68% | 11% |
| 2.0 m | 27% | 79% | 15% |
| **1.5 m, suggested** | **69%** | **85%** | **20%** |
| 1.1 m | 78% | 89% | 28% |

| 2.6 m | 1.5 m |
| --- | --- |
| ![Surfers on a lane in corn of 2.6 m](renders/2-in-the-corn.jpg) | ![The same place with corn of 1.5 m](renders/3-lower-corn.jpg) |

Lanes stay hard to see at any height, so the minimap should show them. The height is one number, `CORN` in `source/design.py`, and should be a slider in the game.

## What was checked

The coast's test car starts from 4,000 random open spots in random directions, on the same solid shapes as in the game's export. Shares of drives that got stopped:

| Speed | Corn | Dam | Redwater | Corn, in the air | Corn, a jump every |
| --- | ---: | ---: | ---: | ---: | ---: |
| 60 km/h | **5.7%** | 8.9% | 11% | 27% | 74 m |
| 76 km/h | **6.1%** | 8.7% | 11% | 42% | 63 m |
| 95 km/h | **6.4%** | 8.4% | 12% | 58% | 64 m |

| Question | Result |
| --- | --- |
| Too steep anywhere? | No. The steepest ground has 36.2 degrees, the limit is 40. No sharp feet |
| Does a car get stuck? | No. 2,400 starts from rest: the ground held the car 0 times, 21 drove into a post or wall. It also gets out of all 183 hollows |
| Roads, ditch, garage, race, silo, roofs | A new car gets through or over all of them, at 60 and 75 km/h |
| Do all cars fit? | A box of 3.9 × 6 × 4.1 m, bigger than any car, fits through every gate, the garage, the silo and along all roads |
| Does a belly touch the ground? | On open ground the buggy and the monster truck never. The ice cream truck in 0.5% of places, less than on the other maps. Its measures under the body are estimates |
| Do enemies arrive? | Yes, from all 4 entrances and from 718 places all round the edge. The longest detour is 1.17 times the straight line |
| Holes? | None. Every square metre of the exported ground is there once, and nothing solid floats |
| The game's own export | 127 markers, 32 meshes, 0 differences |
| 270 simulated rounds | They all play to an end. On medium, 83% are won with the car or mixed and 47% with towers. With the same waves that's between Redwater (97%, 53%) and the dam (33 to 57%, 40%). The simulator still sends surfers along the roads and knows nothing about corn |

**These are checks with simple cars on simple shapes.** Not tried in Unreal at all: the import, how the corn looks, moves and performs, the jumps with the real springs, and the Harvest.

## What the game needs

Nothing outside this folder was changed. For a first drive, without corn:

1. Add the rows from [data](data) to the tables with the same names, and a `Race` row for the map in `unlocks.csv`. Nobody can pick the map without it.
2. Add `Corn=[(1,-50.)]` to `STAGES` and `Corn='map-corn/map-corn.blend'` to `MAPS` in `../map-coast/source/grid.py`, and run it. It writes the same grid as `data/ground-corn.bin.gz`, and the note that the ground was checked.
3. Import the map like the others. [launch.json](launch.json) has the silo's launch and no water.

For the corn:

- **`data/corn-cells.bin.gz` says where it stands:** the letters `WBCN`, six int32 (version 1, columns, rows, size of a cell in cm, X and Y of the corner in cm), then one byte per cell, row by row from the south-west. 1 is corn. The cells fit three to a side into the walking grid.
- **Draw it as instances,** not as objects. `Corn patch` and `Corn patch • flat` are in the export once each, in the far south-west corner. When a car's wheels are on the ground, swap all patches within 3 m of it to flat. Swap them back after two waves.
- **Corn isn't solid.** Cars, surfers and shots go through it.
- **Following:** work out the way to the tank over flat cells only, again whenever a cell changes but at most once a second. It's one search over 43,618 cells. A surfer within 10 m of a flat cell that leads to the tank walks along it.
- **Extra markers:** `RaceArrival`, `HarvestPath_01` and `_02` with their width, `CornCircle_01` to `_03` with their radius. `RaceGate` still says `race-redwater`, because this map's race doesn't exist yet.

**F1 menu, page "Corn":** how high it stands (2.6 m), how wide you flatten it (6 m), how long it stays flat (2 waves), whether surfers follow (on), from how far (10 m), how much longer a way they accept (2.5 times), show the ways they follow (off), flatten everything, let everything grow back, and show or hide all corn to compare the speed.

## Rebuild

From this folder, with **map-coast** and **hero-buggy** next to it. Python needs NumPy, SciPy, Numba and Matplotlib.

```
python source/land.py && python source/shapes.py
blender -b --factory-startup --python-exit-code 1 -P source/build.py          # map-corn.blend and launch.json
blender -b map-corn.blend --python-exit-code 1 -P ../../Game/Tools/export_art.py -- map work && python source/verify.py
python ../map-coast/source/steep.py work/collision.npz
python source/roll.py && python source/ways.py && python source/fit.py && python source/ground.py
python source/corn.py [drives.csv ...]
OUT=renders blender -b map-corn.blend --python-exit-code 1 -P source/photo.py && python source/atlas.py renders/plan.jpg renders/plan.jpg
```

`source/design.py` holds the plan: where everything stands. `land.py` shapes the ground and places the corn, `shapes.py` makes everything solid. `corn.py` tests the trick. The rows in **data** come from `sim/read-map.py` and `sim/import-map.mjs`, run on a copy of the repo.
