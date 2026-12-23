# Wipeout Buggy · Wobbly Tower

The mini evolution of the crab crew, built with Blender in a cloud session. The rules are in [`docs/weapon-evolutions.md`](../../../docs/weapon-evolutions.md). It stands beside the finished [crabs](../../more-weapons/README.md), which aren't changed.

**The joke:** nine crabs stand on top of each other, under their own sign that says MAX. 3 CRABS. The one at the bottom sweats, the sixth does a handstand, and the king on top waves a chequered flag. Then they all fall over onto the crowd.

![Wobbly Tower on the coast, from the driving camera](renders/in-the-game.jpg)

| On its own | Level 5 and the evolution, same scale |
|---|---|
| ![Wobbly Tower](renders/close-up-tower.jpg) | ![Crab crew at level 5 and evolved](renders/level-5-and-evolved.jpg) |

| Bottom | Top | Back |
|---|---|---|
| ![Bottom](renders/close-up-bottom.jpg) | ![Top](renders/close-up-top.jpg) | ![Back](renders/close-up-back.jpg) |

| Falling | Landed |
|---|---|
| ![Falling](renders/close-up-fall.jpg) | ![Landed](renders/close-up-landed.jpg) |

## Pieces

One unit is one metre, Z is up and the front is −Y. All clips run at 24 fps and stay in place. Loops end on a copy of frame 1.

| Mesh | What | Size | Triangles, full / LOD1 / LOD2 |
|---|---|---|---:|
| `WobblyTower_Mesh` | Eight of the finished crabs and the king, plus the sign and the flag | 4.9 m high, 5.3 m with the flag, 2.8 m wide with the sign | 25,827 / 9,283 / 3,093 |

It's one mesh on `WobblyTower_Rig`, 57 bones. **The root is on the ground under the middle of the bottom crab.**

| Clip | Frames | What |
|---|---:|---|
| `Tower_Build` | 41, once | They dig themselves out of the sand and hop up one after the other. Ends on frame 1 of `Tower_Wobble` |
| `Tower_Wobble` | 49, loop | The bottom one runs, the rest sways. **Runs towards +X,** because crabs do |
| `Tower_Snap` | 21, once | The king snaps at a flyer. **Shut on frame 9** |
| `Tower_Fall` | 61, once | Tips over towards +X. **Hits the ground on frame 21,** on a strip about 5 m long and 1 m wide. They lie there dizzy, then dig themselves in and are gone by frame 61 |

The `.blend` holds the lighter meshes as `_LOD1` and `_LOD2`. The script also writes `.glb` files. They aren't in Git, because they can be made again in seconds.

## In the game

1. Play `Tower_Build` where the crabs come out, then `Tower_Wobble` while it runs into the crowd. Turn the root so that +X is the direction of travel. The faces then look sideways, like those of the single crabs.
2. Crabs still pinch ankles at the bottom. Surfers play `Surfer_Pinched`, as before.
3. When a flyer is in reach, play `Tower_Snap`. On that frame the king is stretched up to about 5.5 m.
4. After its time, or as soon as enough surfers stand in the 5 m ahead, play `Tower_Fall`. Everybody on that strip gets hit on frame 21 and plays `Surfer_Bonked` or `Surfer_Blasted`, both from `more-weapons`. Then remove it on frame 61.

- **The height is fixed.** `CrabCrew_Height` in the table is 9, and the model is always nine crabs. For a slightly higher or lower tower, scale the root.
- **Suggestion:** the tower replaces the single runners. Otherwise the crew is on screen twice.
- **On the car** nothing changes, `Toolbox` stays.
- **Sounds:** nine hops that get higher, creaking while it sways, a long whistle for the fall and a clatter of pans at the end.
- **F1 menu,** suggestions: evolve now, seconds until it falls, how fast it runs, size, how many towers at once, and a button for each clip.

## Materials

`M_Evolved4_Paint` and `M_Evolved4_Glow` share the two maps in [`../tools/gulls-crabs/maps`](../tools/gulls-crabs/maps) with [Finders Keepers](../finders-keepers/README.md). They are the maps of the finished gulls and crabs plus a strip with four new pictures.

## Checks

- Each `.glb` was imported again. Triangles, weights and every clip match the `.blend`, with less than 0.001 m difference.
- The loop closes, and no point has more than four bones.
- In `Tower_Build` and `Tower_Fall` the crabs go up to 1.35 m underground on purpose. While it wobbles, the feet dip in by up to 16 cm.

**Weak spots**

- Unreal isn't tested, and there are no collision shapes.
- 25,827 triangles is a lot for something that can show up more than once. Use LOD1 for every tower but the nearest.
- The fall is a fixed clip for flat ground. On a slope, tilt the root with the ground. It doesn't bend over walls or cars.
- The crabs touch each other, and some legs go through the shell below while they sway. You only see it very close up.
- Orange crabs in front of a colourful crowd get a bit lost. The sign and the flag help, because they stick out at the side and at the top.

**Made up here,** and easy to leave out: the sign, the flag, the handstand and the sweat.

## Rebuild

Everything runs without a graphics card, with Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1). Run from this folder.

```sh
python ../tools/gulls-crabs/paint.py                                   # both maps, for the gulls too
python source/wobbly_tower.py                                          # wobbly-tower .blend and three .glb files
python ../tools/gulls-crabs/verify.py . wobbly-tower
python ../tools/gulls-crabs/stage.py wobbly-tower 100 20               # in the game, into work/. Needs finders-keepers/surfer-robbed.blend
SPP=24 python ../tools/gulls-crabs/studio.py wobbly-tower 1400         # close-ups, into work/
```

The icon comes from `art/evolutions/tools/evolution_icon.py`, which arrives with the pull request of Joyride and Walkabout.
