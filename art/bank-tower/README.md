# Clamantha 15, the bank

> "Sorry, we're clammed."

![Clamantha on the beach](renders/hero.jpg)

A giant clam who is a bank. Her shell is her face, two big pearls are her eyes and the brass hinge is her hair. She keeps your XP on a red velvet cushion, wears satin gloves, and trusts nobody. She goes soft when she hears a coin.

- **Base tower:** 14.5 m tall with the feather on her hat, 35,578 triangles
- **Heaviest allowed mix:** Savings 2 + Loan shark 5, 68,578 triangles, and 69,852 with the biggest pile
- **Tallest:** 25 m
- **Units:** meters, Z up, front is -Y, origin on the ground in the middle
- **Materials:** `M_Clam_Paint`, `M_Clam_Pearl` (inside of the shell, with a little light of its own), `M_Clam_Glow` (XP, neon, screens) and `M_Clam_Glass` (umbrella). All four use one 4096 px color map and one 2048 px map with roughness in green and metal in blue

## Files

| File | What it is |
|---|---|
| `bank-tower.blend` | All 128 parts and 13 moves. Opens on the base tower. To see another tier, run the text `show_tier.py` inside it |
| `bank-tower-lod1.blend`, `-lod2.blend` | The same parts, names and pivots with fewer triangles. They use the two pictures in `source` |
| `parts.json` | For every part, the mixes it shows in, like `30` for Savings 3 and Loan shark 0, plus its parent, pivot and triangles, and where `CL_Head` goes |
| `moves.json` | All moves for the game, 15 steps a second |
| `icon.png` | Sticker, 512 px |

The GLB files are not in Git. `build.py save` writes them again.

## What each tier changes

![Savings, tier 1 to 6](renders/savings.jpg)

`CL_` is the base tower, `S1_` to `S6_` the Savings path, `L1_` to `L6_` the Loan shark path. Each row is the change from the tier before. `L3_Shark` and `L6_Shark` mean the whole shark, with every part under them.

| Savings | Looks like | Show | Hide | Triangles |
|---|---|---|---|---:|
| 1 | Long gloves: four white gloves on folding arms, each with a net | `S1_Arm_…`, `S1_Glove_…` | - | 43,458 |
| 2 | Vault: a round steel vault door, 5 m across, with a spoked wheel | `S2_Vault`, `S2_Wheel` | - | 46,962 |
| 3 | **Golden shell:** gold and open almost twice as wide, with a crown of seven giant golden cards | `S3_Shell`, `S3_Jaw`, `S3_Lid`, `S3_Hat`, `S3_Cards` | `CL_Shell`, `CL_Jaw`, `CL_Lid`, `CL_Hat` | 49,780 |
| 4 | Coupons: a cash register as big as a car, with a strip of coupons down to the ground | `S4_Register`, `S4_Drawer`, `S4_Coupons` | - | 53,756 |
| 5 | Umbrella: a see-through umbrella upside down, full of coins and XP | `S5_Umbrella`, `S5_Glass` | - | 61,380 |
| 6 | **Dividend Day:** a fountain of three golden shells with XP running down. She sits on top in an evening gown | `S6_Fountain`, `S6_XP`, `S6_Falls`, `S6_Stars`, `S6_Gown` | `S3_Cards`, `S4_Register`, `S4_Drawer`, `S4_Coupons`, `S5_Umbrella`, `S5_Glass` | 65,346 |

![Loan shark, tier 1 to 6](renders/shark.jpg)

