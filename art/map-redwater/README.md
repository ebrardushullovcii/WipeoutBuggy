# Redwater · the second map

A red desert canyon. Hard ground lies high, and a sea of dunes is sunk between its rims. You race on the rims, fly off them and surf the sand. Open **map-redwater.blend** in Blender 5.3.1. It is still a layout in plain shapes and colors. **How it looks when it's finished** is in [look](look/README.md): one finished corner and the kit for the rest.

![Redwater with its roads, tower squares and loot](renders/plan.png)

[Ten views from the driver's seat](renders/driver.jpg) · [From above](renders/overview.png)

One unit is one metre, +Y north, up is +Z. The ground covers X -352…352 and Y -268…292.

## What there is to play with

| Place | What you do there |
| --- | --- |
| **Dune sea** | Everything outside the dry river, plus pockets inside it. Long slopes that steepen to a sharp crest, 40 to 48 m apart and up to 9 m high. The wind turns over the map, so crests come at you whichever way you drive |
| **Rims** | Every shore of the sea has a raised edge. It is a launch along its whole length |
| **7 mesas** | Flat tops 18 to 22 m high with a kick at the edge. Five have a bench half way to land on. A new car gets up from nearly every side |
| **7 natural arches** | Drive through, or up one side and over the top. The passage is a wide V, so its sides are ramps too. Six have wide shoulders at both ends, so you drive up instead of into them |
| **Mining town** | Thirteen houses in two rows with flat roofs, 12 m streets, plank bridges and launch humps. Its roofs are only a little above the plaza, and a ramp runs along nearly the whole north side. From the racetrack you can jump up over both rows |
| **Racetrack** | The dry river, a hard loop of 1.2 km with 7 crests that throw you in both directions |
| **Mine** | A shortcut for road 3. Hills lean against it, so its roof is a runway |
| **Cannon** | Shoots you 313 m across the map in six seconds |
| **Tailings cones** | Round kickers, 24 m across, for every direction |
| **8 plaza humps** | Low round humps round the tank, so there is always something to jump |

**Fast and slow ground.** Hard ground is fast. Sand is slow and covers 46% of the map. Better tires pay off here. The import counts sand as slow up to a height of 3.4 m, so all dunes stay below that.

## Roads

| Road | Spawn X, Y | Length | At 4 m/s | Steepest over 4 m |
| --- | --- | ---: | ---: | ---: |
| 1 · Salt Flats | -254, -126 | 298.7 m | 75 s | 15.8% |
| 2 · Kiln Bend | 250, -72 | 305.6 m | 76 s | 20.3% |
| 3 · Old Mine | -255, 72 | 326.8 m | 82 s | 15.8% |
| 4 · North Rim | 105, 203 | 243.2 m | 61 s | 21.2% |

## Loot

| Loot | Marker X, Y, Z | Speeds that reach it, km/h |
| --- | --- | --- |
| 01 · Copper table | -117, 10, 21.8 | 47, 60 |
| 02 · Kiln table | 111, 54, 22.8 | 47, 60 |
| 03 · Mill roof | -48, -107, 15.2 | 47, 60, 75, 76, 95 |
| 04 · Pay office | 16, -131, 13.4 | 47, 60, 75, 76, 95 |
| 05 · Mine floor | -132, 67, 6.2 | 47, 60, 75, 76, 95 |
| 06 · Red bend | -10, 156, 4.5 | 47, 60, 75, 76, 95 |
| 07 · Lee dune | -160, -196, 9.3 | 47, 60, 75, 76, 95 |
| 08 · Sail rock | 168, 176, 21.8 | 47, 60 |
| 09 · Cannon landing | 141, 24, 10.4 | 47, 60, 75, 76, 95 |
| 10 · North rim | -72, 198, 22.8 | 47, 60 |
| 11 · West wind | -256, -38, 19.8 | 47 |
| 12 · Long jump | -12, -203, 15.4 | 95 |

A new car drives about 60 km/h, or 75 with boost. An upgraded one drives 76, or 95 with boost. The long jump at (−43, −203) is meant for the upgraded car with boost.

## Import

The 12 collection names and all 121 marker names are the same as on the coast, so the game's import reads this file without new code. Give it its own destination and the settings in [launch.json](launch.json):

- `geyser_launch_mps` is the cannon. The import treats **Blowhole • spring** as its geyser, with a trigger radius of 4 m.
- `water_level_m` is −50. **This is new and needed**, because the dunes go down to −7 m and there is no water on this map.

**Solid:** the ground, `Mining house 0–2`, `Roof wedge`, `Roof bridge`, `Tailings cone`, `Rock arch 42` and `46`, `Mine roof`, `Race post`, `Arch • gate`, `LOCK • rising barrier` and the tank. They must collide with their own meshes, because their slopes are ramps. Everything else is only to look at. Every object in 03, 04, 06 and 07 carries the property `solid`.

**Gate.** Raise **LOCK • rising barrier** by 6.2 m after victory. The race behind it does not exist yet, so keep `race-redwater` locked.

## What was checked

The coast's test car drove both versions of Redwater and the coast. It starts from 4,000 random open spots in random directions, on the shapes the game collides with. It is slower on sand and loses speed in sharp kinks. "First" is the layout before this rework.

| Speed | First: stopped | between stops | in the air | a jump every | New: stopped | between stops | in the air | a jump every | Coast: stopped | between stops | in the air | a jump every |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 60 km/h | 11% | 1790 m | 5% | 293 m | 10% | 2570 m | 30% | 65 m | 26% | 687 m | 20% | 84 m |
| 76 km/h | 12% | 1803 m | 11% | 182 m | 9% | 2966 m | 46% | 58 m | 25% | 759 m | 35% | 66 m |
| 95 km/h | 12% | 1818 m | 20% | 135 m | 9% | 3217 m | 64% | 60 m | 22% | 859 m | 51% | 63 m |

`source/ways.py` drives a new car with a weaker engine over all four roads both ways, the racetrack, the mine, the gate road and every arch, through and over. It also checks the cannon's flight, all reset points, and 600 starts from rest in the dunes. Result: 0 problems.

These are checks on the shapes with a simple car. How the dunes feel needs a drive in the game.

## Rebuild

From this folder, with **map-coast** and **hero-buggy** next to it. Python needs NumPy, SciPy, Pillow and Numba.

```
python source/land.py
blender -b --factory-startup --python-exit-code 1 -P source/build.py
blender -b map-redwater.blend --python-exit-code 1 -P source/photo.py
python source/atlas.py
```

`source/design.py` holds the plan: where everything stands. `land.py` shapes the ground, `pieces.py` the houses, arches, humps and cones. `verify.py` compares the game's own export with the plan.
