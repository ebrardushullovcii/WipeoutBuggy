# Fetch · the tow truck

The fourth vehicle: an old blue tow truck with the soul of a hound. He belongs to **Lost & Hound Beach Towing**, and his only employee is the dachshund in the kennel under the crane. One front fender came from another truck. It was still wet when the dog walked over it, so his orange paw prints run across the hood and over the haunch, all the way home. The bumper is a bone he won't give back. On the hook hang the shorts of the last customer.

The face is only a hint: headlamps under tired lids, a grille with hanging lips, a tow strap in the corner of the mouth, and side mirrors that hang like ears.

![Fetch next to the buggy](renders/hero.png)

| | |
|---|---|
| Files | `tow-truck.blend` is the master, with textures packed. `tow-truck.glb` is ignored by Git |
| Size | 3.26 m wide, 5.88 m long, 2.95 m high. The hook hangs at the very back |
| Triangles | 97,362 in 49 meshes |
| Materials | 6: `Truck_Body`, `Truck_Running`, three small glowing ones for the lamps, and `Truck_Digits` for the counter |
| Textures | Body: 4096 paint, 2048 ORM and normal. Running gear: 2048 paint, 1024 ORM and normal. Digits: 1800 × 256. In ORM, green is roughness and blue is metal |

One unit is one metre, Z is up, it faces −Y, and the origin is on the ground between the axles. All numbers below are Blender axes, with +X on the truck's left.

**The GLB on the PC,** from this folder:

```sh
blender -b tow-truck.blend --factory-startup --python-exit-code 1 -P source/export.py
```

It needs nothing else and stops with an error if a part is missing.

## For the game code

`source/place.py` has everything here as working code: `pose()` moves every part, `hammer(t)` is the trick.

- **Names match the buggy's files:** `Wheel_FL` and so on, with FL and RL at −X. `Caliper_*` steers and rides with its wheel but does not spin. Each wheel has `radius_m`. Every rear wheel is a pair of tyres in one mesh.
- **Do not merge everything else into the body.** Only `Body` and `Cockpit` are fixed.

| Wheels | Front | Rear |
|---|---|---|
| Centre | (±1.10, −1.56, 0.62) | (±1.14, 1.56, 0.70) |
| Radius | 0.62 | 0.70 |
| Steering | up to 28° | none |

**Travel:** 0.20 m up and 0.25 m down from normal ride height, 0.45 m in all. `lift` is how far a wheel has moved up.

| Part | How it moves |
|---|---|
| `Axle_F`, `Axle_R` | Up by the average `lift` of its two wheels, and tilted about Y by atan((left − right) ÷ distance between the wheels), where left is the wheel at −X |
| `Spring_*` | Sits at the top eye, aims local −Z at the bottom eye and stretches along local Z: distance ÷ 0.660 |
| `ShockTop_*` | Same place and aim as the spring, never stretched |
| `ShockRod_*` | Sits at the bottom eye with the same rotation, never stretched |
| `Link_*`, `Shaft_*` | Sit at the chassis end, aim local −Z at the axle end and stretch along local Z |

| Point | Front | Rear |
|---|---|---|
| Spring, top eye, on the body | (±0.53, −1.44, 1.30) | (±0.53, 1.44, 1.32) |
| Spring, bottom eye, on the axle | (±0.51, 0.12, 0.02) from the axle centre | (±0.51, −0.12, 0.02) |
| Link, chassis end | (±0.34, −0.66, 0.66) | (±0.34, 0.66, 0.66) |
| Link, axle end, from the axle centre | (±0.46, 0.08, −0.12) | (±0.46, −0.08, −0.12) |
| Shaft, gearbox end | (0, −0.58, 0.70) | (0, 0.58, 0.70) |
| Shaft, axle end, from the axle centre | (0, 0.36, 0.01) | (0, −0.36, 0.01) |

### The crane

Each part is parented to the one before it, so turning one carries the rest along: `Slew` → `Boom` → `Hang_1` → `Hang_2` → `Hook` → `Shorts`.

| Part | Pivot | How it moves |
|---|---|---|
| `Slew` | (0, 0.95, 2.05) | Turns the crane about Z, up to 15° each way |
| `Boom` | (0, 0.95, 2.20) | About X, −4° to +6°. Let it nod on landings |
| `Hang_1`, `Hang_2`, `Hook` | (0, 2.905, 2.70), (…, 2.19), (…, 1.68) | The chain: two pieces and the hook, each a pendulum. Undo the boom's angle so it hangs straight down |
| `Slack` | from the drum to the tip | The loose chain on top. Swing it about its own Y, scale it along its own Z: 1 normal, 0.5 pulled tight, 1.5 loose. Below 0.5 the links look like wire |
| `Winch`, `Sheave` | their axles | Turn about X while anyone is on the chain, with `tow_truck_winch_loop` |
| `RamTop`, `RamRod` | post (0, 1.10, 1.90) and boom (0, 1.72, 2.27) | Aim at each other, like the shocks |
| `Beacon_L`, `Beacon_R` | in the lamps | Mirrors, spin about Z |
| `Shorts` | (0.19, 2.905, 1.27) | Hang from the hook's tip |

