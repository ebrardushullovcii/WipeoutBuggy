# Wipeout Buggy · Juggling Act

The evolved giant octopus. It builds on [`more-weapons/giant-octopus.blend`](../../more-weapons/README.md), which is unchanged.

**The joke:** for the whole game he swats surfers without looking up from his newspaper. Now he reads that the octopus looks up, looks up, folds the paper into a hat and starts to juggle. Three surfers stay in the air above the car, and when he has had enough of one, he throws them at the others. The surfers love it.

![Juggling Act on the coast](renders/juggling-act.jpg)

Level 5 on the left, Juggling Act on the right, same camera and light:

![Level 5 and Juggling Act](renders/compare-with-level-5.jpg)

| The octopus | He puts the paper down | The hand | All together, from behind |
|---|---|---|---|
| ![Octopus](renders/octopus.jpg) | ![Paper](renders/paper-down.jpg) | ![Hand](renders/hand.jpg) | ![Juggling](renders/juggling.jpg) |

## Pieces

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. Clips run at 24 fps and stay in place. Loops end on a copy of frame 1, so a loop of 72 has 73 keys.

| Piece | What | Triangles, full / LOD1 / LOD2 | Bones | Clips |
|---|---|---:|---:|---|
| `Juggler` | Car part, takes the place of `Octopus`. `Juggler_Mesh` | 7,028 / 2,389 / 766 | 12 | `Juggler_PaperDown`, frames 1 to 45, once. `Juggler_Juggle`, 72 |
| | `Juggler_Chair`, the finished deckchair | 700 / 238 / 69 | – | – |
| `GrabArm` | `GrabArm_Mesh`, the long arm with a hand | 7,992 / 3,996 / 1,598 | 27 | `Juggle_Ready_L` and `_R`, 48. `Juggle_L` and `_R`, 72. `Arm_Grab`, frames 1 to 37, once. `Arm_Throw`, frames 1 to 28, once |
| `JuggledSurfers` | Three bones that carry the surfers through the air. Its mesh is three tiny triangles, hide it | 3 | 4 | `Juggle_Surfers`, 72 |
| `surfer-juggled` | Clips for caught surfers, on the shared skeleton of 20 bones | | 20 | `Surfer_Juggled`, 24. `Surfer_Thrown`, 12 |

| Root | Where it is |
|---|---|
| `Juggler` | Middle of the foot plate. Same places on the car as `Octopus`, also turned 180° |
| `GrabArm`, `JuggledSurfers` | Where the arms leave him: `Arm_Spot` on `Juggler`, 2.43 m above the ground on the roof. −Y is ahead of the car |
| Surfer in either clip | Middle of the body. `Surfer_Thrown` flies head first towards −Y |

`Grab_Spot` on `GrabArm` marks the point on the ground that `Arm_Grab` reaches.

## In the game

1. **Evolving:** swap `Octopus` for `Juggler` and play `Juggler_PaperDown` once. It ends on frame 1 of `Juggler_Juggle`. Keep him on the hat and the paper for a moment, because this is the punchline.
2. **Two arms juggle.** Spawn two `GrabArm` at `Arm_Spot`, facing ahead, one with `Juggle_Ready_L` and one with `Juggle_Ready_R`. As soon as there are surfers, play `Juggle_L`, `Juggle_R`, `Juggle_Surfers` and `Juggler_Juggle` together, all from frame 1.
3. **Surfers in the air:** attach one to each of `surfer_1`, `surfer_2` and `surfer_3`, without board, playing `Surfer_Juggled` at different points of the loop. Keep them upright in the world: take the position of the bone, not its rotation. With one or two surfers, leave the other bones empty.
4. **Picking up:** a third `GrabArm` plays `Arm_Grab`, turned so that `Grab_Spot` lies on the target. The hand closes on frame 13. From then on the surfer follows the bone `hold`, and leaves it for the pattern on frame 27.
5. **Throwing:** `Arm_Throw` lets go on frame 13. From there the surfer is a projectile with `Surfer_Thrown`, −Y ahead. They hit others within 3.1 m, the radius of level 5. Those play `Surfer_Blasted`. Throw one surfer per attack, and pick up the next.
6. The right hand throws on frames 1, 25 and 49, the left hand on 13, 37 and 61.

- **Size on the car:** scale `Juggler` to 0.92 on the roof, and to 0.8 on the passenger seat. The arms stay at 1.
- **Tower breakers** are too heavy to juggle. Let `OctoArm` from level 5 swat them.
- **How many at once:** one act per car. Two juggling arms and one that grabs or throws are about 32,000 triangles with him. Use LOD1 for the arm that grabs far away. LOD2 leaves out the suckers.

**For the F1 menu:** start and stop the act, number of surfers in the air (0 to 3), speed of the juggling, seconds between throws, throw distance, and play `Juggler_PaperDown` again.

**Sounds this needs:** newspaper rustle and fold, a drum roll while he juggles, a slap when a hand catches, a whoosh and a surfer's "wheee" for the throw.

## Materials

`M_Weapons3_Paint` is the shared map of `more-weapons`. `M_Acts_Paint` is new, one 2048 colour map and one 2048 roughness/metal map in `source/maps/`. Gift Wrap and Synchronised Sharks use the same map, so load it once.

## Checks

- Each GLB was imported again. Triangles, materials, weights, skeletons and every clip match the .blend, with 0.000 m difference.
- `fit.py` sweeps the car part through its clips in its places and tests it against the car, Nana and all other weapon parts. At 0.92 on the roof he blocks exactly the same parts as the finished octopus, and on the hood too. On the passenger seat, at 0.8, his arms still brush one bar of the cage. He never touches Nana.

**Not done:** Unreal is not tested, and there are no collision shapes. The long arms were not tested against other parts on the car. They leave above the roof and swing out to the sides, up to about 5 m, so they go through trees and walls beside the road. From the driver's view you see his back when he sits on the seat.

## Rebuild

Everything runs without a graphics card, with Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1). Run from `art/evolutions`. The scripts here also build the other two folders.

```sh
python juggling-act/source/paint.py                                       # the maps for all three
python juggling-act/source/surfers.py                                     # surfer-juggled
python juggling-act/source/package.py juggling-act juggler                # .blend and three .glb files
python juggling-act/source/verify.py juggling-act juggling-act surfer-juggled
python juggling-act/source/fit.py                                         # the car parts of all three on the car
F=20 BACK=10 python juggling-act/source/stage.py juggling-act juggling_act 100 24       # L5=1 shows level 5
python juggling-act/source/studio.py juggling-act 1600                    # each piece on its own
python juggling-act/source/pictures.py juggling-act                       # small JPGs for renders/
```

`look.py` makes small check pictures.
