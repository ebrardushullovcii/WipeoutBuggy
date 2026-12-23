# Kicker 07 · the ramp tower

> "That was a six. Again!"

A loud, proud kangaroo stunt coach. She squats over a ramp, you drive between her sneakers and fly. Her kid sits in the pouch and does all the shooting.

![Kicker with the buggy](renders/hero.jpg)

| | |
|---|---|
| Files | `ramp-tower.blend` is the master with everything packed. `parts.json` and `moves.json` are for the game. `icon.png` is the sticker |
| Size | 17.4 m to the tips of her ears, about 16 m to the top of her head. Perfect Ten reaches 26.5 m with its flames |
| Origin | On the ground in the middle of the ramp. Metres, Z up, she looks to −Y. Cars drive along Y, both ways |
| Materials | `M_Kicker_Enamel` and `M_Kicker_Glow`, on one 4096 px color map and one 2048 px roughness/metal map (green is roughness, blue is metal) |

**The GLBs on the PC.** From this folder, nothing else needed:

```sh
blender -b ramp-tower.blend --factory-startup --python-exit-code 1 -P source/export.py
```

That writes `ramp-tower.glb`, two lighter ones (`-lod1`, `-lod2`) and `ramp-tower-collision.glb`.

![Perfect Ten on the coast map, with the buggy in the air](renders/action.jpg)

## Which parts show at which tier

Names start with `KK_` for the base tower, `S1_` to `S6_` for Stunt show and `K1_` to `K6_` for Kickboxer. `_FX_` marks frozen flames and sparks. Swap those for real effects if you like, nothing is missing without them.

Start with the base parts, then apply every tier the tower owns. **A part shows only if neither path hides it.** `parts.json` also lists the finished result for all 33 allowed mixes under `visible`.

![Stunt show](renders/path-stunt.jpg)

<!-- stunt_show -->
| Tier | Looks like | Show | Hide |
|---|---|---|---|
| 1 | Springy ramp: arrows on fat red springs, and the ramp lies on springs too | `S1_Arrow_1`, `S1_Arrow_2`, `S1_Arrow_3`, `S1_Arrow_4`, `S1_Ramp` | `KK_Ramp` |
| 2 | Score cards: a crab gives a 10, a pelican a 6 | `S2_Judge_L`, `S2_Judge_R` | - |
| 3 | **Ring of fire:** a burning hoop around the gate, a cape and a stunt helmet | `S3_Cape`, `S3_FX_Flames`, `S3_Forearm_L`, `S3_Forearm_R`, `S3_Helmet`, `S3_Hoop`, `S3_UpArm_L`, `S3_UpArm_R` | `KK_Forearm_L`, `KK_Forearm_R`, `KK_Headband`, `KK_Megaphone`, `KK_UpArm_L`, `KK_UpArm_R` |
| 4 | Ooooh!: a grandstand on her back | `S4_Stand` | - |
| 5 | Stunt team: buggies on both arms and one driving down her tail | `S5_Buggy_L`, `S5_Buggy_R`, `S5_Buggy_Tail` | - |
| 6 | **Perfect Ten:** two more hoops, a glowing 10 and fireworks from her ears | `S6_EarRocket_L`, `S6_EarRocket_R`, `S6_FX_Fireworks_L`, `S6_FX_Fireworks_R`, `S6_FX_Flames`, `S6_Hoops`, `S6_Ten` | - |
<!-- /stunt_show -->

![Kickboxer](renders/path-kick.jpg)

<!-- kickboxer -->
| Tier | Looks like | Show | Hide |
|---|---|---|---|
| 1 | Better aim: a golden telescope, longer than the kid | `K1_Telescope` | - |
| 2 | Heavy coconuts: a slingshot like a tree fork and a net of coconuts | `K2_Band_L`, `K2_Band_R`, `K2_Coconut`, `K2_Fork`, `K2_Net` | `KK_Coconut`, `KK_Kid_Band_L`, `KK_Kid_Band_R`, `KK_Kid_Sling` |
| 3 | **Bowling kick:** one leg becomes a spring with a giant red shoe, cocked in the air. Two bowling pins on her back | `K3_Pins`, `K3_Shoe_L`, `K3_Spring_L`, `K3_Thigh_L` | `KK_Leg_L` |
| 4 | One-two: the other leg gets a spring and a blue shoe | `K4_Shoe_R`, `K4_Spring_R`, `K4_Thigh_R` | `KK_Leg_R` |
| 5 | Heavy bowling: iron toecaps with studs and a champion's belt | `K5_Belt`, `K5_Toecap_L`, `K5_Toecap_R` | - |
| 6 | **Golden Boot:** a huge golden boot with wings and a flame. The kid wears a small one as a hat | `K6_Boot`, `K6_FX_Flame`, `K6_KidBoot`, `K6_Wing_L`, `K6_Wing_R` | `K3_Shoe_L`, `K5_Toecap_L` |
<!-- /kickboxer -->