**Limits for the hook:** 15° sideways, 8° while something stands on the tail step, 35° back when driving, 3° forward. When crane or chain are off to one side, it never swings forward.

**Small things that wobble:** `Ear_L`, `Ear_R` (mirrors, about Y, 0 to 70° outwards), `Tongue` (tow strap, about X and Y), `Tag` (about Y).

**The counter:** `Count_10` and `Count_1` each show one digit of `Truck_Digits`. Shift U by 0.1 per digit, each mesh on its own.

### Sixteen surfers on the chain

- `Chain_Start` is on the hook and moves with it. `Chain_Roller` is the bar over the counter, for the dachshund's own chain.
- `Trail_01` to `Trail_16` are the places behind the truck, in the order to fill them. They are on flat ground, so drop each to the real ground, and let the back rows follow the truck's path instead of turning with it.
- Run one main chain from `Chain_Start` down the middle, with a knot 1.5 m in front of every row, and a short chain from the knot to each surfer. `Chain_Meter` from `more-weapons` fills both. `Surfer_Dragged` and `Breaker_Dragged` move towards +Y, seat first, so turn them with their seat to the knot.

| Metres behind the origin (Y) | X |
|---:|---|
| 5.4 | −1, 1 |
| 7 | −2.1, 0, 2.1 |
| 8.7 | −3, −1, 1, 3 |
| 10.5 | −2.1, 0, 2.1 |
| 12.2 | −3, −1, 1, 3 |

![A full chain](renders/chain.png)

### The hammer throw

`hammer(t)` returns the pose for the trick, `t` from 0 to 1, about 1.6 s. The game turns the whole truck about Z.

| t | What happens |
|---:|---|
| 0 to 0.15 | Winds up slowly the other way, the boom lifts |
| 0.15 to 0.75 | Two and a half turns. The boom ducks and braces, the chain comes up to 80°, mirrors, strap and tag fly out |
| 0.75 | **Lets go.** Everyone on the chain flies off |
| 0.75 to 1 | The boom springs up, the empty chain whips back, the winch reels in |

The trail places turn with the truck. Lift the surfers off the ground from about 0.35.

![Just before it lets go](renders/hammer.png)

## Drivers

Put any driver at `Spot_Driver`, (0, −0.10, 0.32), with no rotation and no scale, and play the same seated pose and driving loop as in the buggy. The seats, wheel, dash and belts are the buggy's own. The new cab keeps to the lines of the buggy's cage.

## Weapon places

The dachshund has a porch of his own under the crane that no other weapon uses. Hips and front fenders are spare places for others when their own weapon isn't on board. All of them are in the blend as `Spot_*`, with `_2`, `_3` and so on for the spare ones, and in `places.json` with what blocks what.

**How to use it:** give each part its first place that nothing blocks. If a new part finds no place, move the others. `solve()` in `source/sets.py` is the whole rule, and there is always an answer.

| Part | X | Y | Z | Turn about Z | First place | Spare places |
|---|---:|---:|---:|---:|---|---|
| `WaveTaps` | ±1.02 | 0.02 | 0.855 | 0° | Both side steps | – |
| `ChumBucket` | 1.22 | 2.7 | 0.65 | 180° | Tail step | left hip, right hip, left front fender, right front fender |
| `BeachBlaster` | 0 | −0.12 | 2.425 | 0° | Roof | hood, left hip, right hip, left front fender, right front fender |
| `Mortar` | 1.14 | 1.5 | 1.83 | 0° | Left hip | – |
| `DuckDispenser` | −1.14 | 1.5 | 1.83 | 0° | Right hip | – |
| `Catcher` | 0 | −1.45 | 1.62 | 0° | Hood | roof, left hip, right hip, left front fender, right front fender |
| `WhaleSignal` | 1.02 | −1.7 | 1.69 | 0° | Left front fender | – |
| `Washer` | 0 | −0.12 | 2.425 | 0° | Roof | passenger seat, left hip, right hip, left front fender, right front fender |
| `Tuba` | −1.02 | −1.7 | 1.69 | 32° | Right front fender | – |
| `Rex` | 0 | −1.45 | 1.62 | 0° | Hood | roof, left hip, right hip, left front fender, right front fender |
| `HotSauce` | −1.16 | 2.6 | 0.745 | 0° | Tailpipe | – |
| `Speakers` | 0 | −1.45 | 1.62 | 0° | Hood | roof, left hip, right hip, left front fender, right front fender, tail step |
| `Podium` | 0 | −1.45 | 1.62 | 180° | Hood | roof, left hip, right hip, left front fender, right front fender, tail step |
| `Kennel` | 0 | 1.66 | 1.32 | 180° | His own porch, under the boom | – |
| `Octopus` | 0 | −0.12 | 2.425 | 180° | Roof | hood, left hip, right hip, left front fender, right front fender |
| `Arcade` | 1.22 | 2.7 | 0.65 | 0° | Tail step | passenger seat, left hip, right hip, left front fender, right front fender |
| `Tub` | 1.22 | 2.7 | 0.65 | 0° | Tail step | hood, left hip, right hip, left front fender, right front fender |
| `FryBox` | 1.22 | 2.7 | 0.65 | 0° | Tail step | roof, left hip, right hip, left front fender, right front fender |
| `Toolbox` | 1.22 | 2.7 | 0.65 | 0° | Tail step | passenger seat, left hip, right hip, left front fender, right front fender |
| `PinballMachine` | 0 | −0.52 | 2.47 | 0° | Whole roof | – |
| `TsunamiFlippers` | 0 | −0.35 | 0.15 | 0° | Both side steps | – |
| `SharkWasher` | 0 | −0.12 | 2.425 | 0° | Roof | tail step, left hip, left front fender |
| `BathTub` | −1.14 | 1.5 | 1.83 | 180° | Right hip | – |
| `RexMortar` | 1.14 | 1.5 | 1.83 | 0° | Left hip | – |
| `SauceDancer` | −1.16 | 2.6 | 0.745 | 0° | Tailpipe | – |

