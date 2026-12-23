# Wipeout Buggy · Alien abduction

The super weapon of the UFO and the black hole drain, built with Blender in a cloud session. It follows the rules of [`super-weapons`](../../super-weapons/README.md) and uses its tools, light and coast map.

**The joke:** the mothership really is the alien's mother. She has come to fetch him in her curlers and dressing gown, and because the beach is full of surfers, she brought the vacuum cleaner. Her ship *is* the vacuum: a saucer with a nozzle below and a dust bag on the handle, marked LOST & FOUND. The nozzle runs the bathtub's whirlpool backwards, with the plug still hanging from its chain, so surfers, cool boxes and flip-flops swim up into the bag. A caught surfer shoots up out of the crowd, swells to twice his size, does one lap in the open air under the saucer and is slurped in from the side. Nobody gets hurt. On the car sits her son, the alien of the UFO, on a telephone marked CALL MUM. He holds the receiver at arm's length.

| In action | From the building view |
|---|---|
| ![Alien abduction](renders/abduction.jpg) | ![From above](renders/abduction-from-above.jpg) |

| Mothership | Back | Mum |
|---|---|---|
| ![Mothership](renders/mothership.jpg) | ![Back](renders/mothership-back.jpg) | ![Mum](renders/mum.jpg) |

| Nozzle | Phone | Calling |
|---|---|---|
| ![Nozzle](renders/nozzle.jpg) | ![Phone](renders/mumphone.jpg) | ![Calling](renders/mumphone-call.jpg) |

![Caught surfers, before and now](renders/caught-before-after.jpg)

*Caught surfers, before and now, at the same moment of the loop.*

![The phone on the rear bumper, with the parts of the first ten weapons](renders/on-the-buggy.jpg)

Next to Sharknado, same camera and light:

![Sharknado and Alien abduction](renders/compare-with-sharknado.jpg)

## Pieces

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. All clips run at 30 fps and stay in place. Loops end on a copy of frame 1, so a loop of 48 has 49 keys.

| Piece | What | Size, x × y × z | Triangles, full / LOD1 / LOD2 | Bones | Clips |
|---|---|---|---:|---:|---|
| `Mothership` | `Mothership_Mesh`: ship, mum, water, junk | 13.9 × 16.0 × 16.1 m | 27,002 / 8,630 / 3,366 | 37 | `Mothership_Loop`, 48. `Mothership_Arrive` and `_Leave`, frames 1 to 41, once |
| | `Mothership_Beam`: the see-through funnel, same skeleton | 8.1 × 8.1 × 5.4 m | 392 / 234 / 116 | | |
| `MumPhone` | Car part, `MumPhone_Mesh` | 0.63 × 0.59 × 1.17 m | 6,433 / 2,246 / 754 | 13 | `MumPhone_Idle`, 48. `MumPhone_Call`, frames 1 to 37, once |
| | `MumPhone_HitchArms`, only for its place on the rear bumper | 0.35 × 0.83 × 0.16 m | 496 / 248 / 124 | – | – |
| `surfer-abducted` | The clip for caught surfers, on the shared skeleton of 20 bones | | | 20 | `Surfer_Abducted`, 24 |

| Root | Where it is |
|---|---|
| `Mothership` | On the ground, in the middle of the whirlpool. The saucer hovers at 8 m |
| `MumPhone` | Middle of the foot plate, on the bumper. He looks towards +Y, at the player |
| Surfer in `Surfer_Abducted` | Middle of the body |

The .blend holds the lighter meshes as `<piece>_LOD1` and `_LOD2`, on the same skeleton. `package.py` also writes `alien-abduction.glb`, `-lod1.glb` and `-lod2.glb`. They are not in Git, because they can be made again in a few seconds.

## In the game

