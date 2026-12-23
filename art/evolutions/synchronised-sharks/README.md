# Wipeout Buggy · Synchronised Sharks

The evolved shark pack. It builds on the shark in [`weapons-and-items/weapons.blend`](../../weapons-and-items/README.md), which is unchanged.

**The joke:** they have been taking classes. A round pool opens around a group, six sharks in flowery bathing caps and nose clips swim round it in step, show a fin, wave, and then all leap at the same moment with their noses in, so they make a flower. The pool rules say NO RUNNING, BITING OK.

| The leap | The circle |
|---|---|
| ![The leap](renders/synchronised-sharks.jpg) | ![The circle](renders/circle-in-the-game.jpg) |

Level 5 on the left, Synchronised Sharks on the right, same camera and light:

![Level 5 and Synchronised Sharks](renders/compare-with-level-5.jpg)

| Shark | From behind | Flowers for the bucket |
|---|---|---|
| ![Shark](renders/shark.jpg) | ![From behind](renders/shark-behind.jpg) | ![Bucket](renders/bucket.jpg) |

| Circle | Leap |
|---|---|
| ![Circle](renders/circle.jpg) | ![Leap](renders/leap.jpg) |

## Pieces

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. Clips run at 24 fps. Loops end on a copy of frame 1, so a loop of 48 has 49 keys.

| Piece | What | Triangles, full / LOD1 / LOD2 | Bones | Clips |
|---|---|---:|---:|---|
| `SynchroShark` | The finished shark, `SynchroShark_Mesh` | 2,404 / 813 / 249 | 9 | New: `Synchro_Circle`, 48, and `Synchro_Leap`, frames 1 to 33, once. His old `Shark_Swim` and `Shark_Bite` are there too |
| | `SynchroShark_Cap`: cap, flowers, strap, nose clip and lashes, on the same skeleton | 3,780 / 1,512 / 528 | | |
| `SynchroPool` | `SynchroPool_Mesh`: kerb, water, foam, ladder and sign. 10.8 m across, the water 9.5 m | 4,064 / 2,234 / 1,056 | 18 | `Pool_Open`, frames 1 to 25, once. `Pool_Loop`, 48. `Pool_Close`, frames 1 to 21, once |
| `ChumBucket_Flowers` | Flowers and a fish in a cap, for the finished chum bucket | 3,280 / 1,312 / 432 | – | – |
| `surfer-huddled` | The clip for the group in the middle, on the shared skeleton of 20 bones | | 20 | `Surfer_Huddled`, 24 |

| Root | Where it is |
|---|---|
| `SynchroPool` | On the ground, in the middle. The water is 0.34 m higher, and the kerb goes 0.7 m into the ground |
| `SynchroShark` | At the height of the water when it swims, like the finished shark at ground level |
| `ChumBucket_Flowers` | Same as `ChumBucket`. Attach it there with no offset |
| Surfer in `Surfer_Huddled` | On the ground between the feet |

`Lane` on `SynchroPool` marks a point on the circle that the sharks swim on, 3.4 m from the middle.

## In the game

1. **Pool:** place `SynchroPool` under a group, tilted with the ground, with the sign on the driver's side. Play `Pool_Open`, then `Pool_Loop`. It opens in one second. Surfers inside slow down, move to within 1 m of the middle and play `Surfer_Huddled`, without boards, looking outwards.
2. **Circle:** six `SynchroShark` rise from under the water on the lane, 60° apart, 0.3 m above the ground, and swim round **counter-clockwise seen from above**. The clip bends them to that side. Start `Synchro_Circle` on the same frame for all. The outer fin goes up in the middle of the loop. One full loop per third of the circle looks right. `Shark_Ripple` goes round each of them.
3. **Leap:** all together. Play `Synchro_Leap` from frame 1, and turn each shark to face the middle during frames 1 to 6, while it dips under. The clip does the rest of the movement: do not move the root. The jaws snap on **frame 16**: that is the hit, everyone in the pool at once. The surfers play `Surfer_Blasted`. From frame 27 the sharks are under water.
4. **Close:** `Pool_Close`. Hide the pool on frame 21.

- **All six are the same size.** The huge shark of level 5 is gone, because in this sport nobody stands out.
- Do not scale the sharks and the pool separately: the lane, the leap and the middle fit together. Scale everything between 0.8 and 1.2.
- Leave out `SynchroShark_Cap` and you have the finished shark.
- **How many at once:** one pool. Six sharks, ripples and pool are about 47,000 triangles, so use LOD1 for the sharks from about 20 m. That is a suggestion, not measured in Unreal.

**For the F1 menu:** open a pool at the nearest group, seconds of circling, speed of the circle, number of sharks (3 to 6), size, and leap now.

**Sounds this needs:** a pool filling with a gurgle, a short tune for water ballet, a pool whistle just before the leap, one big snap, six splashes at once.

## Materials

`M_Arsenal_Paint` is the shared map of `weapons-and-items`. `M_Acts_Paint` is the map of these three evolutions, in [`juggling-act/source/maps`](../juggling-act/source/maps). Load it once. The water is painted on, so it needs no water shader, but the game's own water would look better on it.

## Checks

- Each GLB was imported again. Triangles, materials, weights, skeletons and every clip match the .blend, with 0.000 m difference.
- `fit.py` tests the bucket with its flowers against the car, Nana and all other weapon parts. It only touches Sharknado's part, which replaces the bucket anyway, and the flamingo place that the bucket already blocks.
- In the circle and in the leap the six sharks do not touch each other. Before the snap they stay at least 2.5 m above the ground over the group, and the tallest surfer is 2.1 m. Only from frame 32, 3 m under the ground, they overlap.

**Not done:** Unreal is not tested, and there are no collision shapes. On steep slopes the flat pool sticks out on the lower side, up to 0.7 m is covered. Behind a dense crowd the leap is harder to read than the pool.

## Rebuild

The shared scripts are in [`juggling-act/source`](../juggling-act/README.md#rebuild). Run from `art/evolutions`.

```sh
python synchronised-sharks/source/surfers.py                              # surfer-huddled
python juggling-act/source/package.py synchronised-sharks synchro         # .blend and three .glb files
python juggling-act/source/verify.py synchronised-sharks synchronised-sharks surfer-huddled
python juggling-act/source/stage.py synchronised-sharks synchronised_sharks 100 24      # ACT=circle, L5=1 or NEAR=1 for the others
python juggling-act/source/studio.py synchronised-sharks 1600
python juggling-act/source/pictures.py synchronised-sharks
```
