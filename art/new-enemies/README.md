# Wipeout Buggy · Enemies that ask questions

Rubber surfer, surfer leader, surfer chain, and gear that shows who is tough. All on the crowd's own body, its 21 bones and its movements. One unit is one metre, Z is up, everything faces −Y, **30 fps like the crowd**. Positions are in Blender axes. No downloaded models or generated images were used.

![Rubber surfer, leader, a piece of the chain, and the two steps of gear](renders/all-four.jpg)
![About 80 surfers from behind the car, the new ones between 12 and 60 m in front of it](renders/driver.jpg)

## The jokes

- **Rubber surfer.** He can't swim, so he wears all his swim rings at once, the spare ones on his head, and looks like a toddler's stacking toy. The biggest one, a real lifebuoy, stands upright on top. Instead of a board he carries an air pump, because he always leaks a bit. In the end somebody pulls the plug, and he flies off like a balloon.
- **Leader.** A general in a newspaper hat (I AM IN CHARGE, and next to it: NOBODY LISTENS), with kitchen sponges for epaulettes, bottle caps for medals and a foam finger that says he's number one. The sign with the arrow is his own idea. The chest on his back can't stand him. It rolls its eyes, licks his hat, and there is a HELP ME sign where he can't see it. When he is beaten, it pushes itself off, and that knocks him flat on his face. Then it puts on its shades.
- **Chain.** They do the can-can, with their boards on their backs like a fence. The weakest link needs the toilet. Drive through there.
- **Toughness.** Step 1 was dressed by a worried mother: water wings, pool noodles and the safety flag from the child's bike. Step 2 found the kitchen: a cooking pot, oven mitts on the noodles like raised fists, a barbecue grate, boogie boards for shin guards, war paint made of sunscreen, and a very grim face.

## Tell them apart

| Who | What sticks out of the crowd |
|---|---|
| Rubber surfer | A lifebuoy, over a metre wide, standing upright above his head, red and white. Round below, no board. Blue and white in the desert |
| Leader | A sign high above the crowd, and a chest bigger than he is |
| Chain | A fence of boards, all kicking in time. One is doing something else |
| Step 1 | One fat noodle in neon and black, with a neon flag |
| Step 2 | Two noodles in a V with red oven mitts on the tips, and a shiny pot |

In the wave preview each step has its own picture: `icons/noodles-surfer.png` for step 1 (made with `source/icon_noodles.py`) and `icons/tough-surfer.png` for step 2. The screens use them as `enemy-noodles` and `enemy-tough`.

**Draw the rubber surfer and everybody with gear 1.1 times as big**, body and gear together. In the crowd test they are clear at 50 m from the car, where the first version was clear only to about 35 m. The mitts are still clear at 60 m. At that distance, flag and lifebuoy can disappear behind bigger ones in front of them. The leader keeps his size and is clear at 46 m.

![The far part of the crowd test, three times as big, before and now](renders/far-away.jpg)

## Files

| File | What is in it |
|---|---|
| `rubber.blend` | `surfer-rubber_LOD0` to `_LOD3` and his clips |
| `leader.blend` | `surfer-leader_LOD0` to `_LOD3` and his clips |
| `leader-chest.blend` | The loot chest on its own 12 bones, `Chest_LOD0` to `3`, `Chest_Shades_LOD0` to `3`, with new clips |
| `chain.blend` | Only clips. Kip is in there to look at them |
| `tough-coast.blend`, `tough-desert.blend` | `tough1_LOD0` to `3` for everybody, `tough2-<look>_LOD0` to `3`, one Run to look at. The coast file also has the loose pieces |

| Triangles | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---:|---:|---:|---:|
| Basic surfer, for comparison | 11,860 | 3,998 | 1,198 | 364 |
| Rubber surfer | 14,212 | 5,106 | 1,696 | 672 |
| Leader | 11,086 | 4,712 | 1,445 | 427 |
| His chest, with shades | 3,422 | 1,220 | 342 | 150 |
| Step 1, on top of the surfer | 1,058 | 438 | 340 | 124 |
| Step 2, on top of the surfer | 3,366 | 1,564 | 688 | 321 |

Everything shares one material with one 2048 colour picture and one 2048 roughness/metal picture. In the desert use `source/maps/NewEnemies_Desert.png` instead, it fits all meshes. The chest keeps the loot chest's own picture.

## For the game

**One skeleton.** The bones have the crowd's names and rest pose, so rubber surfer and leader can be two more looks of the surfer, the gear works like the beach ball suit, and the new clips are only more rows in the picture of bone movements. All clips for the weapons are made for these bones too. What the rubber surfer and the leader hold hangs on the bone `board`, so hiding the board hides pump and sign as well.

**Loops** (they end on a copy of their first frame): `Rubber_Run`, `Rubber_Pump`, `Leader_March`, `Chain_Run`, `Chain_Sway`, `Chain_Kick`, `Chain_Weak`, `Chain_Sway_Tight`, `Chain_Weak_Tight`, `Chest_Ride`. All others play once.

### Rubber surfer

| Clip | Frames | When |
|---|---:|---|
| `Rubber_Run` | 19 | Instead of Run, 4 m/s |
| `Rubber_Boing_A`, `_B` | 10 | A small hit. He keeps running and only the rings jiggle. A begins on frame 1 of the run, B on frame 10 |
| `Rubber_Pop` | 55 | A strong hit that he survives. The plug pops on frame 4, he gets thin, and plugs himself again on 45 |
| `Rubber_Pump` | 49 | Three strokes, while he waits or gets his rubber back |
| `Rubber_Deflate` | 71 | Beaten. Swells up, takes off on frame 9, flies loops up to 1.2 m to each side and 2 m high, lies flat from frame 53 |

### Leader and his chest

