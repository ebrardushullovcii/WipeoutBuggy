# Wipeout Buggy · Dizzy Board

The mini evolution of the boomerang surfboard: level 5 plus Bounce. The design is in `docs/weapon-evolutions.md`.

**The joke:** at the far end, the boomerang unfolds two more arms and thinks he's a helicopter. His face stays still, tongue out, while the arms whirl around it, and the wind blows everybody away bottom first. Then he feels it himself: his eyes roll over and come up as spirals, he wobbles like a top, and he staggers home with his arms every which way.

![On the coast](renders/on-the-coast.jpg)

| Hovering | Propeller | Level 5 and Dizzy Board |
|---|---|---|
| ![Hovering in his wind](renders/dizzy-board.jpg) | ![Propeller](renders/propeller.jpg) | ![Level 5 and Dizzy Board](renders/level-5-and-dizzy-board.jpg) |

| Folded, on the way out | Dizzy | Coming home |
|---|---|---|
| ![Folded](renders/folded.jpg) | ![Dizzy](renders/dizzy.jpg) | ![Coming home](renders/coming-home.jpg) |

## Pieces

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. Clips run at 30 fps and stay in place. A loop of 24 has 25 keys, and the last one is a copy of frame 1.

| Piece | What | Size | Triangles, full / LOD1 / LOD2 | Bones | Clips |
|---|---|---|---:|---:|---|
| `DizzyBoard` | The board. Lies flat with his face up and opens towards +Y, like the boomerang | 4.6 m from tip to tip | 8,284 / 4,412 / 1,702 | 17 | See below |
| `DizzyWind` | Rings of wind, whirled-up sand, two flip-flops and a palm leaf | 10.5 m wide, 2.8 m high | 7,374 / 2,178 / 832 | 7 | `Wind_Blow`, loop, 24 |
| `surfer-dizzy` | One clip on the shared skeleton, so all six looks can play it | | | 20 | `Surfer_BlownAway`, loop, 16 |

| Clip | Frames | |
|---|---:|---|
| `Dizzy_Fly` | 15, loop | Folded and spinning. Instead of `Boomerang_Spin` |
| `Dizzy_Unfold` | 22, once | Brakes, looks left and right, and the arms snap out: 3 on frame 8, 4 on frame 11, 1 and 2 on frame 14 |
| `Dizzy_Hover` | 24, loop | The propeller, two turns per loop |
| `Dizzy_TurnSick` | 17, once | The eyes roll over |
| `Dizzy_Sick` | 24, loop | Slower and wobbling, with stars |
| `Dizzy_Home` | 30, loop | Arms every which way. For the way home |

| Root | Where it is |
|---|---|
| `DizzyBoard` | The middle of the propeller |
| `DizzyWind` | On the ground below him |
| Surfer in `Surfer_BlownAway` | Middle of the body. He flies towards his +Y, bottom first |

`dizzy-board.blend` holds the lighter meshes as `<piece>_LOD1` and `_LOD2`, on the same skeletons. The GLBs aren't in Git, because `package.py` makes them again in seconds.

## In the game

1. **Out.** Swap `Boomerang` for `DizzyBoard` with `Dizzy_Fly`. Scale him by `Radius` ÷ 2.3.
2. **Stop.** At the far end play `Dizzy_Unfold`, then `Dizzy_Hover`. Hover 3 m above the ground and **lean him about 45° towards the camera, chin first.** Lying flat, he's only a line from the driver's view.
3. **Wind.** Put `DizzyWind` on the ground below him, tilted with the slope, and let it grow from 0 to full size in 0.3 seconds. The rings reach 5 m. Surfers who come near play `Surfer_BlownAway` and fly outwards.
4. **Dizzy.** For the last second play `Dizzy_TurnSick`, then `Dizzy_Sick`. That's the sign that the wind stops soon. Let it shrink again.
5. **Home.** Play `Dizzy_Home` and bring him back to the glove on a slightly wavy path. Blend over about 5 frames, because the arms change place. The glove stays as it is.

- `Unfold`, `Hover`, `TurnSick` and `Sick` follow each other without a jump, if `Hover` plays whole loops.
- **How many:** three boards with their wind, one full and two LOD1, are about 29,000 triangles.
- Bosses and surf vans are too heavy for the wind. Enemies with other skeletons have no clip for it yet and can be pushed like today.

## Materials

`M_DizzyBoard_Paint` uses one 2048 colour map and one 2048 roughness/metal map, both in `source/maps/`. In the second, green is roughness and blue is metal. The wind isn't see-through.

## Checks

- Both GLBs were imported again. Triangles, materials, weights, skeletons and all clips match the .blend, with 0.000 m difference.
- **Not done:** Unreal isn't tested, and there are no collision shapes.

## Rebuild

With Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1), no graphics card needed. Run from this folder:

```sh
python source/paint.py            # both maps
python source/package.py          # dizzy-board .blend and three .glb files
python source/surfers.py          # surfer-dizzy
python source/verify.py dizzy-board surfer-dizzy
python source/stage.py dizzy-board 100 32 work/final
python source/studio.py 1600      # every piece on its own
python source/pictures.py         # small JPGs for renders/
```

`look.py` makes small check pictures. The scripts read `super-weapons/`, `more-weapons/`, `weapons-and-items/`, `surfers/` and `hero-buggy/`. The icon is the boomerang's in the purple ring of all evolutions.
