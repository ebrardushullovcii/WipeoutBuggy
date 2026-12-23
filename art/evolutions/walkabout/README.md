# Wipeout Buggy · Walkabout

The mini evolution of the black hole drain, built with Blender in a cloud session. It uses the tools, light and coast map of [`super-weapons`](../../super-weapons/README.md), and stands beside the finished [drain](../../more-weapons/README.md), which isn't changed.

**The joke:** whoever lives down there was tired of waiting for lunch. He has pushed his mouth up through the drain, bars and all, and now goes to find it himself, with his bath water around him. Because he's still on the chain, the plug rattles along behind.

![Walkabout on the coast. The front one is eating, the one at the back is on his way](renders/coast.jpg)

| On its own | Eating |
|---|---|
| ![Walkabout](renders/walkabout.jpg) | ![Walkabout eating](renders/gulp.jpg) |

Level 5 and the evolution, same scale:

![The drain at level 5 and Walkabout](renders/level-5-and-walkabout.jpg)

![From behind](renders/walkabout-back.jpg)

## The piece

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. All clips run at 30 fps and stay in place. Loops end on a copy of frame 1, so a loop of 48 has 49 keys.

| Mesh | Size, x × y × z | Triangles, full / LOD1 / LOD2 | Bones |
|---|---|---:|---:|
| `Walkabout_Mesh` | 8.6 × 9.8 × 4.1 m, with the plug behind | 21,462 / 7,725 / 2,789 | 34 |

**The root is the middle of the pool, on the ground,** like the drain's. The water reaches 4 m, so **scale evenly by `Radius` ÷ 4,** also like the drain. At level 5 that's 1.625, and he's 6.5 m tall.

| Clip | Frames | What |
|---|---:|---|
| `Walkabout_Rise` | 1 to 25, once | The plug pops on frame 5, the lips push up through the ring, the eyes come out last |
| `Walkabout_Roam` | 48, loop | Two steps of a very large snail. The water turns, the eyes look for the next group, the plug hops |
| `Walkabout_Gulp` | 1 to 37, once | Rears up, opens wide by **frame 12**, snaps shut on **frame 14**, chews, swallows on frame 28 |
| `Walkabout_Leave` | 1 to 43, once | Burps on frame 11, somebody's shorts fly out, he sinks, and the plug drops into the hole on frame 36 |

`Rise`, `Gulp` and `Leave` all join frame 1 of `Roam`.

The .blend holds the lighter meshes as `_LOD1` and `_LOD2`, on the same skeleton. `package.py` also writes `walkabout.glb`, `-lod1.glb` and `-lod2.glb`. They aren't in Git, because they can be made again in a few seconds.

## In the game

What it does and its rules are in [`docs/weapon-evolutions.md`](../../../docs/weapon-evolutions.md). For the model:

- **Move** the root over the ground with −Y in the direction of travel, and tilt it with the slope. The pool is flat, so on bumpy ground lift it a few centimetres. He takes two steps per loop. At scale 1.625, about 3 m/s should fit the steps, which is a guess.
- **Turn slowly,** because the plug swings on its chain inside the clip and doesn't know about turns. If turns look stiff, turn `chain_1` to `chain_4` and `plug` a little later than the root.
- **Eating:** surfers on the water circle him in `Surfer_Swirled`, −Y towards the middle. When there's a group in front, play `Walkabout_Gulp`. From frame 8 to 13, pull them to the bone `mouth` in `Surfer_Dropped` or `Surfer_Flushed`, and hide them on frame 14 when the lips are shut.
- The mouth has a throat about 0.9 m deep with a small galaxy at the bottom, so surfers can really go in. The ground isn't open below him.
- **The tower breaker is too wide,** as with the drain. Suggestion: play `Breaker_Stuck` on the bone `mouth` and skip the swallowing.
- **On the car** nothing changes, `Tub` stays.
- **F1 menu,** suggestions: evolve now, speed, pause between two bites, size, and a button for each clip.

## Materials

`M_Walkabout_Paint` and `M_Walkabout_Glow` share one 2048 colour map and one 2048 roughness/metal map, both in `source/maps/` (green is roughness, blue is metal). Only the galaxy in the throat glows.

## Checks

- Each GLB was imported again. Triangles, materials, weights, skeleton and every clip match the .blend, with 0.000 m difference.
- The loop closes, and every clip joins frame 1 of `Roam`.

**Not done:** Unreal isn't tested, and there are no collision shapes. The pool and the junk on it are one stiff piece, so the duck, the bucket and the flip-flop sometimes pass through the tongue. While he chews, a bit of the tongue can show below the lower lip. The water doesn't flow by itself, it only turns.

## Rebuild

Everything runs without a graphics card, with Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1). Set `GPU=1` to use one for the picture on the coast. The tools are those of [Joyride](../joyride/README.md). Run from this folder.

```sh
python source/paint.py                                        # both maps
python ../joyride/source/package.py walkabout                 # walkabout .blend and three .glb files
python ../joyride/source/verify.py walkabout walkabout
python ../joyride/source/stage.py walkabout 100 48            # on the coast
python ../joyride/source/studio.py walkabout 1600             # on a plain background. LOD=1 or 2 shows the lighter versions
python ../joyride/source/look.py walkabout Walkabout_Gulp 12:25:12       # small check pictures: clip, then frame:direction:height
python ../joyride/source/pictures.py walkabout                # small JPGs for renders/
python ../tools/evolution_icon.py ../../more-weapons/icons/black-hole-drain.png icons/walkabout.png
```