`KK_Card` and `KK_Card_00` to `KK_Card_10` stay hidden except during the move `score`.

## The ramp

![60 m before the ramp](renders/seat.jpg)

A smooth hump, 14 m long, 7 m wide and 1.95 m high (2.19 m from Stunt show 1). It works in both directions. The arrows point up to the crest from both ends. Crash mats slope down to the ground at all four corners, so there is no step or gap beside it.

**Use only the shapes in `ramp-tower-collision.glb`.** Everything else should not collide, including bumpers, springs, arrows, hoop and flames.

| Shape | When | What for |
|---|---|---|
| `KK_Col_Ramp` | Stunt show 0 | What the wheels touch. Use the mesh itself, not a convex hull |
| `S1_Col_Ramp` | Stunt show 1 and up | The same for the springy ramp |
| `KK_Col_Guide_L`, `_R` | Always | Sneakers and soft bumpers. A funnel that turns cars back onto the ramp. Give it very little friction |
| `KK_Col_Leg_R`, `KK_Col_Leg_L` | Always, but `_L` only up to Kickboxer 2 | Legs. From Kickboxer 3 on the left one is in the air |
| `KK_Col_Body`, `KK_Col_Tail` | Always | Body and tail |

### How high and far a car should fly

From the coast map's driving simulation, on flat ground, with exactly these shapes. "High" is how far the wheels are above the ground.

| Speed before the ramp | Base: far | high | in the air | Springy ramp, shape only: far | high | in the air |
|---:|---:|---:|---:|---:|---:|---:|
| 60 km/h | 20 m | 3.3 m | 1.3 s | 21 m | 3.6 m | 1.4 s |
| 75 km/h | 30 m | 4.4 m | 1.6 s | 31 m | 4.9 m | 1.7 s |
| 95 km/h | 47 m | 6.3 m | 2.0 s | 48 m | 6.9 m | 2.2 s |

A full flip takes a bit under 2 seconds, so it needs boost. **The steeper springy ramp alone hardly throws you farther,** because climbing it costs speed. It needs a push from the game. My suggestion is 15% more upward speed at the crest, then test it.

### How forgiving it is

| Test | Result |
|---|---|
| Driving simulation, aimed up to 2 m beside the middle, up to 20° crooked, 60, 75 and 95 km/h, both directions | All 162 tries per speed fly, on both ramps |
| Whole car outline seen from above, up to 2 m beside the middle, up to 15° crooked | Buggy and monster truck always get through and keep at least 77% of their speed |
| The same, 2 to 3 m beside the middle | Buggy 86 of 88, monster truck 76 of 88. The rest hit a bumper tip and stop |
| Monster truck in the air on the springy ramp, all moves and all mixes | At least 0.6 m of room above the cab. With the tallest weapons on its roof the champion's belt is only just clear |

Whoever aims at a sneaker still stops. The outline test is a simple one of my own (friction 0.2), so please try it in Unreal.

## Where she can stand

- **She needs more ground than the other towers.** The ramp reaches 7 m to the front and back, the bumpers 5.6 m to the sides and the tail 7.9 m to her left. The ramp goes 0.8 m into the ground, which hides small slopes.
- **Turn her to fit the ground.** On the coast map, 26 of the 35 squares are flat enough (within 0.4 m) in at least one direction. Squares 05, 06, 18, 20, 21, 22, 23, 34 and 35 are not: the ground beside them is 0.55 to 2 m off. Level it there, or don't offer her.
- **Two linked Kickers** side by side leave about 4 m between them. The golden boot reaches 9.6 m to her left, but high up.
- She should face the road, because the kicks go to the front and slightly to her left.

## Moves

![All moves](renders/moves.jpg)

`moves.json` has every move as keys per part, 20 a second: position in metres, rotation as w, x, y, z and scale, all inside the part's parent. **Set the values as they are,** in Blender's axes. A part that isn't listed keeps its rest pose from `parts.json`. Skip parts that are hidden.

