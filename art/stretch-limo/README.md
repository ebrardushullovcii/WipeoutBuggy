# Just Famous · the stretch limo

The car of a star nobody has heard of. Long, low and narrow, pearl white with far too much gold. The side asks "DO YOU KNOW WHO I AM?", the flags say ME, the number plate says JUST FAMOUS and the badge on the hood is a star with a question mark. The headlights are star sunglasses and the grille is a big smile with one gold tooth. A gold statue of the star taking a selfie stands on the hood.

In the back bubbles a hot tub. The star hides in it with a snorkel. The rubber plant next to it is the bodyguard, in a tuxedo pot with sunglasses and an earpiece. The dark side windows are a stuck-on film that is peeling off, and under it is no window at all.

![Next to the buggy on the coast](renders/coast.jpg)

| | |
|---|---|
| ![Front](renders/front.jpg) | ![Side](renders/side.jpg) |
| ![The face](renders/face.jpg) | ![Behind](renders/back.jpg) |
| ![The statue](renders/statue.jpg) | ![The window](renders/window.jpg) |
| ![The wheel](renders/wheel.jpg) | ![The dash](renders/dials.jpg) |
| ![The plant](renders/plant.jpg) | ![The tail](renders/tail.jpg) |

| | |
|---|---|
| Files | `stretch-limo.blend` is the master with packed textures, with two lighter versions in the collection `STRETCH LIMO LODS`. `red-carpet.blend` holds the carpet and the burrito, `limo-board.blend` the surfboard, `limo-ghost.blend` the ghost. GLB files are ignored by Git |
| Icon | `../icons/stretch-limo.png`, 512 px, like the other cars' |
| Size | 2.40 m wide over the mirrors (2.37 m without), 6.56 m long, 1.88 m high |
| Triangles | 99,700 in 36 meshes. The lighter versions have 34,213 and 7,896 |
| Materials | 4: `Limo_Body`, `Limo_Running` (wheels, axles, springs, flags, plant, tub water and carpet roll) and two small glowing ones for the lamps. The carpet has `Limo_Carpet` and `Limo_Guests` |
| Textures | Body: 4096 paint, 2048 ORM and normal. Running gear: 2048 paint, 1024 ORM and normal. In ORM, green is roughness and blue is metal |

One unit is one metre, Z is up, it faces −Y, and the origin is on the ground between the axles. All numbers below are Blender axes, with +X on the limo's left.

**The GLB on the PC,** from this folder:

```sh
blender -b stretch-limo.blend --factory-startup --python-exit-code 1 -P source/export.py
```

## For the game code

`source/place.py` has all of this as working code. `pose()` moves every part.

- **Names match the other cars:** `Wheel_FL` and so on, with FL and RL at −X. `Caliper_*` steers and rides with its wheel but does not spin. Each wheel has `radius_m`.
- **Do not merge everything else into the body.** Only `Body` and `Cockpit` are fixed.

| Wheels | Front | Rear |
|---|---|---|
| Centre | (±0.95, −2.15, 0.48) | (±0.95, 2.15, 0.48) |
| Radius | 0.48 | 0.48 |
| Steering | up to 30° | none |

**Travel:** 0.15 m up and 0.20 m down from normal ride height. `lift` is how far a wheel has moved up.

| Part | How it moves |
|---|---|
| `Axle_F`, `Axle_R` | Up by the average `lift` of its two wheels, tilted about Y by atan((left − right) ÷ 1.90), where left is the wheel at −X |
| `Spring_*` | Sits at the top eye, aims local −Z at the bottom eye and stretches along local Z. Its length in the file is the length at normal ride height |
| `ShockTop_*` | Same place and aim as the spring, never stretched |
| `ShockRod_*` | Sits at the bottom eye with the same rotation, never stretched |
| `Link_*`, `Shaft_*` | Sit at the chassis end, aim local −Z at the axle end and stretch along local Z |

| Point | Front | Rear |
|---|---|---|
| Spring, top eye, on the body | (±0.42, −2.03, 0.93) | (±0.42, 2.03, 0.93) |
| Spring, bottom eye, from the axle centre | (±0.40, 0.12, 0.02) | (±0.40, −0.12, 0.02) |
| Link, chassis end | (±0.34, −1.25, 0.43) | (±0.34, 1.25, 0.43) |
| Link, axle end, from the axle centre | (±0.44, 0.08, −0.10) | (±0.44, −0.08, −0.10) |
| Shaft, gearbox end | (0, −1.25, 0.47) | (0, 1.25, 0.47) |
| Shaft, axle end, from the axle centre | (0, 0.34, 0.01) | (0, −0.34, 0.01) |

