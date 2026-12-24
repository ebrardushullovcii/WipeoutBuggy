# Not A Duck · the swan pedal boat

A rental swan from the lake that nobody ever brought back. Its side says NOT A DUCK and RETURN BY 5 PM. The board at the back says DUE BACK 1987. It drives on tiny furniture wheels, its pedals spin by themselves far too fast, and it takes all of this personally.

![The swan next to the buggy](renders/hero.jpg)

| | |
|---|---|
| Files | `swan-boat.blend` is the master, with textures packed. `swan-boat.glb` is ignored by Git and made by `source/export.py` |
| Size | 2.58 m wide with folded wings, 5.31 m long with the tow rope, 3.07 m high with the crown. The hull alone is about 4.7 m long. Wings open: 6.0 m wide |
| Triangles | 97,104 in 25 meshes. 12 weapon racks add 13,660 all together, and only the ones in use are shown |
| Far away | `swan-boat-lods.blend`: `Name_LOD1` 36,962 triangles, `Name_LOD2` 12,147. Same pivots, UVs and material names, so they use the textures of the master |
| Materials | `Swan_Body`, `Swan_Running`, `Swan_Racks`, and two that glow: `Swan \| Lamps`, `Swan \| Tail lamps` |
| Textures | Body: 4096 paint, 2048 ORM and normal. Running gear: 2048 and 1024. Racks: 1024 and 512. In ORM, green is roughness and blue is metal |

One unit is one metre, Z is up, it faces −Y, and the origin is on the ground between the axles. All numbers are Blender axes. Like in the buggy's files, `L` is at −X and `R` at +X.

**The GLB,** from this folder:

```sh
blender -b swan-boat.blend --factory-startup --python-exit-code 1 -P source/export.py
```

![Face](renders/face.jpg)

## For the game code

`source/place.py` has everything here as working code: `pose()` moves every part, `takeoff(t)` is the trick, `RANGE` holds the limits below. There are no bones. Hang the parts under each other as in the table.

### Wheels

| | Front | Rear |
|---|---|---|
| Centre | (±0.72, −1.32, 0.26) | (±0.72, 1.32, 0.26) |
| Radius, `radius_m` on each wheel | 0.26 | 0.26 |
| Steering | up to 28° | none |

**Travel:** 0.12 m up and 0.14 m down. `Caliper_*` is the fork. It steers and rides with its wheel but doesn't spin. There are no springs, because furniture has none. Mass: 700 kg in the design.

### Moving parts

| Part | Sits on | Pivot | How it moves |
|---|---|---|---|
| `Neck_1` | the car | (0, −1.727, 1.671) | Turns 16° each way about Z, nods 9° about X |
| `Neck_2` | `Neck_1` | (0, −1.663, 1.958) | 16° each way, nods −8° to 13° |
| `Neck_3`, the head | `Neck_2` | (0, −1.550, 2.224) | 28° each way, nods 14°, tilts 16° about Y |
| `Beak` | `Neck_3` | (0, −1.87, 2.535) | Opens 26° about X |
| `Lid_L`, `Lid_R` | `Neck_3` | (±0.148, −1.812, 2.672) | 0° is insulted, 55° shut, −25° shocked. The axis is in `pose()` |
| `Crown` | `Neck_3` | (0, −1.625, 2.815) | Wobbles 16° about X and Y |
| `Wing_L`, `Wing_R` | the car | (±1.142, −0.40, 1.00) | See below |
| `WingTip_L`, `WingTip_R` | the wing | (±0.92, −0.03, 0) in the wing's space | Bends 24° up and down |
| `Pedals` | the car | (0, −0.68, 1.235) | Turns about X, always |
| `Tail` | the car | (0, 1.62, 1.25) | Wags 18° about Z, lifts 16° about X |
| `Sign` | the car | (−0.19, 2.245, 1.06) | Swings 13° sideways and 30° back |
| `Rope` | the car | (0.25, 2.15, 0.62) | Drags behind, 22° each way about Z |

