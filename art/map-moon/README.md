# Moon Beach, in plain shapes

**A first version to drive on, not a finished map.** Only the ground, the ways, the jumps and the places are here, all in plain colours. Nothing is modeled or painted yet. The idea comes from [the plan for the next maps](../../docs/next-maps/moon.md), which the owner hasn't decided on.

**You drive on the face of the moon, and every jump is a flight.** Gravity is 0.4 of normal, but only in the air. On the ground the car drives exactly as on the other maps.

Open **map-moon.blend** in Blender 5.3.1.

![The map from above with entrances, roads, tower squares and loot](renders/plan.jpg)

[From the side](renders/overview.jpg) · [Start](renders/1-start.jpg) · [Left eye](renders/2-left-eye.jpg) · [In the eye](renders/3-in-the-eye.jpg) · [Grin and teeth](renders/4-grin-and-teeth.jpg) · [Ski jump](renders/5-ski-jump.jpg) · [In the air](renders/6-in-the-air.jpg) · [Eyebrow](renders/7-eyebrow.jpg) · [Burp hole](renders/8-burp-hole.jpg) · [Lever](renders/9-lever.jpg) · [Edge](renders/10-edge-of-the-moon.jpg)

One unit is one metre, +Y north, up is +Z. The ground covers X -340…340 and Y -290…290, the playground is an oval of 580 × 490 m. Orange shapes throw you up, turquoise squares are for towers. The white lumps stand for a cloud of dust at the edge. They aren't solid.

## What works, what's weak

| | |
| --- | --- |
| **Works** | Every crater can be crossed from every side, at every speed that was tried. The ground never stopped the test car, only posts and walls did |
| **Works: steering in the air** | With the game's own driving code, a player finds ten places in a row as fast as on the coast. Held to one side, the big jump lands 81 m further left or right. With normal gravity it's 29 m |
| **Weak: flips** | You hold the gas nearly all the time, and in the game that starts a flip after 1.5 s in the air. With flights this long, 22% of all landings go wrong. Starting after 4 s on this map brings that down to 7 to 10%, the same as on the other maps |
| **Weak: boost in the air** | Whoever never lets go of boost lands more than 60 degrees over 23% of the time. The car rights itself, but it looks clumsy |
| **Weak: the car's share of the fight** | You're in the air 42 to 62% of the time, and up there you can't ram anybody. In simulated rounds the car alone wins less often than at the dam, towers more often |
| **Unknown until someone drives it** | Whether 0.4 feels floaty or slow, whether the camera follows long flights well, and whether the other side at the edge is fun or confusing |

## Places

| Place | X, Y | What you do there |
| --- | --- | --- |
| **The eyes** | -108, 100 · 108, 100 | Two craters, 88 m wide and 13 m deep. Drive round and round, and fly out over the rim |
| **13 smaller craters** | all over | 24 to 54 m wide, 3 to 7 m deep. Every rim is a jump |
| **The grin** | a bow in the south, from cheek to cheek | A half-pipe 6.6 m deep. Drive along it, jump across, or hop over its three teeth |
| **The eyebrows** | ±112, 178 | Two bent ridges 7.4 m high, ramps from both sides |
| **Ski jump** | 104, -206 | 10.5 m high. The simple test car flies 74 m at 60 km/h, 108 m at 75 and 157 m at 95 |
| **Burp hole** | -196, -92 | Throws you 340 m across the map, 43 m high, into the right eye. It takes 10 seconds |
| **Lever** | 156, -24 | 35 m tall, with LOW, HIGH and WHY |
| **15 kickers** | all over | Ramps for every direction, 2.3 m high |
| **Ski jumper** | -14, -232 | He holds up his own score, where the ski jump ends |

## Entrances and roads

| Road | Spawn X, Y | Length | At 4 m/s | Steepest over 4 m |
| --- | --- | ---: | ---: | ---: |
| 1 · Left Cheek | -248, 84 | 275.1 m | 69 s | 16.2% |
| 2 · Right Cheek | 246, 78 | 276.6 m | 69 s | 13.4% |
| 3 · Chin | -92, -222 | 255.4 m | 64 s | 15.0% |
| 4 · Forehead | 28, 232 | 262.1 m | 66 s | 15.6% |

