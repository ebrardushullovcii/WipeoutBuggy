# Wipeout Buggy · Gulp

The mini evolution of the inflatable flamingo, built with Blender in a cloud session on top of the finished model in [`more-weapons`](../../more-weapons/README.md). That one is unchanged.

**The joke:** the flamingo has found the buffet. He stands on a dinner plate next to a sign that says ALL YOU CAN EAT, wears a surfer bib and holds a knife and fork. He swallows surfers whole. Their legs kick out of the beak, then a lump with a face squeaks down the neck, and the belly takes the shape of everyone inside. The duck ring around him gets tighter and tighter. When he's full: BURP! Nobody gets hurt.

| In action | The burp |
|---|---|
| ![Gulp](renders/gulp.jpg) | ![Burp](renders/burp.jpg) |

Level 5 on the left, Gulp on the right:

![Level 5 and Gulp](renders/compare-with-level-5.jpg)

| Empty | Full |
|---|---|
| ![Empty](renders/empty.jpg) | ![Full](renders/full.jpg) |

| Swallowing | On the way down | The blast |
|---|---|---|
| ![Swallowing](renders/swallow.jpg) | ![Lump](renders/lump.jpg) | ![Blast](renders/burp-blast.jpg) |

## Pieces

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. All clips run at **24 fps** like the finished flamingo and stay in place. Loops end on a copy of frame 1.

| Root | Meshes | Size, x × y × z | Triangles, full / LOD1 / LOD2 | Bones |
|---|---|---|---:|---:|
| `Gulp`, the car part | `Gulp_Mesh` | 1.04 × 0.99 × 1.21 m, 1.7 m with heads | 16,032 / 5,770 / 2,083 | 26 |
| | `Gulp_Head_1`, `_2`, `_3` | | 3,246 / 1,166 / 446 each | same |
| | `Gulp_HitchArms`, only for the bumpers | 0.35 × 0.83 × 0.16 m | 496 / 248 / 124 | – |
| `GulpNeck`, one per head that is out | `GulpNeck_Mesh` | 1.1 m wide, reaches 7.3 m | 9,434 / 3,396 / 1,218 | 13 |
| `BurpBlast` | `BurpBlast_Mesh` | 5.0 × 6.9 × 5.0 m | 13,056 / 5,222 / 2,087 | 28 |
| `BurpWord` | `BurpWord_Mesh` | 4.7 × 0.3 × 1.3 m | 1,784 / 1,604 / 1,248 | 6 |
| `surfer-gulped` | Two clips for the shared surfer skeleton | | | 20 |

| Clip | Frames | What happens |
|---|---:|---|
| `Gulp_Idle_0` to `Gulp_Idle_5` | 49, loop | He waits, with 0 to 5 surfers inside |
| `Gulp_Swallow_1` to `Gulp_Swallow_5` | 17, once | Someone arrives in the belly. `_3` starts like `Idle_2` and ends like `Idle_3` |
| `Gulp_Burp` | 49, once | From `Idle_5`: he swells, lets go on frame 21, and ends like `Idle_0` |
| `Gulp_Appear` | 29, once | For the moment he evolves. Ends like `Idle_0` |
| `GulpNeck_Hover` | 49, loop | The neck waits, stretched out |
| `GulpNeck_Swallow` | 32, once | The beak opens, shuts on frame 7, the head goes back with the legs kicking until about 15, and the lump travels down and arrives on 29 |
| `GulpNeck_Burp` | 49, once | Lets go on frame 21, like `Gulp_Burp`. Start both together |
| `Burp_Blast` | 31, once | Green bubbles, three rings, a flip-flop and other things he shouldn't have eaten. Start it on frame 21 of the burp |
| `Burp_Word` | 37, once | The letters pop up one by one, wobble and float away |
| `Surfer_Gulped` | 13, loop | Head first in the beak, legs kicking |
| `Surfer_Burped` | 25, loop | Flies through the air, surprised |

## In the game

**The car part**
- `Gulp` replaces `Flamingo` and takes its places: the same positions, all turned 180° so he looks at the player. There's one more place, because he is wider than before.

