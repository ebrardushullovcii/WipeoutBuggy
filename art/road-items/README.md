# Wipeout Buggy · Road items

The models for Nana's Handbag, which Big Phony throws, and for Grandpa's Nap, which you throw from the car. Built with Blender in a cloud session, with the tools, light and coast map of [`super-weapons`](../super-weapons/README.md).

> **Changed on 23 December 2026:** both can be built into the game now. The handbag is no longer an item. It belongs to the taunt tower: [his plan](../../docs/big-phony.md) has the rules, and [his moves with the bag](#big-phony-throws-it) are here. Grandpa is thrown from the car and shouts right after he lands. His model stays as it is, and [the plan for items](../../docs/road-items.md#grandpa-with-the-model-he-has) says which clips to play.

**Nana's Handbag.** Big Phony "borrowed" it and throws it into the thickest crowd. Every surfer wants to know what's inside, so they stop and fight over it. It bursts, and inside is a smaller handbag. In that one is a purse, and in the purse are only Nana's false teeth, which snap at everybody and run off in their little trainers. The bag is in Nana Nitro's style: teal, gold, pearls, polka dots, a bolt and chequers.

**Grandpa's Nap.** He lands in the crowd in his deckchair, still asleep under THE DAILY NAP (today: NOTHING HAPPENED). DO NOT DISTURB, says the sign on the back. Then he jumps up, takes a deep breath and shouts the whole crowd away. Then he claps his chair together and stomps off, grumbling. Nobody gets hurt.

![Big Phony has just thrown the handbag](renders/throw.jpg)

| It lands | They fight over it |
|---|---|
| ![Landing](renders/landing.jpg) | ![Surfers tugging at the handbag](renders/tug.jpg) |

| Both on the road, from the driver's view | From the building view |
|---|---|
| ![Fight](renders/fight.jpg) | ![From above](renders/fight-from-above.jpg) |

| The shout | The first burst |
|---|---|
| ![Shout](renders/shout.jpg) | ![Burst](renders/burst.jpg) |

| Handbag | Smaller handbag | Purse | Teeth |
|---|---|---|---|
| ![Handbag](renders/handbag.jpg) | ![Smaller](renders/handbag-small.jpg) | ![Purse](renders/purse.jpg) | ![Teeth](renders/teeth.jpg) |

| Asleep | Close | Back | Bursting bag |
|---|---|---|---|
| ![Asleep](renders/grandpa.jpg) | ![Close](renders/grandpa-face.jpg) | ![Back](renders/grandpa-back.jpg) | ![Burst](renders/handbag-burst.jpg) |

| Waking | Shouting | Close | Stomping off |
|---|---|---|---|
| ![Waking](renders/grandpa-wake.jpg) | ![Shouting](renders/grandpa-shout.jpg) | ![Close](renders/grandpa-shout-face.jpg) | ![Stomping](renders/grandpa-stomp.jpg) |

Icons: [`nanas-handbag.png`](icons/nanas-handbag.png) and [`grandpas-nap.png`](icons/grandpas-nap.png), 512 × 512, see-through, with the sticker outline of the weapon icons.

## Big Phony throws it

His model and his own moves stay as they are. `phony-bag-moves.json` has eight more moves for the same parts, in the format of [his `moves.json`](../decoy-tower/README.md), at 30 frames a second.

![Pulls it out, waits, swings it, swings back, lets go](renders/phony-hands.jpg)

![Tossing up the purse, the big bag tossed, falling and punched, and the bag from the souvenir shop](renders/phony-gloves.jpg)

| Upgrades | How | Moves | The bag is off at |
|---|---|---|---:|
| Hands: Superstar 0–2, no Stuntman | The purse, like his tomatoes | `PurseTake` 0.9 s → `PurseHold` loop 1.5 s → `PurseThrow` 1.3 s | 0.63 s |
| Hands: Superstar 3–5, no Stuntman | A handbag, swung by its handles | `BagTake` 1.0 s → `BagHold` loop 3.0 s → `BagThrow` 2.1 s | 1.40 s |
| Boxing gloves: Stuntman 1–6 | One glove tosses it up, the other punches it away | `BagPunch` 1.7 s | 1.07 s |
| Superstar 6, with or without gloves | Both hands hold his statue, so it shoots out of the souvenir shop | `BagShop` 1.6 s | 0.80 s |

**Which bag:** the higher of his two paths decides. Purse at 0–2, smaller handbag at 3–4, big handbag at 5–6.

![The bag on his fingers](renders/phony-grip.jpg)

1. **Turn him to the crowd first.** Every throw goes to his front, −Y.
2. **While he has the bag,** put its root where `bag.tracks.<bag>` says, relative to the part in `bag.on`, from `bag.starts` until `bag.let_go`. The bag plays its `_Held` clip. In `PurseTake`, `BagTake` and `BagPunch` it grows as it comes out from behind his back.
3. **When he lets go,** the game moves the bag. `bag.flight` has the place of its root at that moment, from the middle of the tower, and the frame of `_Fly` to start on, so nothing jumps. Keep the root upright, let the bag's size go to 1 within 0.1 s, and turn its front to the camera on the way.
4. **It should land upright.** Play `_Fly` until it reaches frame 25 for the second time, exactly when the bag touches the ground. For the 1.6 s of the plan, its speed is (49 − start frame) ÷ 48, so 0.83 for a start on frame 9.
5. **On the ground:** `_Land`, then `_Idle`, and the fight starts.

If he's knocked out or topples while he holds a bag, hide it and let him take a new one afterwards.

![The flight and the landing](renders/handbag-flight.jpg)

**For the F1 menu:** his page is in [the plan](../../docs/big-phony.md#the-f1-page). Three more lines would help to tune these moves: how long the bag flies, how high, and how many somersaults it makes.

## Pieces

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. Every root is on the ground, in the middle of its piece.

| Piece | Size, x × y × z | Mesh | Triangles, full / LOD1 / LOD2 | Bones |
|---|---|---|---:|---:|
| `HandbagBig` | 3.1 × 2.0 × 3.5 m | `HandbagBig_Mesh` | 9,342 / 3,176 / 1,120 | 26 |
| | | `HandbagBig_Stuff`: what flies out | 3,934 / 1,572 / 625 | |
| `HandbagSmall` | 1.8 × 1.4 × 2.2 m | `HandbagSmall_Mesh` | 5,132 / 1,744 / 614 | 22 |
| | | `HandbagSmall_Stuff` | 2,902 / 1,148 / 452 | |
| `Purse` | 1.3 × 0.8 × 1.2 m | `Purse_Mesh` | 3,840 / 1,304 / 460 | 18 |
| | | `Purse_Stuff` | 1,920 / 768 / 304 | |
| `Teeth` | 1.2 × 1.3 × 1.2 m | `Teeth_Mesh` | 4,460 / 1,604 / 574 | 7 |
| `Grandpa` | 4.2 × 4.3 × 5.2 m asleep, parasol included | `Grandpa_Mesh` | 19,778 / 6,328 / 2,171 | 44 |
| | | `Grandpa_Chair` | 2,536 / 1,268 / 607 | |
| | | `Grandpa_Parasol` | 1,504 / 827 / 450 | |
| | | `Grandpa_Paper` | 320 / 320 / 320 | |
| | | `Grandpa_Zzz` | 228 / 136 / 68 | |
| | | `Grandpa_Shout`: three rings and QUIET! | 3,304 / 1,652 / 826 | |
| | | `Grandpa_Grumble`: the black cloud | 954 / 428 / 238 | |
| `surfer-tug` | | A clip on the surfers' shared skeleton | | 20 |

The .blend files hold the lighter meshes as `<piece>_LOD1` and `_LOD2`, on the same skeleton. `package.py` also writes a `.glb`, `-lod1.glb` and `-lod2.glb` per file. They are not in Git, because they can be made again in a few seconds.

## Clips

30 fps, in place. Loops end on a copy of frame 1, so a loop of 24 has 25 keys.

| Clip | Frames | What |
|---|---:|---|
| `<bag>_Held` | loop 48 | On Big Phony's fingers, the handles close together. The purse stands on his palm |
| `<bag>_Fly` | loop 24 | One somersault in the air, bottom first. Upright on frame 1. The game moves it |
| `<bag>_Land` | 1–28 | Hits the ground on frame 1, squashes, hops twice, ends on frame 1 of the idle |
| `HandbagSmall_PopOut`, `Purse_PopOut` | 1–25 | Jumps out of the bag before |
| `<bag>_Idle` | loop 48 | Waits and wobbles a little |
| `<bag>_Tug` | loop 24 | Pulled left and right, for a bag in good shape |
| `<bag>_Strain` | loop 24 | Bulges and shakes: about to burst |
| `<bag>_Burst` | 1–60 | Bursts on **frame 9**, opens up flat, the contents fly, then it shrinks away |
| `Teeth_PopOut` | 1–25 | Out of the purse, ends on frame 1 of the chatter |
| `Teeth_Chatter` | loop 12 | Three bites and two steps |
| `Teeth_Gone` | 1–31 | Last bite, last jump, gone |
| `Grandpa_Drop` | 1–41 | Lands with chair and parasol, still asleep |
| `Grandpa_Sleep` | loop 96 | One long snore, Zs rise |
| `Grandpa_Stir` | loop 96 | The crowd is getting loud: he frowns, fidgets and opens an eye |
| `Grandpa_Wake` | 1–25 | Jumps up, the paper flies off, chair and parasol slide 2 m back |
| `Grandpa_Shout` | 1–61 | Breathes in, shouts from **frame 21** |
| `Grandpa_Fold` | 1–41 | Folds the chair and the parasol, ends on frame 1 of the stomp |
| `Grandpa_Stomp` | loop 24 | Two angry steps with everything under his arm |
| `Surfer_Tug` | loop 24 | Two pulls. Hands about 1.4 m up |

## In the game

- **The chain:** `Held` → `Fly` → `Land` → `Idle` until the first surfer arrives → `Tug` → `Strain` when little of this bag's health is left → `Burst`. On frame 9 of the burst, start the next piece's `PopOut` at the same place. The last burst lets out `Teeth_PopOut`, then `Teeth_Chatter`, then `Teeth_Gone`.
- **Grandpa:** `Sleep` in the air, the end of `Drop` when he lands, then at once `Wake` → `Shout` → `Fold` → `Stomp`. Throw the crowd back on frame 21 of `Shout`. If too few surfers are near, he sleeps on. [The plan](../../docs/road-items.md#grandpa-with-the-model-he-has) has the details, and `Stir` is there if he should fidget first.
- **The game moves two loops** along −Y: the teeth 1.36 m per loop (3.4 m a second) and the stomping Grandpa 2.93 m per loop (3.7 m a second). At these speeds their feet don't slide.
- `HandbagBig_Drop` is gone, because the bag no longer falls from the sky.
- **Turn them to the camera when they land**, up to about 25° off. The badge, the tag and the newspaper are on the front. The sign is on the back.
- **QUIET! and the Zs are read from the front only.** They hang on the bones `word` and `zed_1` to `zed_3`, so those bones can be turned to the camera.
- The rings grow to 16.5 m around him, about the 16 m of `BlastRadius`. For another reach, scale `Grandpa_Shout` evenly, or the bones `ring_*`.
- **Tugging surfers** stand about 0.4 m from the bag's side and face it, without boards, playing `Surfer_Tug` at different points. When Grandpa shouts, the crowd's own `Wipeout_A` to `_C` and `Slide` fit, and `GetUp` after.
- Hide `_Stuff`, `_Shout`, `_Zzz`, `_Paper` and `_Grumble` while they aren't used. They are shrunk to almost nothing then, but still cost a draw.
- Sounds to look for: a clasp snapping, cloth ripping, a cork pop, chattering teeth, snoring, a creaking deckchair, "QUIET!", and grumbling.

## Materials

`M_RoadItems_Paint` and `M_RoadItems_Glow` share one 4096 colour map and one 4096 roughness/metal map, both in `source/maps/`. Glow is for the Zs, QUIET!, the rings and the bolts.

## Checks

- Each GLB was imported again. Triangles, materials, weights, skeletons and every clip match the .blend, with 0.000 m difference.
- Big Phony's moves were read back from the file: they start where the one before ends, and no bag goes through him (it may brush him), on all 33 mixes of upgrades. His arms are the only parts left out of that check.
- Feet stay on the road in all walking clips, within 5 cm.
- Seen from the driving camera on the coast map, about 30 m away and in the middle of a crowd: the bag reads by its bolt, Grandpa by his parasol and his Zs.

**Not done:** Unreal is not tested, and there are no collision shapes. For small things on the road they are big: Grandpa has 19,778 triangles, so use LOD1 beyond about 15 m. The tuggers' hands don't hold on to the moving bag exactly. While he stomps, the closed parasol lies through the frame of the chair. Big Phony's fingers don't bend, so the bags hang on flat fingers, and the handle of the smaller bag stretches a little to fit over his glove. The bag appears small from behind his back and grows, which shows if you look at him from behind. Up close, the bursting bag folds open more like a flower than like torn cloth.

## Rebuild

Everything runs without a graphics card, with Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1). Set `GPU=1` to use one for the game pictures and icons. Run from this folder.

```sh
python source/paint.py                    # both maps
python source/package.py nanas-handbag    # .blend and three .glb files
python source/package.py grandpas-nap
python source/surfers.py                  # surfer-tug
python source/phony.py                    # phony-bag-moves.json. With check: looks for jumps and for bags that go through him
python source/verify.py nanas-handbag     # also grandpas-nap and surfer-tug
python source/stage.py tug 100 36 work    # also throw, landing, fight-all, shout and burst
python source/studio.py 1600              # each piece on its own. LOD=1 or 2 shows the lighter versions
python source/phony_pictures.py hands     # also gloves, grip and flight
python source/icon.py nanas-handbag       # also grandpas-nap
python source/pictures.py                 # small JPGs for renders/
```

The scripts read `super-weapons/`, `surfers/`, `hero-buggy/` and `decoy-tower/`.