### Moving parts

| Part | Pivot | How it moves |
|---|---|---|
| `CarpetRoll` | (0, −3.125, 0.45) | Spins about X, + lets the carpet run out forwards. It gets thinner by scaling local Y and Z: √(0.048 + 0.952 × carpet left), from 1 for full to 0.22 for empty |
| `TubWater` | (0, 2.04, 1.355) | Tilts up to 8° about X and Y, against the push of the corner. Shape keys `Wave_1` and `Wave_2`, −1 to 1: swing them a quarter turn apart |
| `Famous` | rides on `TubWater` | The star in the tub. Hide this mesh if the tub should be empty |
| `Flag_L`, `Flag_R` | (±1.0, −2.62, 1.19) | Turn about Z up to 60°. Shape keys `Flutter_1` and `Flutter_2`, −1 to 1, a quarter turn apart |
| `Plant` | (0.50, 2.80, 1.29) | Leans up to 14° about X and Y. Let it lag behind the car like a spring |

Empties: `Spot_Driver` (0, −0.80, 0) and `Spot_Aerial` (−0.60, 1.36, 1.08), the place for the small aerial with the effect charms. No weapon uses that place.

![The tub](renders/tub.jpg)

### The red carpet

![The trick](renders/trick.jpg)

Both models are in `red-carpet.blend`.

- **`Carpet`** is 25 × 3 m, starts at its origin and runs along −Y. No edge is longer than 0.8 m, so a shader or the code can bend it over the ground. Roll it out by showing it only up to the current length, and put `CarpetRoll` or the burrito at the end of it.
- **`CarpetBurrito`** is the same carpet rolled up with everybody inside: 1.04 m thick, 3 m wide, origin on the axis it rolls around, which lies along X. Feet stick out of both ends, one hand waves and one still films. Hide the caught surfers and show this instead, then roll it by the distance ÷ 0.52 radians.
- Shoot the carpet out from (0, −3.3) in front of the car. While it is out, `CarpetRoll` stays thin.
- Surfers on it can use `Cheer` from `surfers/crowd` for waving at the cameras, as in the picture.

![The burrito](renders/burrito.jpg)

## Drivers

Put any driver at `Spot_Driver` with no rotation and no scale, and play the same seated pose and driving loop as in the buggy. Seats, wheel, dash and belts are the buggy's own. The gauges now measure FAME, KM/H, EGO and FANS.

![All ten drivers](renders/drivers.jpg)

## Weapon places

475 places for all 41 parts are in `places.json`, with what blocks what. Give each part its first place that nothing blocks. If a new part finds no place, move the others. There is always an answer for any six weapons.

