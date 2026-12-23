# Buzz Cut · the lawnmower

A ride-on mower that is fed up with you standing on its lawn. Sleepy eyes, a garden gnome for an exhaust, somebody's flip-flop on the blades and a striped grass bag that fills with every surfer it runs over. Its board is a strip of lawn.

![Next to the buggy](renders/hero.jpg)
![Fresh Cut: small surfers go in at the front and come out of the side as hay bales](renders/freshcut.jpg)

**Not tested in Unreal yet.** Everything below was checked in Blender 5.3.1.

| File | What |
|---|---|
| `lawnmower.blend` | The mower, with `LAWNMOWER_LOD1` and `LAWNMOWER_LOD2`. Textures are packed |
| `lawnmower-racks.blend` | Ten small racks, each only shown while a weapon stands on it |
| `places.json` | Where all 41 weapon parts can go |
| `hay-bale.blend`, `surfer-baled.blend` | The bale, and the clip that ties any of the six small surfers into it |
| `lawnmower-board.blend`, `lawnmower-board-lods.blend`, `lawnmower-board.json` | The surfboard, its wake and its clips |
| `lawnmower-ghost.blend` | The ghost sheet with a neat stripe mown through it |
| `icon.png` | 512 × 512, clear background |

| | |
|---|---|
| Size | 2.02 m wide, 3.47 m long, 2.09 m high, with a full bag |
| Triangles | 77,162 / 30,280 / 8,660 in 17 meshes |
| Materials | `Mower_Body`, `Mower_Running`, and two small glowing ones, `Lamps` and `Tail lamps` |
| Textures | Body: 4096 paint, 2048 ORM and normal. Moving parts: 2048 paint, 1024 ORM and normal. In ORM, green is roughness and blue is metal |

One unit is one metre, Z is up, it faces −Y, and the origin is on the ground between the axles. +X is the mower's left. The GLBs are not in Git:

```sh
blender -b lawnmower.blend --factory-startup --python-exit-code 1 -P source/export.py
```

## Moving parts

`FL` and `RL` are at −X, as in the buggy's files. Each wheel has `radius_m`. Only `Body` and `Cockpit` are fixed. `pose()` in `source/place.py` has all of this as working code.

| Part | Sits at | How it moves |
|---|---|---|
| `Wheel_FL`, `Wheel_FR` | (∓0.62, −0.95, 0.30) | Spin about X, steer up to 38°, the most of all cars |
| `Wheel_RL`, `Wheel_RR` | (∓0.72, 0.85, 0.48) | Spin about X |
| `Caliper_*` | With its wheel | Steers and rides, doesn't spin |
| `Axle_F`, `Axle_R` | Middle of each axle | Up by the average of its two wheels, tilted about Y |
| `Blades` | (0, −0.14, 0.135) | Spin about Z whenever it drives. Drop with the deck |
| `Deck` | (0, −0.14, 0.30) | Drops 0.12 m for Fresh Cut |
| `ChuteFlap` | (−0.948, −0.12, 0.305) | Turns about Y, 0 to 70°. Drops with the deck |
| `GrassBag` | (0, 1.02, 0.74) | Shape key `Full`, 0 to 1 |
| `Gnome` | (−0.265, −0.60, 1.085) | Nods about X, a few degrees with the engine |

Wheels travel 0.08 m up and 0.12 m down. There are no springs or shafts to aim.

| Spot | Position | For |
|---|---|---|
| `Spot_Driver` | (0.30, 0, 0) | Any driver, no turn, no scale, same pose and clip as in the buggy |
| `Spot_Aerial` | (0.33, −0.62, 1.045) | The small aerial with the effect charms, left on the hood. No weapon place reaches it |
| `Spot_Smoke` | (−0.265, −0.60, 1.74) | Smoke, out of the gnome's hat |
| `Spot_Chute` | (−1.02, −0.12, 0.22) | Clippings and bales, towards −X |
| `Spot_Grass` | (0, 1.045, 1.62) | The bag's burp |

![Close-ups: face, gnome, bag normal and full, flip-flop, chute](renders/close-ups.jpg)

## What the game has to do

- **The bag needs its shape key.** Import `GrassBag` with morph targets, which makes it a skeletal mesh. If that is too much work, scale the part up to about (1.18, 1.10, 1.14) instead. That is an estimate and may touch the seat.
- **Start hay bales 1.6 m from the middle of the car.** They are 0.92 m thick, so closer they cut through the right step and its rack.
- **Tie up a surfer:** show his body without his board, play `Surfer_Baled` (24 frames at 24 fps, a loop) and put `HayBale` on the same spot. The origin of both is the middle of the bale and its long axis is Y. Then roll it like a barrel.
- **Don't drop the deck while surfing.** It would cut into the board.
- **The mown stripe** in the picture is only there for the picture: two lanes, light and dark green, 1.44 m wide together. The game needs a decal or strip for it.

