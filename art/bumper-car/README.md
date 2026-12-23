# Dodgy · the bumper car

A bumper car that got away from the fair. Dodgy thinks everyone is here to have fun, so being rammed is how you say hello. The rubber ring squashes, the pole whips, the bell rings, and the plate at the back says it's not Dodgy's fault. One headlamp, a half-closed lid, and the ticket for **one ride, used 1994** still stuck to the hood.

![Dodgy next to the buggy](renders/hero.jpg)

![A bump on the coast. The sparks are drawn for the picture](renders/coast.jpg)

| | |
|---|---|
| Files | `bumper-car.blend` is the master, with textures packed. `bumper-car-board`, `bumper-car-board-lods` and `bumper-car-ghost` are its surfboard and ghost. The icon is `../icons/bumper-car.png` |
| Size | 2.40 m wide, 3.00 m long, 3.01 m high to the ball on the pole. The body is 1.3 m high |
| Triangles | 80,520 in 15 meshes. Lighter versions: 33,804 and 10,491. The ten small racks have 8,848 together |
| Materials | 6: `Bumper_Body`, `Bumper_Running`, and four small glowing ones: `Bumper \| Lamp`, `Bumper \| Tail lamps`, `Bumper \| Bulbs A` and `Bumper \| Bulbs B` |
| Textures | Body: 4096 paint, 2048 ORM and normal. Running gear: 2048 paint, 1024 ORM and normal. In ORM, green is roughness and blue is metal |
| Mass | 600 kg |

One unit is one metre, Z is up, it faces −Y, and the origin is on the ground between the axles. All numbers below are Blender axes, with +X on the car's left.

**The GLB,** from this folder:

```sh
blender -b bumper-car.blend --factory-startup --python-exit-code 1 -P source/export.py
```

It lands in `work/export` and stops with an error if a part is missing.

| | | |
|---|---|---|
| ![Face](renders/face.jpg) | ![Back](renders/back.jpg) | ![Canopy, bell and sparks](renders/canopy.jpg) |
| ![Paint and rubber](renders/ring.jpg) | ![Dash](renders/dash.jpg) | ![Side](renders/side.jpg) |

## For the game code

`source/place.py` has everything here as working code: `pose()` moves every part, `bump(t)` is one bump, `ding(t)` is the trick.

- **Names match the buggy's files:** `Wheel_FL` and so on, with FL and RL at −X. `Caliper_*` steers and rides with its wheel but does not spin. Each wheel has `radius_m`.
- **Do not merge everything else into the body.** Only `Body` and `Cockpit` are fixed.
- **Lighter versions** are in the hidden collections `BUMPER CAR LOD1` and `BUMPER CAR LOD2`, with the same names and `_LOD1` or `_LOD2` behind them. Their rings have the same five shapes.

| Wheels | Front | Rear |
|---|---|---|
| Centre | (±0.56, −0.76, 0.28) | (±0.56, 0.76, 0.28) |
| Radius | 0.28 | 0.28 |
| Steering | up to 24° | none |

**Travel:** 0.09 m up and 0.13 m down from normal ride height. `lift` is how far a wheel has moved up.

### The ring

`Ring` has five shape keys, and the .glb carries them as morph targets. **Import them,** or the ring stays stiff.

| Shape | What it does |
|---|---|
| `Squash_Front`, `Squash_Back`, `Squash_Left`, `Squash_Right` | Flat on the side that was hit, up to 0.19 m, and wider next to it. For a corner, use two at about 0.7. Left is +X |
| `Puffed` | The whole ring swells up, for Ding Ding |

`bump(t, which)` is one hit, 0.6 s, `t` from 0 to 1: flat at once, springs back past its rest, wobbles out. The pole whips the way the car was going and the bell swings.

| As always | Hit in front | Puffed up for Ding Ding |
|---|---|---|
| ![Ring at rest](renders/plain.jpg) | ![Ring squashed](renders/squash.jpg) | ![Ring puffed](renders/puffed.jpg) |

### The pole

`Pole` → `PoleTop`, and `Pole` → `Canopy` → `Bell`. Each part is parented to the one before it, so what hangs on it comes along.

| Part | Pivot | How it moves |
|---|---|---|
| `Pole` | (0.60, 0.73, 1.10) | Leans any way on its spring, up to 12° |
| `PoleTop` | (0.60, 0.73, 2.50) | Leans on its own small spring, 1.5 times as far again |
| `Canopy` | (0.49, 0.21, 2.24) | Fixed to the pole. The rack on its roof carries a weapon or the babies |
| `Bell` | (0.49, 0.21, 2.115) | Swings any way, up to 38° |
| `PoleTip` | an empty in the ball | Sparks start here. They are not part of the model |

### Ding Ding, the trick

`ding(t)` returns the pose for the 4 s, `t` in seconds. The bell rings twice, the ring puffs up in 0.2 s, trembles, and lets its air out over the last 0.45 s. Let `Bulbs A` and `Bulbs B` blink in turns while it runs. On normal days they can blink slowly.

## Drivers

Put any driver at `Spot_Driver`, (0, 0, −0.16), with no rotation and no scale, and play the same seated pose and driving loop as in the buggy. The steering wheel, dash and seats stand where the buggy has its own.

![All ten drivers](renders/drivers.jpg)

## Weapon places

`places.json` has 383 places for all 41 weapon parts, in the same format as the other cars. **How to use it:** give each part its first place that nothing blocks. If a new part finds none, move the others, there is always an answer.

