# Wipeout Buggy · Bouncy Whale

The mini evolution of the [whale drop](../../whale-drop/README.md), built with Blender in a cloud session. What it does is in [weapon-evolutions.md](../../../docs/weapon-evolutions.md).

**The joke:** all that belly flopping makes tired. Belly Flo lands, rolls onto her back, pops on a pink sleep mask and dozes off, with a bubble as big as your car at her mouth. Her belly is now a bouncy castle, with the last surfers still flat on it.

![Belly Flo sleeps while surfers and the car bounce off her](renders/bouncy-whale.jpg)

Same camera and light as level 5:

![Whale drop at level 5 and Bouncy Whale](renders/next-to-level-5.jpg)

| Asleep | From the side |
|---|---|
| ![Bouncy Whale](renders/whale.jpg) | ![From the side](renders/whale-side.jpg) |

| Sleep mask | Somebody lands on her | Bouncing surfer |
|---|---|---|
| ![Sleep mask](renders/mask.jpg) | ![Belly pressed in](renders/boing.jpg) | ![Bouncing surfer](renders/surfer.jpg) |

## Pieces

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. All clips run at 30 fps. Loops end on a copy of frame 1, so a loop of 60 has 61 keys.

| Piece | What | Size asleep, x × y × z | Triangles, full / LOD1 / LOD2 | Bones |
|---|---|---|---:|---:|
| `BouncyWhale_Mesh` | Belly Flo herself, with a sleep mask | 13.8 × 15.3 × 7.3 m, of which 1.5 m is below ground | 31,490 / 10,074 / 3,148 | 34 |
| `BouncyWhale_Bubble` | The bubble, on the same skeleton | 3.8 m wide | 1,610 / 723 / 322 | |
| `surfer-boing` | One clip for the surfers, on their shared skeleton. The surfer in the file is only there to look at | | | 20 |

This whale replaces `Whale_Mesh` while the evolution is on. She has the old one's 30 bones plus `mask`, `duck`, `bubble` and `bubble_top`. `whale.blend` itself is unchanged. The skin at the corners of her mouth follows its bones a little differently, because the old weights made creases on her back. Her root is on the ground under the belly, as before. A surfer in `Surfer_Boing` has it in the middle of the body.

| Clip | Frames | Type | What |
|---|---:|---|---|
| `Bouncy_Drop` | 101 | Once | Falls, lands, rolls onto her back, mask on, first bubble |
| `Bouncy_Nap_Loop` | 60 | Loop | She snores, and the bubble grows and shrinks. Three loops are the 6 seconds |
| `Bouncy_Boing` | 25 | Once | Someone lands on her belly. Starts and ends on frame 1 of the nap |
| `Bouncy_WakeUp` | 111 | Once | The bubble bursts, she rolls upright and leaves as she always does |
| `Surfer_Boing` | 24 | Loop | Star jump in mid-air |

The `.blend` holds the lighter meshes as `<piece>_LOD1` and `_LOD2`, on the same skeleton. `package.py` also writes the GLBs. They are not in Git, because they can be made again in a few seconds.

## Timing

| Seconds | What happens | What the game does |
|---:|---|---|
| 0.0 | `Bouncy_Drop` starts, 44 m up | Ring and shadow, as before |
| 1.0 | **Belly flop,** the same moment as in `Whale_Drop` | Damage, splash, puddle and flat surfers, as before |
| 1.8 to 2.3 | Rolls onto her back | |
| 2.4 | The mask is on | |
| 3.3 | Asleep. `Bouncy_Nap_Loop` | The bouncy castle opens |
| 9.3 | `Bouncy_WakeUp` | The bouncy castle closes |
| 9.6 | The bubble bursts | A pop and a few drops |
| 10.7 | Takes off, as in `Whale_Exit` | |
| 13.0 | Gone | Remove her |

## In the game

- **In the game she jumps now,** like the [whale drop](../../../docs/weapon-strength.md): out of one whirlpool, onto her belly beside the car's way, and after the nap down into another one. So the fall and `Take off` in the table only show on the F1 choices with the falling whale.
- **Size.** Scale her evenly by `Radius` ÷ 8 × `Size`, like the whale drop. Level 5 is 0.71. Leave the surfers at 1.
- **Surfers bounce off.** Whoever walks into her flies away in an arc with `Surfer_Boing`, for about a second, and gets up as usual. Play `Bouncy_Boing` for the first one, then at most twice a second.
- **The car jumps.** The top of her belly is 4.8 m up at scale 1, so 3.8 m at level 5. Her flippers lie on the ground like ramps, and from there to the belly it goes up at about 40 degrees on average. The mesh is too bumpy to drive on. Use a simple smooth shape instead: a ramp over each flipper and a flat dome on top. On the dome, throw the car straight up, keep its speed, and play `Bouncy_Boing`. Frame 5 is the deepest point, frame 10 the push. This is also a real jump for `MeteorLanding` and `AirTime`.
- **Head and bubble** are no ramp. The bubble hangs in front of her nose and may burst when the car drives through: scale the bones `bubble` and `bubble_top` to 0.001 until the loop starts again.
- **Direction.** Point her nose at the player, so the mask shows. Then her flippers are left and right.
- **How many at once.** Level 5 drops her and a calf every 8 seconds, and whoever naps stays for 13 seconds. Only she takes a nap, the calf does her usual drop. Use the full mesh for the closest one and LOD1 for the others. This isn't measured in Unreal.
- **Naps on a road** may block it for the car. Everyone else bounces off, so no surfer gets stuck behind her.

## Materials

Her own two (`whale | atlas` and `Squashed surfer`) are the same as in `whale.blend`, so load them once. New are `M_Nap_Paint` for the mask, `M_Nap_Bubble` and `M_Nap_Shine`. They share one 1024 px picture, `source/maps/Nap_Paint.png`. The bubble is more see-through in the middle than at the edge. The GLB can't hold that, so add a Fresnel to its opacity in Unreal, 0.2 in the middle and 0.8 at the edge.

## Checks

Each GLB was imported again. Triangles, materials, weights, skeletons and all five clips match the `.blend`, with 0.000 m difference.

**Not done:** Unreal is not tested, and there are no collision shapes. The jump over the flippers has not been driven. **Still weak:** from straight ahead, the mask covers most of her face, and you see her belly best from the side or from above. The bubble hides part of what's behind her.

## Rebuild

Runs without a graphics card, with Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1).

```sh
python source/paint.py                    # the map
python source/package.py                  # bouncy-whale .blend and three .glb files
python source/surfers.py                  # surfer-boing
python source/verify.py bouncy-whale surfer-boing
python source/stage.py bouncy 100 24 work # the picture in the game. LEVEL5=1: today's whale drop
python source/studio.py 1600              # each piece on its own. LOD=1 or 2 shows the lighter versions
python source/pictures.py                 # small JPGs for renders/
```

`look.py` makes small check pictures. The scripts read `whale-drop/`, `weapons-and-items/`, `super-weapons/`, `more-weapons/`, `bosses/`, `surfers/` and `hero-buggy/`. The icon is the one of the whale drop in the purple ring of all evolutions.
