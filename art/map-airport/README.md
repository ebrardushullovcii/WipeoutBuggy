# Lost Luggage International, in plain shapes

**A first version to drive on, not a finished map.** Only the ground, the ways, the jumps and the baggage belts are here, all in plain colors. Nothing is modeled or painted yet. The idea comes from [the plan for the next maps](../../docs/next-maps/airport.md), which the owner hasn't decided on.

**Surfers come out of the baggage claim on moving belts. Drive over a red button, and a belt runs backward.**

Open **map-airport.blend** in Blender 5.3.1.

![The map from above with halls, roads, belts, buttons, tower squares and loot](renders/plan.jpg)

[From the side](renders/overview.jpg) · [A belt from above](renders/belt-from-above.jpg) · [Start](renders/1-start.jpg) · [Riding a belt](renders/2-riding-a-belt.jpg) · [Hall and button](renders/3-hall-and-button.jpg) · [Terminal roofs](renders/4-terminal-roofs.jpg) · [Runway](renders/5-runway.jpg) · [Parked plane](renders/6-parked-plane.jpg) · [Boarding stairs](renders/7-boarding-stairs.jpg) · [Suitcases](renders/8-suitcases.jpg) · [Engine test](renders/9-engine-test.jpg) · [Flight 9](renders/10-flight-9.jpg)

One unit is one metre, +Y north, up is +Z. The ground covers X -340…340 and Y -290…290, the playground is an oval of 610 × 510 m. Orange shapes throw you up. Turquoise squares are for towers that can merge, white ones for single towers.

## What works, what's weak

| | |
| --- | --- |
| **Works** | You can drive over everything. The ground never stopped the test car, only posts and walls did. Terminal, planes and suitcases are ramps from all sides |
| **Works** | Every surfer rides a belt, because all of them start on one. Even though most leave the road later |
| **Changed: the button** | In the plan, surfers keep walking against the belt and lose only 3 m. **Now they sit down,** and it carries them back 31 m. Agents chose this, and it's a line in the F1 menu, see below |
| **Weak: belts near the tank** | Most surfers have left the road by then. A press there catches 29% instead of 82% |
| **Weak: belts help the enemy** | Nobody has to press a button. If you never do, everybody arrives 14 to 20 seconds sooner |
| **Unknown until someone drives it** | How it feels when the ground moves under the car, and whether the jumps on the belts are fun |

## Places

| Place | X, Y | What you do there |
| --- | --- | --- |
| **Terminal** | -54, 168 · 0, 174 · 54, 168 | Three long roofs, 6.8 m high, that reach the ground on all sides. Jump across all three |
| **Runway** | along Y -132 | 524 × 44 m, straight and wide, with six humps 4 m high. The fastest place on the map |
| **Four parked planes** | 104, -16 · -206, 8 · -96, -206 · 12, -208 | Sunk in up to the windows, 4.6 m high. Drive up a wing or over the back |
| **Boarding stairs** | 228, -10 | The big ramp, 10 m high. A new car flies 32 m at 60 km/h and 42 m with boost |
| **Five giant suitcases** | -200, 176 · -160, 188 · -120, 200 · 126, 200 · 166, 188 | Lying flat, 4.6 to 5.8 m high, for hopping |
| **Engine test** | -250, -132 | Park in front of the engine. It shoots you 410 m across the map, 61 m high, to 139, -3. Behind that, 154 m of level ground let you brake |
| **15 kickers** | all over | Ramps for every direction |
| **Control tower, departure board** | 88, 92 · -6, 92 | Landmarks. You drive through under the board |

**Left out on purpose:** the glass front, the duty-free shop and the security gate. They'd be upright walls between the roofs, and walls beside a hill catch the car.

## Entrances and roads

| Road | Spawn X, Y | Length | At 4 m/s | Steepest over 4 m |
| --- | --- | ---: | ---: | ---: |
| 1 · Hall A | -236, 128 | 292.5 m | 73 s | 37% |
| 2 · Hall B | 238, 104 | 270.8 m | 68 s | 36% |
| 3 · Hall C | -206, -186 | 290.1 m | 73 s | 32% |
| 4 · Hall D | 150, -222 | 291.6 m | 73 s | 33% |

The steepest part is always the jump on the belt. Without it the roads reach 10 to 19%. There are 35 tower squares in the same 10 groups and with the same numbers as on the other maps, and 12 places for loot. By the game's own rules, a tower can stand on 52% of the playground. In an oval of that size it's 46% on the corn and 30 to 37% on the first three maps.

## The belts

