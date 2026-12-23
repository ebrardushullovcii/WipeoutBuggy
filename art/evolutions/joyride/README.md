# Wipeout Buggy · Joyride

The mini evolution of the UFO, built with Blender in a cloud session. It uses the tools, light and coast map of [`super-weapons`](../../super-weapons/README.md), and stands beside the finished [UFO](../../more-weapons/README.md), which isn't changed.

**The joke:** the claw never held anything, so he has bought a net. And a convertible. The roof is down, the goggles are on, the scarf flaps behind him and his tongue hangs out like a dog's. He drags the net from group to group, and when it's full, he tips everybody out over the next one.

![Joyride on the coast. The one at the back is tipping his net out](renders/coast.jpg)

| On its own | Level 5 and the evolution, same scale |
|---|---|
| ![Joyride](renders/joyride.jpg) | ![UFO at level 5 and Joyride](renders/level-5-and-joyride.jpg) |

| The net | Back |
|---|---|
| ![The net](renders/net.jpg) | ![Back](renders/joyride-back.jpg) |

## Pieces

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. All clips run at 30 fps and stay in place. Loops end on a copy of frame 1, so a loop of 48 has 49 keys.

| Mesh | What | Size, x × y × z | Triangles, full / LOD1 / LOD2 |
|---|---|---|---:|
| `Joyride_Mesh` | Saucer, alien, scarf and claw arm | 3.7 × 4.5 × 3.3 m | 18,750 / 6,738 / 2,401 |
| `Joyride_Net` | The net, its ring and the fish that lives in it | 2.7 × 2.7 × 3.2 m | 9,758 / 4,097 / 1,817 |

Both hang on `Joyride_Rig`, 34 bones. The net is empty, so the surfers in it are real ones. **The root is the middle of the saucer,** like the UFO's. The net's knot hangs about 4.3 m below it.

| Clip | Frames | What |
|---|---:|---|
| `Joyride_FlyEmpty` | 48, loop | The net flutters behind |
| `Joyride_Scoop` | 1 to 37, once | Dips by 1.35 m and drags the ring through the group on **frames 10 to 20**. Starts on frame 1 of `FlyEmpty`, ends on frame 1 of `FlyFull` |
| `Joyride_FlyFull` | 48, loop | The net is round and heavy, and swings |
| `Joyride_Tip` | 1 to 41, once | Brakes and turns the net over. **Everybody is out between frames 14 and 24.** Ends on frame 1 of `FlyEmpty` |

`surfer-netted.blend` holds two clips on the shared surfer skeleton of 20 bones:

| Clip | Frames | Root |
|---|---:|---|
| `Surfer_Netted` | 24, loop | Middle of the body. Rolled up at the bottom of the net |
| `Surfer_NetRide` | 24, loop | Where the ring runs under the arms. Hangs over the edge and waves |

The .blend holds the lighter meshes as `_LOD1` and `_LOD2`, on the same skeleton. `package.py` also writes `joyride.glb`, `-lod1.glb` and `-lod2.glb`. They aren't in Git, because they can be made again in a few seconds.

## In the game

What it does and its rules are in [`docs/weapon-evolutions.md`](../../../docs/weapon-evolutions.md). For the model:

- **Fly** with the root about 5.8 m above the ground and −Y in the direction of travel. The clips lean and swing by themselves, so the game only moves and turns the root. Scale 1.
- **Scoop:** play `Joyride_Scoop` so that frames 10 to 20 pass over the group. Whoever the ring touches is hidden on the ground and appears in the net.
- **Up to six fit in the net,** on the bones `net_1` to `net_6`, without their boards. Fill them in this order. Offsets are metres in the saucer's own axes, turns are degrees about X, Y and Z. Start each at a different frame, otherwise they move in step.

| Bone | Clip | Offset | Turn |
|---|---|---|---|
| `net_1` | `Surfer_Netted` | 0, 0, 0 | 0, 0, 30 |
| `net_2` | `Surfer_Netted` | 0, 0.22, −0.22 | 24, 0, −40 |
| `net_3` | `Surfer_Netted` | 0, 0, 0 | 0, 80, 200 |
| `net_4` | `Surfer_NetRide` | −0.12, −0.36, 0.55 | 0, 0, −28 |
| `net_5` | `Surfer_NetRide` | 0.18, −0.10, 0.47 | 0, 0, 62 |
| `net_6` | `Surfer_NetRide` | 0, 0.34, 0.43 | 0, 0, 175 |

- With one or two in the net, `FlyFull` still looks right. It's drawn for a full one.
- **Tip:** from frame 14 of `Joyride_Tip`, let one go every two frames. They fall in `Surfer_Dropped`, and whoever they land on plays `Surfer_Bonked`, both from `more-weapons`.
- **Nobody stays longer than 6 seconds,** so tip the net out then, even if it isn't full.
- **The tower breaker is too big for the net.** Suggestion: he only gets the damage, and staggers in `Breaker_Clawed`.
- **On the car** nothing changes, `Arcade` stays.
- **F1 menu,** suggestions: evolve now, flying height and speed, how many fit in the net, seconds until he tips, and a button for each clip.

## Materials

`M_Joyride_Paint` and `M_Joyride_Glow` share one 2048 colour map and one 2048 roughness/metal map, both in `source/maps/` (green is roughness, blue is metal). `M_Joyride_Glass` is the windscreen.

## Checks

- Each GLB was imported again. Triangles, materials, weights, skeleton and every clip match the .blend, with 0.000 m difference.
- Every loop closes, and every clip ends where the next one starts.

**Not done:** Unreal isn't tested, and there are no collision shapes. The net isn't a simulation: arms and hats stick out through the holes, sometimes through a rope. With the net it's 28,508 triangles, plus up to six surfers, so use LOD1 when more than one is close.

## Rebuild

Everything runs without a graphics card, with Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1). Set `GPU=1` to use one for the picture on the coast. Run from this folder.

```sh
python source/paint.py                             # both maps
python source/package.py joyride                   # joyride .blend and three .glb files
python source/surfers.py                           # surfer-netted
python source/verify.py joyride joyride
python source/verify.py joyride surfer-netted
python source/stage.py joyride 100 48              # on the coast
python source/studio.py joyride 1600               # on a plain background. LOD=1 or 2 shows the lighter versions
python source/look.py joyride Joyride_Tip 19:30:5  # small check pictures: clip, then frame:direction:height
python source/pictures.py joyride                  # small JPGs for renders/
python ../tools/evolution_icon.py ../../more-weapons/icons/ufo.png icons/joyride.png
```

[Walkabout](../walkabout/README.md) uses the same tools.
