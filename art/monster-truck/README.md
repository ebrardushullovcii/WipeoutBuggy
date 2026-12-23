# Cannonball · the monster truck

The third vehicle: a grumpy, boxy pickup on 1.86 m wheels. It wasn't heavy enough, so somebody strapped a cartoon ten-ton weight into the bed. The wheels are life rings with starfish spokes, a pool ladder hangs off the back, and the belly reads HEADS UP! for anyone standing underneath. The face is only a hint: two round headlamps under one heavy brow, a clenched grille and a bumper with an underbite.

![Cannonball next to the buggy](renders/hero.png)

| | |
|---|---|
| Files | `monster-truck.blend` is the master, with textures packed. `monster-truck.glb` is ignored by Git |
| Size | 3.62 m wide, 5.72 m long, 3.04 m high |
| Triangles | 97,542 in 35 meshes |
| Materials | 5: `Truck_Body`, `Truck_Running` and three small glowing ones for the lamps |
| Textures | Body: 4096 paint, 2048 ORM and normal. Running gear: 2048 paint, 1024 ORM and normal. In ORM, green is roughness and blue is metal |

One unit is one metre, Z is up, it faces −Y, and the origin is on the ground between the axles. All numbers below are Blender axes, with +X on the truck's left.

**The GLB on the PC,** from this folder:

```sh
blender -b monster-truck.blend --factory-startup --python-exit-code 1 -P source/export.py
```

It needs nothing else and stops with an error if a part is missing.

## For the game code

- **Names match the buggy's files:** `Wheel_FL` and so on, with FL and RL at −X. `Caliper_*` steers and rides with its wheel but does not spin. Each wheel has `radius_m` = 0.93.
- **Do not merge everything else into the body.** The buggy's export script does that. Only `Body` and `Cockpit` are fixed.
- **Wheel centres:** (±1.36, ±1.42, 0.93).
- **Travel:** 0.30 m up and 0.35 m down from normal ride height, 0.65 m in all. The buggy has 0.51 m.
- **Steering:** front up to 25°. The rear can also steer, up to 12°, if you want tighter turns.

`source/place.py` has all of this as working code, in `pose()`. `lift` is how far a wheel has moved up from normal ride height.

| Part | How it moves |
|---|---|
| `Axle_F`, `Axle_R` | Up by the average `lift` of its two wheels, and tilted about Y by atan((left − right) ÷ 2.72), where left is the wheel at −X |
| `Spring_*` | Sits at the top eye, aims local −Z at the bottom eye and stretches along local Z: distance ÷ 0.891 |
| `ShockTop_*` | Same place and aim as the spring, never stretched |
| `ShockRod_*` | Sits at the bottom eye with the same rotation, never stretched |
| `Link_*`, `Shaft_*` | Sit at the chassis end, aim local −Z at the axle end and stretch along local Z |
| `TenTon` | The weight. Let it float up to 0.12 m in the air and slam down a moment after the wheels land, for a second thud |
| `Jaw` | Turns about X, 0 to 16°. The bumper drops open on hard landings |
| `Flap_L`, `Flap_R` | Exhaust lids. Turn about X, 0 to −55° |

| Point | Position |
|---|---|
| Spring, top eye, on the body | (±0.58, ±1.42, 1.92) |
| Spring, bottom eye, on the axle | (±0.62, 0, +0.10) from the axle centre |
| Link, chassis end, on the body | (±0.38, ±0.62, 1.13) |
| Link, axle end | (±0.52, 0.08 towards the middle of the truck, −0.13) from the axle centre |
| Shaft, gearbox end, on the body | (0, ±0.66, 1.24) |
| Shaft, axle end | (0, 0.40 towards the middle of the truck, +0.02) from the axle centre |

![In the air, at rest, landing](renders/suspension.png)

## Drivers

Put any driver at `Spot_Driver`, (0, 0.12, 0.90), with no rotation and no scale, and play the same seated pose and driving loop as in the buggy. The seat, wheel, dash and belts are the buggy's own, and the cage around the driver follows the same lines. The mirrors, screen and roof are new.

![Four of the ten drivers](renders/drivers.png)

## Weapon places

Any six weapons fit together. `source/places.py` tried all 298,042 possible sets of the 28 parts, super weapons included, on real triangles and through all their clips. No part touches another, any of the ten drivers, the moving wheels, the bumper or the hopping weight.

`places.json` has every place with what blocks it, for the game. Give each part its first place that nothing blocks. If a new part finds no place, move the others. In the .blend the first places are `Spot_<part>`, the others `Spot_<part>_2` and so on.