<!-- moves -->
| Move | Seconds | What happens | Events |
|---|---:|---|---|
| `idle` | 3.0 | Breathes, talks, blinks. Loops | - |
| `shoot` | 1.0 | The kid lets go, grabs the next coconut from the pouch and pulls back | `fire` 0.10, `coconut_back` 0.62 |
| `kick` | 1.1 | The left leg swings and the spring shoots out. Before Kickboxer 3 the plain leg swings | `hit` 0.34 |
| `one_two` | 1.4 | From Kickboxer 4: she sits back on her tail and kicks with both feet | `hit_left` 0.34, `hit_right` 0.60 |
| `cover_eyes` | 2.4 | After a bad landing: hand over her eyes, ears down, then one careful peek | `peek` 1.55 |
| `score` | 2.4 | Holds up a card | `show_card` 0.22, `hide_card` 2.10 |
| `knocked_out` | 1.0 | Goes limp, ears hanging, and the kid ducks into the pouch. Stays in the last pose. Play it backwards to get up | - |
<!-- /moves -->

To watch one in Blender, open the text `play_move.py` in the .blend, set the name and press Run.

**For code instead of keys:**

| Part | How it moves |
|---|---|
| `KK_Ear_L`, `KK_Ear_R` | Follow the car. Turn each ear up to 50° around its own length, `ear_axis` in `parts.json` |
| `KK_Head` | Turns on Z, up to 40° each way |
| `KK_Eye_L`, `KK_Eye_R` | Turn freely around their center |
| `KK_Lid_L`, `KK_Lid_R` | X, 0° open to 68° closed |
| `KK_Kid` | Turns on Z to aim, up to 35° each way. From Kickboxer 2 on only about 10°, because the big slingshot is fixed to the pouch |
| Bands and springs: `KK_Kid_Band_*`, `K2_Band_*`, `K3_Spring_L`, `K4_Spring_R` | Their own Z runs along them. Point Z at the other end and scale Z to distance ÷ `length` in `parts.json` |
| `S1_Arrow_1` to `4` | Scale Z a little when a car takes off |
| `S5_Buggy_L`, `_R`, `_Tail` | Hide them while the ghost buggies are flying |

The coconut leaves at the event `fire`. Start the flying one at `KK_Coconut`, or `K2_Coconut` from Kickboxer 2.

## Triangles

<!-- triangles -->
| Build | Full | LOD1 | LOD2 |
|---|---:|---:|---:|
| Base | 49,434 | 20,762 | 8,181 |
| Stunt show 3 | 66,820 | 28,056 | 10,711 |
| Stunt show 6 | 86,480 | 36,305 | 13,806 |
| Kickboxer 3 | 53,170 | 22,327 | 8,869 |
| Kickboxer 6 | 61,196 | 25,686 | 10,368 |
| Kickboxer 6 + Stunt show 2 | 74,248 | 31,160 | 12,418 |
| **Heaviest: Stunt show 6 + Kickboxer 2** | 89,872 | 37,730 | 14,308 |
<!-- /triangles -->

LOD1 is meant for about 60 m and more, LOD2 for about 150 m. The parts have the same names with `_LOD1` or `_LOD2` at the end, and the same pivots.

## What was checked

- All GLB files imported into Blender again: names, parents, pivots, rest rotations, triangles and textures match `parts.json`.
- Collision shapes are closed. On top of the ramp no two faces meet at more than 25°, except under the guides where no wheel gets.
- Turning by code: head, ears and eyes were turned to their limits in every mix and run into nothing. Only frozen sparks and flames touch at Perfect Ten.
- Not tested: Unreal itself, and Kicker beside every other tower.

## Changed from the design page

- **The hoop stands around the gate,** not above her head. Cars fly 3 to 7 m high, so nobody would have gone through it.
- **The ramp is 2 m high instead of 3,** and the gate 7 m wide instead of 6. At 3 m the ramp would be so steep that fast cars hit her.
- **From Kickboxer 3 she stands on one leg** and leans on her tail. The bowling pins are on her back, because the judges sit on her shoulders.
- **The Perfect Ten hoops** get smaller towards the top, otherwise they would be over 30 m.

## Rebuild

From `source`, with Blender 5.3. `paint.py` needs Pillow, NumPy and the macOS font Arial Black, `drive.py` also SciPy and Numba.

```sh
python paint.py                              # both maps. They aren't in Git, the .blend has them packed
sh run.sh "save" save.py                     # the .blend, parts.json, moves.json. Before committing: python ../../privacy.py clean ../ramp-tower.blend
sh run.sh "verify" verify.py blend           # also glb, lod1, lod2, collision after export.py
python drive.py base                         # and springy: the driving test
python hull.py                               # whole cars against the guides
sh run.sh "room" check.py room               # headroom in every move. Also mix: parts that touch
sh run.sh "hero" shots.py hero               # also path-stunt, path-kick, moves. PCT=100 SPP=64 OUT=folder
sh run.sh "coast" coast.py action            # also seat
sh run.sh "icon" icon.py && python icon.py
```

Everything is our own work, made in Blender from code. No downloaded models, no generated images.