Six belts, 14 m wide, lie flat in the ground on the four roads and run toward the tank at 5 m/s. Four start in the halls, two lie closer to the tank. Each has a jump of 3.4 m, and its red button lies in the grass, 15 m from its middle.

**Do surfers ride them?** 400 from each hall, walking by the game's own rule, where three of four leave the road early:

| | With belts | Without |
| --- | ---: | ---: |
| Who rides at least a bit | 100% | |
| How far | 59 to 81 m | |
| On foot until the tank | 57 to 67 s | 76 to 81 s |

**What does one press do?** 64 surfers come out within 16 seconds, and you press at the best moment. The belt runs backward for 10 seconds:

| What surfers do meanwhile | Belt at a hall: caught | Carried back | Everybody arrives later by | Belt near the tank: caught | Later by |
| --- | ---: | ---: | ---: | ---: | ---: |
| Walk on against it, as first planned | 82% | 3 m | 9.2 s | 29% | 3.3 s |
| **Sit down, the default** | **82%** | **31 m** | **12.7 s** | 29% | 4.4 s |
| Sit down, belt 9 m/s | 82% | 43 m | 14.2 s | 29% | 4.6 s |

"Later" is the average of all 64, compared with not pressing. Sitting down also looks right: they're on a baggage belt. On the best tower square, the whole crowd then spends twice as long in reach.

**What do they do to the car?** The test car on ground that moves:

| | With the belt | Belt standing still | Against it |
| --- | ---: | ---: | ---: |
| Jump off its hump at 60 km/h | 25 m | 14 m | 0 m |
| Jump off its hump at 95 km/h | 51 m | 38 m | 27 m |

Straight across a belt at 60 km/h, it carries you 3.4 m to the side. Random drives get stopped as often with belts as without, at 5.9 and 5.9% for 60 km/h.

## Flight 9

It waits outside the playground until wave 11, lands along the runway from east to west and stops at **-46, -132**. That's 30 m farther west than planned. `Flight9Path` holds its way, `Flight9Stop` its place and the 60 m in which surfers queue. After it stopped, it's a ramp 7 m high from every side.

**People walk differently once it's there.** `data/ground-airport-flight9.bin.gz` is a second walking grid for after the landing. Everything below was also checked with the plane in place.

The runway has no tower squares, and the game shouldn't let anyone build there.

## What was checked

The coast's test car starts from 4,000 random open spots in random directions, on the same solid shapes as in the game's export. Shares of drives that got stopped:

| Speed | Airport | Corn | Dam | Redwater | Airport, in the air | Airport, a jump every |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 60 km/h | **5.5%** | 5.7% | 8.9% | 11% | 26% | 78 m |
| 76 km/h | **6.0%** | 6.1% | 8.7% | 11% | 40% | 68 m |
| 95 km/h | **6.0%** | 6.4% | 8.4% | 12% | 55% | 68 m |

| Question | Result |
| --- | --- |
| Too steep anywhere? | No. The steepest ground has 36.1 degrees, the limit is 40. No sharp feet |
| Does a car get stuck? | No. 2,400 starts from rest: the ground held the car 0 times, 19 drove into a post or wall and got away again. It also gets out of all 171 hollows |
| Roads, runway, garage, race | A new car gets through all of them, the roads and the runway in both directions |
| Do the buttons work? | Yes. You hit them in 132 of 138 tries, from all sides, at 60 and 95 km/h |
| Do all cars fit? | A box of 3.9 × 6 × 4.1 m, bigger than any car, fits through every hall, the garage, under the board and along all roads |
| Does a belly touch the ground? | On open ground the buggy and the monster truck never. The ice cream truck in 0.7% of places. Its measures under the body are estimates |
| Do enemies arrive? | Yes, from all 4 halls and from 715 places all round the edge. The longest detour is 1.15 times the straight line |
| Holes? | None. Every square metre of the exported ground is there once, and nothing solid floats |
| The game's own export | 141 markers, 20 of them new, 43 meshes, 32 solid shapes in place, and Flight 9's solid shape fits its walking grid |
| Simulated rounds | 540 rounds, all play to an end. With belts that never turn around, 70% are won on medium, and a round takes 19 minutes. With the same map without belts it's 78% and 24 minutes. The simulator sends surfers along the roads the whole way, so in the game belts matter less, and it can't press buttons |

**These are checks with simple cars on simple shapes.** Not tried in Unreal at all: the import, the moving belts under the real car, the jumps with the real springs, and the landing.

