# Crop Circle County, in plain shapes

**This is the layout, in plain grays: the ground, the ways, the jumps and the corn. [How the finished map looks](look) is on top of it, in corn-look.blend.** The idea comes from [the plan for the next maps](../../docs/next-maps/corn.md), which the owner hasn't decided on.

**Corn stands nearly everywhere, and wherever you drive you flatten a lane. Surfers take your lanes, so you draw their roads.**

Open **map-corn.blend** in Blender 5.3.1.

![The map from above with entrances, roads, barns, tower squares and loot](renders/plan.jpg)

[From the side](renders/overview.jpg) · [A lane that surfers follow](renders/lane-from-above.jpg) · [Start](renders/1-start.jpg) · [Barn roof](renders/4-barn-roof.jpg) · [Greenhouses](renders/5-greenhouses.jpg) · [Ditch](renders/6-ditch.jpg) · [Big ramp](renders/7-big-ramp.jpg) · [Stranded bow](renders/8-stranded-bow.jpg) · [Silo](renders/9-silo.jpg)

One unit is one metre, +Y north, up is +Z. The ground covers X -340…340 and Y -290…290, the playground is an oval of 600 × 510 m. Orange shapes throw you up, turquoise squares are for towers.

## What works, what's weak

| | |
| --- | --- |
| **Works** | You can drive over everything. The ground never stopped the test car, only posts and walls did. Every roof is a ramp from all sides, and surfers reach the tank from everywhere |
| **Works in the simulator** | Enemies take a lane whenever it brings them to the tank more easily. Nobody gets stuck, and rounds stay about as hard |
| **Weak: seeing lanes** | At 1.5 m the driver sees most surfers, but only 20% of a flat lane 20 to 40 m away. The minimap has to show the lanes |
| **Weak: straight lanes** | A lane straight to the tank brings a few more surfers past a tower. A lane across their way brings nearly twice as many |
| **Watch: fewer sides** | Lanes bring enemies together, so they come in from fewer sides than without corn |
| **Unknown until someone drives it** | How it feels, and how fast the corn draws in Unreal |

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

### How high

**1.5 m by default, agents chose it. The F1 page "Corn" changes it live.** This is what you can see from the owner's camera, 8.4 m behind the car and 4.7 m up, 20 to 40 m away:

| Corn | A surfer's head | The tip of a board | A flat lane |
| ---: | ---: | ---: | ---: |
| 2.6 m, the first plan | 17% | 68% | 11% |
| 2.0 m | 27% | 79% | 15% |
| **1.5 m** | **69%** | **85%** | **20%** |
| 1.1 m | 78% | 89% | 28% |

| 1.5 m | 2.6 m |
| --- | --- |
| ![Surfers on a lane in corn of 1.5 m](renders/2-in-the-corn.jpg) | ![The same place with corn of 2.6 m](renders/3-first-plan-2.6m.jpg) |

### How enemies use the lanes

**A metre on a lane counts as one metre, a metre anywhere else as 3.5.** Everyone on foot takes the way that costs least, and gets on a lane when it saves at least 10%. That works from anywhere, not only where a lane crosses their path. Bosses, whoever hunts the car and carriers of crowds keep their own ways.

There's no search for each enemy. One field over 43,618 cells, renewed at most once a second, tells everyone where to go. It has no dead ends, and nobody walks more than 3.5 times their direct way.

**400 surfers without any fighting,** on the way to the tank. Past a tower means within its 36 m of range, on 13 of the squares away from the tank:

| | Past the tower | Their way, on average | The longest | Come in on the 4 busiest of 16 sides |
| --- | ---: | ---: | ---: | ---: |
| No lanes | 21% | 1.21x | 1.65x | 41% |
| A lane straight in, past the tower | 26% | 1.18x | 1.65x | 60% |
| **A quarter of a circle across their way, then in past the tower** | **39%** | 1.24x | 1.90x | 67% |
| The same, but only 75% follow lanes | 35% | 1.24x | 1.90x | 65% |
| The tracks of normal driving | 20% | 1.16x | 1.65x | 78% |

**Nobody got stuck and everybody arrived,** also with lanes made to confuse them: a dead end, a closed circle, a spiral three times round the tank, a zigzag, a ring without a way in, lanes into walls, and everything flat. **Flattening everything doesn't pay off:** they arrive after 66 s instead of 101 s.

**Is it fair? About as hard as without lanes.** Whole rounds, 30 per number, with the car, mixed and with towers:

