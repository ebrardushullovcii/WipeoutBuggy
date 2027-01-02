# Big Phony 05, the decoy

![Big Phony waving at the beach](renders/hero.jpg)

A badly painted plywood copy of the [water tank](../water-tank) who thinks he's a movie star. The goggles are painted on, the eyes behind them are real. The wrench sign is his nose, the garage is his mouth, and only the front got paint. From behind you see bare plywood, tape and two planks holding him up.

- **Base tower:** 13.9 m tall, 31,522 triangles
- **Heaviest allowed mix:** Superstar 6 + Stuntman 2, 74,908 triangles
- **Tallest:** 25.4 m
- **Units:** meters, Z up, front is -Y, origin on the ground in the middle
- **Materials:** `M_Phony_Paint`, `M_Phony_Glow`, `M_Phony_Glass` and `M_Phony_Beam`, all on one 4096 px color map and one 2048 px roughness/metal map

## Files

| File | What it is |
|---|---|
| `decoy-tower.blend` | All 87 parts and 14 moves. Opens on the base tower. To see another tier, run the text `show_tier.py` inside it |
| `decoy-tower-lod1.blend`, `-lod2.blend` | The same parts, names and pivots with fewer triangles. They use the two pictures in `source` |
| `parts.json` | For every part, the mixes it shows in, like `30` for Superstar 3 and Stuntman 0, and its triangles |
| `moves.json` | All moves for the game, 15 steps a second |
| `icon.png` | Sticker, 512 px |

The GLB files are not in Git. `build.py -- save` writes them again.

## What each tier changes

![Superstar, tier 1 to 6](renders/path-superstar.jpg)

`BP_` is the base tower, `A1_` to `A6_` the Superstar path, `S1_` to `S6_` the Stuntman path. Each row is the change from the tier before.

| Superstar | Looks like | Show | Hide | Triangles |
|---|---|---|---|---:|
| 1 | Spotlights: two film spotlights, beams crossing in the sky | `A1_Brackets`, `A1_Lamp_L`, `A1_Lamp_R`, `A1_FX_Beam_L`, `A1_FX_Beam_R` | - | 34,906 |
| 2 | Autographs: pink carpet with gold posts, a pen 9 m tall and a signed photo | `A2_Carpet`, `A2_Pen`, `A2_Photo` | - | 37,718 |
| 3 | **Paparazzi, movie star:** star sunglasses, fur collar, a giant golden star behind him, four flashing cameras | `A3_Glasses`, `A3_Boa`, `A3_Star`, `A3_Booms`, `A3_Cam_1`, `A3_Cam_2`, `A3_Cam_3`, `A3_Cam_4`, `A3_FX_Flash_1`, `A3_FX_Flash_2`, `A3_FX_Flash_3`, `A3_FX_Flash_4` | - | 51,086 |
| 4 | Fan club: a balloon of his own head, bigger than he is | `A4_Balloon`, `A4_Rope` | - | 55,198 |
| 5 | Souvenir shop under his belly, full of little Big Phonys | `A5_Shop` | `BP_Sign` | 62,524 |
| 6 | **World Premiere:** cinema marquee with running lights, curtains, a golden front, and he holds up a gold statue of himself | `A6_Marquee`, `A6_Bulbs_A`, `A6_Bulbs_B`, `A6_Fan`, `A6_Curtains`, `A6_Statue`, `A6_Upper_L`, `A6_Upper_R`, `A6_Fore_L`, `A6_Fore_R`, `A6_Hand_L`, `A6_Hand_R` | `BP_Lifebuoy`, `BP_Duck`, `BP_Upper_L`, `BP_Upper_R`, `BP_Fore_L`, `BP_Fore_R`, `BP_Hand_L`, `BP_Hand_R`, `A3_Star`, `A4_Balloon`, `A4_Rope` | 70,520 |

![Stuntman, tier 1 to 6](renders/path-stuntman.jpg)