| Loan shark | Looks like | Show | Hide | Triangles |
|---|---|---|---|---:|
| 1 | Small print: two contracts roll down the steps, and a fountain pen on a chain | `L1_Contracts`, `L1_Pen` | - | 36,690 |
| 2 | Cash machine: it swallowed the left column. The money slot is a mouth | `L2_CashMachine` | - | 38,396 |
| 3 | **Mr. Please:** a gray shark in a pinstripe suit leans out of a window that wasn't there yesterday. Black marble, neon sign EASY MONEY | `L3_Bank`, `L3_Columns`, `L3_Beam`, `L3_Neon`, `L3_Shark` | `CL_Bank`, `CL_Columns`, `CL_Beam` | 48,914 |
| 4 | Second cash machine, red carpet and velvet ropes | `L4_CashMachine`, `L4_Carpet` | - | 52,140 |
| 5 | Repo men: two pilot fish in overalls with a hand truck full of boards and pots | `L5_Fish_…`, `L5_HandTruck` | - | 57,194 |
| 6 | **Hostile takeover:** a black skyscraper in the shape of a shark fin. He has the top office, feet on the desk. She is the reception | `L6_Tower`, `L6_Desk`, `L6_Reception`, `L6_Shark` | `L3_Bank`, `L3_Columns`, `L3_Beam`, `L3_Neon`, `L3_Shark` | 54,724 |

**Mixing:** ask `visible(savings, loan_shark)` in `source/tiers.py`, or read `parts.json`.

**`CL_Head` has to move with some tiers.** It is an empty that holds all of her. `place` in `parts.json` has the numbers:

| Tier | Move CL_Head by (x, y, z in m) | Size |
|---|---|---:|
| Savings 6 | 0, 0.55, 13.25 | 0.6 |
| Loan shark 3 to 5 | 0, 0, 3.25 | 1 |
| Loan shark 6 | 0, -1.6, -0.42 | 0.62 |
| Everything else | 0, 0, 0 | 1 |

## The pile of XP

![Empty, the four sizes, and nearly shut with light in between](renders/pile.jpg)

