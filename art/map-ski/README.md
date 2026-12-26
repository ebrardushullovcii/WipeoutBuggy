# Off-Piste, the ski valley

![Up the valley, with the finished look](renders/look-up-the-valley.jpg)

**The finished look is in [look](look/README.md)** and lies on top of the plain layout, which this page describes. The game imports **ski-look.blend**. The avalanches, cracks and pennants are in [events](events/README.md), whoever sits in the chairlifts and the ski school in [people](people/README.md), the [animals](animals/README.md) and three [tank hats](hats/README.md) in folders of their own. **map-ski.blend** is the layout in plain grays, for changing ways, jumps and slopes. The idea comes from [the plan for the next maps](../../docs/next-maps/ski.md), which agents suggested and the owner hasn't decided on in detail.

**A round valley full of snow. Surfers come down from every side, and your big landings bury them under avalanches.**

Open **map-ski.blend** in Blender 5.3.1.

![The map from above with entrances, roads, slopes, tower squares and loot](renders/plan.jpg)

[From the side](renders/overview.jpg) · [An avalanche](renders/avalanche.jpg) · [Start](renders/1-start.jpg) · [Above the west slope](renders/2-above-the-west-slope.jpg) · [Over the lip](renders/3-over-the-lip.jpg) · [Ski jump](renders/4-ski-jump.jpg) · [Igloos](renders/5-igloos.jpg) · [Rink](renders/6-rink.jpg) · [Up the valley](renders/7-up-the-valley.jpg) · [Red run](renders/8-red-run.jpg) · [Under the lift](renders/9-under-the-lift.jpg)

One unit is one metre, +Y north, up is +Z. The ground covers X -340…340 and Y -290…290, the playground is an oval of 600 × 510 m. It lies 4 to 50 m high, and the tank stands on a hill of 12 m. Orange shapes throw you up, turquoise squares are for towers.

## What works, what's weak

| | |
| --- | --- |
| **Works: a valley without walls** | Open ground stays under 35 degrees, apart from six single square metres. The limit is 40. All five cars climb from the tank straight up to the rim, in 12 to 15 seconds from a standstill. The ground never held a car |
| **Works: enemies from all sides** | They reach the tank from all four entrances and from 719 places all round the edge |
| **Works: towers** | By the game's own rules there's room for one on 43% of the ground, more than on any finished map |
| **Works early, weak late: avalanches** | One can bury most of an early wave, but only about every eighth surfer of a late one, see below |
| **Weak: few small jumps** | At 60 km/h you take off every 83 m, a bit less often than in the corn (74 m) or on Redwater (65 m) |
| **Weak: chairs on the lift** | They hang high. Aimed perfectly, a car reaches one from 13% of the places at 75 km/h, and from 24% at 95 km/h |
| **Unknown until someone drives it** | How the jumps feel with the real springs, how snow and ice should grip, and whether you can still read hills when everything is white |

## Places

| Place | X, Y | What you do there |
| --- | --- | --- |
| **Six slopes** | 104 to 246 m from the tank | Jump off the orange lip at the top and land on the loaded snow below it |
| **Ski jump** | 157, 246 | The biggest one. Drive up behind it, then down and off. The gate to the race stands on top |
| **Hotel Igloo** | around 178, -30 | Ten round domes. Each is a kicker from every side |
| **Rink** | -92, -22 | Flat ice, 70 × 50 m |
| **Snow cannon** | -186, -14 | Drive under it from any side. It shoots you 266 m over the tank, 63 m high, onto the Red run at 75, 36. From there you roll out up the road. It used to land you at 222, -99, but in the game that threw every car out of the valley |
| **Two chairlifts** | -119, 215 and 15, -238 | From the rim down to about 74 m from the tank. Jumps stand under both |
| **17 kickers, two fields of moguls** | all over | For every direction |
| **Snowman** | -60, 262 | 40 m high, outside the bank, so nobody runs into it. Around his upper half the ground is level for 5 m, so cars don't get wedged between him and the slope |

## Entrances and roads

| Road | Spawn X, Y | Length | At 4 m/s | Steepest over 4 m |
| --- | --- | ---: | ---: | ---: |
| 1 · Blue run | -216, 150 | 272.0 m | 68 s | 30.3% |
| 2 · Red run | 214, 148 | 279.6 m | 70 s | 35.9% |
| 3 · Black run | -190, -168 | 295.4 m | 74 s | 27.1% |
| 4 · The run nobody has named | 200, -160 | 298.3 m | 75 s | 26.5% |

