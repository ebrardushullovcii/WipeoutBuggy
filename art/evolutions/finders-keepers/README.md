# Wipeout Buggy · Finders Keepers

The mini evolution of the seagull swarm, built with Blender in a cloud session. The rules are in [`docs/weapon-evolutions.md`](../../../docs/weapon-evolutions.md). It stands beside the finished [seagulls](../../more-weapons/README.md), which aren't changed.

**The joke:** the gulls turn burglar. They have a mask, a wool hat and a striped jersey, and carry off the surfer's own board. He runs after it, screaming, with steam coming out of his ears. The boss in the fry box sells the loot: one board, one fry.

![Finders Keepers on the coast, from the driving camera](renders/in-the-game.jpg)

| The chase | Level 5 and the evolution, same scale |
|---|---|
| ![A gull with Kip's board, and Kip behind it](renders/the-chase.jpg) | ![Seagull at level 5 and evolved](renders/level-5-and-evolved.jpg) |

| The thief | Face | Back |
|---|---|---|
| ![Thief](renders/close-up-thief.jpg) | ![Face](renders/close-up-face.jpg) | ![Back](renders/close-up-back.jpg) |

| The robbed | The fry box |
|---|---|
| ![Five robbed surfers](renders/close-up-robbed-surfers.jpg) | ![Fry box with loot](renders/close-up-fry-box.jpg) |

**On the other maps** they take whatever the surfers ride there: sandboards and an ironing board in the desert, and at the dam a toilet door, a piano, a grandfather clock and a sign that says NO SURFING.

| Desert | Dam |
|---|---|
| ![Six thieves with the desert boards](renders/loot-desert.jpg) | ![Six thieves with the dam's boards](renders/loot-dam.jpg) |
| ![The six desert surfers, furious](renders/robbed-desert.jpg) | ![The six dam surfers, furious](renders/robbed-dam.jpg) |

![A gull with the toilet door, and Finn behind it](renders/the-chase-dam.jpg)

## Pieces

One unit is one metre, Z is up and the front is −Y. All clips run at 24 fps and stay in place. Loops end on a copy of frame 1, so a loop of 25 frames lasts one second.

| Mesh | What | Root | Triangles, full / LOD1 / LOD2 |
|---|---|---|---:|
| `Thief_Mesh` | The gull, as big as before: 2.6 m wingspan | Middle of the body, like `Gull` | 5,788 / 2,083 / 625 |
| `Thief_XP` | The purple star, as before | Same skeleton | 76 / 44 / 30 |
| `Loot_Kip`, `_Coco`, `_Finn`, `_Luna`, `_Bo`, `_June` | Each surfer's own board, 1.85 m long | On the thief's bone `cargo` | up to 872 / 262 / 84 |
| The same six names in `loot-desert.blend` | Five sandboards and June's ironing board | On `cargo` | up to 960 / 276 / 52 |
| The same six names in `loot-dam.blend` | NO SURFING sign, piano, toilet door, chopping board, wet floor sign, grandfather clock | On `cargo` | up to 1,568 / 371 / 52 |
| `Fury_Mesh` | Shouting mouth and steam out of both ears | The surfer's bone `head` | 2,754 / 826 / 275 |
| `Guard_Disguise` | Mask, hat and jersey for the boss in the fry box | On `Guard_Rig` | 1,940 / 776 / 291 |
| `FryBox_Loot` | Two boards for sale | On the carton of the fry box | 526 |

`Thief_Rig` has 15 bones: the gull's 12, the two ends of the mask and `cargo`. The whole fry box is in the file too, unchanged, so that the two new parts sit in the right place.

| Clip | Frames | What |
|---|---:|---|
| `Thief_Fly` | 25, loop | On the way, empty claws |
| `Thief_Dive` | 13, loop | Dives with open claws |
| `Thief_Grab` | 19, once | **The claws close on frame 7,** then it heaves the board up |
| `Thief_Haul` | 25, loop | Flies off with the board, flapping hard |
| `Thief_Drop` | 25, once | **Lets go on frame 6,** and the board falls away |
| `Fury_Steam` | 25, loop | The mouth shouts and the steam puffs |
| `FryBox_Guard`, `FryBox_Toss` | 73, 24 | As before |

`surfer-robbed.blend` holds three clips on the crowd's shared skeleton of 20 bones. They fit all six looks.

| Clip | Frames | What |
|---|---:|---|
| `Surfer_Robbed` | 25, once | Looks at his empty hands, then up |
| `Surfer_ChaseBoard` | 13, loop | Runs with both arms up |
| `Surfer_ChaseFist` | 25, loop | Runs and shakes a fist |

The `.blend` holds the lighter meshes as `_LOD1` and `_LOD2`. The scripts also write `.glb` files. They aren't in Git, because they can be made again in seconds.

## In the game

1. A thief flies with `Thief_Fly` and dives with `Thief_Dive`, like a gull of level 5. It aims for the surfer's **board**.
2. On frame 7 of `Thief_Grab`, hide the surfer's board by shrinking his bone `board` to zero. In the same moment show the `Loot_…` of his look on the thief. All six share one skeleton with it, and only one is ever visible.
3. He plays `Surfer_Robbed` once, then `Surfer_ChaseBoard` or `Surfer_ChaseFist` while he runs after the thief. Start every surfer at a different frame, or they run in step.
4. Hang `Fury_Mesh` on his bone `head` while he chases. Its root is where that bone sits at rest, 1.31 m up, so no offset is needed. Skip it for surfers who are far away.
5. The thief flies `Thief_Haul` about 4 m above the ground and 2 m ahead of its owner. For the best "trail of furious surfers", let several thieves fly one behind the other.
6. After `SeagullSwarm_ChaseSeconds` it plays `Thief_Drop`. The board falls about 9 m in the clip, so hide it when it touches the ground. Give the surfer his own board back there. Then he's dizzy, and nobody can rob him again for a while, as the document says.

- **Bosses and very heavy surfers keep their boards.** They only take the damage.
- **On the car,** show `Guard_Disguise` and `FryBox_Loot` on the finished `FryBox`. Its places stay the same.
- **Other maps:** `loot-desert.blend` and `loot-dam.blend` have the same skeleton, clips and names. So the game only swaps the six meshes and the material, like it does with the crowd. The thief, the clips of the robbed surfers and `Fury_Mesh` stay the same on all maps.
- **Sounds:** a cheeky gull laugh for the grab, a scream and a kettle whistle for the owner, a clatter for the falling board.
- **F1 menu,** suggestions: evolve now, seconds of the chase, how many thieves, flying height with a board, steam on or off, and a button for each clip.

## Materials

`M_Evolved4_Paint` and `M_Evolved4_Glow` share one 2048 colour map and one 2048 roughness/metal map (green is roughness, blue is metal), in [`../tools/gulls-crabs/maps`](../tools/gulls-crabs/maps). They are the maps of the finished gulls and crabs plus a strip with four new pictures, so the finished models look the same with them. [Wobbly Tower](../wobbly-tower/README.md) uses them too. The boards keep the material of their crowd: `surfer-crowd`, `surfer-desert` or `surfer-dam`. The two loot files don't hold the crowd's pictures again. They point to them in `art/surfers`, so keep the folders where they are.

## Checks

- Each `.glb` was imported again. Triangles, weights and every clip match the `.blend`, with less than 0.001 m difference.
- Every loop closes, and no point has more than four bones.
- **On the car:** the fry box is 20 cm taller with the boards. All 184,917 sets of six weapons with it still fit, the super weapons included.

- **Other maps:** the claws were measured on all 12 boards, and the shouting mouth and the steam were looked at on all 12 surfers.

**Weak spots**

- Unreal isn't tested, and there are no collision shapes.
- The surfers' faces are painted on. `Fury_Mesh` covers the painted smile, but on June and Luna its corners still show a little when you're very close.
- In the desert and at the dam, the two boards for sale in the fry box are still surfboards from the coast.
- The mask is dark on dark eyebrows, so from far away the board and the stripes tell you more than the face does.
- The thief has almost twice as many triangles as the old gull. Use LOD1 for all but the nearest.

**Made up here,** and easy to leave out: the wool hat, the jersey, the steam, and the boards for sale in the fry box.

## Rebuild

Everything runs without a graphics card, with Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1). Run from this folder.

```sh
python ../tools/gulls-crabs/paint.py                                       # both maps, for the crabs too
python source/finders_keepers.py                                           # finders-keepers .blend and three .glb files
python source/loot.py                                                      # loot-desert and loot-dam
python source/surfers_robbed.py                                            # surfer-robbed
python ../tools/gulls-crabs/verify.py . finders-keepers                    # and: surfer-robbed, loot-desert, loot-dam
python source/fit_sets.py                                                  # does it still fit on the car
python ../tools/gulls-crabs/stage.py finders-keepers 100 20                # in the game, into work/
SPP=24 python ../tools/gulls-crabs/studio.py finders-keepers 1400          # close-ups, into work/
```

The icon comes from `art/evolutions/tools/evolution_icon.py`, which arrives with the pull request of Joyride and Walkabout.
