# Slushie Machine · Riptide and Brain Freeze merged

> Flavor: blue. A road full of slush, and everyone stuck to the waist.

[Riptide](../../water-cannon) brings the water and [Brain Freeze](../../freezer) brings the cold. Between them stands a cup as big as a house. The penguin has one job: hold the lever down. But there's a crazy straw, and it ends in his beak. So every time he drinks too fast he gets a brain freeze of his own, grabs his head with both hands and lets go. He never learns.

![The brain freeze, and what it does to the road](renders/blast.jpg)

| He drinks again. Everybody else is stuck | From the road |
|---|---|
| ![On the coast](renders/on-the-coast.jpg) | ![Stuck to the waist](renders/stuck-to-the-waist.jpg) |

Same place, camera and light: the two finished towers, and what they turn into.

![Riptide and Brain Freeze, and the Slushie Machine](renders/compare-with-riptide-and-brain-freeze.jpg)

| Brain freeze | Drinking | Riptide didn't see that coming |
|---|---|---|
| ![Brain freeze](renders/freeze.jpg) | ![Drinking](renders/drinking.jpg) | ![Surprised](renders/surprised.jpg) |
| **The dome** | **The menu** | **Knocked out** |
| ![Dome](renders/dome.jpg) | ![Menu](renders/menu.jpg) | ![Knocked out](renders/knocked-out.jpg) |

More pictures: [whole tower](renders/tower.jpg), [back](renders/back.jpg), [cup](renders/cup.jpg), [Riptide](renders/riptide.jpg), [his tank](renders/tank.jpg), [the lever](renders/lever.jpg), [the way through](renders/below.jpg), [the blast](renders/blast-close.jpg), [back of the menu](renders/refunds.jpg), [slush for the ground](renders/ground.jpg). The sticker is [`icon.png`](icon.png).

## What is new here

The game plan has the flavor and the slush up to the waist. Everything else is my idea, so it can all be changed:

- the giant cup between the two, with the crazy straw to the penguin
- the lever he has to hold, the sign DO NOT LET GO, and the attack that starts because he does
- slush in Riptide's tank and in his mouth
- the menu: BLUE, BLUE, ALSO BLUE, in the sizes S, M, L and THE ROAD. On the back: NO REFUNDS. IT WAS BLUE. AS PROMISED.
- the sign when the tower is knocked out: OUT OF ORDER, STAFF HAS BRAIN FREEZE
- the stuck surfers taste the slush, and get a brain freeze too

## Files

| File | What it holds |
|---|---|
| `slushie-machine.blend` | Skeleton `SlushieMachine`, the full meshes, two lighter versions, eight collision shapes and the slush for the ground |
| `surfer-slush.blend` | Two clips for the crowd, shown on Kip. His paint is a small copy, so use only the clips |

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. `package.py` and `surfers.py` also write the GLB files in a few seconds, so those aren't in Git.

| Mesh | What | Full | LOD1 | LOD2 |
|---|---|---:|---:|---:|
| `SlushieMachine_Mesh` | The tower | 142,606 | 62,504 | 20,318 |
| `SlushieMachine_Dome` | The clear lid | 720 | 452 | 128 |
| `SlushieMachine_Slush` | The blast and what runs from the tap | 21,694 | 9,110 | 2,602 |

The tower is 32.9 × 12.5 × 30.7 m, menu board and straw included. That's two towers and a cup at once.

| For the ground | Size | Triangles | What for |
|---|---|---:|---|
| `SlushRoad` | 10 × 8 m, 0.8 m deep | 3,128 | One tile along +Y. Both ends fit together, so it can follow a road as a spline mesh |
| `SlushEnd` | 5.2 m long | 432 | The round end. Its flat side is at y 0. Turn it 180° for the other end |
| `SlushPuddle` | 11 m wide | 2,640 | For enemies who aren't on a road |
| `SlushCollar` | 2.3 m wide, 1 m high | 780 | The heap around one surfer |

All four have their origin on the ground.

## Where it stands

- **On a pair of linked squares,** 8 × 8 m each and 18 m apart, middle to middle. Riptide stands on the square at x −9, Brain Freeze on the one at x +9, both 10% bigger than on their own. The cup stands on the machine between them.
- **Origin:** on the ground in the middle of the pair. That's the marker `TowerGroup_xx`, minus the 17 cm it floats above the ground. Turn it like the marker, and another 180° if the road is on the marker's +Y side.
- **The menu board** stands outside the square, at x −17.6 to −13. It has no collision.
- **The buggy can drive through:** the opening is 10 m wide and at least 5.19 m high in every clip. The lowest point is the tip of the tap. The monster truck with its tallest weapons needs 4.05 m.

## Collision

Use only the eight convex shapes `Slushie_Col_*`: `Tank`, `Dock`, `Riptide`, `Fridge`, `Penguin`, `Machine`, `Cup` and `Lid`. Straw, lever, signs and slush have none.

## Clips