| | Won on medium | Won on hard | Enemies on foot who reach the tank |
| --- | ---: | ---: | ---: |
| No lanes | 73% | 70% | 0.3% |
| Lanes from normal driving | 87% | 70% | 0.4% |
| Lanes drawn on purpose every second wave | 70% | 73% | 0.5% |

With so few rounds, differences of 15 points can be luck. So lanes don't break the balance, but the simulated player doesn't win more by drawing them either. In 72 more rounds, 75% followers and 100% followers came out alike. **In all 252 rounds nobody out of 581,000 got stuck.**

If they should come from more sides, let fewer follow. That's a line on the F1 page.

These numbers use the simulator of the crowd that leaves the roads, [sim-roam.patch](../../docs/enemies-off-road). The real game's crowd is its own version of that.

### How much corn is drawn

Counted through the owner's camera at 3,000 moments of simulated rounds, without leaving out what hills hide:

| | Usually | At most |
| --- | ---: | ---: |
| Patches in view | 5,350 | 16,036 |
| Triangles, every plant drawn | 1.9 million | 5.8 million |
| **Triangles, simpler with distance** | **0.16 million** | **0.32 million** |
| Whole plants drawn | 1,926 | 2,358 |

| Simple far away | Every plant, with shadows |
| --- | --- |
| ![Corn that gets simpler with distance](renders/2-in-the-corn.jpg) | ![Every plant drawn](renders/2-every-plant.jpg) |

1. **Plants only near the camera.** The layout above used 18 plants and 360 triangles per patch. In the finished field each instance already covers 12 plants in 3 × 3 m, with 324 triangles up to 35 m, 72 up to 110 m and 12 beyond.
2. **One component per block of 24 x 24 m,** which shows the level for its distance, and one for its straw. `CornField.cpp` does it. One component per level for the whole field was tried and was 18% slower on the Mac: nothing out of view can be left out, and every patch is checked three times.
3. **No shadows from single plants.** The ground under the corn is painted darker instead. If the edge of the field looks too light, only the blocks cast one.
4. **Flatten with one number per instance** that the material uses to lay the plants down. Nothing gets added or removed. A car flattens about 11 patches a second.
5. **Wind only near the camera,** in the material. The game already does that for plants, up to 110 m.

**Keep the current corn and distances.** On 25 December 2026 we tested the finished field in Unreal 5.9 on an Apple M3 Mac at native 1920 × 1080. After a separate warm-up, each change ran between two unchanged passes in the same run. Median savings in ms, with straw left in place, are shown as **standing / driving**.

| Change | Game thread | Render thread | GPU |
| --- | ---: | ---: | ---: |
| Hide near plants | 0.54 / 0.46 | 0.72 / 1.92 | 0.80 / 1.86 |
| Hide middle plants | 0.21 / 0.23 | 0.28 / 0.44 | 0.27 / 0.44 |
| Hide far plants | 0.10 / 0.10 | 0.37 / 0.53 | 0.09 / 0.47 |
| Middle patches from 72 to 12 triangles | 0.04 / 0.18 | 0.34 / 0.30 | 0.40 / 0.38 |
| Whole plants to 15 m instead of 35 m | 0.25 / −0.03 | 0.60 / 0.40 | 0.66 / 0.40 |

Only removing the plants around the car saved over 1 ms, and only while driving. At 15 m a stripe appeared across the field. Even hiding the entire middle or far ring saved less than 1 ms, so we left the lighter model out of the game.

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
| The game's own export | 127 markers, 30 meshes, 0 differences. The newer export on the `next` branch reads the map and the corn, too |
| Lanes in C++ | [CornLanes.h](game/CornLanes.h) gives the same ways as an exact calculation, to 13 cm. It chooses differently from the simulated rounds in at most 9 of 42,942 places. One update takes 7 to 12 ms on a cloud computer |
| 270 simulated rounds | They all play to an end, without lanes. On medium, 83% are won with the car or mixed and 47% with towers. With the same waves that's between Redwater (97%, 53%) and the dam (33 to 57%, 40%). These rounds still send surfers along the roads and know nothing about corn |

**The layout checks used simple cars on simple shapes.** The Unreal timing test above covered the corn, leaving jumps with the real springs and the Harvest outside that test.

## What the game needs

Nothing outside this folder was changed. For a first drive, without corn standing:

1. Add the rows from [data](data) to the tables with the same names, and a `Race` row for the map in `unlocks.csv`. Nobody can pick the map without it.
2. Add `Corn=[(1,-50.)]` to `STAGES` and `Corn='map-corn/map-corn.blend'` to `MAPS` in `../map-coast/source/grid.py`, and run it. It writes the same grid as `data/ground-corn.bin.gz`, and the note that the ground was checked.
3. Copy [game/Corn.json](game/Corn.json) to `Game/Tools/maps` and run `Import-Art.ps1 -Map Corn`. That's the import on the `next` branch. The file has the silo's launch, no water, and **the entry under `plants` for the corn. Without it the import stops.** The light is still the coast's.

For the corn:

- **`data/corn-cells.bin.gz` says where it stands:** the letters `WBCN`, six int32 (version 1, columns, rows, size of a cell in cm, X and Y of the corner in cm), then one byte per cell, row by row from the south-west. 1 is corn. The cells fit three to a side into the walking grid.
- **Draw it as instances,** not as objects, as described above. The import only makes the meshes `Corn_LOD0` and `CornFlat_LOD0`. The map places none, because the corn has to stand up and lie down. While a car's wheels are on the ground, all patches within 3 m of it go flat, for that wave and the next.
- **Corn isn't solid.** Cars, surfers and shots go through it.
- **Following:** [game/CornLanes.h](game/CornLanes.h) has the whole rule, in plain C++ without Unreal. `Start` it with the walking grid, call `Drive` with the car's way and `Update` once a second on another thread. Then ask `Wants` and `Down` in the crowd's `Heading`, before it follows its own plan. Whoever takes a lane drops their gate.
- **Extra markers:** `RaceArrival`, `HarvestPath_01` and `_02` with their width, `CornCircle_01` to `_03` with their radius. `RaceGate` still says `race-redwater`, because this map's race doesn't exist yet.

**F1 page "Corn":** [game/CornPage.cpp](game/CornPage.cpp) and [CornSettings.h](game/CornSettings.h) can move into the game's source as they are. The page appears only on a map with corn, and the corn has to read its numbers:

| Line | Starts at |
| --- | ---: |
| **Corn height** | **1.5 m** |
| Lane width | 6 m |
| Lanes stay flat for | 2 waves |
| Enemies follow lanes | on |
| How many follow them | 100% |
| Longest detour for a lane | 3.5x |
| Show their ways | off |
| Flatten all corn, stand all corn up | |
| Show corn | on |
| Whole plants up to, simple plants up to | 35 m, 110 m |

They were compiled against the real `TuneMenu.h` with stand-ins for Unreal's own types, not in Unreal.

## Rebuild

From this folder, with **map-coast** and **hero-buggy** next to it. Python needs NumPy, SciPy, Numba and Matplotlib.

```
python source/land.py && python source/shapes.py
blender -b --factory-startup --python-exit-code 1 -P source/build.py          # map-corn.blend, plants/corn.blend, launch.json and game/Corn.json
blender -b map-corn.blend --python-exit-code 1 -P ../../Game/Tools/export_art.py -- map work && python source/verify.py
python ../map-coast/source/steep.py work/collision.npz
python source/roll.py && python source/ways.py && python source/fit.py && python source/ground.py
python source/corn.py [drives.csv ...] && python source/cost.py drives.csv ...
g++ -std=c++17 -O2 -o work/test-lanes game/test-lanes.cpp && node game/test-lanes.mjs
OUT=renders blender -b map-corn.blend --python-exit-code 1 -P source/photo.py && python source/atlas.py renders/plan.jpg renders/plan.jpg
```

`source/design.py` holds the plan: where everything stands. `land.py` shapes the ground and places the corn, `shapes.py` makes everything solid. `corn.py` measures how much gets flat and what you see over the corn, and tested the first, simpler idea of following. `cost.py` counts what's drawn. The rows in **data** come from `sim/read-map.py` and `sim/import-map.mjs`, run on a copy of the repo.

**The simulated enemies** run in a copy of the repo with `docs/enemies-off-road/sim-roam.patch`, then `sim/lanes.patch`. Import the rows from **data**, put `lanes.mjs` and `ground-corn.bin.gz` into the copy's `sim`, and the other files from here into its top folder:

```
node walkers.mjs none | hook | spoke | normal | mean        # nobody fights, does everybody arrive?
bash fair.sh 5                                               # whole rounds with and without lanes
```

**What belongs to this map:** its event models and animals in [pieces](pieces/README.md), the tank hats in [hats](hats/README.md), the van's farm clothes in [boss](boss/README.md), the six surfers in [crowd-corn](../surfers/crowd-corn/README.md) and four more enemies in [more-enemies-corn](../more-enemies-corn/README.md).
