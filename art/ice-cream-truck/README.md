# Sundae Driver · the ice cream truck

The fifth vehicle: a waffle hot rod dipped in strawberry sauce. Its front bumper is a banana with a GENUINE BUMPER sticker, its tires are chocolate doughnuts, and its lamps are ice cream cones and cherries. The door promises 99 flavors, all sold out.

**The music.** An organ of eight waffle cones stands on the back. Every note throws its scoop into the air and catches it again. A drum with sprinkles for pins turns in front of it.

**The joke.** The sign says FREE ICE CREAM. A little sign underneath says TOMORROW. So the queue never ends, and NOW SERVING counts how long it is.

![Sundae Driver](renders/hero.png)

| | |
|---|---|
| Files | `ice-cream-truck.blend` is the master, with textures packed. `ice-cream-truck.glb` is ignored by Git |
| Size | 3.77 m wide at the outer cones, 5.69 m long, 2.71 m high |
| Triangles | 99,400 in 43 meshes |
| Materials | 5: `Ice_Body`, `Ice_Running` and three small glowing ones for the lamps |
| Textures | Body: 4096 paint, 2048 ORM and normal. Moving parts: 2048 paint, 1024 ORM and normal. In ORM, green is roughness and blue is metal |

One unit is one metre, Z is up, it faces −Y, and the origin is on the ground between the axles. All numbers below are Blender axes, with +X on the truck's left.

**The GLB on the PC,** from this folder:

```sh
blender -b ice-cream-truck.blend --factory-startup --python-exit-code 1 -P source/export.py
```

## For the game code

- **Names match the buggy's files:** `Wheel_FL` and so on, with FL and RL at −X. `Caliper_*` steers and rides with its wheel but does not spin. Each wheel has `radius_m`: 0.50 in front, 0.66 at the back.
- **Only `Body` and `Cockpit` are fixed.** Everything else moves, so do not merge it into the body.
- **Wheel centres:** (±1.08, −1.55, 0.50) and (±1.17, 1.50, 0.66).
- **Travel:** 0.20 m up, 0.25 m down. **Steering:** up to 32° in front.

`source/place.py` has all of this as working code, in `pose()` and `music()`.

### The organ

| Part | How it moves |
|---|---|
| `Scoop_1` to `Scoop_8` | Low note to high note, big cones to small ones. For each note, out of the cone along its own Z for 0.05 m, then straight up to 0.30 m and back within 0.42 s. Then a small wobble of 0.045 m |
| `Drum` | Turns about X, once per round of the tune |
| `Reel_1` to `Reel_3` | Hundreds, tens and ones of NOW SERVING, as the player reads them from behind. +36° about X per digit, 0 when not turned |
| `Tomorrow` | The small sign. Swings about X |
| `Banana` | Nods about X, up to 14° on hard landings |

`tune.json` has every note with its time, scoop and pitch. The first six notes are the bell tune the truck already plays in the garage (`pick_car`). The rest is an answer to it. The jumps can stop while the music is off: the scoops rest in their cones.

### Suspension

`lift` is how far a wheel has moved up from normal ride height.

| Part | How it moves |
|---|---|
| `Axle_F`, `Axle_R` | Up by the average `lift` of its two wheels, tilted about Y by atan((left − right) ÷ 2.16) in front and ÷ 2.34 at the back, where left is the wheel at −X |
| `Spring_*` | Sits at the top eye, aims local −Z at the bottom eye and stretches along local Z: distance ÷ 0.62 |
| `ShockTop_*`, `ShockRod_*` | Same line, at the top and the bottom eye, never stretched |
| `Link_*`, `Shaft_R` | Sit at the chassis end, aim local −Z at the axle end and stretch along local Z |

