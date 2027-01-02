# Gurgle 06, the whirlpool

![Gurgle on the beach](renders/hero.jpg)

A greedy antique porcelain toilet on golden lion's paws. The lid is his head, the seat is his lower lip and the bowl is his belly. He looks down on everybody through a monocle, eats surfers with a golden fork and dabs his mouth with toilet paper after every flush. A sign on the chain says PLEASE FLUSH TWICE.

- **Base tower:** 16.5 m tall, 44,334 triangles
- **Heaviest allowed mix:** Spin cycle 6 + Plughole 2, 87,056 triangles
- **Tallest:** 24.2 m
- **Units:** meters, Z up, front is -Y, origin on the ground in the middle
- **Materials:** `M_Gurgle_Paint`, `M_Gurgle_Glass` for the monocle, both on one 4096 px color map and one 2048 px roughness/metal map

## Files

| File | What it is |
|---|---|
| `whirlpool-tower.blend` | All 102 parts and 16 moves. Opens on the base tower. To see another tier, run the text `show_tier.py` inside it |
| `whirlpool-tower-lod1.blend`, `-lod2.blend` | The same parts, names and pivots with fewer triangles. They use the two pictures in `source` |
| `parts.json` | For every part, the mixes it shows in, like `30` for Spin cycle 3 and Plughole 0, and its triangles |
| `moves.json` | All moves for the game, 15 steps a second |
| `icon.png` | Sticker, 512 px |

The GLB files are not in Git. `build.py -- save` writes them again.

## The whirlpool on the road

![Surfers go round while the buggy drifts past](renders/action.jpg)

| Piece | What it is | Triangles |
|---|---|---:|
| `X_Whirl_Water` | Whirlpool on the road, radius 5 m at scale 1. Spins on Z, clockwise. Own root | 1,930 |
| `X_Whirl_Rim` | Its porcelain edge, does not turn. Own root | 2,048 |
| `X_Whirl_Hole` | Its golden plughole, does not turn. Own root | 548 |
| `X_Maelstrom_Water` | The giant one, radius 18 m. Own root | 5,396 |
| `X_Maelstrom_Rim` | Its edge. Own root | 7,104 |
| `X_Maelstrom_Hole` | Its plughole. Own root | 548 |
| `X_Geyser` | Geyser, 7.5 m. Own root | 3,284 |

- **Size:** `X_Whirl` is 5 m in radius at scale 1. Scale X and Y by `PoolRadius` ÷ 5 and Z by the square root of that, so the edge stays low. The rim adds 12% outside the radius.
- **From 12 m on use `X_Maelstrom`,** made for 18 m. It has more arms, so it doesn't look blown up.
- **Direction:** clockwise from above, one turn in 2 seconds, the same as the black hole drain in `more-weapons`. Only `_Water` turns. `_Rim` and `_Hole` stand still.
- **On slopes** lay all three pieces along the ground and lift them until the rim is free, like in the pictures.
- **No collision.** Cars drive over the rim.
- **Surfers** use what they already have: `Surfer_Swirled` while they circle clockwise, with their front to the hole and the board hidden, then `Surfer_Flushed` once in the middle. The tower breaker plays `Breaker_Stuck`.
- `WhirlOpen`, `WhirlSwirl` and `WhirlClose` in `moves.json` have the size and turn for each step. Multiply them with your scale.
- **Blocked pipes:** put `X_Geyser` where somebody was flushed. It is 7.5 m tall.

![The maelstrom, 36 m across](renders/maelstrom.jpg)

## What each tier changes

![Spin cycle, tier 1 to 6](renders/path-spin.jpg)

`GU_` is the base tower, `C1_` to `C6_` the Spin cycle path, `P1_` to `P6_` the Plughole path. Each row is the change from the tier before.

