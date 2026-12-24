# Wipeout Buggy · Lord Thermidor

The lobster boss for the ship. The kitchen wanted to serve him, but he put on a bow tie and had himself promoted to guest. The card on his trolley still says CATCH OF THE DAY, crossed out in blue pen, with GUEST under it. The idea and the fight are in [his brief](../../../docs/new-bosses/lord-thermidor.md).

![Lord Thermidor on deck with the buggy, two surfers and Tiny](renders/size.jpg)

| | Lord Thermidor | Loose pieces |
|---|---|---|
| File | `lord-thermidor.blend` (17 MB) | `thermidor-props.blend` (1.5 MB) |
| Size, W × L × H | 12.8 × 14.1 × 11.7 m, the trolley alone 6.7 × 9.7 m | see below |
| Triangles, step 0 / 1 / 2 / 3 | near 49,460 / 49,544 / 48,632 / 46,858 | 260 to 764 each |
| from 35 m | 18,945 / 18,976 / 18,616 / 17,922 | |
| from 80 m | 5,795 / 5,601 / 5,377 / 5,139 | |
| Skeleton | `LT_Rig`, 45 bones, at most 2 on a vertex | none |
| Material | one, `lord-thermidor \| atlas` | one, `thermidor-props \| atlas` |
| Pictures: color, roughness/metal, normal | 2048 each | 1024, 512, 512 |

One unit is one metre, Z is up, **the front is −Y** and the origin is on the ground in the middle. 30 frames a second. Pictures are packed. The GLB isn't in Git, the `rig` step below makes it in `work/`.