- **Weapons are drawn 0.62 times as big,** like on the motorcycle. The positions are already meant for that size.
- **`needs`:** show these `Rack_*` parts while a weapon stands there, and hide all other racks. They fold out over the ring and never touch it.
- **`rides: Canopy`:** the part leans with the pole. The baby seat gets the canopy first.
- **`SawFish`** has four places just outside the ring, at the height of the hubs. **`Ant_L`** sits on the two small lamps.
- Hide every `*_RoofArms`, `*_BumperArms` and `*_HitchArms`. The aerial goes to `Spot_Aerial`.

| Place | Where | Racks |
|---|---|---|
| Rear deck | behind the seats | `Rack_Deck` |
| Behind, left and right | over the back of the ring | `Rack_Back_L`, `Rack_Back_R` |
| Sides, rear and front, left and right | over the ring | `Rack_Side_*`, `Rack_Rear_*`, `Rack_Front_*` |
| Canopy | on its roof | none |
| Hood | left of the lamp | `Rack_Hood` |

| From the front | From behind |
|---|---|
| ![Six weapons](renders/weapons.jpg) | ![Six others](renders/weapons-back.jpg) |

## Surfboard

A piece of the fair's floor, torn off at the front, with the bolts, the lucky 7 and the NO BUMPING sign still on it. Underneath there is old chewing gum and THIS SIDE DOWN. Same bones and clips as the other boards in [`car-boards`](../car-boards/README.md): `Board_Flip_Out`, `Board_Land`, `Board_Surf` and `Board_Fold_In`. It is 4.6 × 4.6 m. `bumper-car-board.json` says how high the wheels are above the water: 0.155 m. Triangles 16,881, 5,572 and 1,432, the wake 7,808, 3,060 and 840.

![On the water](renders/surf.jpg)

## Ghost

The pole pokes through the sheet, so somebody took it for a tent: a pennant on top, and four ropes with pegs that never held anything. Root `Ghost_BumperCar`, meshes `GhostSheet_`, `GhostEyes_`, `GhostTag_` and `GhostTent_BumperCar`, and the same skeleton, clip names, materials and rules as [the other ghosts](../more-ghost-cars/README.md#in-the-game). Triangles 8,133, 2,863 and 978. Show the car's own four wheels underneath.

![The ghost and the real one](renders/ghost.jpg)

## What was tested

Everything ran on the finished file, with textures. Only the weapons were tested on the same shapes just before the bake.

| Test | Result |
|---|---|
| Export: every part, its triangles, its place and the ring's five shapes, against the .blend | The same |
| Wheels: 40 positions, full travel and full steering, with the ring in all 6 shapes | No contact |
| Ring in every shape | No face turned over, never lower than 0.27 m |
| Pole: 48 positions, up to 12° in 12 directions, with the bell swinging | Touches nothing |
| Drivers: all ten, every frame of both cockpit clips, also with the pole leaning over them and the ring puffed | Both hands on the wheel, nothing else touches |
| Weapons: every part with the space its clips need, against the car, the drivers and each other. Then all 2,543,728 sets of six | Every set fits, super weapons included. 20,000 random sets with the game's way of choosing, none without a place |
| Water tank with its doors open, all three damage states, 1 m off centre and 10° crooked, also with a box around all weapons | Clear. 1.05 m free on each side of the planned 4.5 × 3.2 m, 0.19 m above the ball |
| Surfboard: the test of the other boards | Stands on its wheels, touches nothing in any clip, loops close |
| Ghost: the test of the other ghosts | Same bones, clips and materials, wheels stay under the sheet, export matches |

## Known limits

- **Not tested in Unreal.** Import, collision shapes and how it drives are still open.
- A few weapons are missing from the hood because they hide too much of the road: the cat, the baby seat, the shark washer and the judge's desk.
- With a weapon on the canopy it is up to 3.6 m high, higher than the planned 3.2 m of the water tank. The real tank has room for it.
- The design had its wheels further out. They moved in, so they can steer without touching the ring.
- Steering does not turn the steering wheel, because the drivers' hands are fixed to it, the same as in the buggy.

## Rebuild

Run from `source`, or `blender -b --factory-startup --python-exit-code 1 -P script.py -- args`. It also works with Blender as a Python module: `python script.py -- args`. The work goes to `work`, which is not in Git.

```sh
python maps.py                                  # the decals, only for new art: needs Pillow
look.py && view.py hero front chase             # builds without baking, for a quick look
package.py                                      # bakes, then writes the .blend and the .glb, about 5 minutes on four cores
test.py wheels                                  # also ring, pole, glb, garage 0, drivers nana-nitro,big-tuna
fit.py car && fit.py places && fit.py write     # weapon places and all sets of six. Uses the tools and measurements in ../car-places
board.py && board.py check                      # the surfboard
ghost.py drape && ghost.py build && ghost.py check
weapons.py weapons BabySeat Octopus Mortar Speakers Rex DuckDispenser     # weapons on the car, for the pictures
shots.py hero 100 28 work/final                  # one picture per run, see the top of the script. renders has them as JPG
icon.py                                         # ../icons/bumper-car.png
```

The build reads the buggy's cockpit from `hero-buggy`. The modelling kit comes from `monster-truck`, the board tools from `car-boards`, the sheet from `more-ghost-cars` and `last-weapons`. Everything is original work, with no downloaded models, textures or generated images.