| Clip | Frames | When |
|---|---:|---|
| `Leader_March` | 19 | Instead of Run, 4 m/s |
| `Leader_Command` | 61 | Now and then: stops and points with the finger, on frames 14, 24 and 34 |
| `Leader_Beaten` | 51 | The chest leaves on frame 6, he lies on his face from frame 21 |
| `Chest_Ride` | 91 | On his back. Rolls its eyes, puts out its tongue from frame 47 to 73, then looks innocent |
| `Chest_Free` | 71 | Once. Pushes off, one somersault, lands on frame 25, laughs, shades on |

- **On his back:** put the chest at (0, 0.62, 1.60) in his rest pose and let it follow the bone `chest`. The clips already make it 0.6 times as large as the loot chest.
- **Letting go:** on frame 6 of `Leader_Beaten`, take it off the bone, stand it on the ground 1.0 m behind him (+Y, facing the way he does) and play `Chest_Free`. It starts where it was on his back and grows to full size in the air.
- **Then it is loot:** the last frame of `Chest_Free` is the first frame of `Loot_Idle`, so swap it for the real loot chest there.

### Chain

Everybody faces the middle. **The hands of neighbours meet at half their distance,** so one number decides everything: `h`, from the middle of a surfer sideways to the hand.

- Radius of a ring of `n` surfers: **R = h ÷ tan(180° ÷ n)**, with one surfer every 360° ÷ n. In a straight line they stand 2 × h apart.
- `h` is **0.80 m** in the wide clips and **0.62 m** in the tight ones. The hands are 1.03 m above the ground.

| Surfers | Wide ring | Tight ring |
|---:|---:|---:|
| 8 | 1.93 m | 1.50 m |
| 9 | 2.20 m | 1.70 m |
| 10 | 2.46 m | 1.91 m |
| 11 | 2.72 m | 2.11 m |
| 12 | 2.99 m | 2.31 m |

**The buggy needs at least 11.** Its corners reach 2.45 m from its middle. With 8 to 10, let them close in front of the car as an arc instead of a full ring.

| Clip | Frames | When |
|---|---:|---|
| `Chain_Run` | 19 | Running up with both arms out, 4 m/s |
| `Chain_Link` | 19 | Stops and grabs, the hands meet on frame 8. Begin it for all at once, at the wide radius |
| `Chain_Sway`, `Chain_Kick` | 49 | Holding the ring, and the can-can to taunt you |
| `Chain_Weak` | 49 | One in every chain, at the weak spot |
| `Chain_Close` | 49 | Four small steps to the middle, from wide to tight. On frame f, h = 0.80 − 0.18 × s² × (3 − 2s), with s = (f − 1) ÷ 48 |
| `Chain_Sway_Tight`, `Chain_Weak_Tight` | 49 | Holding the tight ring |
| `Chain_LookUp` | 57 | You jump over them: heads follow from the front to the back, straight up at frame 31. Nobody lets go |
| `Chain_Torn_R`, `_L` | 61 | You drive through beside him, on his right or left. Spins twice, then looks for the hand he was holding |

- **Everybody has to be on the same frame** of the holding clips. Sway, Kick and Weak share one path for the hands, so any mix of them holds together.
- The boards ride on their backs in all chain clips.
- Measured in rings of 8, 10 and 12 with every mix of the holding clips: the hands meet within 2.7 cm, well inside a fist.

### Toughness

- Draw `tough1` or `tough2-<look>` on top of the surfer, with his own bones and the same frame.
- **It comes off at any moment:** just stop drawing it. When Gurgle washes it off, spin `loose_pot`, `loose_noodle`, `loose_mitt`, `loose_wing` and `loose_grate` in the whirlpool. They have no skeleton, and their origin is in the middle.
- One washing can take one step: from 2 to 1, then to none.
- The gear for the desert fits over the desert hats, so use `tough-desert` there. June's umbrella pokes out of the pot on purpose.

## Checked

- Every GLB was loaded again: meshes, triangles, bones, clips and poses match, and the loops close.
- All 36 clips for the weapons (`more-weapons`, `super-weapons`, `last-weapons`) were played on the rubber surfer, the leader and the gear. Same bones, same movements. How much the rings and the chest press into arms or ground in each of them was not looked at.

- Not tested in Unreal.

## Known limits

- The face is fixed, so the grim look comes from brows and paint, and the mouth still smiles.
- Noodles, flag and mitts were tested against heads, hats, hands and boards in all 11 clips of the crowd (`touch.py`). Hats and hair press up to 6 cm into the foam, most of all Coco's hair. In the first version it was up to 4 cm.
- While somebody tumbles through a wipeout, the tips dip into the sand for a moment, up to 57 cm. The lifebuoy does the same with the crowd's wipeouts, up to 48 cm.
- The crowd test was only drawn on the coast. In the desert the shapes are the same, and only the lifebuoy has other colours.
- Swim rings cover the hips, so knees press into the lowest ring while running.
- Air, dust and splashes need real effects in the game.

## Rebuild

From `source/`, with Blender 5.3.1. GLBs are not in git.

```sh
python paint.py                    # the pictures, needs Pillow, NumPy and Mac fonts
./run.sh build.py rubber           # or leader, chain, tough coast, tough desert: .blend and .glb
./run.sh chest.py                  # leader-chest
./run.sh check.py rubber           # or leader, chain, tough-coast, tough-desert, leader-chest
./run.sh strip.py rubber rubber 22 8 6 2.2 Rubber_Run:1,5,10,14 && ./run.sh draft.py rubber 60 4
```

`run.sh` runs one job at a time and stops it above 3 GB of memory. `people.py` has the figures and the gear, `moves.py` all movements. The scripts read the crowd, the loot chest and the coast map and never change them.