`Body` and `Cockpit` are fixed. Don't merge the rest into them.

**Wings:** `out` swings them away from the body like a door, 0 to 90°. `flat` then lays them down, 0 to 90°. `flap` lifts them −22 to 34°, and `bend` lifts the tip on top of that. Open them in that order and close them in the opposite one, then nothing touches. `WINGS` lists the tested poses.

![Wings open](renders/wings-open.jpg)

**What makes it alive:**

- The pedals turn all the time, about twice per second when standing and five times at top speed. No driver touches them.
- The neck looks into a curve a moment too late, and the head keeps looking at whoever is next to it.
- Lids at 0 most of the time, with a slow blink. −22 in the air and after a crash.
- Crown, sign, tail and rope lag behind the car.

### The neck in the player's view

Measured with the camera numbers in the game, on flat ground. Surfers are counted across 6 m of road, straight ahead.

| Camera | Screen behind neck and head | Road behind them | Surfers behind them |
|---|---:|---:|---|
| Far and high, the usual one | 0.2% | 3 to 4% | 3 to 8% up to 10 m, none from 15 m on |
| Closer and lower | 0.6% | 6% | 5 to 18% up to 30 m, none at 50 m |

So the usual camera needs nothing. If the closer one should get a see-through neck, no new part is needed: fade `Neck_1`, `Neck_2`, `Neck_3`, `Beak`, `Lid_L`, `Lid_R` and `Crown` together and leave `Body` alone. `Body` is closed under the neck, so there is no hole. The crown uses `Swan_Running` and the other six `Swan_Body`, like the hull, so set the faded paint on these seven parts only.

### The trick: Ugly Takeoff

`takeoff(t)` returns the pose, `t` from 0 to 1 over 3 seconds. The game lifts the car.

| t | What happens |
|---:|---|
| 0 to 0.18 | Wings swing out and lie down, eyes and beak open |
| 0.16 to 0.82 | Five flaps, never quite together. The glide at about 3 m. The wind pushes surfers up to 9 m to both sides |
| 0.74 to 0.93 | The flapping dies, it drops onto its bum |
| 0.90 to 1 | Wings fold. It slides 10 m, with its nose up by about 12° |

At the lowest beat the tips reach the ground if the car stands on it, so start flapping once it is in the air. There is no blast on landing, that belongs to the monster truck.

![Ugly Takeoff](renders/takeoff.jpg)

![The trick from the front](renders/moves.jpg)

### Places on the car

| Empty | Place | For |
|---|---|---|
| `Spot_Driver` | (0, 0.22, 0.24) | All ten drivers, no rotation, no scale, the seated pose and driving loop of the buggy. Seat, belts and steering wheel are the buggy's |
| `Spot_Aerial` | (0.76, 1.14, 1.62) | The small aerial, on the chrome hoop |
| `Spot_Beak` | (0, −2.40, 2.49) | Tip of the beak, moves with the head. For the honk |

## Weapons

The swan does what the motorcycle does: weapons are drawn **0.62 times** as big, and they stand on racks that only show while they are used. The racks are `Rack_*` in the .blend, hidden.

**How to use `places.json`:** give each part its first place that no other part blocks. If a new part finds none, move the others. There is always an answer. `needs` lists the racks to show, and `each` lists the places of parts that come in twos or fours.

| Place | Rack | Parts that fit | First place of |
|---|---|---:|---:|
| Shelf above the tail | `Perch` | 37 | 22 |
| Passenger seat | `Seat` | 28 | 10 |
| In front of the bow | `Nose` | 37 | 3 |
| Bow, left and right | `Nose_L`, `Nose_R` | 36 | 2 |
| Beside the neck, left and right | `Cheek_L`, `Cheek_R` | 36 | – |
| Beside the tail, left and right | `Hip_L`, `Hip_R` | 36 | – |
| Behind the stern, left and right | `Stern_L`, `Stern_R` | 36 | – |
| Roof rack | `Roof` | 37 | – |
| Bow sides, stern sides, wheels, headlights | none | `WaveTaps`, `TsunamiFlippers`, `SawFish`, `Ant_L` | 4 |