![The buggy's view: a tip of the gravy boat, and butter on the deck](renders/driver.jpg)

## Damage steps

A mesh belongs to a step when that digit is in its name, like `LT_S012_Body_LOD0`. Show one step at a time.

![All four steps](renders/damage.jpg)

| Step | What you see |
|---|---|
| 0 Healthy | Everything polished. Blue rubber bands on both claws |
| 1 Below 66% | The band on the big claw has snapped. Cracked monocle, a plaster on the claw, holes in the tablecloth |
| 2 Below 33% | Both bands gone, the bow tie hangs open, a feeler is bent, and one wheel is gone, so its fork drags along |
| 3 Beaten | A small lobster in his own platter of water, the silver lid for a hat. For `Wipeout` from frame 70 and `Bath_Loop` |

## Clips

Frames count from 1. Everything plays in place, the game does the moving. A loop's last frame is a copy of its first, so `Roll` has 49 keys for 48 frames.

![Nine of his moves](renders/moves.jpg)

| Clip | Frames | What happens |
|---|---:|---|
| Roll | 48, loop | Rolls along like royalty, one front wheel wobbles. The wheels turn once, which is 5.0 m, so it fits **3.1 m/s** |
| Entrance | 110 | The silver lid lifts, he polishes his monocle, and only then does he look at you |
| Slide_L, Slide_R | 24, loop | Rolls to his own left or right and leans the other way. The face stays calm |
| Snip | 72 | The big claw **clacks on 14 and 26 and hits on 40** |
| Butter | 60 | Tips the gravy boat. **The puddle lands on 36** |
| Ring | 60 | **Rings on 12, 24 and 36. The waiters come on 45** |
| Tip | 30 | The trolley turns over and **he's on his back on 18.** His shirt rolls up like a blind |
| Belly_Loop | 48, loop | On his back, legs paddling, the wheels still spin. **This is when he takes double damage** |
| Tip_Up | 36 | Swings back up and straightens his bow tie |
| Attack | 60 | A slap with the big claw. **Hit on 34** |
| Stunned | 60, loop | Spirals in his eyes. A cuckoo clock would be jealous |
| Wipeout | 180 | The trolley leaves without him. **Switch to step 3 on 70,** when the lid falls on him. **It lifts on 140** |
| Bath_Loop | 60, loop | Extra. Sits in his bath, for as long as somebody watches after `Wipeout` |
| Souvenir | 121, loop | The snow globe is stuck on his big claw. He looks in, and he's touched |
| Wash | 65, loop | Scrubs his back with the napkin, then dries the monocle |
| Refuse | 90 | Looks at the ice cream through the monocle and sends it back to the kitchen |
| Wrestled | 150 | The Big Hunk holds both claws. **Frames 18 to 108 can repeat, he's pushed away on 116.** They stand **7.5 m** apart, origin to origin, face to face |

`Snip`, `Butter`, `Ring`, `Attack`, `Souvenir`, `Wash`, `Refuse` and `Wrestled` start and end on the first frame of `Roll`. `Entrance` and `Tip_Up` end there. `Tip` ends on the first frame of `Belly_Loop`, and `Wipeout` on the first of `Bath_Loop`.

![Snow globe, car wash, free samples and the Big Hunk](renders/towers.jpg)

## Weak spot

**His belly, in hot pink `#ff3d8b` with quilted flowers, like the armchair he'd rather sit in.** The shirt covers it until he tips over. The pink is nowhere else on him. In `Belly_Loop` its middle is about 6 m above the ground, and it's roughly 3 m wide.

![On his back, with the belly showing](renders/belly.jpg)

## For the game

**Points.** Positions are in the rest pose.

| Point | Bone | X, Y, Z |
|---|---|---|
| `Point_Hat` | `head` | 0, -0.25, 9.72 |
| `Point_Foam` | `chest` | 0, -1.30, 6.50 |
| `Point_Globe` | `claw_L` | 4.54, -0.96, 9.78 |
| `Point_Shirt` | `chest` | 0, -1.95, 5.20 |

- **Snow globe:** put the middle of its glass ball on `Point_Globe`. In the picture `SurferGlobe` is 1.45 times as big and its foot is 1.2 m below the point.
- **Reach:** the closed claw gets 10 m in front of the origin in `Snip` and `Attack`. The brief hits up to 12 m, so the last 2 m need a shock wave or a splash.
- **Room on his back:** `Belly_Loop` covers 9.3 m to the front, 5.8 m to the back, 7.5 m to his left and 5.3 m to his right.
- **Bones that shrink to 0.001:** `bib` and `bib_roll` (the shirt and the rolled-up shirt), and at the end also `trolley`, `bell` and `gravy`. In step 3 those three wait 60 m behind him, so set his bounds by hand.
- **Simple collision:** a box for the trolley and a capsule for him. Give feelers, bell, gravy boat, napkin and monocle none.

### The loose pieces

![Butter, waiters, tray, bow tie and rubber band](renders/props.jpg)

The tray and the bow tie at the front are shown two and three times as big.

| Object | Size | Triangles | Origin and use |
|---|---|---:|---|
| `Thermidor_Butter` | 10.5 × 10.0 m, 0.12 m high, two lumps 0.4 m | 754 | On the ground, in the middle |
| `Thermidor_Tray` | 0.94 m across, 0.42 m high with its lid | 764 | Bottom, in the middle. Goes on a waiter's raised hand |
| `Thermidor_BowTie` | 0.52 × 0.54 × 0.16 m | 452 | **The middle of the neck,** not the ground. On a surfer from `surfer-crowd` it goes on the bone `neck`, at 0, -0.08, 1.25 of the rest pose |
| `Thermidor_Band` | 3.9 × 1.5 × 1.0 m | 260 | Its own middle, so it can spin. The rubber band flies off when a step changes |

## The end

![Beaten, in his bath, with the lid for a hat](renders/ending.jpg)

![Three moments of Wipeout](renders/ending-steps.jpg)

## Closer

![The face](renders/face.jpg)

![From behind, with his own sea water on ice](renders/back.jpg)

![Near, from 35 m and from 80 m](renders/versions.jpg)

[A crowd with waiters, and the bell rings](renders/hero.jpg)

## Checked, and what isn't great

`verify.py` checks the finished file: bones, weights, names, clip lengths, loops, first and last poses, and it loads the GLB back in and compares nine poses. All of it passes.

- **Not tried in Unreal.** Nothing of him has been in the game yet.
- **Near, he has about 10% more triangles** than the 45,000 of the brief. From 80 m it's up to 5% more than 5,500.
- **While he lies on his back,** the bottle and the ice bucket stick up to 1.8 m into the ground under the trolley. You can't see it on solid ground.
- **Wheels sink up to 0.25 m** into the ground for a moment in `Snip` and the slides, because the trolley leans.
- **In `Wipeout` and `Tip_Up` the tail dips into the ground** for a few frames while he flies.
- **The version for 80 m** has no monocle chain, teeth or shirt collar.
- **`Wrestled` was only looked at in a few frames** together with the Big Hunk. His flippers rest on the claws and don't close around them.
- **The deck, railing and sea** in the pictures are staging, not part of the files.

## Rebuild

With Blender 5.3 as a Python module (`bpy`), in `source/`:

```sh
python artwork.py                         # sofa pattern, card, crest and label
python assemble.py -- model               # sculpts everything, seconds
python assemble.py -- bake color          # then orm and normal, 2 to 3 minutes each on 4 cores
python assemble.py -- rig                 # skeleton, clips, lighter versions, .blend and .glb
python props.py                           # the loose pieces
python verify.py                          # the checks above
python pictures.py                        # all pictures, or name one: python pictures.py face
python motion.py ../lord-thermidor.blend out.png front 0 Snip:14,26,40     # a quick contact sheet
```

`lord.py` is the lobster, `moves.py` is what he does, `scenes.py` is who stands where in the pictures. The scripts borrow `kit.py`, `anim.py` and `tools.py` from `../../source` and the iris from the first bosses, and never change them.