All clips run at 30 frames a second and stay in place. `Slushie_Attack` and `Slushie_KnockedOut` start in the first pose of `Slushie_Idle`.

| Clip | Frames | What happens |
|---|---:|---|
| `Slushie_Idle` | 1–121, loops | He drinks, and lumps of slush run through the straw. Riptide watches the road, and now and then that lever |
| `Slushie_Attack` | 1–166, once | See below. Ends in the first pose of the idle |
| `Slushie_KnockedOut` | 1–61, once | He hangs on his straw, Riptide's nose drops and the sign falls in front of the cup at frame 24. Hold the last frame. Play it backwards to get up |

| Frame of the attack | Seconds | What happens |
|---:|---:|---|
| 1–24 | 0.00 | He drinks faster and faster |
| 27 | 0.87 | Brain freeze. His hand leaves the lever |
| 33 | 1.07 | Ice shoots out of his head, the tap opens |
| **36** | **1.17** | **Riptide fires. Damage and the 4 seconds of `HoldSeconds` start here** |
| 36–100 | 1.17 | The blast. The slush in the dome sinks |
| 100–108 | 3.30 | He finds the lever again. Blast and tap stop |
| 138 | 4.57 | He drinks again |

**What the game has to do:**

- **Aim** with `riptide_turn`, up to 45° each way, on top of the clip. Further than that, his barrel hits the cup. Don't turn the penguin's head, because the straw is in his beak.
- **The blast** `SlushieMachine_Slush` is one frozen moment, made for a road 16 m in front of the tower. It works as it is, but particles from the bone `blast` to the target will look better. The clips scale it away, so hide the mesh if no clip is playing.
- **Slush on the road** from frame 36: let `SlushRoad` and `SlushEnd` rise out of the ground along the road, and sink again when the 4 seconds are over. Enemies off the road get a `SlushPuddle`. The buggy should be able to drive through all of it.
- **Moving slush:** the map of `M_Slushie_Slush` has no edges, so it can slide slowly in tank, dome and blast.

## What the surfers do

![Caught, a taste, and another brain freeze](renders/surfers.jpg)

Two new clips on the crowd skeleton of 21 bones. All six looks can play them.

| Clip | Frames | What happens |
|---|---:|---|
| `Surfer_SlushCaught` | 1–21, once | Starts on the first frame of `Run`. The slush stops his legs, the rest of him keeps going |
| `Surfer_SlushStuck` | 1–121, loops | He pulls, it doesn't let go. He tastes it (frame 60), and gets a brain freeze (80–104). Starts where `Surfer_SlushCaught` ends |

- The surfers stay at the height of the ground. The slush comes up to their waist, and `SlushCollar` closes the gap around each one.
- The frozen face from [the new faces](../../surfers/faces/README.md) (number 1) would fit frames 80–104. I haven't tried it.
- Start `Surfer_SlushStuck` at a different point for each surfer. Their legs are always hidden, so they can be left out from far away.

## Materials

Two materials belong to the finished towers and use their maps: `Riptide | sunburnt enamel & salt • PBR` and `Brain Freeze • enamel, powder & frost`. The new ones are `M_Slushie_Paint` and `M_Slushie_Glow` on one 4096 colour map and one 2048 roughness/metal map (green is roughness, blue is metal), `M_Slushie_Slush` on a 1024 map that repeats, and the see-through `M_Slushie_Glass`. The new maps are in `source/maps`.

## What was checked

- Every GLB was loaded again: triangles, materials, weights, skeleton and all five clips match the .blend. The loops close, and the attack starts and ends exactly in the idle.
- The way through was measured on every sixth frame of all three clips, on the whole surface.
- The slush on the coast map is `SlushRoad` and `SlushEnd` bent along the real road.

**Not done and weak spots:**

- Unreal is not tested.
- The blast is one shape that grows. From close by you see that it doesn't flow.
- The slush is painted, not see-through, and looks a bit like blue marble up close.
- With 165 thousand triangles it's the biggest tower so far. Use the lighter versions early.
- From far on the left, the straw covers part of the penguin's face.
- Only Kip was looked at up close in the surfer clips. There are no clips for the big enemies.

## Rebuild

With Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1). No graphics card needed. Run from `source`.

```sh
python paint.py                  # the three maps
python package.py                # slushie-machine.blend and its GLB files
python surfers.py                # surfer-slush.blend and .glb
python verify.py                 # everything loaded again and compared
python icon.py
python studio.py 1500            # large pictures of every part. LOD=1 or 2 shows the lighter versions
python stage.py blast 100 24     # on the coast map. Also stuck, road and before
python pictures.py               # small JPGs for renders/
python strip.py Slushie_Attack "-7,5,86,0,-3,14" 1 26 31 37 60 96 122 150      # any moments of a clip side by side
```

It reads the finished parts of `water-cannon` and `freezer`, the mesh tools of `lifeguard-tower`, the crowd in `surfers` and the font in `screens`.

Everything is our own work, made in Blender from code. No downloaded models, no generated images.