| Stuntman | Looks like | Show | Hide | Triangles |
|---|---|---|---|---:|
| 1 | Boxing gloves on springs instead of hands | `S1_Spring_L`, `S1_Spring_R`, `S1_Glove_L`, `S1_Glove_R` | `BP_Fore_L`, `BP_Fore_R`, `BP_Hand_L`, `BP_Hand_R` | 32,298 |
| 2 | Crash helmet, chin strap and a taped mattress. The duck gets a helmet too | `S2_Helmet`, `S2_Strap`, `S2_Mattress` | `BP_Duck` | 35,982 |
| 3 | **Wobble man:** legs and planks are gone, he sits on a big round ball | `S3_Ball` | `BP_Legs`, `BP_Props`, `BP_Sign` | 32,568 |
| 4 | Ten-ton bottom: the ball is black iron now, with chains | `S4_Weight`, `S4_Chains` | `S3_Ball` | 38,408 |
| 5 | Firework shorts, with 10 TONS as a champion belt | `S5_Shorts`, `S5_Rockets`, `S5_FX_Fuses` | `S4_Chains` | 39,954 |
| 6 | **Blockbuster:** cape, real goggles, a giant rocket with its own opinion, scorched launch pad | `S6_Rocket`, `S6_Cape`, `S6_Goggles`, `S6_Pad`, `S6_FX_Fuse` | `S5_Rockets`, `S5_FX_Fuses` | 44,766 |

**Mixing:** ask `visible(superstar, stuntman)` in `source/tiers.py`, or read `parts.json`. Two things only happen in a mix: at Superstar 6 the boxing gloves hold the statue (`A6_Glove_L`, `A6_Glove_R`, `A6_Spring_L`, `A6_Spring_R`), and the crash helmet moves to the statue's head (`A6_Helmet`).

## Moves

![Waving, throwing, sweating, peeking while he dies, falling over, lying on the ball](renders/moves.jpg)

| Move | Length | What happens |
|---|---|---|
| `Idle` | 6 s, loop | Sways, looks whether you are watching, raises a brow |
| `Wave` | 1.6 s, loop | Waves at surfers |
| `Throw` | 1.3 s | Throws a tomato back. It leaves the +X hand at 0.62 s |
| `Sweat` | 1.2 s, loop | Somebody is poking him. Show BP_FX_Sweat |
| `Topple` | 3.4 s | Falls over, hits the ground at 0.72 s, bounces up from 1.95 s |
| `KnockedOut` | 6 s | The opera death: hand on the forehead, one eye checks the audience, falls at 4.65 s and stays down |
| `Revive` | 1.4 s | Up again, starts where KnockedOut ends |
| `Punch` | 0.7 s | Both boxing gloves, hits at 0.16 s and 0.34 s. From Stuntman 1 on |
| `Trophy` | 1.2 s, loop | Pumps the gold statue. Superstar 6 |
| `BlastLaunch` | 2.6 s | Rattles, ignites at 0.45 s, leaves the pad at 1.35 s |
| `BlastFall` | 0.6 s, loop | Falls face first. The game moves him |
| `BlastLand` | 2.68 s | Impact on the X at 0 s, up again from 1.23 s |
| `BlastHome` | 3.2 s, loop | Hangs from the parachute and waves, the rocket is used up. Show it again when it is recharged. The game moves him |
| `BlastArrive` | 1.6 s | Touches down and wobbles |

`moves.json` gives place (`loc`), turn (`rot`, as x y z w) and sometimes `stretch_z` for each moving part, relative to its parent. One value means it doesn't change. `show` and `hide` say when a part appears or disappears, as time and 1 or 0. Parts that aren't visible at the current tier can be skipped.

**Toppling in any direction.** `Topple` and `BlastLand` also have a curve called `tilt`, in degrees. The arms and face in the file work for every direction, only `BP_Body` has to be calculated:

- **On legs (Stuntman 0 to 2):** turn him by `tilt` around the edge of his feet. That edge is `r` meters from the middle in the falling direction, where `r` is the largest value of `x * dx + y * dy` over the points in `support`.
- **On the ball (3 and up):** he rolls. Turn him around the ball's center, 3.8 m above the ground, and move him `3.8 * tilt` meters (tilt in radians) in the falling direction.
- A negative tilt leans the other way. `topple()` in `source/moves.py` is the whole thing in eight lines.

He lies flat at 84° on legs and 87° on the ball. His nose and shoulders are up to 0.5 m in the ground then, which looks like squashing.

**Blockbuster:** `BlastLaunch`, then the game flies him over while `BlastFall` loops, `BlastLand` on the X, `BlastHome` under the parachute, and `BlastArrive`. The rocket is used up on the way home. Show `S6_Rocket` and `S6_FX_Fuse` again when it's recharged, and players can see when he's ready.

**Extra pieces**, never visible by default:

| Part | What it is |
|---|---|
| `BP_Mouth_Wow` | Mouth wide open, for sweating, falling and dying |
| `BP_FX_Sweat` | Sweat drops, only while he is being poked |
| `S6_FX_Flame` | Rocket flame, only in flight |
| `S6_FX_Smoke` | Launch smoke on the pad |
| `X_Mark` | The X where he lands, 10 m across. Own root, put it on the road |
| `X_Shadow` | Landing shadow, 9 m across. Own root, scale it up while he falls |
| `X_Parachute` | Parachute for the way home. Hangs from BP_Body |
| `X_Tomato` | Tomato, own root, pivot in the center |
| `X_Splat` | Squashed tomato, own root, flat on the ground |

## Moving parts

| Part | Movement |
|---|---|
| `BP_Body` | Everything that topples. Use the formula below |
| `BP_Eye_L` | BP_Eye_R turns the same way. Up to 24° each way |
| `BP_Lid_L` | Local X: -40° wide open, 0 as built, +55° shut |
| `BP_Brow_L` | Up and down on Z, tilt on Y |
| `BP_Upper_L` | Shoulder. The elbow (`BP_Fore_L`) and wrist (`BP_Hand_L`) hang from it |
| `S1_Spring_L` | Starts at the elbow. Scale local Z from 1 to 2.5 to punch, and move the glove with it |
| `BP_Duck` | Rocks on local Y |
| `BP_Sign` | Swings on local X |
| `A1_Lamp_L` | Free. The beam hangs from it |
| `A2_Pen` | Pivot at the nib, so it can be knocked over |
| `A3_Cam_1` | Free, also 2 to 4. They look at his face |
| `A4_Balloon` | Sways about its knot, 5° is plenty |
| `A6_Statue` | Up and down on Z, only with the arms (move `Trophy`) |
| `S6_Cape` | Flutters on local X, a few degrees |

Parts that end in `_L` are at -X, `_R` at +X. Parts with `_FX_` are light, sparks, flames, smoke and sweat. Swap them for real effects any time, nothing gets a hole.

**Running lights:** show `A6_Bulbs_A` and hide `A6_Bulbs_B`, then swap every 0.15 s.

## Distance

![Full, lighter and lightest](renders/distance.jpg)

| Version | Base | Heaviest mix | Good from |
|---|---:|---:|---|
| Full | 31,522 | 74,908 | 0 m |
| LOD1 | 13,223 | 31,605 | 45 m |
| LOD2 | 6,349 | 15,329 | 110 m |

The distances are a starting point, tune them in the game.

## Size

Below 3 m everything stays within 4.25 m of the middle, except the carpet: it lies flat and reaches 7.2 m to the front, with two posts at 6.4 m. **Give the carpet no collision,** so cars drive over it. High up, the widest parts reach 8.5 m (cameras and golden star at Superstar 3 and up, the rocket at Stuntman 6), so two linked towers 18 m apart don't touch.

For collision, one capsule or cylinder with a 3.4 m radius for the body is enough. It should topple with him.

## In the game

![Fans at square 4, with the real tank behind him](renders/action.jpg)

![Falling onto a crowd](renders/topple.jpg)

![From the driver's seat, 60 m away](renders/driver.jpg)

## Checked

- `verify.py` opens all blends and GLBs again: names, pivots, triangles, pictures and moves match.
- `clearance.py` tests new parts of one path against the other in all 33 allowed mixes, the arms in every move, and toppling in 16 directions. What still touches is soft on purpose: the fur collar on the mattress, and the cape around the spotlight arms.
- Unreal is not tested yet.

## Rebuild

From `source`, with Blender 5.3.1 and Python with Pillow and NumPy (fonts: `art/lettering.py`):

```sh
python paint.py
blender -b --factory-startup -P build.py -- save
blender -b --factory-startup -P verify.py -- full        # also lod1, lod2
blender -b --factory-startup -P clearance.py -- mix      # also moves, ground
blender -b --factory-startup -P shots.py -- hero 1600 64 # also superstar, stuntman, moves, distance
blender -b --factory-startup -P coast.py -- fans 1600 48 # also topple, driver
blender -b --factory-startup -P icon.py && python icon.py finish
python3 readme.py
```

`sheet.py` is the layout of the color map, `kit.py` the mesh helpers, `build.py` the base tower, `upgrades.py` the tiers and `moves.py` the moves. The pictures borrow the beach, the coast map, the surfers and the buggy from the other folders and never change them.