![Empty and the four sizes, 60 m from the driver's seat](renders/pile-far.jpg)

| Part | Show it while she is |
|---|---|
| none | empty |
| `CL_Pile_1` | up to a quarter full: one heap, on the right when you look at her |
| `CL_Pile_2` | up to half full: a heap on both sides |
| `CL_Pile_3` | up to three quarters full: both heaps as high as her brows. On in the file |
| `CL_Pile_4` | full: a mountain behind her eyes as well, and it runs over her lip |
| `CL_Glow` | nearly shut and not empty: violet light between the two halves |

They are violet five-point stars like the XP the surfers drop in the game.

## Moves

![Collecting, laughing, peeking, paying, closed, asleep, knocked out](renders/moves.jpg)

| Move | Length | What happens |
|---|---|---|
| `Idle` | 6 s, loop | Counts the pile, looks over both shoulders, counts again |
| `Collect` | 1 s | A glove brings XP and she drops it in with two fingers, at 0.45 s |
| `Snap` | 1.1 s | Slams shut at 0.22 s, looks through a crack until 0.7 s, opens again |
| `PayOut` | 1.5 s | A deep sigh, then she throws. The sack leaves her hand at 0.95 s |
| `Laugh` | 0.9 s, loop | The upper half claps. For talking too |
| `Shut` | 0.8 s | After the wave, into Closed |
| `Closed` | 4 s, loop | Nearly shut, light comes out, she peeks |
| `Open` | 0.8 s | Out of Closed |
| `Sleep` | 4 s, loop | Eyes shut, the shell breathes. For the lullaby singer |
| `KnockedOut` | 3 s | Shut at 0.75 s, padlock at 0.95 s, CLOSED FOR LUNCH at 1.3 s, XP on the steps. Stays shut |
| `Revive` | 1.4 s | Rattles, the padlock is gone at 0.45 s, open at 0.7 s |
| `Shark_Bite` | 1.4 s | The briefcase opens and bites at 0.7 s. For the shark in the window, in the office and on his feet |
| `Shark_Walk` | 1 s, loop | Only for X_Shark. Walks on the spot, one loop is 2.0 m |

`moves.json` gives place (`loc`), turn (`rot`, as x y z w) and sometimes `size` for each moving part, relative to its parent. One value means it doesn't change. `show` and `hide` say from when to when a part is switched on or off. Parts that aren't visible at the current tier can be skipped. For `CL_Head`, only use `place` above.

- **`Snap`** is shut at 0.22 s and looks through the crack until 0.7 s. The last 0.4 s are only for opening again, so you can blend out early.
- **`PayOut`:** `X_Sack` starts in her glove `CL_Hand_R` at 0.95 s.
- **`Shark_Bite`** plays on top of `Idle`, it only moves the shark. He bites at 0.7 s.
- **Talking:** loop `Laugh` at half strength.

**Always moving,** not part of the moves:

| Part | Motion |
|---|---|
| `S6_Stars` | Slides down 1.05 m on local Z, then starts again. The jump doesn't show, because the next star is exactly there |
| `S2_Wheel` | Turns around the axis 0.8, -0.6, 0 while she collects interest. It looks the same after every fifth of a turn |

**Her shell:** `CL_Jaw` opens and shuts on local X, 0 is shut and -50 as built. The golden one is `S3_Jaw`, 0 to -80. `CL_Hat` and `S3_Hat` turn the other way, so the hat stays upright. `CL_Upper_L` and `_R` are the eyelids: local X -21 as built, +35 shut.

## Loose pieces

![Sack, coupon and contract](renders/loose.jpg)

| Piece | What it is | Triangles |
|---|---|---:|
| `X_Sack` | Sack of XP that flies to the car, 0.8 m. Own root | 806 |
| `X_Coupon` | Coupon on a spring for the roof of another tower, 2.5 m. Own root | 658 |
| `X_Contract` | Contract that wraps around a surfer. Own root | 276 |
| `X_Shark_…` | Mr. Please on his feet, 4.7 m tall. 18 parts under `X_Shark` | 8,430 |

![Mr. Please](renders/shark-front.jpg)

Mr. Please walks with `Shark_Walk`, 2.0 m per loop, on the spot. Move `X_Shark` along at that speed. When he gets there, play `Shark_Bite`: the briefcase opens and bites. His lighter versions have 2,768 and 954 triangles.

## Sleeping cap and sweatband

They go where her hat is. Hide `CL_Hat` (from Savings 3 on `S3_Hat`) and put the piece at the same place, with the same parent.

| | |
|---|---|
| Place in the file | -1.9, -1.578, 12.873 m, on the front edge of the upper half |
| Tilt | 8 degrees to her right (local Y -8), otherwise upright |
| Size | The hat's brim is 2.0 m across. A cap 2 m wide at the bottom fits |

`Sleep` shuts her eyes. While she sleeps the piece has to follow `CL_Hat` in `moves.json`.

## Distance

![Full, lighter and lightest](renders/distance.jpg)

| Version | Base | Heaviest mix | Good from |
|---|---:|---:|---|
| Full | 35,578 | 68,578 | 0 m |
| LOD1 | 15,994 | 30,639 | 45 m |
| LOD2 | 5,759 | 11,017 | 110 m |

The distances are a starting point, tune them in the game.

## In the game's setting

![Mr. Please is out for a walk on the coast map](renders/action.jpg)

![From the driver's seat, 60 m away](renders/driver.jpg)

## Size

Below 4 m everything stays within 4.31 m of the middle. High up, the widest part reaches 9 m. For collision, a box of 8 x 8 x 5 m is enough.

## Checked

- `verify.py` opens all blends and GLBs again: names, pivots, triangles, pictures and moves match.
- `smooth.py`: no move jumps, every loop closes and moves that follow each other fit.
- `clearance.py` tests all allowed mixes and every move. Known and small: at Savings 2 + Loan shark 6 the vault door cuts into the top of the second cash machine, in quick moves her right forearm brushes the vault door, and when she is knocked out her left glove rests on the neon sign.
- **Not tested in Unreal.**

## Rebuild

From `source`, with Blender 5.3.1 as a Python module (`pip install bpy==5.3.1`), Pillow and NumPy:

```sh
python paint.py
python build.py save
python verify.py full          # also lod1, lod2
python smooth.py
python clearance.py mix        # also own, arms, shark
python shots.py hero 1800 24   # the other names are at the top of the file
python coast.py action 1800 20 # also driver
python icon.py && python icon.py finish
python readme.py
```

`sheet.py` is the layout of the color map, `kit.py` the mesh helpers, `tower.py` the base tower, `savings.py`, `loanshark.py` and `shark.py` the tiers, `loose.py` the loose pieces, `moves.py` the moves. The pictures borrow the beach, the buggy and Gurgle from the other folders and never change them.
