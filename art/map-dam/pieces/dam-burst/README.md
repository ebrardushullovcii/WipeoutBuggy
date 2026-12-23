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
| ![One jet](renders/close-up-jet.jpg) | ![Where it hits the lake](renders/close-up-splash.jpg) | |

## Pieces

Everything is in `dam-burst.blend`. One unit is one metre, Z is up, −Y looks down the valley. The clips run at 30 fps and are keyed on every frame.

| Piece | Place on the map | Triangles, full / LOD1 / LOD2 | Bones | Clips |
|---|---|---:|---:|---|
| `DamLeak` | **(0, −200, 44), not turned** | 73,205 / 27,816 / 10,980 | 205 | `DamLeak_Run`, frames 1 to 109, once. `DamLeak_Loop`, 48 |
| `DamBurst` | **the same point** | 93,877 / 35,673 / 14,081 | 213 | `DamBurst_Break`, frames 1 to 120, once. `DamBurst_Pour`, 48 |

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
- **Materials:** `Concrete • wet` is the map's own. `Burst foam` and `Burst paint` are plain: the painted color `Dye`, one roughness, no textures. `Burst water` (the big sheet) and `Burst jet` (jets, splashes and the water that shoots up) run, see below. `Dye` is stored per face corner, not per point as on the map.
- **For the F1 menu:** "burst the dam" plays both pieces one after the other, and works at any time if the water stands at 26.5 m. Also how fast the water runs (1 is normal), how much foam it has, and how much spray.
- **Sounds to match:** the plaster rips off at frame 82 of `DamLeak_Run` (37.7 s), the first jet shoots out on frame 14 (35.4 s).

**If you play on in endless mode,** hide both. The dam is whole again.

## The water runs

One picture, [source/maps/burst-flow.png](source/maps/burst-flow.png), slides over all the water. **Without this material the water stands still and has no holes,** and a GLB can't carry it. So it has to be built once in Unreal:

1. Import the picture without sRGB, compression Masks, repeating both ways.
2. Put [source/water.hlsl](source/water.hlsl) into a Custom node. Its first lines name all inputs. It returns the color and the mask.
3. Make two materials from it, both used with skeletal meshes:

| | `Burst water` | `Burst jet` |
|---|---|---|
| Used for | The big sheet | Jets, splashes, water that shoots up |
| Blend mode | Opaque | **Masked** at 0.5, **two sided** |
| `Tiles`, pictures that run past in 1.6 s | 2 | 3 |
| `Torn` | 0 | 1 |
| Roughness, specular | 0.17, 0.28 | 0.20, 0.28 |
| Glow, a share of the color | 0.08 | 0.10 |

- **Two UV layers.** `Flow` is where the picture lies: U across the water, V along it. `Foam` says how white (U) and how torn (V) the water is at that point.
- **V already gets longer where the water gets faster.** Drops and foam rolls move at the same speed as the picture, so keep 1.6 s, or change the speed of the clips with it.
- V is counted from the top in glTF and Unreal, from the bottom in Blender. The script expects Unreal's way.

## Real spray, to add in Unreal

The model has big drops, but no mist. Four particle effects would finish it. All of them can hang on bones, so nothing has to be placed by hand:

| Effect | On the bones | When |
|---|---|---|
| **Splash on the lake,** the most important one: white puffs thrown 3 to 5 m up, and a ring that spreads on the water | `jet01_splash` to `jet14_splash` | 13 frames after the jet starts, until the end |
| **Hiss at the holes:** a short, narrow cone of fine spray, and concrete dust in the first half second | `jet01_1` to `jet14_1` | Jets start on frames 14, 26, 38, 47, 56, 62, 67, 71, 75, 79, 82, 85, 87 and 89 of `DamLeak_Run` |
| **Mist at the foot of the big sheet:** wide, soft and slow, up to 10 m high | `flood_6w`, `flood_6m`, `flood_6e` | From frame 12 of `DamBurst_Break` |
| **Drops from the tips** of the water that shoots up | `sheet_a1_4` to `sheet_h2_4` | From frame 8 of `DamBurst_Break`, less after frame 60 |

Keep the middle free: at frame 31 of `DamBurst_Break` the car, the tank and the letters have to be seen on the postcard. No mist within 13 m of the middle of the road. These sizes are starting values.

## Checks

- The three GLBs were opened again: same triangles, materials, bones, color and both UV layers. The full one matches the clips at 20 moments, with 0.000 m difference.
- Both loops close, and each `once` clip runs into its loop without a jump (0.001 m at most).
- No more than 4 bones pull on a point.
- `water.hlsl` was run outside Unreal on 4,000 spots of each material, and gives the same colors and holes as the pictures here.

**Not done:** nothing was tried in Unreal. The pieces were fitted to the map of 23 December. If the wall or the path of the ride changes, change `on` and `wall` in `kit.py` and build again.

**Weak spots:** seen from very near, the loose skin around a jet is thin like paper where it tears. Without the spray from above, the splashes on the lake look flat. Jets don't bend or break when something flies through them. Both pieces are still heavy for something you see for five seconds, so try LOD1 first. The running material costs two texture reads per pixel, and `Burst jet` has up to four layers behind each other.

## Rebuild

With Blender as a Python module (`pip install bpy==5.3.1 pillow numpy`), without a graphics card. Run from this folder.

```sh
python source/flow.py               # paints maps/burst-flow.png
python source/package.py            # dam-burst.blend and three .glb files, 20 seconds
python source/verify.py             # opens them all again and compares
python source/check.py              # does anything touch the car?
python source/stage.py postcard     # on the map. Also ride, leaks, above, pour, and film for a short film
python source/studio.py guard       # close-ups. LOD=1 or 2 shows the lighter versions
python source/pictures.py           # small JPGs for renders/
```

`kit.py` holds the shape of the wall and the tools, `leak.py` and `burst.py` the two pieces, `running()` in `kit.py` the material of the water, `critters.py` the fish and the guard. The GLBs are not in Git, because they can be made again in a few seconds.
