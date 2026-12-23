# The bursting dam

What you see in the last seconds of the finale, 35 to 39.6 s after the king is beaten: cracks and water jets on the wall as you ride towards it, and the burst behind you when you fly off the top. The timing comes from [finale.md](../../finale.md), section 3.

**The jokes:** the first crack has been held together by a sticking plaster since 1974, "TEMPORARY FIX". It lets go. And the guard, whose sign says he is asleep, really is: he comes out with the water in his bed and doesn't wake up. The fish wear the climbing helmets of the fish ladder.

![The postcard at 39.6 s](renders/postcard.jpg)

| 36.8 s, from behind the car | 38 s, from the lake |
|---|---|
| ![Cracks](renders/cracks-from-the-car.jpg) | ![Jets](renders/jets.jpg) |

| 39.6 s, from above | 41.5 s, if you let it run on |
|---|---|
| ![From above](renders/burst-from-above.jpg) | ![After the burst](renders/after-the-burst.jpg) |

| | | |
|---|---|---|
| ![The guard](renders/close-up-guard.jpg) | ![His face](renders/close-up-guard-face.jpg) | ![Fish](renders/close-up-fish.jpg) |
| ![Plaster](renders/close-up-plaster.jpg) | ![Chunk of the wall](renders/close-up-chunk.jpg) | ![Water](renders/close-up-water.jpg) |
| ![Jets](renders/close-up-jets.jpg) | ![Cracks](renders/close-up-cracks.jpg) | ![The whole burst](renders/close-up-burst.jpg) |

## Pieces

Everything is in `dam-burst.blend`. One unit is one metre, Z is up, −Y looks down the valley. The clips run at 30 fps and are keyed on every frame.

| Piece | Place on the map | Triangles, full / LOD1 / LOD2 | Bones | Clips |
|---|---|---:|---:|---|
| `DamLeak` | **(0, −200, 44), not turned** | 74,465 / 28,296 / 11,271 | 163 | `DamLeak_Run`, frames 1 to 109, once. `DamLeak_Loop`, 48 |
| `DamBurst` | **the same point** | 94,157 / 35,777 / 14,060 | 213 | `DamBurst_Break`, frames 1 to 120, once. `DamBurst_Pour`, 48 |

The point is the middle of the road on the dam, where the ride leaves it. Both pieces are bent to the wall of `land.py`, so they fit only there and only without a turn. Loops end on a copy of frame 1, so a loop of 48 has 49 keys. Each once-only clip ends on frame 1 of its loop.

## In the game

| Second | Do this |
|---:|---|
| 35.0 | Show `DamLeak`, play `DamLeak_Run`, then `DamLeak_Loop` |
| 38.6 | Show `DamBurst`, play `DamBurst_Break`. Its first frames open left and right of the car, the middle only opens behind it |
| 39.6 | **Frame 31 is the postcard.** The water, the letters, the fish and the guard are arranged for it |
| Later | Only if the picture isn't frozen: `DamBurst_Pour`. From 40 s on `DamLeak` can be hidden |

- **A camera for the postcard:** at (−9, −243, 57.6), looking at (−1.7, −204, 49.7), 76° wide. It shows the car, the board, the tank and the lake. In the finale's own camera ride, cut to it at about 39.2 s.
- **Nothing touches the car,** also when it is steered 8 m to either side. `check.py` follows the board from `finale.json`: 1.15 m is the closest anything of the burst gets. On the wall, the cracks lie flat under the board, up to about half a metre high.
- **Only to look at, no collision.** The solid wall stays as it is underneath. The water and the raised slabs hide it, so no part of the map has to be hidden or broken.
- **Water level:** the jets land on 26.5 m, the level of the last ride. At any other level they end in the air or below the water.
- **Materials:** `Concrete • wet` is the map's own. `Burst water`, `Burst foam` and `Burst paint` are plain: the painted color `Dye`, one roughness, no textures. `Dye` is stored per face corner, not per point as on the map, because the stripes of the water need hard edges.
- **For the F1 menu:** "burst the dam" plays both pieces one after the other, and works at any time if the water stands at 26.5 m.
- **Sounds to match:** the plaster rips off at frame 82 of `DamLeak_Run` (37.7 s), the first jet shoots out on frame 14 (35.4 s).

**If you play on in endless mode,** hide both. The dam is whole again.

## Checks

- The three GLBs were opened again: same triangles, materials, bones and color. The full one matches the clips at 20 moments, with 0.000 m difference.
- Both loops close, and each `once` clip runs into its loop without a jump (0.001 m at most).
- No more than 4 bones pull on a point.

**Not done:** nothing was tried in Unreal. The pieces were fitted to the map of 23 December. If the wall or the path of the ride changes, change `on` and `wall` in `kit.py` and build again.

**Weak spots:** close up, the jets look more like bent ribbons than water, and the ones nearest to the camera show it. The big sheet of water has painted stripes that don't move, only the foam runs down. Both pieces are heavy for something you see for five seconds, so try LOD1 first.

## Rebuild

With Blender as a Python module (`pip install bpy==5.3.1 pillow numpy`), without a graphics card. Run from this folder.

```sh
python source/package.py            # dam-burst.blend and three .glb files, 20 seconds
python source/verify.py             # opens them all again and compares
python source/check.py              # does anything touch the car?
python source/stage.py postcard     # on the map. Also ride, leaks, above, pour, and film for a short film
python source/studio.py guard       # close-ups. LOD=1 or 2 shows the lighter versions
python source/pictures.py           # small JPGs for renders/
```

`kit.py` holds the shape of the wall and the tools, `leak.py` and `burst.py` the two pieces, `critters.py` the fish and the guard. The GLBs are not in Git, because they can be made again in a few seconds.