| Part | X | Y | Z | Turn about Z | First place | Spare places |
|---|---:|---:|---:|---:|---|---:|
| `WaveTaps` | 1.02 | 0.1 | 0.72 | 0° | Both running boards | 1 |
| `ChumBucket` | -1.26 | 0.72 | 0.455 | -90° | Right running board, rear | 15 |
| `BeachBlaster` | 0 | 0.84 | 1.725 | 0° | Roof, rear | 15 |
| `Mortar` | 0.92 | 2.2 | 1.325 | 0° | Left rear fender | 13 |
| `DuckDispenser` | 1.14 | 0.72 | 0.455 | 90° | Left running board, rear | 15 |
| `Catcher` | -1.26 | -0.18 | 0.455 | 90° | Right running board, front | 15 |
| `WhaleSignal` | 0 | 0.84 | 1.725 | 180° | Roof, rear | 15 |
| `Washer` | -1.04 | 2.2 | 1.265 | 180° | Right rear fender | 12 |
| `Tuba` | 0.92 | 2.2 | 1.265 | 180° | Left rear fender | 8 |
| `Rex` | 0.92 | 2.2 | 1.265 | 180° | Left rear fender | 15 |
| `HotSauce` | -0.72 | 3.36 | 0.66 | 0° | Right trumpet | 1 |
| `Speakers` | -1.38 | 0.72 | 0.455 | -90° | Right running board, rear | 11 |
| `Podium` | 0.92 | 2.2 | 1.325 | 180° | Left rear fender | 14 |
| `Kennel` | 0 | 0.1 | 1.725 | 180° | Roof, front | 15 |
| `Octopus` | 1.26 | 0.72 | 0.455 | 90° | Left running board, rear | 14 |
| `Arcade` | -1.02 | -0.3 | 0.455 | -90° | Right running board, front | 16 |
| `Tub` | 1.04 | 2.2 | 1.265 | 180° | Left rear fender | 13 |
| `FryBox` | -0.92 | 2.2 | 1.265 | 180° | Right rear fender | 14 |
| `Toolbox` | 1.26 | -0.3 | 0.455 | 90° | Left running board, front | 15 |
| `Flamingo` | 0.92 | 2.2 | 1.265 | 180° | Left rear fender | 14 |
| `SawFish` | 0 | 0 | 0 | 0° | All four hubs | 0 |
| `Snowman` | -1.38 | 0.72 | 0.615 | -90° | Right running board, rear | 15 |
| `Ant_L` | 0.8 | -3.05 | 1.1 | 0° | Both headlights | 0 |
| `Coffin` | 0.92 | 2.2 | 1.325 | 180° | Left rear fender | 1 |
| `Cat` | 1.26 | 0.72 | 0.455 | 90° | Left running board, rear | 12 |
| `IroningBoard` | -1.26 | -0.18 | 0.455 | -90° | Right running board, front | 15 |
| `BabySeat` | 0.92 | 2.2 | 1.265 | 180° | Left rear fender | 15 |
| `PinballMachine` | 0 | 0.45 | 1.74 | 0° | Whole roof | 0 |
| `TsunamiFlippers` | 0 | 0 | 0 | 0° | Both running boards | 0 |
| `SharkWasher` | 1.04 | 2.2 | 1.325 | 180° | Left rear fender | 13 |
| `BathTub` | 0.92 | 2.2 | 1.265 | 180° | Left rear fender | 15 |
| `RexMortar` | 0.92 | 2.32 | 1.265 | 180° | Left rear fender | 9 |
| `SauceDancer` | -0.72 | 3.42 | 0.66 | 0° | Right trumpet | 1 |
| `KrakenKennel` | 0.92 | 2.2 | 1.265 | 180° | Left rear fender | 14 |
| `DJBooth` | 1.26 | 0.72 | 0.455 | 90° | Left running board, rear | 15 |
| `NightShift` | -1.26 | -0.3 | 0.455 | -90° | Right running board, front | 13 |
| `LaserCat` | 1.16 | 2.2 | 1.265 | 0° | Left rear fender | 11 |
| `MumPhone` | 0 | 3.54 | 0.53 | 180° | Rear step | 5 |
| `CrabTower` | 0 | 3.22 | 1.095 | 180° | Trunk | 6 |
| `JudgeDesk` | 1.14 | 0.72 | 0.455 | 90° | Left running board, rear | 9 |
| `MusicBlender` | 1.04 | 2.2 | 1.265 | 180° | Left rear fender | 14 |

- `WaveTaps`, `SawFish`, `Ant_L` and `TsunamiFlippers` come in pairs or fours, left and right.
- Hide every `*_RoofArms`, `*_BumperArms` and `*_HitchArms`. The limo has a flat spot everywhere.

| | |
|---|---|
| ![Weapons](renders/weapons.jpg) | ![More weapons](renders/weapons-back.jpg) |

## Surfboard

The lid of a grand piano, with the keys along the tail, a tune in gold down the middle and a burning candelabra on the nose. "ONE-HIT WONDER". Underneath are the golden frame and the strings, with "THIS SIDE LOUD".

Everything works as in [car-boards](../car-boards/README.md): the same bones, the same four clips, the same rules. The objects are `Board Stretch Limo`, `Wake Stretch Limo` and `Stretch Limo board rig`. Size 3.20 × 10.12 × 2.38 m, the wheels are 0.199 m above the water, all numbers are in `limo-board.json`. Triangles: 16,217 / 11,528 / 1,877, lighter versions in `limo-board-lods.blend`.

![The board](renders/board.jpg)

![From above](renders/board-top.jpg)

## Ghost

One sheet was too short for the limo, so somebody sewed three together: white, with roses and from a picnic. It is still too short at the back, and the needle is still hanging on it.