Surfers also arrive from everywhere else on the edge. There are 35 tower squares in the same 10 groups and with the same numbers as on the other maps, and 12 places for loot. On 24 December ten of them moved closer to the roads, because towers there reached none: the nose four, the chin bend pair, the brow pair and the hairline pair. The middle square is now 27 m from a road instead of 31, and 12 are within 25 m instead of 4. 36% of the playground has room for an 8 m tower square with at most 1.5 m from its lowest to its highest point. On the coast it's 42%, at the dam 24% and on Redwater 14%.

## How steep may a crater be?

One crater on flat ground, driven across with the game's own code at 60 to 95 km/h, 78 times for every wall, through the middle and nearer to the side. "Loses half" is the share of drives where one landing took more than half the speed.

| Wall | Loses half: 26 m wide | 48 m wide | 88 m wide |
| ---: | ---: | ---: | ---: |
| 20° | 0% | 0% | 0% |
| **27°, as built** | **0%** | **0%** | **0%** |
| 32° | 10% | 1% | 1% |
| 36° | 15% | 14% | 4% |
| 40° | 22% | 24% | 6% |
| 50° | 14% | 21% | 4% |

No wall stopped the car for good, not even at 50 degrees, and a parked car got out of every one. But from 32 degrees on you feel a hit, so the craters have 27. The bend from floor to wall is up to 10 m long.

## Flying

Driven with the game's `BuggySim.cpp`, compiled without Unreal: somebody holds the gas, steers and boosts at random, 1,600 times 30 seconds. "Today's car" has some upgrades.

| | In the air | Middle jump | Longest | Lands more than 60° over | Loses half its speed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Coast | 25% | 18 m | 111 m | 8.6% | 6.5% |
| Redwater | 41% | 20 m | 112 m | 12.4% | 6.5% |
| Dam | 36% | 20 m | 106 m | 9.4% | 5.6% |
| **Moon, new car** | **42%** | **28 m** | **134 m** | **6.5%** | **5.8%** |
| Moon, today's car | 56% | 41 m | 204 m | 9.7% | 4.6% |
| Moon, every upgrade | 62% | 50 m | 291 m | 8.9% | 4.7% |

**Nobody leaves the map.** 12,800 tries over the edge, with endless boost and every upgrade too, ended at most 0.3 m past the dust. Two ways to do it, and both work:

- **Over the other side:** you come back 6 m inside on the opposite edge, at the same speed and the same height above the ground.
- **Thrown back:** 18 m/s in, 7 m/s up, and 60% of the speed along the edge stays.

**The lever at WHY** must not simply take gravity away. That threw cars up to 193 m high. The game's own way to hold a car at one height, 7.8 m, keeps them under 43 m, with 11% bad landings and 0.2% if you let go of the gas.

**The burp hole** keeps you on the map however you steer. 2 of 20 tries landed nearly on the side.

## What was checked

The coast's test car, with moon gravity in the air, starts from 4,000 random open spots in random directions. Shares of drives that got stopped:

| Speed | Moon | Corn | Dam | Redwater | Moon, in the air | Moon, a jump every |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 60 km/h | **4.9%** | 5.7% | 8.9% | 11% | 36% | 103 m |
| 76 km/h | **5.1%** | 6.1% | 8.7% | 11% | 56% | 102 m |
| 95 km/h | **5.0%** | 6.4% | 8.4% | 12% | 75% | 122 m |