Rack names carry `L` at −X like the rest of the files. The place names in `places.json` are for people and say left as the driver sees it.

Nothing stands where the wings open. Hide the parts' own arms, as on the motorcycle.

![Six weapons at once](renders/weapons.jpg)

![All racks at once, which never happens in the game](renders/racks.jpg)

## Surfboard

![The frog](renders/frog.jpg)

A lily pad with a pink rim, a lotus on the nose, and a frog in the notch who was sleeping there and now holds on for his life. The swan looks away from him: turn the neck by about (4, 6, 24)° while surfing.

- `swan-boat-board.blend` and `swan-boat-board-lods.blend`, made with the tools and rules of [`car-boards`](../car-boards). Same bones, same four clips: `Board_Flip_Out`, `Board_Surf`, `Board_Land`, `Board_Fold_In`.
- Three bones more: `frog`, `frog.L` and `frog.R`. They are already in the clips.
- `swan-boat-board.json` has the row for `car-boards.json`. The wheels stand 0.177 m above the water.
- 20,179 triangles, then 12,010 and 3,348. The wake is the same stand-in as on the other boards.

![The board from the front](renders/board-front.jpg)

## Ghost

![The ghost](renders/ghost.jpg)

The neck turns the sheet into a giant sock puppet with a sewn mouth. The eyes sit on the head, and the crown stays on top, because a ghost can still be royal. `swan-boat-ghost.blend` follows [`more-ghost-cars`](../more-ghost-cars): root `Ghost_SwanBoat`, clips `Ghost_Appear`, `Ghost_Drift`, `Ghost_Boo` and `Ghost_Vanish`, and the empty `Puff_Spot_SwanBoat`. Show the swan's four wheels below it. 8,359 triangles, then 2,954 and 1,023. `GhostCrown_SwanBoat` is its own mesh and new, the other ghosts have none.

## What the game has to do

1. **`data/cars.csv`:** `Swan`, Swan pedal boat, `RubberDuckArmy`, 4500. Health 95, TopSpeed 15.5, Acceleration 8, BoostSpeed 20, BoostAcceleration 12, BoostSeconds 2.4, TrickBoost 1.1, DriftBoost 1.1, JumpPower 1.1, Damping 0.8, SoftGroundSlowdown 2.2, SoftGroundGrip 0.8, BrakePower 0.7, CornerGrip 0.7, RamDamage 10, RamMinSpeed 5, RamSlowdown 0.9, RamDamageTaken 0.9, RepairTime 1.4, PickupRadius 7. The rest like the buggy.
2. **`data/car_extras.csv`:** Water, 1.4, `LongNeck` 0.2 / 35 / 0, `UglyTakeoff` 14 / 3 / 9 / 0.3 / 0.02 / 0, Ready False.
3. **New code:** its own speed on water, 15% above its speed on land, and no sinking when it slows down. The glide of the trick. `LongNeck` for the towers. The racks from `needs`, and weapons at 0.62.
4. **Import:** a line in `CARS` in `Tools/export_cars.py`, a place in `$cars` in `Tools/Import-Art.ps1`, a `Make…` function in `CarModels.cpp`, an engine row in `art/sound/engines.csv`, a row in `data/garage_stats.csv`.
5. **Sounds it needs:** squeaky furniture wheels, a rattling pedal chain, an insulted honk, wings like a wet tent, and fiberglass sliding on sand.
6. **Still missing:** its stickers for `art/icons`.

### Worth a line in the F1 menu

- Drive the swan, and drive it on water
- Ugly Takeoff now
- Wings open and shut, by slider
- Swan face: insulted, shut, shocked, honk
- Pedal speed
- All racks on
- Six weapons at random, places from `places.json`
- Board out, land and in, with the frog
- Ghost swan