| Part | First place | X | Y | Z | Turn | Others |
|---|---|---:|---:|---:|---:|---|
| `Rex` | Tailgate | 0 | 2.41 | 2.25 | 180° | right front fender, front, left front fender, front, right front fender, back, left front fender, back |
| `WaveTaps` | Steps on the side tanks | 1.05 | 0.05 | 1.47 | 0° | – |
| `ChumBucket` | Tow hitch | 0 | 3.02 | 1.14 | 180° | – |
| `BeachBlaster` | Roof, front | 0 | −0.10 | 2.99 | 0° | left front fender, front, right front fender, front |
| `Catcher` | Roof rack | 0 | 0.98 | 2.95 | 0° | right front fender, front, left front fender, front |
| `PinballMachine` | Whole roof | 0 | 0.42 | 2.99 | 0° | – |
| `Mortar` | Bed rail, left | 1.10 | 1.95 | 2.33 | 0° | left front fender, front, right front fender, front |
| `RexMortar` | Bed rail, left | 1.15 | 2.36 | 2.33 | 180° | left front fender, front, right front fender, front |
| `DuckDispenser` | Bed rail, right | −1.10 | 1.95 | 2.33 | 0° | right front fender, back, left front fender, back |
| `BathTub` | Bed rail, right | −1.12 | 1.95 | 2.33 | 180° | right front fender, front, left front fender, front, right front fender, back, left front fender, back |
| `Washer` | Passenger seat | 0.33 | 0.16 | 1.86 | 180° | roof, middle, left front fender, back, right front fender, back |
| `SharkWasher` | Roof, middle | 0 | 0.16 | 2.99 | 0° | right front fender, back, left front fender, back, left front fender, front, right front fender, front, behind the bumper |
| `Tuba` | Right front fender | −1.06 | −1.62 | 2.35 | 32° | left front fender |
| `WhaleSignal` | Left front fender | 1.06 | −1.78 | 2.35 | 0° | left front fender, back, right front fender, back |
| `Speakers` | Roof, middle | 0 | 0.16 | 2.99 | 0° | left front fender, back, right front fender, back, left front fender, front, right front fender, front, bed rail, left, bed rail, right |
| `Podium` | Roof, middle | 0 | 0.16 | 2.99 | 180° | right front fender, back, left front fender, back, right front fender, front, left front fender, front, bed rail, left, bed rail, right |
| `Octopus` | Roof, middle | 0 | 0.16 | 2.99 | 180° | right front fender, back, left front fender, back, right front fender, front, left front fender, front, bed rail, left, bed rail, right |
| `Flamingo` | Roof, middle | 0 | 0.16 | 2.99 | 180° | right front fender, front, left front fender, front, left front fender, back, right front fender, back, bed rail, left, bed rail, right |
| `Kennel` | Right front fender, front | −1.06 | −1.98 | 2.35 | 0° | left front fender, front, passenger seat, roof, middle, right front fender, back, left front fender, back |
| `Arcade` | Passenger seat | 0.33 | 0.16 | 1.83 | 0° | left front fender, back, right front fender, back, behind the bumper |
| `Tub` | Right front fender, back | −1.08 | −1.02 | 2.35 | 180° | left front fender, back, behind the bumper, right front fender, front, left front fender, front, bed rail, right, bed rail, left |
| `FryBox` | Left front fender, back | 1.08 | −1.02 | 2.35 | 180° | right front fender, back, behind the bumper, left front fender, front, right front fender, front, bed rail, left, bed rail, right |
| `Toolbox` | Passenger seat | 0.33 | 0.10 | 1.86 | -90° | behind the bumper, right front fender, back, left front fender, back, right front fender, front, left front fender, front |
| `HotSauce` | Right tailpipe | −0.56 | 2.60 | 1.41 | 0° | left tailpipe |
| `SauceDancer` | Right tailpipe | −0.56 | 2.60 | 1.41 | 0° | left tailpipe |
| `Snowman` | Left tailpipe | 0.56 | 2.60 | 1.41 | 0° | right tailpipe |
| `SawFish` | All four hubs | 0 | 0 | 0 | 0° | – |
| `Ant_L`, `Ant_R` | Both headlights | 1.00 | −2.69 | 2.00 | 0° | – |
| `TsunamiFlippers` | Steps on the side tanks | 0 | −0.14 | 0.75 | 0° | – |

- `SawFish`: one per wheel, 1.74 m from the middle of the truck, at the height of the hub. It steers and rides with the wheel.
- `Ant_L` and `Ant_R`: mirrored, 1.25 times their size.
- `WaveTaps`, `TsunamiFlippers`: mirrored to both sides.
- Hide `Tuba_RoofArms` and the other `*_RoofArms`, `*_BumperArms` and `*_HitchArms`.

The personal wave was made for the buggy, so it is too small for the truck. Start at about 1.5 times the size. That is an estimate, not tested.

![Twelve weapon parts at once](renders/weapons-back.png)

## What was tested

The first three tests ran on the GLB after importing it into Blender 5.3.1 again. The weapon test used the .blend.

| Test | Result |
|---|---|
| Wheels: 105 positions, both axles, full travel and full steering, also with opposite sides up and down | No contact with the body, bumper, axles, links or springs |
| Drivers: all ten, every frame of both cockpit clips | Both hands on the wheel, nothing else touches |
| Water tank: the real tank with its doors open, three damage states | 1.5 m to spare on each side, 1.2 m with every weapon on. Up to 26° crooked, the most tested |
| Weapons: all 298,042 sets of six, every clip, with wheels, bumper and weight moving | Every set fits |

The garage is roomier than the 4.5 × 3.2 m in the map notes: the tank's own test measured 6.8 × 5.4 m. The bare truck fits the smaller size too. With weapons on the roof it is up to 4.05 m high.

Unreal import, collision shapes and distance versions are not done. Steering does not turn the steering wheel, because the drivers' hands are fixed to it, the same as in the buggy.

## Rebuild

Run from `source`. `run.sh` keeps Blender at low priority. On Windows, use `blender -b --factory-startup -t 3 --python-exit-code 1 -P script.py -- args` instead.

```sh
python maps.py                                   # decals, only for new art: Pillow and macOS fonts
GPU=1 ./run.sh look.py hero face                 # quick look without baking
GPU=1 ./run.sh package.py                        # bakes, then writes the .blend and .glb
./run.sh test.py wheels                          # also drivers and garage
./run.sh places.py table                         # weapon places, writes places.json
GPU=1 ./run.sh shots.py hero,side,face 100 40 renders  # pictures
```

`shots.py` can also render two pictures on the coast map, `chase` and `air`. Run them one at a time, because two together ran out of graphics memory. The build reads the buggy's cockpit from `hero-buggy`. The modelling kit comes from `bosses`. Everything is original work, with no downloaded models, textures or generated images.