There are 35 tower squares in 10 groups and 11 singles, 12 places for loot and 30 places to put a car back.

**Room for free towers,** by the rules in `BuildRules.cpp` (at most 2.5 m uneven, 12 m from roads, 26 m from the tank), measured the same way on each map:

| Ski valley | Dam | Redwater | Coast |
| ---: | ---: | ---: | ---: |
| **43%** | 38% | 30% | 24% |

## The trick: avalanches

A slope slides when a car lands on its loaded snow after enough time in the air. The snow rolls down to the fence, 104 to 112 m from the tank. Every car gets 1.6 to 2.5 seconds of air off every lip and lands on loaded snow, with and without boost.

**How long in the air?** The plan says 1.0 second. **Agents suggest 1.3.** That still counts every jump off a lip, but halves the avalanches somebody starts by accident:

| Accidents per minute of random driving | 60 km/h | 75 km/h | 95 km/h |
| --- | ---: | ---: | ---: |
| 1.0 s | 0.2 | 0.4 | 0.8 |
| **1.3 s, suggested** | **0.1** | **0.2** | **0.4** |

**How many surfers does one hit?** Simulated with the waves and the walking rules of the game, at the best moment of each wave:

| Wave | Under one avalanche |
| ---: | ---: |
| 1 | 49 of 56 |
| 2 | 57 of 90 |
| 4 | 34 of 84 |
| 6 | 26 of 72 |
| 8 | 21 of 84 |
| 12 | 32 of 225 |
| 14 | 43 of 336 |

That's the best case. On average 6 to 18 surfers are on the fullest slope. Early waves follow the roads, later ones come from everywhere, so it gets weaker.

**That's why the roads cross the slopes.** The plan keeps them clear. Then one avalanche caught 10 to 25 surfers at best, and about half of them never crossed a slope at all. Now each road runs through the lower half of one slope, and 69 to 97% cross one at some time.

**Sledding makes the map harder.** The plan lets surfers sled at 7 m/s instead of 4. In simulated rounds on medium that takes wins from 83% down to between 37 and 77%, depending on how you play, and an avalanche hits about 30% fewer. **Agents suggest 6 m/s or less,** or sledding only on the slopes.

## What was checked

The coast's test car starts from 4,000 random open spots in random directions, on the same solid shapes as in the game's export. Shares of drives that got stopped, always by a post or a wall:

| Speed | Ski valley | Corn | Dam | Redwater | Ski valley, in the air | A jump every |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 60 km/h | **7.0%** | 5.7% | 8.9% | 11% | 19% | 83 m |
| 76 km/h | **7.5%** | 6.1% | 8.7% | 11% | 33% | 63 m |
| 95 km/h | **7.7%** | 6.4% | 8.4% | 12% | 49% | 59 m |

| Question | Result |
| --- | --- |
| Too steep anywhere? | No, the coast's check passes. Two single square metres near 158, -129 have 42 degrees, which is too small to stop a car. No sharp feet |
| Does every car get back up? | Yes. All five, with their own speed and acceleration: up all four roads from a standstill, and straight up in 71 of 72 directions. The last one ends at a lift mast |
| Does a car get stuck? | No. 2,400 starts from rest: the ground held the car 0 times, 31 drove into a post or wall and got away in another direction. The weakest car gets out of each of the 77 hollows |
| Roads, garage, race gate, snow cannon, way of the head | A new car gets through at 60 and 75 km/h. **At 95 km/h it flies out of the snowman's groove** in the tight bend south-east of the tank |
| Do all cars fit? | A box of 3.9 × 6 × 4.1 m, bigger than any car, fits everywhere |
| Does a belly touch the ground? | The buggy and the monster truck never. The ice cream truck in 0.1% of places, and 2% on kickers and igloos |
| Do enemies arrive? | Yes, from all 4 entrances and from 719 of 719 places round the edge. The longest detour is 1.15 times the straight line |
| Holes? | None in the ground, and nothing solid floats. Behind the edge the land goes on without a gap |
| The game's own export | 133 markers, 36 meshes, 0 differences |
| 90 simulated rounds on each difficulty | They all play to an end, see below |

Rounds won, 30 for each number:

| | With the car | Mixed | With towers |
| --- | ---: | ---: | ---: |
| **Ski valley, easy** | 97% | 100% | 100% |
| **Ski valley, medium** | 83% | 83% | 83% |
| **Ski valley, hard** | 83% | 60% | 67% |
| Coast, medium | 93% | 77% | 77% |
| Redwater, medium | 83% | 93% | 73% |
| Dam, medium | 67% | 80% | 47% |