| Question | Result |
| --- | --- |
| Too steep anywhere? | No. Only 2 m² in all are steeper than 35 degrees, the limit is 40. No sharp feet |
| Does a car get stuck? | No. 2,400 starts from rest: the ground held the car 0 times. It also gets out of all 101 hollows |
| Craters, grin, eyebrows, ski jump, garage, race arrival | A car gets through or over all of them at 60 to 95 km/h. Along the whole grin with the game's own code |
| Loot | A new car reaches 12 of 12, the one in the air after the ski jump too |
| Do all cars fit? | A box of 3.9 × 6 × 4.1 m, bigger than any car, fits through every gate, the garage, the race arrival and along all roads |
| Does a belly touch the ground? | On open ground the buggy and the monster truck never, the ice cream truck in 0.1% of places. Its measures under the body are estimates |
| Do enemies arrive? | Yes, from all 4 entrances and from 720 places all round the edge. The longest detour is 1.15 times the straight line |
| Holes? | None. Every square metre of the exported ground is there once, and nothing solid floats |
| The game's own export | 127 markers, 29 meshes, 0 differences. All ground inside the playground counts as dirt |
| Simulated rounds, medium, 60 each | With the dam's waves the moon is won 40% with the car, 55% mixed and 67% with towers. The dam itself: 52%, 48% and 42%. The simulator still sends surfers along the roads, and knows nothing about the lever or craters. For it, cars on the moon are in the air 1.6 times as long as on the coast |

**These are checks on simple shapes.** The driving code is the game's, but the body of the car is a plain box and the posts are missing in those drives. Not tried in Unreal at all: the import, the camera on long flights, the edge and WHY.

## What the game needs

Nothing outside this folder was changed. For a first drive:

1. Add the rows from [data](data) to the tables with the same names, and a `Race` row for the map in `unlocks.csv`. Nobody can pick the map without it. The bosses in `maps.csv` come from the plan, and it borrows the dam's waves. `map_zones.csv` is a new table for the code of the new maps' tricks.
2. Add `Moon=[(1,-50.)]` to `STAGES` and `Moon='map-moon/map-moon.blend'` to `MAPS` in `../map-coast/source/grid.py`, and run it. It writes the same grid as `data/ground-moon.bin.gz`, and the note that the ground was checked.
3. Import the map like the others. It has no water and no plants.

For the flying:

- **Gravity 0.4 in the air, on this map only.** `ARoundGame` already calls `Buggy->SetAir(...)` every tick. Multiply its first number by the map's gravity there and where the round resets it. Other maps keep 1.
- **Flips after 4 s instead of 1.5 s** (`FlipMinAir`), on this map only.
- **The burp hole:** `AGeyser::LaunchFor` works out the flight with normal gravity and has to use the map's. [launch.json](launch.json) has the speed for 10 seconds at 0.4.
- **WHY:** hold cars with `bFly` at 7.8 m for 10 seconds, not with gravity 0.
- **A false alarm:** `WatchForTrouble` takes a car without wheels on the ground and slower than 5 m/s for 2.6 s for one on its roof. A car that hovers can look like that, so it should also ask whether it's upside down.
- **The edge** is the oval in `map_zones.csv`, 588 × 498 m.
- **Extra markers:** `RaceArrival`, `MoonAir` with gravity and flip time, `MoonCloud` with the oval and both speeds, `MoonLever`, `SkiJumper`, `SeaColumn`. `RaceGate` still says `race-redwater`, because this map's race doesn't exist yet.

**F1 menu, page "Moon":** gravity in the air (0.4), seconds until a flip starts (4), pull the lever to WHY now, how long WHY lasts (10 s), how high things float (7.8 m), what the edge does (other side, thrown back), how hard it throws in and up (18 and 7 m/s), and fire the burp hole.

## Rebuild

From this folder, with **map-coast** and **hero-buggy** next to it. Python needs NumPy, SciPy, Numba and Matplotlib, and the drives with the game's code need g++.

```
python source/land.py && python source/shapes.py
blender -b --factory-startup --python-exit-code 1 -P source/build.py          # map-moon.blend, launch.json and data/map_zones.csv
blender -b map-moon.blend --python-exit-code 1 -P ../../Game/Tools/export_art.py -- map work && python source/verify.py
python ../map-coast/source/steep.py work/collision.npz
python source/roll.py && python source/ways.py && python source/fit.py && python source/ground.py
python source/craters.py && python source/flying.py
OUT=renders blender -b map-moon.blend --python-exit-code 1 -P source/photo.py && python source/atlas.py renders/plan.jpg renders/plan.jpg
```

`source/design.py` holds the plan: where everything stands. `land.py` shapes the ground, `shapes.py` makes everything solid. `source/car` drives the game's own code without Unreal, on any height map. The other rows in **data** come from `sim/read-map.py` and `sim/import-map.mjs`, run on a copy of the repo.