## More pictures

[Whole](renders/whole.jpg) · [side](renders/side.jpg) · [back](renders/back.jpg) · [chase camera](renders/chase.jpg) · [bow](renders/bow.jpg) · [stern](renders/sign.jpg) · [bench](renders/pit.jpg) · [pedals](renders/pedals.jpg) · [wing](renders/wing.jpg) · [wheel](renders/wheel.jpg) · [shocked face](renders/profile.jpg) · [board from behind](renders/board.jpg) · [ghost from behind](renders/ghost-back.jpg) · [lighter versions](renders/lods.jpg)

## What was tested

All of it on the finished file. The export came back from a GLB import with every part in place.

| Test | Result |
|---|---|
| Wheels: 42 positions, full travel and full steering | Touch nothing |
| Wings, neck, beak, lids, crown, tail, sign, rope: 101 poses, with the corners of all ranges and the whole trick | Touch nothing |
| Ten drivers, all 51 frames of the driving loop | Both hands on the wheel in every frame, nothing else touches |
| Water tank: the real one in all three damage states, 1 m off centre and 10° crooked, without weapons | Clear. 0.96 m free on each side, 0.13 m above the crown |
| Weapons: 41 parts in 433 places, against swan, drivers and each other, then all 2,543,728 sets of six | Every set fits |
| View: the worst part hides 20% of the road and 41% of the driver's view | Inside the 25% and 45% of `car-places` |
| Board: all checks of `car-boards` | Good |
| Ghost: loop closes, at most four bones on a corner, three GLBs come back whole | Good |

## Different from the design

- **Wheels:** radius 0.26 instead of 0.32 and closer together, 0.72 instead of 0.85. That keeps them comically small and the hull clean.
- **Longer:** the hull is 4.7 m instead of 4.4, and the rope and rub rail stick out further.
- **My own ideas:** DUE BACK 1987, NO REFUNDS on the bench, DO NOT FEED THE DRIVER, the broken rental timer, the crown, the eyelids, the chrome hoop, the rub rail, the number 13, and the frog's panic.

## Weak spots

- **Not tried in Unreal.** Collision shapes aren't done.
- **Neck in the closer camera:** in "Closer and lower" it hides up to about 18% of the surfers straight ahead. See below.
- **RETURN BY 5 PM** bends over the shoulder of the hull. From the front, its top line is hard to read.
- **Wing joint:** where the arm meets the feathered tip, a fold is visible from close up when the wings are shut.
- **With weapons on the roof rack** it is higher than the water tank's door. Weapons weren't tested in the tank.
- **Steering** doesn't turn the steering wheel, because the drivers' hands are fixed to it, the same as in the buggy.
- **Ghost:** the cloth bunches up at the front hem.
- **LOD2** loses its pupils, the balls on the crown and the headlight grilles. It is meant for about 60 m and more, which is a guess. The textures inside the LOD file are small copies for a look, so its lettering is blurry there.

## Rebuild

Run from `source` with Blender's Python, or `blender -b --factory-startup --python-exit-code 1 -P script.py -- args`. It needs `tow-truck`, `hero-buggy`, `car-places`, `car-boards`, `more-ghost-cars`, `last-weapons` and the weapons next to it.

```sh
python maps.py                        # the decals, only for new art
python look.py hero face big          # builds without baking, for a quick look
python package.py                     # bakes, writes the .blend and .glb, 7 minutes on four processor cores
python lods.py
python test.py wheels swan-boat.blend F        # also: wheels … R, moves … wings|rest, drivers … nana-nitro,pinchy, garage … 0|1|2, glb swan-boat.glb
python places.py shapes swan-boat.blend && python places.py look 0 1 && python places.py fit && python places.py write
python board.py && python board.py check
python ghost.py drape && python ghost.py && python ghost_check.py
python shots.py hero 100 32 out       # one picture per run, the names are at the top of the script
```

Everything is original work, with no downloaded models, textures or generated images.