The simulator sends surfers along the roads and knows nothing about avalanches, lifts or ice. With 30 rounds, differences under about 15 points don't mean much.

**These are checks with simple cars on simple shapes.** Not tried in Unreal at all: the import, the jumps with the real springs, grip on snow and ice, how it looks, and how it runs.

## What the game needs

Nothing outside this folder was changed. For a first drive, without avalanches:

1. Add the rows from [data](data) to the tables with the same names: `maps`, `map_roads`, `map_road_points`, `map_sites` and `map_loot_spots`. Add a `Race` row for the map to `unlocks.csv`. Nobody can pick the map without it.
2. Add `Ski=[(1,-50.)]` to `STAGES` and `Ski='map-ski/map-ski.blend'` to `MAPS` in `../map-coast/source/grid.py`, and run it. It writes the same grid as `data/ground-ski.bin.gz`, and the note that the ground was checked.
3. Copy [game/Ski.json](game/Ski.json) to `Game/Tools/maps` and import with `Import-Art.ps1 -Map Ski`. It's the plain valley's file. The one with the look is `Game/Tools/maps/Ski.json`.

For the rest:

- **[data/map_zones.csv](data/map_zones.csv) has the places for the code:** crack, foot and width of the six slopes, the ice, where the snowman's head falls off and a circle it can roll on. The circle is 22 m clear of solid things and 11 m of tower squares. The real groove isn't round: the marker `HeadPath_01` has its exact line. [data/slopes.json](data/slopes.json) says which part of each slope is loaded.
- **Avalanches stop at the foot,** where the fence stands. All numbers above count on that.
- **Snow counts as grass and packed snow as dirt,** because the game knows no snow. **Ice doesn't exist as a surface at all,** so the rink drives like grass until somebody adds it.
- **Extra markers:** `RaceArrival`, `AvalanchePath_01` to `_06` and `HeadPath_01` with their width, `LiftPath_01` and `_02`, `Rink_01` with its size, and `Snowman`. `RaceGate` still says `race-redwater`, because this map's race doesn't exist yet.
- **The chairs move in the game,** down one side of the lift and back up the other (`SkiTrick.cpp`). They're loose props without collision, and here they hang where they start.

**F1 menu, page "Ski":** the lines from [the plan](../../docs/next-maps/ski.md#f1-page-ski), with 1.3 s in the air instead of 1.0 and sledding at 6 m/s or less instead of 7. Also: after how many waves a slope is full again (2), and show the six slopes and the way of the head (off).

## What's different from the plan

- The roads cross the lower half of four slopes, see above.
- The lifts end 74 m from the tank instead of crossing the whole valley. Otherwise their masts would stand in the busiest place.
- The snowman stands outside the bank, and his head rolls closer to the tank in the south-east than 150 m, to stay clear of towers.
- Fences stand only at the feet of the slopes, not all round the tank.
- The tank's hill is 12 m high instead of 8, and the igloos stand a little further east.

## Rebuild

From this folder, with **map-coast** and **hero-buggy** next to it. Python needs NumPy, SciPy, Numba and Matplotlib.

```
python source/land.py && python source/shapes.py
blender -b --factory-startup --python-exit-code 1 -P source/build.py          # map-ski.blend, launch.json and game/Ski.json
blender -b map-ski.blend --python-exit-code 1 -P ../../Game/Tools/export_art.py -- map work && python source/verify.py
python ../map-coast/source/steep.py work/collision.npz
python source/roll.py && python source/ways.py && python source/fit.py && python source/ground.py
python source/avalanche.py && python source/towers.py Coast Redwater Dam
OUT=renders blender -b map-ski.blend --python-exit-code 1 -P source/photo.py && python source/atlas.py renders/plan.jpg renders/plan.jpg
```

`source/design.py` holds the plan: where everything stands. `land.py` shapes the ground, `shapes.py` makes everything solid. `avalanche.py` tests the trick. `map_zones.csv` and `slopes.json` come from `land.py`, the other rows in **data** from `sim/read-map.py` and `sim/import-map.mjs`, run on a copy of the repo.

### Lines along the pistes

**F1 → Ski test drives** takes you to a red or blue line. [The view from the garage](renders/piste-lines.jpg) shows how the old snow texture cut holes through the paint on the left. On the right it still varies the colour, but the line stays visible. The ground, grip and tower squares are the same.