- `Mothership_Arrive` ends on frame 1 of the loop, and `Mothership_Leave` starts there. She drops in, brakes and starts sucking. When she leaves, she stops the water first.
- Scale evenly by `Radius` ÷ 8: the water on the ground reaches 8 m. Turn her face roughly towards the camera. The water turns inside the clip.
- She is 16 m tall. Closer than about 20 m to the car, the top of her head leaves the picture.
- **Caught surfers:** attach them to `catch_1` to `catch_8`, playing `Surfer_Abducted` at different points of the loop, without boards. Raise them by 0.5 m in the bone's own space. Each bone climbs from the ground to the nozzle once per loop, then starts again below. Swap or hide the surfer at the top. Everyone else in reach can play `Surfer_Swirled` from `more-weapons`.
- **Let the surfers take the size of the bone.** It grows from 1 to 2.2 on the way up and shrinks to 0.2 in the nozzle. If they are attached with a fixed world size, they stay small and don't fit into the nozzle. When the whole ship is scaled down, they shrink with her: at half her size they are about as big as the crowd.
- Neighbours in the air are three bones apart. So that they don't look the same, hand out the six looks in the order `catch_1`, `_4`, `_7`, `_2`, `_5`, `_8`, `_3`, `_6`.
- Scroll U of the water texture so the water keeps flowing between frames.
- `MumPhone` sits on the rear bumper at (0, 2.37, 0.50), the UFO's place, with `MumPhone_HitchArms`. It takes the places of `Arcade` and `Tub`. Play the call when she is on her way: the hat takes off and the dish sends two rings up.
- Other places that fit: the right running board at (−1.45, −0.02, 0.42), turned 90°, also with `MumPhone_HitchArms`, and the front bumper at (0, −2.30, 0.60), turned 180°, where it has no brackets yet.
- **How many at once:** two every 5 seconds for 4 seconds, so up to four while old ones leave. One full, one LOD1 and two LOD2 are about 45,000 triangles with their funnels. That is a suggestion, not measured in Unreal.

## Materials

`M_Abduction_Paint` and `M_Abduction_Glow` share one 4096 colour map and one 4096 roughness/metal map, both in `source/maps/`. `M_Abduction_Glass` is the funnel. `M_Super_Water` is the water of the other super weapons, so load it once. The painted parts would fit into the empty quarter of the second shared map of `super-weapons`, which would save these two maps.

## Checks

- Each GLB was imported again. Triangles, materials, weights, skeletons and every clip match the .blend, with 0.000 m difference.
- `sets.py` sweeps the phone through its clips in its three places and tries all 497,967 sets of six weapons. Every set with the phone fits. 94 sets without it find no place, all of them with the fire tornado's `SauceDancer`. The rings of the call may pass through anything and were left out.
- The phone touches neither Nana nor any part of the first ten weapons. Only its hitch arms pass through the shark bucket's hitch, like those of the UFO.

**Not done:** Unreal is not tested, and there are no collision shapes. She has more triangles than Sharknado (27,002 against 16,038). About half of the caught surfers are always on the far side, where the whirlpool and the nozzle partly hide them, and from the building view the saucer covers most of them. For a moment, some brush the plug or the junk.

## Rebuild

Everything runs without a graphics card, with Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1). Set `GPU=1` to use one for the pictures. Run from this folder.

```sh
python source/paint.py                    # both maps
python source/package.py                  # alien-abduction .blend and three .glb files
python source/surfers.py                  # surfer-abducted
python source/verify.py alien-abduction surfer-abducted
python source/mount.py check              # the phone next to the first ten weapons. picture 150 renders them
python source/sets.py                     # any six weapons on the car, about 5 minutes
python source/stage.py abduction-all 100 32 work/final
COMPARE=1 python source/stage.py abduction 100 24 work/compare      # from the camera of the Sharknado picture
python source/studio.py 1600              # each piece on its own. LOD=1 or 2 shows the lighter versions
FROM=<folder> python source/studio.py caught        # another version's .blend files, for before and after. Works for stage.py too
python source/icon.py
python source/pictures.py                 # small JPGs for renders/
```

`look.py` makes small check pictures. The scripts read `super-weapons/`, `more-weapons/`, `surfers/` and `hero-buggy/`.
