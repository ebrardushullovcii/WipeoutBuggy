# One Second · the dragster

All the money went into the engine. It is bigger than the driver, it has a mouth, sunglasses and a sun hat, and it gets the good view. For the rest of the car there was a bicycle's front axle, a tennis ball for the tip of the nose, and a beach umbrella where the brake parachute should be. The name is how long the plan was.

![One Second next to the buggy on the coast](renders/coast.jpg)

| | |
|---|---|
| ![From the front](renders/hero.jpg) | ![From behind](renders/back.jpg) |
| ![The engine](renders/engine.jpg) | ![The umbrella](renders/umbrella.jpg) |
| ![The engine laughs](renders/mouth.jpg) | ![Startled headlamps, a tennis ball and bicycle wheels](renders/eyes.jpg) |
| ![The nose goes up on boost](renders/wheelie.jpg) | ![The umbrella blown inside out](renders/insideout.jpg) |
| ![In the driver's seat](renders/cockpit.jpg) | ![Behind it on the coast](renders/chase.jpg) |

| | |
|---|---|
| Files | `dragster.blend` is the master, with textures packed and two lighter versions inside. `dragster-board.blend` and `dragster-board-lods.blend` are its surfboard, `dragster-ghost.blend` its ghost. The `.glb` files are not in Git |
| Size | 2.66 m wide, 6.38 m long, 2.40 m high to the top of the hat, 1.82 m to the hoop |
| Triangles | 99,066 in 33 meshes. The 10 racks have 10,664 more, but only show with weapons |
| Lighter versions | `*_LOD1` 28,900 and `*_LOD2` 7,200 triangles, hidden in the same file, with the same places, names and shape keys |
| Materials | 5: `Dragster_Body`, `Dragster_Running` and three small glowing ones for lamps and reflectors |
| Textures | Body: 4096 paint, 2048 ORM and normal. Running gear: 2048 paint, 1024 ORM and normal. In ORM, green is roughness and blue is metal |

One unit is one metre, Z is up, it faces −Y, and the origin is on the ground between the axles. All numbers below are Blender axes, with +X on the car's left.

**The GLB on the PC,** from this folder. It needs nothing else and stops with an error if a part is missing:

```sh
blender -b dragster.blend --factory-startup --python-exit-code 1 -P source/export.py
```

## What changed from the first plan

- **Higher:** the plan said 1.9 m. An engine that stands behind the driver and wears a hat needs 2.40 m.
- **Longer:** 6.38 m instead of 6.0 m, because of the closed umbrella and the training wheels at the back.
- **The driver sits in the middle.** The body is too narrow for two seats. The seat, wheel and belts are the buggy's own, the dash is new.
- **`Nose` carries nearly everything.** In the plan it lifts only the nose and the front wheels, but then the cockpit would tear off the body. Now the whole car turns about the back axle, and only the back wheels stay on the road.
- **More racks than a frame over the nose and the back axle.** With six weapons that wasn't enough room, so there are three small racks on each side as well.

## For the game code

- **Names match the other cars:** `Wheel_FL` and so on, with FL and RL at −X. `Caliper_*` steers and rides with its wheel but does not spin. The front ones carry the mudguards. Each wheel has `radius_m`.
- **Do not merge everything else into the body.** Only `Body` and `Cockpit` are fixed.
- **Wheel centres:** front (±0.80, −2.55, 0.38), rear (±1.00, 1.55, 0.85).
- **Travel:** 0.10 m up and 0.12 m down. **Steering:** front, up to 25°.

`source/place.py` has everything below as working code, in `pose()`.

| Part | How it moves |
|---|---|
| `Nose` | An empty point in the middle of the back axle. Turn it about X, 0 to −8°, and the front comes up. Everything hangs on it except `Wheel_R*`, `Caliper_R*` and `Axle_R`. At 8° the lowest part is still 4 cm above the road |
| `Engine` | Hangs on `Nose`. Shake it up to 1.5° about X, Y and Z, faster with speed |
| `Blower` | Hangs on `Engine`. The upper half of its mouth. Turns about X, 0 to −28°. Let it chatter in idle and open wide on boost |
| `SunHat` | Hangs on `Blower`. Let it hop off by up to 0.12 m on bumps and landings |
| `Umbrella` | Hangs on `Nose`. Shape keys, see below |
| `Axle_*`, `Spring_*`, `ShockTop_*`, `ShockRod_*`, `Link_*`, `Shaft_R` | As on the [monster truck](../monster-truck/README.md#for-the-game-code). Springs are divided by 0.440 at the front and 0.434 at the back |
| `Pipe_L1` to `Pipe_R4` | Empty points at the ends of the eight pipes, for flames. They shake with the engine |

**The umbrella** goes from 0, closed, to 1, open, with two shape keys at the same time: `Open` = t and `Halfway` = 4 × t × (1 − t). `Halfway` pushes it out first, otherwise it would catch the back wheels. When the exhaust blows into it, `InsideOut` goes from 0 to 1 while `Open` stays at 1.

A plan for the **Parasol Brake**, at 30 frames a second: open in 3 frames, stand still by frame 12, `InsideOut` in frames 10 to 14 with the engine at full shake and mouth wide open, then turn around and shoot off. Close it over 8 frames while driving away.

| Point | For |
|---|---|
| `Spot_Driver` (0.295, −0.55, −0.24) | Any of the ten drivers, no turn, no scale. The buggy's seat is off to one side, so this point is too, and the driver ends up in the middle |
| `Spot_Aerial` (−0.36, 1.775, 1.275) | The small aerial for the effect charms. A pole up to 0.6 m high and 0.14 m wide stays free there, with every set of weapons |
| `Smoke_L`, `Smoke_R` | On the road behind the back wheels, for burnouts |
| `Umbrella_Tip` | The yellow knob at the end of the umbrella |

## Weapons

[`places.json`](places.json) has places for all 41 weapon parts, in the format of the other cars. Use the first one that isn't blocked, and if none is free, move the others.

![Six weapons](renders/weapons.jpg)

- **`needs` names the racks** a place stands on. Show those, hide the other racks. Without weapons the car has none.
- **All parts keep their full size.** They hang on `Nose`, except `SawFish` on the back wheels.
- **`TsunamiFlippers`:** the first number of `at` is how far each half moves outwards, as on the shopping cart.
- **`PinballMachine`** is wider than the whole car, so it rides along on one side like a sidecar.

![All racks](renders/racks.jpg)

## Drivers and lighter versions

![Five of the ten drivers](renders/drivers.jpg)

![From left to right: full, LOD1, LOD2](renders/levels.jpg)

Switch to `_LOD1` at about 25 m and to `_LOD2` at about 60 m.

## Surfboard

![On its water ski](renders/board.jpg)

One huge water ski, with a rubber foot strap in size 94 that fits nobody. `Board Dragster`, `Wake Dragster` and `Dragster board rig` work exactly like the ones in [`car-boards`](../car-boards/README.md): same bones, same four clips, wheels at height 0. The numbers are in `dragster-board.json`, in the format of `car-boards.json`.

## Ghost

| | |
|---|---|
| ![The ghost](renders/ghost.jpg) | ![Its washing tag](renders/ghost-back.jpg) |

The sheet is too short, so the engine sticks out, with its own pair of eyes. `Ghost_Dragster` has the skeleton, clips, cloth material and timing of the [other ghosts](../more-ghost-cars/README.md): `GhostSheet_`, `GhostEyes_`, `GhostTag_` and `GhostEngine_Dragster`, with `_LOD1` and `_LOD2`. Show the car's own four wheels under it. Baby ghosts start at `Puff_Spot_Dragster`.

## Worth adding to the F1 menu

- Sliders for `Nose`, engine shake, `Blower`, `SunHat`, umbrella and `InsideOut`
- A button for the Parasol Brake, without waiting for it
- All racks on, and any part on any of its places
- The surfboard's and the ghost's four clips
- Which lighter version is drawn

## Checked

All of it on the finished file, with every triangle:

- **Wheels:** 50 positions of travel, steering and lifted nose, with all racks on. No wheel, axle or spring touches anything.
- **Moving parts:** engine shake, mouth, hat and seven steps of the umbrella. The only contact is the umbrella's pole in its socket.
- **All ten drivers** sit without touching anything and hold the wheel with both hands. Their highest point is 1.78 m, and the hoop is at 1.82 m.
- **Six weapons at once:** all 2,543,728 sets have places. In 20,000 sets that were built up one by one, as in the game, a place was always free.
- **The water tank's garage,** in all three damage states: a box around the car with every weapon on has 1.2 m to spare on each side.
- **Surfaces** face outwards, so the rims, tires and umbrella have no holes in the game.
- **Surfboard:** in all four clips no wheel goes through the ski, and all of it comes back from GLB. **Ghost:** same bones, clips and timing as the first ghost, and no tire comes through the cloth at full travel.

## Not solved yet

- **Nothing here has been in Unreal,** and no collision shapes are included.
- **The front of the engine blocks nothing, but the car is long.** The chase camera needs the same distance as for the trucks, about 7.2 m behind and 3.8 m up. That's what the weapon places were tested with.
- **On most sets of weapons the racks at the sides are full.** Then the car looks less like a needle.
- **Weapons on the racks above the back wheels** hide up to a sixth of the road from the chase camera.
- **The umbrella moves in straight lines between its shapes.** Over the few frames it takes, that isn't visible.
- **The game picks other places than the first one very often,** because most parts share the same first place. That's how the lists work, but it's more shuffling than on the trucks.

## Build it again

With Blender 5.3.1 as a Python module (`pip install bpy==5.3.1 pillow numpy`), from `source/`. It runs without a graphics card.

```sh
python maps.py                      # lettering
python look.py hero engine          # quick pictures without baking
for k in 0 1 2 3; do python sweep.py $k 4; done     # the room that weapons and drivers need
python package.py draft             # small textures, about half a minute
python places.py car                # then look k n, fit, write and play, see the top of the file
python package.py                   # the real one
python test.py wheels               # also parts, drivers, garage
python board.py && python board.py check
python ghost.py drape && python ghost.py build && python ghost.py verify
python shots.py hero,engine 100 48  # all names are at the top of the file
```

It reads the sibling art folders and never writes to them.