**To find out in a real drive:** whether the car should feel the belt this much, whether you find the buttons while fighting, whether 5 m/s looks fast enough, and whether the humps on the runway throw you too far at full speed.

## What the game needs

Nothing outside this folder was changed. For a first drive, with belts standing still:

1. Add the rows from [data](data) to the tables with the same names (the game's own `map_zones.csv` has these places already, with a unique `Name` for each), and a `Race` row for the map in `unlocks.csv`. Nobody can pick the map without it.
2. Add `Airport=[(1,-50.)]` to `STAGES` and `Airport='map-airport/map-airport.blend'` to `MAPS` in `../map-coast/source/grid.py`, and run it. It writes the same grid as `data/ground-airport.bin.gz`, and the note that the ground was checked.
3. Copy `data/ground-airport-flight9.bin.gz` into the game's `data` folder, next to the other ground files and under the same name. Without it people walk through Flight 9 after the landing.
4. Import the map like the others. [launch.json](launch.json) has the engine's launch and no water.

For the belts and Flight 9. The code for this is written separately, together with the tricks of the other new maps, and reads the places from this folder:

- **`data/map_zones.csv` says where they are.** `Belt` lies on a road from `FromM` to `ToM`, in metres from the spawn, and runs toward `ToM`. `BeltButton` belongs to the belt with the same name, and `Width` is how wide it is. `Runway` goes from where the plane touches down to its end, and `PlaneStop` is where it stops.
- **Ride:** whoever stands within half the width moves along with the belt. In the air they keep their speed. Cars take on the belt's speed in about a third of a second.
- **Press:** a car that touches the button, or passes less than 2.5 m above it, turns the belt around for 10 seconds. Then the button rests for 40.
- **Sit:** surfers on a belt that runs backward sit down, don't walk and get carried back until it turns around again. Bosses keep walking. At the end of the belt they stay seated, each at their own place in the last metres, or they'd get up and walk right back onto it. There's no sitting clip yet. `Slide` is a loop, but it shows them lying flat.
- **Nobody gets held:** surfers walk 4 m/s, a belt runs 5. Whoever has left the road and wants to a gate on the far side can walk against a belt near the tank forever, and then the wave never ends. That was 71 of 9,600 in the test. If they give up on a gate they could only reach against a belt and go straight to the tank, it's 0.
- **Landing:** move the plane along `Flight9Path`, then load the second walking grid. `Flight 9 Solid` is what stops and lifts the car then, with its own triangles as collision. It has the plane's exact shape without the tail, is never drawn, and waits next to the visible `Flight 9 • float`. Both have their origin in the plane's middle on the runway's height, and their nose along +X, so +X points west. Hide the visible one at X 430 once the plane is on its way.
- **Look only:** hall roofs, curtains, the button's plate and sign, the departure board and the planes' tails. They have "float" in their names, and cars go through them.
- **Extra markers:** `RaceArrival`, `BeltPath_01` to `_06`, `BeltButton_01` to `_06`, `Flight9Path`, `Flight9Stop`, `BaggageHall_01` to `_04`, `DepartureBoard`. `RaceGate` still says `race-redwater`, because this map's race doesn't exist yet.

**F1 menu, page "Airport":** how fast the belts run (5 m/s), how long they run backward (10 s), how long a button rests (40 s), turn all belts around now, belts move the car (on), how strongly (100%), "Surfers sit down when it runs backward" (on, off means they walk on against it), land Flight 9 now, take it away again, how long surfers queue (20 s), from how far (60 m), and how many suitcases it drops.

## Rebuild

From this folder, with **map-coast** and **hero-buggy** next to it. Python needs NumPy, SciPy, Numba and Matplotlib.

```
python source/land.py && python source/shapes.py                             # also data/map_zones.csv
blender -b --factory-startup --python-exit-code 1 -P source/build.py          # map-airport.blend and launch.json
blender -b map-airport.blend --python-exit-code 1 -P ../../Game/Tools/export_art.py -- map work && python source/verify.py
python ../map-coast/source/steep.py work/collision.npz && python ../map-coast/source/steep.py work/collision-9.npz
python source/roll.py && python source/ways.py && python source/fit.py && python source/ground.py
python source/belts.py
OUT=renders blender -b map-airport.blend --python-exit-code 1 -P source/photo.py && python source/atlas.py renders/plan.jpg renders/plan.jpg
```

`source/design.py` holds the plan: where everything stands. `land.py` shapes the ground, `shapes.py` makes everything solid. `belts.py` tests the trick. The rows in **data** come from `sim/read-map.py` and `sim/import-map.mjs`, run on a copy of the repo.