| Point | Front | Rear |
|---|---|---|
| Spring, top eye, on the body | (±0.50, −1.55, 1.19) | (±0.62, 1.50, 1.36) |
| Spring, bottom eye, from the axle centre | (±0.50, 0, 0.07) | (±0.62, 0, 0.08) |
| Link, chassis end, on the body | (±0.34, −0.78, 0.56) | (±0.36, 0.72, 0.56) |
| Link, axle end, from the axle centre | (±0.44, 0.06, −0.05) | (±0.50, −0.09, −0.08) |
| Shaft | – | (0, 0.74, 0.60) to (0, −0.30, 0.02) from the axle centre |

Links are 0.72 m long unstretched, the shaft 0.50 m.

## Drivers

Put any driver at `Spot_Driver`, (0, 0.42, 0.22), with no rotation and no scale, and play the same seated pose and driving loop as in the buggy. The seat, wheel, dash and belts are the buggy's own, and the cage around the driver follows the same lines.

## Weapon places

Any six weapons fit together. `source/places.py` tried all 298,042 possible sets of the 28 parts, super weapons included, on real triangles and through all their clips. No part touches another, any of the ten drivers, the moving wheels, the banana or a jumping scoop.

`places.json` has every place with what blocks it, for the game. Give each part its first place that nothing blocks. If a new part finds no place, move the others. In the .blend the places are `Spot_<part>_1`, `_2` and so on.

| Part | First place | X | Y | Z | Turn | Others |
|---|---|---:|---:|---:|---:|---|
| `Speakers` | Deck behind the seats | 0 | 1.63 | 1.43 | 0° | hood, front |
| `WaveTaps` | Both running boards | 1.06 | −0.06 | 0.70 | 0° | – |
| `ChumBucket` | Tow hitch | 0 | 3.00 | 0.50 | 180° | – |
| `BeachBlaster` | Roof, left half | 0.42 | 0.30 | 2.33 | 0° | hood, right rear fender, left rear fender |
| `Catcher` | Roof, right half | −0.40 | 0.40 | 2.33 | 0° | hood |
| `PinballMachine` | Whole roof | 0 | 0.20 | 2.35 | 0° | – |
| `Mortar` | Left rear fender | 1.14 | 1.44 | 1.68 | 0° | hood, left front fender |
| `RexMortar` | Left rear fender | 1.14 | 1.30 | 1.68 | 0° | hood, right front fender, left front fender, behind the spoon |
| `DuckDispenser` | Right rear fender | −1.14 | 1.47 | 1.68 | 0° | – |
| `BathTub` | Right front fender | −1.03 | −1.60 | 1.34 | 180° | left front fender |
| `WhaleSignal` | Left front fender | 1.03 | −1.60 | 1.34 | 0° | – |
| `Tuba` | Right front fender | −1.03 | −1.60 | 1.34 | 32° | left front fender |
| `Washer` | Roof, middle | 0 | 0.42 | 2.33 | 0° | passenger seat, hood, right front fender, left front fender |
| `SharkWasher` | Roof, middle | 0 | 0.42 | 2.33 | 0° | hood, right front fender, left front fender, behind the spoon |
| `Octopus` | Roof, middle | 0 | 0.42 | 2.33 | 180° | hood, right front fender, left front fender, right rear fender, left rear fender |
| `Rex` | Hood | 0 | −1.12 | 1.38 | 180° | right front fender, left front fender, behind the spoon, right rear fender |
| `Podium` | Roof, middle | 0 | 0.42 | 2.33 | 180° | hood, right front fender, left front fender, right rear fender, left rear fender |
| `Kennel` | Hood | 0 | −1.12 | 1.38 | 0° | passenger seat, roof, middle, behind the spoon, right front fender, left front fender |
| `Arcade` | Passenger seat | 0.33 | 0.46 | 1.15 | 0° | hood, behind the spoon, right front fender, left front fender |
| `Tub` | Hood | 0 | −1.12 | 1.38 | 180° | behind the spoon, roof, middle, right front fender, left front fender, right rear fender |
| `FryBox` | Hood | 0 | −1.12 | 1.38 | 180° | behind the spoon, roof, middle, left front fender, right front fender, right rear fender, left rear fender |
| `Toolbox` | Passenger seat | 0.33 | 0.40 | 1.18 | -90° | behind the spoon, hood, right front fender, left front fender |
| `Flamingo` | Roof, middle | 0 | 0.42 | 2.33 | 180° | hood, behind the spoon, right front fender, left front fender |
| `HotSauce` | Right exhaust | −1.02 | 2.70 | 0.64 | 0° | left exhaust |
| `SauceDancer` | Right exhaust | −1.02 | 2.70 | 0.64 | 0° | left exhaust |
| `Snowman` | Left exhaust | 1.02 | 2.70 | 0.64 | 0° | right exhaust |
| `SawFish` | All four hubs | 0 | 0 | 0 | 0° | – |
| `Ant_L`, `Ant_R` | Both headlights | 0.63 | −2.30 | 1.15 | 0° | – |
| `TsunamiFlippers` | Both running boards | 0 | −0.02 | 0.18 | 0° | – |