| Spin cycle | Looks like | Show | Hide | Triangles |
|---|---|---|---|---:|
| 1 | Wider bowl: a second, much wider bowl that spills over all the way round | `C1_Dish` | - | 51,938 |
| 2 | Stir it up: the fork is gone, he carries a plunger as long as a truck like a sceptre | `C2_Plunger` | `GU_Fork` | 52,890 |
| 3 | **Double flush:** two heads back to back under one arch, with two crowns, two chains and one plunger to argue about | `C3_Arch`, `C3_Cistern`, `C3_Lever_L`/`R`, `C3_Chain_L`/`R`, `C3_Plunger`, `C3_Foot_L`/`R`, `C3_Bowl_L`/`R`, `C3_Seat_L`/`R`, `C3_Water_L`/`R`, `C3_Tongue_L`/`R`, `C3_Lid_L`/`R`, `C3_Upper_L_L`/`R`, `C3_Upper_R_L`/`R`, `C3_Brow_L_L`/`R`, `C3_Brow_R_L`/`R`, `C3_Crown_L`/`R`, `C3_Eye_L_L`/`R`, `C3_Eye_R_L`/`R`, `C3_Monocle_R` | `GU_Bowl`, `GU_Seat`, `GU_Water`, `GU_Tongue`, `GU_Lid`, `GU_Eye_L`, `GU_Eye_R`, `GU_Upper_L`, `GU_Upper_R`, `GU_Brow_L`, `GU_Brow_R`, `GU_Monocle`, `GU_Crown`, `GU_Cistern`, `GU_Lever`, `GU_Chain`, `GU_Yoke`, `GU_Arm_L`, `GU_Arm_R`, `GU_Fore_L`, `GU_Fore_R`, `GU_Hand_L`, `GU_Hand_R`, `GU_Paper`, `C1_Dish`, `C2_Plunger` | 57,620 |
| 4 | Dizzy: spirals for eyes, and a ring of rubber fish circles both heads | `C4_Spiral_L_L`, `C4_Spiral_R_L`, `C4_Spiral_L_R`, `C4_Spiral_R_R`, `C4_Fish` | `C3_Eye_L_L`/`R`, `C3_Eye_R_L`/`R` | 62,628 |
| 5 | Heavy duty: steel bowls with iron bands and a huge red valve wheel | `C5_Bowl_L`, `C5_Bowl_R`, `C5_Pipe`, `C5_Valve` | `C3_Bowl_L`/`R` | 70,236 |
| 6 | **Maelstrom:** the sea itself as a hat, with a small ship going round in it | `C6_Maelstrom`, `C6_Ship`, `C6_Spout` | - | 77,336 |

![Plughole, tier 1 to 6](renders/path-plughole.jpg)

| Plughole | Looks like | Show | Hide | Triangles |
|---|---|---|---|---:|
| 1 | Strong pull: a thick brass pipe winds around him, with a gauge for his thirst | `P1_Pipe` | - | 48,230 |
| 2 | Soaked: two shower heads, always running | `P2_Showers`, `P2_FX_Rain` | - | 55,602 |
| 3 | **Plughole:** the bowl becomes a huge black drain with a chrome grid for teeth, and the plug on its chain is his necklace | `P3_Drain`, `P3_Vortex`, `P3_Grid`, `P3_Plug` | `GU_Bowl`, `GU_Seat`, `GU_Water`, `GU_Tongue` | 55,940 |
| 4 | Big gulp: fat cheeks, a napkin, and a pair of legs that did not get chewed enough | `P4_Cheeks`, `P4_Napkin`, `P4_Legs` | - | 59,308 |
| 5 | Blocked pipes: four bent pipes shoot up fountains, one has a flip-flop in it | `P5_Pipes`, `P5_FX_Fountains` | - | 68,120 |
| 6 | **Royal Flush:** golden throne, ermine cape, a crown as big as a car and five giant playing cards | `P6_Throne`, `P6_Lever`, `P6_Chain`, `P6_Crown`, `P6_Cape`, `P6_Cards` | `GU_Crown`, `GU_Cistern`, `GU_Lever`, `GU_Chain`, `P1_Pipe`, `P2_Showers`, `P2_FX_Rain`, `P4_Legs`, `P5_Pipes`, `P5_FX_Fountains` | 54,460 |

**Mixing:** ask `visible(spin, plughole)` in `source/tiers.py`, or read `parts.json`. Two parts only exist in a mix: `C3_P1_Pipe` is the brass pipe for the arch, and `P3_C1_Lip` is the wider bowl once he has turned into a drain.

## Moves

![Laughing, dabbing, chewing, one small burp, being sorry, and checking whether anybody saw him faint](renders/moves.jpg)

