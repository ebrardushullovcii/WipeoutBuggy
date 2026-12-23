# Wipeout Buggy · Loose Screws

The mini evolution of the saw wheels, built with Blender in a cloud session on top of the finished model in [`more-weapons`](../../more-weapons/README.md). That one is unchanged.

**The joke:** each saw fish has bent his own saw into a full circle and bolted the tip to the back of his head, with one big yellow screw that is always about to fall out. Now he is the hub of a huge round blade and holds on with all his fins. He has never been so dizzy. Every few seconds the fish let go, roll off through the crowd, turn around and clip back on. Meanwhile, a small sign waits at the wheel: BACK SOON.

![Loose Screws](renders/loose-screws.jpg)

Level 5 on the left, Loose Screws on the right:

![Level 5 and Loose Screws](renders/compare-with-level-5.jpg)

| Round saw | Rolling |
|---|---|
| ![Round saw](renders/round-saw.jpg) | ![Rolling](renders/rolling.jpg) |

| The fish | What stays on the wheel |
|---|---|
| ![The fish](renders/saw-fish.jpg) | ![Back soon](renders/back-soon.jpg) |

## Pieces

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. All clips run at **24 fps** like the finished saw fish and stay in place. Loops end on a copy of frame 1.

| Root | Mesh | Size, x × y × z | Triangles, full / LOD1 / LOD2 | Bones |
|---|---|---|---:|---:|
| `RoundSaw`, four times. Origin in the middle of the wheel | `RoundSaw_Mesh` | 2.08 × 2.08 × 0.57 m | 12,942 / 4,659 / 1,627 | 25 |
| `SawHub`, four times. Origin on the car's hub, the arm points along +X | `SawHub_Mesh` | 1.60 × 0.32 × 0.89 m | 1,526 / 686 / 304 | 3 |

| Clip | Frames | What happens |
|---|---:|---|
| `Round_Cut` | 9, loop | Lies flat on its arm and spins, one turn per loop |
| `Round_Roll` | 13, loop | Upright, rolls towards −Y, one turn per loop |
| `Round_LetGo` | 19, once | From `Cut` to `Roll`: ducks, hops off, turns upright in the air |
| `Round_ClipOn` | 19, once | From `Roll` to `Cut`: hops up, falls flat, bounces once |
| `Round_Turn` | 25, once | Leans into the corner like a coin and ends half a turn further. After it, turn the piece by 180° and play `Roll` |
| `Round_Rest` | 73, loop | The car stands still, and he sways |
| `Round_Bend` | 37, once | For the moment it evolves: the straight saw snaps round into the circle |
| `Hub_Hold` | 9, loop | The blade is on |
| `Hub_Open`, `Hub_Shut` | 15 and 9, once | The sign pops up when the blade leaves, and folds away before it lands |
| `Hub_Wait` | 25, loop | The sign sways |

## In the game

**On the car**
- `SawHub` replaces `SawFish` on all four hubs. It turns with the wheel's steering and rides with it, but doesn't spin with it. `RoundSaw` sits at the hub's empty `Round_Spot`, 1.32 m further out.

| Car | Front hubs | Rear hubs | Size |
|---|---|---|---:|
| Buggy | (±1.19, −1.045, 0.493) | (±1.225, 1.04, 0.569) | 1 |
| Cannonball | (±1.74, −1.42, 0.93) | (±1.74, 1.42, 0.93) | 1 |
| Motorcycle | (±0.335, −0.985, 0.41) | (±0.42, 0.845, 0.495) | 0.7 |

- **Turn about Z:** on the buggy and Cannonball −16° front left, 16° rear left, 196° front right and 164° rear right. That keeps the front and rear blades apart when the wheels steer fully. On the motorcycle 0° and 180°.
- **The blades on the car reach less far:** 3.6 m from the middle of the car, against the 5.2 m of level 5. They can't be larger, because the front and rear ones would touch. So the damage around the car should reach about 3.6 m, and the rolling blades do the rest. If the 5.2 m stay, surfers fall over without being touched.

**Letting go**
1. Play `Round_LetGo` and `Hub_Open`. After it he stands upright, with his middle at the piece's origin, so raise or lower the piece during the clip until its origin is **1.04 m × size above the ground**.
2. Turn −Y the way he rolls and play `Round_Roll`. One loop covers 6.5 m × size, so match the speed: 13 m per second at size 1 is normal speed.
3. Grow him to **size 1.3** as he leaves. That is how he looks in the picture, and it reads better from the driver's seat. Shrink him again on the way back.
4. At the far end play `Round_Turn`, then roll back to where the wheel is by then.
5. Close to the car, play `Hub_Shut`, then `Round_ClipOn` while the piece glides to `Round_Spot`.

The four directions of `SawWheels_Directions`: each blade rolls away from its own wheel, so front left goes forward and left. It's a suggestion to let two go at a time, one front and one on the other side at the back, so there are always two on the car.

**Surfers:** the finished ones fit. Whoever is rolled over plays `Surfer_Sawn` on the two halves of his board (`HalfBoards`), or `Surfer_Blasted` through the air.

**F1 menu lines:** all four let go now (Enter) · seconds between two rounds · how far they roll · speed · size while rolling, 130% · how many let go at once, 1 to 4.

**Sounds it needs:** a twang when the saw bends, a rattling screw, a metal rolling hum, a clonk when he clips back on.

## Materials

Most of it uses the finished weapon's `M_Weapons5_Paint` and `M_Weapons5_Glow`. Only the sign, the dizzy eyes and some details use `M_LooseScrews_Paint`: one 1024 colour map and one 1024 roughness/metal map in `source/maps/`.

## Checks

- The three GLBs were imported again. Triangles, materials, weights, skeletons and every clip match the .blend, and every loop closes.
- `fit_sets.py` sweeps all four, cutting, letting go and clipping on, and tries every set of six weapons, 368,525 in all. **All of them fit.**
- `fit_hubs.py` puts them on the buggy, the motorcycle and Cannonball, with the front wheels steered by up to 25° and every wheel moved up and down. They touch neither the car nor each other.

**Not done:** Unreal is not tested, and there are no collision shapes. Four blades with their hubs have 57,900 triangles at full detail, against 12,200 for the finished ones, so use LOD1 for those that roll further away: 21,400 for all four. When one rolls straight away from the camera, you see it from its narrow side.

## Rebuild

Everything runs without a graphics card, with Blender as a Python module (`pip install bpy pillow numpy`, tested with bpy 5.3.1). Set `GPU=1` to use one for the pictures. Run from `source/`.

```sh
python paint.py                    # both maps
python package.py                  # loose-screws.blend and three .glb files
python verify.py                   # everything against the exported files
python fit_hubs.py                 # on the hubs of all three cars
python fit_sets.py                 # any six weapons on the car, about 2 minutes
python stage.py loose-screws 100 40        # also compare. Pictures land in work/
python studio.py 1400              # each piece on its own
python pictures.py                 # small JPGs for renders/
```

`look.py` makes small check pictures. The GLBs are not in Git, because they can be made again in a few seconds. The icon is the finished one in the purple ring of all evolutions.
