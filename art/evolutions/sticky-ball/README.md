# Wipeout Buggy · Sticky Ball

The mini evolution of the beach ball: level 5 plus Bounce. The design is in `docs/weapon-evolutions.md`.

**The joke:** somebody dropped the beach ball in bubblegum. He doesn't bounce any more, he rolls, and everybody he rolls over sticks to him: by the feet, by the back, or head first. They take it well and wave. When he's full he swells up, bursts, and they fly off in all directions. What's left of him is his face, flat on the ground and seeing stars.

![On the coast](renders/on-the-coast.jpg)

| Full of surfers | Rolling | Level 5 and Sticky Ball |
|---|---|---|
| ![Sticky Ball](renders/sticky-ball.jpg) | ![Rolling](renders/rolling.jpg) | ![Level 5 and Sticky Ball](renders/level-5-and-sticky-ball.jpg) |

| The burst | After the burst | On the car |
|---|---|---|
| ![Burst](renders/burst.jpg) | ![After the burst](renders/after-the-burst.jpg) | ![Pump](renders/pump.jpg) |

## Pieces

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. Clips run at 30 fps and stay in place. A loop of 30 has 31 keys, and the last one is a copy of frame 1.

| Piece | What | Size | Triangles, full / LOD1 / LOD2 | Bones | Clips |
|---|---|---|---:|---:|---|
| `StickyBall` | The ball, with gum threads between him and the ground | 4 m, about 7.5 m with surfers | 8,846 / 3,102 / 622 | 21 | `Sticky_Roll`, loop, 30. `Sticky_Full`, once, 25 |
| `GumBurst` | Puddle, his flat face, ten flying drops | Puddle 5 m, the drops land up to 6.6 m out | 4,881 / 2,985 / 358 | 13 | `Gum_Burst`, once, 60 |
| `BlasterGum` | Gum on the funnel of the pump, `BeachBlaster` | 0.7 m | 1,742 / 416 / 242 | – | – |
| `surfer-sticky` | Clips on the shared skeleton, so all six looks can play them | | | 20 | `Surfer_StuckFeet`, 30. `Surfer_StuckBack`, 30. `Surfer_StuckHead`, 20. All loops |

| Root | Where it is |
|---|---|
| `StickyBall` | The middle of the ball, 2 m above the ground, like the beach ball |
| `GumBurst` | On the ground, below the ball |
| `BlasterGum` | The same as `BeachBlaster`, at (0, −0.42, 2.13) on the buggy |
| Surfer in a stuck clip | On the skin of the ball |

`sticky-ball.blend` holds the lighter meshes as `<piece>_LOD1` and `_LOD2`, on the same skeletons. The GLBs aren't in Git, because `package.py` makes them again in seconds.

## In the game

1. **Roll.** Scale him by `Radius` ÷ 2 and turn his −Y in the direction he rolls. `Sticky_Roll` is one turn, 12.57 m at this size. So at 12.6 m/s it plays at normal speed. Don't turn the object itself: the clip does that, and the gum threads stay on the ground behind him.
2. **Stick.** Whoever he touches goes to a free place, `stick_01` to `stick_14`, plays one of the three stuck clips and loses his board. All three have the same root, so every place takes every clip. Each surfer keeps his own size, whatever the ball's is. Start the clips at different points.
3. **How a surfer sits on the bone.** In Blender, the bone's +Y points away from the ball and is the surfer's up, and its +Z is his back. Check the axes after the import into Unreal, because it turns bones.
4. **Under the ball.** The places sink into the gum when they come near the ground and pop out again behind him. That's in the clip. If code turns the ball instead, push a place in by `R + 2.05 + R / z` metres, from 0 to 2.17. `R` is the radius and `z` is how far the place points up, from −1 to 1. Only below the middle.
5. **Full.** With 14 surfers, or before the first one has been on for 6 seconds, play `Sticky_Full`. It starts with his face in front, like frame 1 of the roll, so wait for the end of a turn. He swells to 1.46 times his size and the places move out with him.
6. **Burst.** On its last frame, swap him for `GumBurst`, turned with the face to the camera. Let the surfers go outwards with `Surfer_Blasted`, `Surfer_Swatted` or `Surfer_BassDrop`, then dizzy for a second. The gum has soaked away on frame 60.

- **Too heavy to stick:** bosses and surf vans. Tower breakers, car hunters, kite surfers, small surfers and crowd carriers have other skeletons and no stuck clip yet. They could be hit and pushed like today.
- **On the pump:** show `BlasterGum` and put the ball there at 0.15 times his size, 0.84 m above the pump's root. LOD2 is enough.
- **How many:** three at once with 14 surfers each are 42 surfers off the ground. One full and two LOD1 are about 15,000 triangles without them.

## Materials

`M_StickyBall_Paint` uses one 2048 colour map and one 2048 roughness/metal map, both in `source/maps/`. In the second, green is roughness and blue is metal.

## Checks

- Both GLBs were imported again. Triangles, materials, weights, skeletons and all clips match the .blend, with 0.000 m difference.
- **Not done:** Unreal isn't tested, there are no collision shapes, and `BlasterGum` wasn't tested next to every other weapon. It sticks out about 3 cm over the funnel.
- His face is painted on, like the beach ball's. So he can't blink or look around.

## Rebuild

With Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1), no graphics card needed. Run from this folder:

```sh
python source/paint.py            # both maps
python source/package.py          # sticky-ball .blend and three .glb files
python source/surfers.py          # surfer-sticky
python source/verify.py sticky-ball surfer-sticky
python source/stage.py sticky-ball 100 32 work/final
python source/studio.py 1600      # every piece on its own
python source/pictures.py         # small JPGs for renders/
```

`look.py` makes small check pictures. The scripts read `super-weapons/`, `more-weapons/`, `weapons-and-items/`, `surfers/` and `hero-buggy/`. The icon is the beach ball's in the purple ring of all evolutions.