| Move | Length | What happens |
|---|---|---|
| `Idle` | 6 s, loop | Water turns, looks down on everybody, sniffs |
| `Laugh` | 0.8 s, loop | The lid claps |
| `Flush` | 1.4 s | The chain pulls itself. Open the whirlpool at 0.45 s |
| `Dab` | 2 s | Dabs his mouth with toilet paper. After every flush |
| `Chew` | 0.8 s, loop | Chews with his mouth closed |
| `Swallow` | 1.1 s | Gone, at 0.6 s |
| `Burp` | 1.8 s | One small burp at 0.34 s, then he is terribly sorry |
| `Offended` | 2.4 s | Shuts his mouth and turns away. When he gets hit |
| `Stir` | 1.6 s, loop | Stirs with the plunger. From Spin cycle 2 on, while you drift |
| `Gulp` | 1.3 s | Swallows the strongest one. Bites at 0.5 s |
| `RoyalFlush` | 2.6 s | Pulls twice and laughs. The flush leaves at 1.0 s |
| `KnockedOut` | 5 s | Faints, peeks, waves the paper as a white flag and stays down |
| `Revive` | 1.3 s | Up again, starts where KnockedOut ends |
| `WhirlOpen` | 0.8 s | The whirlpool opens, full size at 0.45 s |
| `WhirlSwirl` | 2 s, loop | One turn, clockwise from above |
| `WhirlClose` | 1 s | It runs dry |

A good round for him is `Flush`, then `Dab`. When somebody goes down the drain, play `Chew`, `Swallow` and now and then `Burp`.

`moves.json` gives place (`loc`), turn (`rot`, as x y z w) and sometimes `size` for each moving part, relative to its parent. One value means it doesn't change. Parts that aren't visible at the current tier can be skipped. From Spin cycle 3 on, both heads play every move, the right one a moment later.

**Always turning,** not part of the moves:

| Part | Axis | Degrees per second |
|---|---|---:|
| `GU_Water`, `C3_Water_L`, `C3_Water_R` | Z | -180 |
| `P3_Vortex` | Z | -180 |
| `C6_Maelstrom` | Z | -40 |
| `C4_Fish` | Z | -70 |
| `C4_Spiral_…` | Y | -200 |
| `C5_Valve` | Y | -60 |

**His head:** `GU_Lid` turns on local X. As built it is slightly open, +17 is shut and -20 is as wide as it goes before the crown touches the cistern. `GU_Upper_L` and `_R` are the eyelids: +60 shut, -40 wide open. Parts that end in `_L` are at -X, `_R` at +X.

## Distance

![Full, lighter and lightest](renders/distance.jpg)

| Version | Base | Heaviest mix | Good from |
|---|---:|---:|---|
| Full | 44,334 | 87,056 | 0 m |
| LOD1 | 18,590 | 36,511 | 45 m |
| LOD2 | 8,903 | 17,497 | 110 m |

The distances are a starting point, tune them in the game.

## Size

Below 3 m everything stays within 4.22 m of the middle. High up, the widest part reaches 8.9 m, so two linked towers 18 m apart don't touch. For collision, a cylinder with a 3.6 m radius is enough.

![From the driver's seat, 60 m away](renders/driver.jpg)

## Checked

- `verify.py` opens all blends and GLBs again: names, pivots, triangles, pictures and moves match.
- `clearance.py` tests new parts of one path against the other in all 33 allowed mixes, and arms, lid and crowns in every move.
- `smooth.py` checks that no move jumps and every loop closes.
- Unreal is not tested yet.

## Rebuild

From `source`, with Blender 5.3.1 and Python with Pillow and NumPy (fonts: `art/lettering.py`):

```sh
python paint.py
blender -b --factory-startup -P build.py -- save
blender -b --factory-startup -P verify.py -- full            # also lod1, lod2
blender -b --factory-startup -P clearance.py -- mix          # also moves
blender -b --factory-startup -P shots.py -- hero 1600 64     # also spin, plughole, moves, distance
blender -b --factory-startup -P coast.py -- action 1600 48   # also maelstrom, driver
blender -b --factory-startup -P icon.py && python icon.py finish
python3 readme.py
```

`sheet.py` is the layout of the color map, `kit.py` the mesh helpers, `build.py` the base tower, `upgrades.py` the tiers and extra pieces, `moves.py` the moves. The pictures borrow the beach, the coast map, the surfers and the buggy from the other folders and never change them.