It works as in [more-ghost-cars](../more-ghost-cars/README.md): root `Ghost_StretchLimo`, clips `Ghost_Appear` (19 frames), `Ghost_Drift` (49, loop), `Ghost_Boo` (17) and `Ghost_Vanish` (21) at 24 frames a second. The sheet has three materials, `M_Weapons6_Sheet_White`, `_Roses` and `_Picnic`. For the game's other two cloths, swap the three pictures around. Two lighter versions, `_LOD1` and `_LOD2`, are in the same file. The back hem is at 1.02 m, so the rear wheels show.

![The ghost](renders/ghost.jpg)

## What the game still needs

- **Drift:** the back end is long. While drifting, push surfers away from the rear corner on the outside, (±1.1, 3.2).
- **Carpet:** bend it over the ground, as above.
- **Tub:** tilt the water from the sideways push, and add a few drops when it goes over 6°.
- **Collision:** no shapes are included. The body fits a box of 2.3 × 6.5 × 1.0 m that starts 0.2 m above the ground.
- **Sound:** there are no engine recordings for it yet.

## What was tested

All of them ran on the GLB after importing it into Blender again.

| Test | Result |
|---|---|
| Export: every part, its triangles and its place against the .blend | The same |
| Wheels: 84 positions, full travel and full steering, also with opposite sides up and down | No contact with the body, axles, links or springs |
| Moving parts: 150 positions of flags, water, plant and carpet roll inside the limits above | No contact with the body or each other |
| Drivers: all ten, every frame of both cockpit clips | Both hands on the wheel, nothing else touches |
| Weapons: every part in every place, through its clips, then all 2,543,728 sets of six | Every set fits. 20,000 random sets chosen the way the game does it: none without a place |
| Driver's view, with the limits from `car-places` | No place hides more than 45% of the driver's view or 25% of the road |
| Water tank: the real tank with its doors open, all three damage states, without weapons | Clear at 1 m off centre and at 10° crooked |
| The same tank with all weapons on, every part in every place at once | Clear in the middle and 5 cm to each side. Without the swing of the tsunami flippers and the swordfish saws |
| The planned 4.5 × 3.2 m doorway, without weapons | 1.05 m free on each side and 1.32 m above, up to 22° crooked |
| Surfboard: every clip with the finished limo on it | Never touches the car, loops close, GLB and .blend match |
| Ghost: every clip in every GLB, with the real wheels under it | Wheels never come through the cloth |

## Different from the design

- Wheels at ±2.15 m instead of −2.25 and 2.05, so that the steering has room and front and rear can share their parts.
- 2.40 m wide over the mirrors instead of 2.30, and 6.56 m long instead of 6.60.
- New ideas: the smile with the gold tooth, star sunglasses as headlights, the selfie statue, the hidden star, the plant as bodyguard, the texts, the candelabra and the needle.

## Known limits

- Not tried in Unreal.
- The steering wheel does not turn, because the drivers' hands are fixed to it, the same as in the buggy.
- The tsunami flippers and the swordfish saws swing wider than the tank's door on every car, this one too. Fold or hide them in the garage.
- The driver sits low behind a tall gold frame, which crosses some faces when you look from the front.
- The gauges are small. Their words are only for close-ups.
- `Famous` is mostly under water, so from low angles you see the cap and the snorkel only.
- The burrito is one stiff model. It does not unroll by itself.

## Rebuild

Run from `source`. `BLENDER=python3` works too, with `bpy` 5.3 installed.

```sh
python maps.py                                  # signs and decals, only for new art
./run.sh look.py front tub cab                  # builds without baking, for a quick look
./run.sh package.py                             # bakes and writes the .blend and .glb files, 8 minutes on four cores without a graphics card
./run.sh test.py wheels stretch-limo.glb F      # also wheels R, parts, drivers, glb, garage 0, 1, 2, 0w, 1w, 2w
./run.sh weapons.py sweeps                      # then shapes, car, fit and write: the places
./run.sh board.py package                       # then check
./run.sh ghost.py drape                         # then package and verify
./run.sh icon.py                                # the sticker for the menus
./run.sh shots.py coast 100 18                  # one picture per run
```

The build reads the cockpit from `hero-buggy` and scripts from `car-places`, `car-boards` and `more-ghost-cars`. Everything is original work, with no downloaded models, textures or generated images.