| | Position | Turn |
|---|---|---:|
| Roof, middle | (0, 0.28, 2.18) | 180° |
| Hood, middle | (0, −1.02, 1.045) | 180° |
| Rear wing, middle | (0, 1.62, 1.505) | 180° |
| Rear bumper, with `Gulp_HitchArms` | (0, 2.38, 0.50) | 180° |
| New: front bumper, with `Gulp_HitchArms` | (0, −2.30, 0.60) | 180° |

- He always has three heads, because he evolves from level 5.

**Swallowing**
1. Put a `GulpNeck` at the empty `Gulp_Spot_1`, `_2` or `_3`, turn its −Y towards the surfer, and hide the small head with the same number while the neck is out.
2. At size 1 the beak closes 7.3 m away and 1.5 m lower. Scale it evenly by distance ÷ 7.3, and tilt it a little if the target is higher or lower. Reach 12 m makes size 1.6.
3. Play `GulpNeck_Swallow`. On **frame 7**, attach the surfer to the empty `GulpNeck_Guest` without an offset, playing `Surfer_Gulped` and without his board. Leave the board on the ground. Hide him on about frame 16, when he is inside. Counter-scale him if the neck isn't at size 1.
4. On **frame 29**, play the next `Gulp_Swallow_…`, then the `Gulp_Idle_…` with the same number.

One swallow takes 1.33 seconds. With three heads, that's one surfer every 0.45 seconds, the `Interval` of level 5.

**Burping**
1. Burp at five surfers, or before the first one has been inside for `EvolutionHoldSeconds` (6 seconds). `Gulp_Burp` starts from the full belly; with fewer inside, blend into it over 3 frames.
2. Play it with one `GulpNeck` on the middle spot, playing `GulpNeck_Burp`, turned towards the biggest group. Hide the middle small head.
3. On **frame 21**, put `BurpBlast` at the empty `GulpNeck_Beak`, with its −Y along the neck, and let everyone inside fly out along it in `Surfer_Burped`. It covers about 7 m × 5 m. Whoever it hits can play `Surfer_Blasted` from `more-weapons`. After landing, the swallowed ones are dizzy and safe from him for a while, as in [weapon-evolutions.md](../../../docs/weapon-evolutions.md).
4. Show `BurpWord` above the car with its −Y towards the camera. In the picture it is 25% larger. Draw it unlit: with the sun behind it, the letters get dark.

Bosses and the tower breaker don't fit into the neck. Let him peck them with the finished `PeckNeck`.

**F1 menu lines:** burp now (Enter) · surfers in the belly, 0 to 5 · surfers until he burps, 5 · size of the burp, 100% · show BURP!, on.

**Sounds it needs:** gulp, squeaky rubber as the lump travels, a stretch when someone arrives, a big burp.

## Materials

Most of it uses the finished weapon's `M_Weapons5_Paint`. Only the plate, sign, bib and faces use `M_Gulp_Paint`: one 2048 colour map and one 2048 roughness/metal map in `source/maps/`.

## Checks

- The three GLBs and `surfer-gulped` were imported again. Triangles, materials, weights, skeletons and every clip match the .blend, and every loop closes.
- `fit_sets.py` sweeps him through all his clips in all five places and tries every set of six weapons, 368,525 in all. **280 sets, 0.08%, find no free place.** Most of them have the laser headlights and pinball or Sharknado in them. Without the front bumper it would be 2,167.
- In each place he touches only what he stands on.

**Not done:** Unreal is not tested, and there are no collision shapes. Full, he has 26,000 triangles with his heads, against 10,154 for the finished one, so use LOD1 for the car part when many weapons are on the car. The burp's bubbles have visible corners from close up. On the motorcycle and Cannonball he has only been thought through, not tested.

## Rebuild

Everything runs without a graphics card, with Blender as a Python module (`pip install bpy pillow numpy shapely`, tested with bpy 5.3.1). Set `GPU=1` to use one for the pictures. Run from `source/`.

```sh
python paint.py                    # both maps
python surfers.py                  # surfer-gulped
python package.py                  # gulp.blend and three .glb files
python verify.py                   # everything against the exported files
python fit_sets.py                 # any six weapons on the car, about 5 minutes
python stage.py gulp 100 40        # also burp and compare. Pictures land in work/
python studio.py 1400              # each piece on its own
python pictures.py                 # small JPGs for renders/
```

`look.py` makes small check pictures. The GLBs are not in Git, because they can be made again in a few seconds. The icon is the finished one in the purple ring of all evolutions.