- The loud speakers come with the truck, so they get the best place: right behind the seats, in front of the organ.
- `SawFish`: one per wheel, 1.23 m from the middle of the truck in front and 1.40 m at the back, at the height of the hub. It steers and rides with the wheel.
- `Ant_L` and `Ant_R` are mirrored, at the size they have on the buggy. `WaveTaps` and `TsunamiFlippers` are mirrored to both sides.
- Hide the `*_RoofArms`, `*_BumperArms` and `*_HitchArms`.

## What was tested

The first three tests ran on the GLB after importing it into Blender 5.3.1 again. The weapon test used the .blend. The tank test ran just before the last change to the body, which closed two small holes above the front springs.

| Test | Result |
|---|---|
| Wheels: 105 positions, full travel and full steering, also with opposite sides up and down | No contact |
| Organ: 64 moments of the tune | No scoop touches another scoop or the car |
| Drivers: all ten, every frame of both cockpit clips | Both hands on the wheel, nothing else touches |
| Water tank: the real tank with its doors open, three damage states | 1.6 m to spare on each side, 1.3 m with weapons. Up to 26° crooked, the most tested |
| Weapons: all 298,042 sets of six, every clip, with wheels, banana and scoops moving | Every set fits |

`ice-cream-truck-lighter.blend` has the same truck with lighter versions for further away, 33,767 and 9,367 triangles. `python ../tow-truck/source/lighter.py -- ice-cream-truck` makes it from the big one, and it's the file the game imports. See [docs/trucks.md](../../docs/trucks.md). Steering does not turn the steering wheel, because the drivers' hands are fixed to it, the same as in the buggy.

## Rebuild

Run from `source`. `run.sh` keeps Blender at low priority. On Windows, use `blender -b --factory-startup -t 3 --python-exit-code 1 -P script.py -- args` instead.

```sh
python maps.py                                   # decals and waffle, only for new art: Pillow, NumPy and macOS fonts
./run.sh look.py build                           # the model without baking, in work/raw.blend
GPU=1 ./run.sh look.py hero                      # one quick picture of it
GPU=1 ./run.sh package.py                        # bakes, then writes the .blend and .glb
./run.sh test.py wheels                          # also drivers and garage
./run.sh places.py table                         # weapon places, writes places.json
GPU=1 ./run.sh shots.py hero 100 40 renders
python readme.py                                 # this file
```

`shots.py` has more scenes that have not been rendered as finals: `back`, `side`, `face`, `organ`, `weapons`, `weapons-back`, `driver:<name>` and `queue`.

The weapon test needs the sweeps that `more-weapons/source/places.py` leaves in its `work` folder. The build reads the buggy's cockpit from `hero-buggy`. The modelling kit comes from `bosses`. Everything is original work, with no downloaded models, textures or generated images.
