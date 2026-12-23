# Wipeout Buggy · The angry goat

The second item you [throw from the car](../../docs/road-items.md#the-goat). He runs off by himself and headbutts whoever is closest to the water tank. The other one of the pair is [Grandpa's Nap](../road-items/README.md), and the goat is built with the same kit, light and skin colours.

He was in the middle of eating a beach towel when somebody threw him. It's Grandpa's, in the stripes of his deckchair, and it says so on the towel.

![He hits](renders/butt-close.jpg)

| From the driver's seat | From behind, 30 m from the camera | From the building view |
|---|---|---|
| ![Driver](renders/butt.jpg) | ![Crowd](renders/chase.jpg) | ![Above](renders/butt-from-above.jpg) |

| Angry | Close | Running | Back |
|---|---|---|---|
| ![Goat](renders/goat.jpg) | ![Face](renders/goat-face.jpg) | ![Side](renders/goat-side.jpg) | ![Back](renders/goat-back.jpg) |

| Headbutt | On the springboard | In the air | Shaking off the sand |
|---|---|---|---|
| ![Butt](renders/goat-butt.jpg) | ![Hold](renders/goat-hold.jpg) | ![Fly](renders/goat-fly.jpg) | ![Shake](renders/goat-shake.jpg) |

| The towel | Spitting out a thread before he leaves | Full, LOD1 and LOD2 |
|---|---|---|
| ![Towel](renders/goat-towel.jpg) | ![Leave](renders/goat-leave.jpg) | ![Levels](renders/levels.jpg) |

Icon: [`angry-goat.png`](icons/angry-goat.png), 512 × 512, see-through, with the sticker outline of the weapon icons.

## Pieces

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. The origin is on the ground between his feet.

| Mesh | Triangles, full / LOD1 / LOD2 | Bones |
|---|---:|---:|
| `Goat_Mesh` | 9,200 / 3,036 / 1,007 | 30 |
| `Goat_Towel` | 860 / 200 / 72 | same skeleton |
| `Goat_Thread`: what he spits out in `Goat_Leave` | 144 / 56 / 43 | same skeleton |
| `Goat_Star_Mesh`: the yellow star for the hit | 348 / 346 / 208 | none |

- **Size, standing:** 2.65 m high with the horns and 2.9 m long. The horns and ears are 1.65 m wide, the belly about 1.35 m. The towel reaches 1.8 m out on his left while he stands and up to 2.9 m while he runs, so that you can see it from the car behind him.
- The .blend holds the lighter meshes as `<mesh>_LOD1` and `_LOD2`. `package.py` also writes `angry-goat.glb`, `-lod1.glb` and `-lod2.glb`. They aren't in Git, because they can be made again in a few seconds.
- **Bones:** `root`, `body`, `chest`, `head`, `jaw`, `lids`, `eye_R/L`, `brow_R/L`, `ear_R/L`, `beard`, `tail`, `towel_1` to `_3`, `thread`, and three for each leg (`front_R_1` to `hind_L_3`).
- **Materials:** `M_Goat_Paint` and `M_Goat_Glow` share one 2048 colour map and one 1024 roughness/metal map, both in `source/maps/`. Glow is only for the star.

## Clips

30 fps. Loops end on a copy of frame 1, so a loop of 16 has 17 keys.

| Clip | Frames | What |
|---|---:|---|
| `Goat_Hold` | loop 48 | Sits on the springboard and chews. A nice day |
| `Goat_Fly` | loop 24 | Head over heels, forward, all four legs rowing. Turns round the middle of his belly, 1.13 m above the origin |
| `Goat_Land` | 1–16 | Starts as frame 1 of `Goat_Fly`. Four feet down on **frame 4**, a squash, shakes his head. Ends on frame 1 of `Goat_Mad` |
| `Goat_Run` | loop 16 | A gallop with big jumps |
| `Goat_Butt` | 1–16 | Starts and ends on frame 1 of `Goat_Run`. **Hits on frame 6** |
| `Goat_Mad` | loop 48 | Looks left, scrapes the ground twice, looks right |
| `Goat_Leave` | 1–45 | Looks at everybody, spits out a thread on frame 19, turns, trots off and shrinks away |

## In the game

- **The run is in place.** Move him 7.5 m per loop (14 m/s) along −Y. At that speed his hooves don't slide.
- **The headbutt:** keep moving him at 14 m/s up to frame 6, then stop him. From there he bounces back, lands and pushes off again on the spot. His horns are about 2 m in front of the origin on frame 6, so start the clip when the surfer is about 4.5 m away. Start it from frame 1 of the run, or blend over 2 frames.
- **`Goat_Leave` moves him itself,** 2.7 m, away from where he looked and over his left shoulder. Leave the actor where it is and remove it after frame 45. The thread lies on the ground until he's gone.
- **In the air** he turns once every 0.8 s. Pick the starting frame so that a loop ends when he lands, or blend into `Goat_Land` over 3 frames.
- **On the springboard** he's a quarter of his size, as planned. He sits with his bottom on the origin's height, so put the origin on the board.
- **The star** isn't in any clip. Show it on frame 6 of the butt at the horns, 1.3 m above the ground and turned to the camera. Grow it from 0.3 to 1 in 2 frames and take it away after 6.
- Hide `Goat_Thread` outside of `Goat_Leave`. It's shrunk to almost nothing then, but still costs a draw.
- The towel is made of two layers, one for each side, so no two-sided material is needed. GRANDPA'S can be read from both sides.
- Sounds to look for: an angry bleat, hooves, the bonk, chewing, a snort, "ptoo".
- For the F1 menu, a line that plays each clip on a goat in front of the car would help to judge them.

## Checks

- Each GLB was imported again. Triangles, materials, weights, skeleton and every clip match the .blend, with 0.000 m difference.
- While a hoof is on the ground in `Goat_Run` it moves back 0.46 to 0.51 m per frame. 0.47 m would be perfect.
- The towel was tested against his round body on every frame of every clip and never goes through it.

**Not done, and weak spots:** Unreal isn't tested, and there are no collision shapes. With his horns he's wider than the 1.3 m of the plan. The towel only flies on his left side, so from the right he's a white goat with horns and a bit of red behind him. In the big jump his legs stretch a little longer than they are. In `Goat_Fly` and `Goat_Land` the towel can touch his horns. The lowest version loses his nostrils and teeth.

**Made up here:** that the towel is Grandpa's, the letter-box eyes (goats have those), the hairy ankles and the plain knees.

## Rebuild

Everything runs without a graphics card, with Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1). Run from this folder.

```sh
python source/paint.py              # both maps
python source/package.py            # angry-goat.blend and three .glb files
python source/verify.py             # loads the GLBs again and compares them
python source/studio.py 1600        # close-ups. LOD=1 or 2 shows the lighter versions
python source/stage.py butt-all 100 32 work     # also butt-close and chase
python source/icon.py
python source/pictures.py           # small JPGs for renders/
```

The model is in `source/goat.py` and the clips are in `source/moves.py`. The scripts read `road-items/`, `super-weapons/`, `surfers/`, `map-coast/` and `hero-buggy/`.