## Weapons

Weapon parts are 0.62 times their size here, like on the motorcycle. `places.json` lists 448 places for 41 parts. Use the first one that nothing blocks, and show the racks in its `needs`. If a new part finds no place, move the others: **all 2,543,728 sets of six fit**.

| Rack | Holds a part at |
|---|---|
| `Rack_Fender_L`, `Rack_Fender_R` | Above the rear wheels. Most parts start here |
| `Rack_Side_L`, `Rack_Side_R` | Beside the steps |
| `Rack_Wing_L`, `Rack_Wing_R` | Above the front wheels |
| `Rack_Rear`, `Rack_Shelf` | Behind and above the hitch |
| `Rack_Front`, `Rack_Roof` | In front of the grille, and on the roof |

`WaveTaps`, `HotSauce`, `SauceDancer`, `Ant_L`, `TsunamiFlippers` and `SawFish` need no rack. Eleven tall parts skip the hood because they would hide the road.

![Six weapons, front](renders/weapons.jpg)
![Six weapons, back](renders/weapons-back.jpg)
![Behind the wheel, from the game camera](renders/chase.jpg)

## Hay bale, board and ghost

| | |
|---|---|
| ![A surfer in a hay bale](renders/haybale.jpg) | ![The board](renders/board.jpg) |
| ![The ghost](renders/ghost.jpg) | ![The mown stripe up close](renders/ghost-stripe.jpg) |

| | Triangles, near to far | |
|---|---|---|
| `HayBale` | 5,616 / 1,502 / 220 | 0.92 m thick. The hay is 0.80 m long. Painted into `Dye`, no texture |
| Board | 17,390 / 10,393 / 1,936 | 2.60 × 6.94 × 1.82 m. Wheels 0.21 m above the water. Same bones and clips as the [other boards](../car-boards/README.md) |
| Wake | 7,808 / 3,060 / 840 | Same as the other boards |
| `Ghost_Lawnmower` | 8,084 / 2,849 / 977 | Clips `Ghost_Appear`, `Ghost_Drift`, `Ghost_Boo`, `Ghost_Vanish`. Only the four wheels stay visible under it. Same materials as the [other ghosts](../more-ghost-cars/README.md) |

## What was tested

| Test | Result |
|---|---|
| Wheels: 135 positions, full travel and steering, opposite sides up and down | Nothing touches |
| Blades, deck, flap, bag and gnome through their full movement | Nothing touches. The full bag leans on the two rear fenders on purpose |
| All ten drivers, every frame of the driving loop | Both hands on the wheel, nothing else touches |
| Water tank garage, all three damage states, weapons on | 1.8 m to spare on each side |
| All 2,543,728 sets of six weapons | Every set fits, and no driver is touched |
| Racks | Touch only where they are bolted on |
| Bale around all six surfers, board clips, ghost clips | Bodies stay inside the hay, wheels stay on the deck and out of the cloth |
| GLB out and in again | Same parts and poses |

## Weak spots

- At lower detail the ghost's stripe breaks up into patches.
- The steering wheel doesn't turn, because the drivers' hands are fixed to it, same as in the buggy.
- The saw fish are big on such a small car: they reach far out from the hubs.
- From the driver's place the gnome stands in view. It covers the road ahead on the right.
- The green paint ends in a slightly ragged edge under the steps. You only see it from very close and low down.
- Collision shapes are not made.
- The garage's upgrades don't change its looks, as on the other cars.

![Three levels of detail](renders/lods.jpg)
![From below, with the flip-flop](renders/under.jpg)

## Rebuild

Python 3.13 with `bpy` 5.3.1, run from `source`. The scripts read the buggy, the drivers, the weapons and a few shared tools from the sibling folders and only write here.

```sh
python maps.py                      # decals, only for new art
python look.py                      # builds the shapes
python package.py                   # bakes and writes lawnmower.blend and the GLBs, about 5 minutes
python test.py wheels               # also parts, drivers and garage
python places.py racks              # then fit, write and rackcheck
python surfboard.py                 # also haybale.py, ghost.py and icon.py
python shots.py hero,face 100 32    # pictures, then jpg.py
python rows.py                      # suggested garage rows for data/
```