- Hide every `*_RoofArms`, `*_BumperArms` and `*_HitchArms`. The truck has a flat spot everywhere.
- `WaveTaps` are two parts, left and right.

## What was tested

All of them ran on the GLB after importing it into Blender 5.3 again. After crane, water tank and weapons had passed, only the window pillars were made thinner. The other tests ran again on that final version.

| Test | Result |
|---|---|
| Export: every part, its triangles and its place against the .blend | The same |
| Wheels: 84 positions, full travel and full steering, also with opposite sides up and down | No contact with the body, axles, links or springs |
| Drivers: all ten, every frame of both cockpit clips | Both hands on the wheel, nothing else touches |
| Crane: 122 positions inside the limits above, and the whole hammer throw | Hook, chain, boom and mirrors touch nothing |
| Water tank: the real tank with its doors open, 1 m off centre and 10° crooked, truck without weapons. One damage state on the GLB, all three on the build before the bake | Clear |
| The planned 4.5 × 3.2 m | 0.62 m free on each side and 0.25 m above, up to 15° crooked |
| Weapons: every part in every place, through all its clips, against the truck, ten drivers, moving wheels and crane, and each other. Then all 92,172 sets of six | Every set fits, super weapons included |

## Known limits

- `tow-truck-lighter.blend` has the same truck with lighter versions for further away, 33,300 and 10,077 triangles. `python source/lighter.py -- tow-truck` makes it from the big one, and it's the file the game imports. See [docs/trucks.md](../../docs/trucks.md).
- Steering does not turn the steering wheel, because the drivers' hands are fixed to it, the same as in the buggy.
- With weapons on the roof he is up to 3.95 m high, too high for 4.5 × 3.2 m. Weapons were not tested in the real tank.
- The kennel's kick when it fires, the dog's return and the start of the arcade's small saucer were left out of the weapon test, as on the buggy.
- From straight behind you look along the boom, so chain and hook do most of the talking there.
- The tyres are the closest thing to Cannonball's: big, black and lettered.
- In `hammer.png` the loose chain on top is squashed too flat. The pose in the code is already corrected.
- `chain.png` was rendered just before the window pillars got thinner, and its sixteenth surfer is cut off at the bottom.

## Rebuild

Run from `source`, or `blender -b --factory-startup --python-exit-code 1 -P script.py -- args`. On the shared PC, put the line for heavy jobs in front.

```sh
python maps.py                                   # decals, only for new art: Pillow and Windows fonts
./run.sh look.py nana kennel hero chase          # builds without baking, for a quick look. view.py renders more of it
./run.sh package.py                              # bakes, then writes the .blend and .glb, about 5 minutes
./run.sh respot.py                               # new weapon or chain places without a new bake
./run.sh test.py wheels                          # also crane, glb, garage tow-truck.glb 0, drivers tow-truck.glb nana-nitro,big-tuna
./run.sh sweep.py && python slim.py              # once: measures every weapon part and driver
./run.sh fit.py && python sets.py                # weapon places, then all sets of six
./run.sh shots.py hero 100 40 renders            # one picture per run. Also side, behind, hammer, chain, weapons, weapons-back, driversA, driversB
```

The build reads the buggy's cockpit from `hero-buggy`. The modelling kit comes from `monster-truck`. Everything is original work, with no downloaded models, textures or generated images.
