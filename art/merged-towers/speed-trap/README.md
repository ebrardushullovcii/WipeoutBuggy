# Speed Trap · Glare and Whistler merged

> "NO RUNNING!" She takes the photo, he writes the ticket, and a whole road stops and looks guilty.

[Glare](../../lighthouse-tower) is now a giant camera and [Whistler](../../lifeguard-tower) runs the beach police from a gate across the way through. She never blinks. So in every photo she takes, it's everybody else who has blinked, and he fines them for that too. The fine is one ice cream.

![The whole road looks guilty](renders/guilty-road.jpg)

| The flash | He shows the ticket |
|---|---|
| ![The flash](renders/flash.jpg) | ![On the coast](renders/on-the-coast.jpg) |

Same place, camera and light: the two finished towers, and what they turn into.

![Glare and Whistler, and Speed Trap](renders/compare-with-glare-and-whistler.jpg)

| Glare | Whistler | Knocked out |
|---|---|---|
| ![Glare](renders/glare.jpg) | ![Whistler](renders/whistler.jpg) | ![Knocked out](renders/knocked-out.jpg) |
| **The photo comes out** | **Wall of shame** | **Writing the ticket** |
| ![Photo](renders/photo.jpg) | ![Wall of shame](renders/wall.jpg) | ![Writing](renders/writing.jpg) |

More pictures: [whole tower](renders/tower.jpg), [back](renders/back.jpg), [his face](renders/face.jpg), [his eyes from the road, before and after](renders/eyes-from-the-road.jpg), [her back](renders/glare-back.jpg), [ticket](renders/ticket.jpg), [signs](renders/signs.jpg), [her door](renders/ground.jpg). The sticker is [`icon.png`](icon.png).

## Files

| File | What it holds |
|---|---|
| `speed-trap.blend` | Skeleton `SpeedTrap`, the full mesh, two lighter versions, six collision shapes and the ticket for the surfers |
| `surfer-guilty.blend` | Two clips for the crowd, shown on Kip. His paint is a small copy, so use only the clips |

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. `package.py` and `surfers.py` also write the GLB files in a few seconds, so those aren't in Git.

| Mesh | Size, x × y × z | Full | LOD1 | LOD2 |
|---|---|---:|---:|---:|
| `SpeedTrap_Mesh` | 29.7 × 9.5 × 21.9 m | 106,457 | 44,372 | 12,761 |
| `SpeedTrap_Flash`, the see-through burst | 12.1 × 1.3 × 9.8 m | 64 | 64 | 64 |
| `SurferTicket` | 0.30 × 0.04 × 0.40 m | 64 | – | – |

That's for two towers at once. Fully upgraded, Glare alone has up to 68,158 triangles and Whistler up to 89,842. The lighter versions are called `_LOD1` and `_LOD2` and use the same skeleton.

## Where it stands

The game has no merged towers yet, so I took the ground from the coast map and `data/map_sites.csv`:

- **On a pair of linked squares.** They are 8 × 8 m each and 18 m apart, middle to middle. She stands on the square at x −9, his legs and slide on the one at x +9, and the gate spans the 10 m in between.
- **Origin:** on the ground in the middle of the pair. That's the marker `TowerGroup_xx`, minus the 17 cm it floats above the ground. Turn it like the marker. If the road is on the marker's +Y side, turn it another 180°, or he looks the wrong way. That's the case at Beacon Pair and Windmill Pair, for example.
- **In groups of three or four** it fills two neighbouring squares and stays within 4.5 m of the line between them. Only his tail flippers reach 5.2 m, high up on the deck. The next square is 18 m away, so another tower fits beside it.
- **The buggy can drive through:** the opening is 11 m wide and at least 4.97 m high in every clip. The monster truck with its tallest weapons needs 4.05 m.

## Collision

Use only the six convex shapes `SpeedTrap_Col_*`: `House`, `Shaft`, `Camera`, `Legs`, `Deck` and `Whistler`. `Legs` is one smooth block around all legs, so no car gets stuck between them. Nothing else should collide: no cones, ropes, impounded surfboards or slide.

## Clips

All clips run at 30 frames a second and stay in place. `SpeedTrap_Attack` and `SpeedTrap_KnockedOut` start in the first pose of `SpeedTrap_Idle`.

| Clip | Frames | What happens |
|---|---:|---|
| `SpeedTrap_Idle` | 1–121, loops | Both watch the road, she with one enormous eye |
| `SpeedTrap_Attack` | 1–151, once | See below. Ends in the first pose of the idle |
| `SpeedTrap_KnockedOut` | 1–49, once | She blinks, for the first time since 1887, and her counter drops to zero at frame 24. He slumps under his cap. Hold the last frame. Play it backwards to get up |

| Frame of the attack | Seconds | What happens |
|---:|---:|---|
| 9 | 0.27 | The whistle is in his mouth. Whistle sound until frame 30 |
| 13–28 | 0.40 | He points at the road with his pencil |
| **18** | **0.57** | **Flash. Damage and the 4 seconds of `HoldSeconds` start here** |
| 26–46 | 0.83 | The photo buzzes out below her eye |
| 46–91 | 1.50 | He writes the ticket |
| 62 | 2.03 | The photo lands on the wall of shame, in the place marked YOU? |
| 104–134 | 3.43 | He shows the ticket to everybody |
| 136 | 4.50 | The pin gives up and the photo drops. The place is free again |

**For code instead of keys:** `glare_turn` turns her head, up to 30° each way, on top of the clip. Bring it back to 0 between frames 26 and 62, because the photo flies from her to the wall. `glare_eye` can look around freely up to 25°. The flash only shows during the attack. In all other clips the clip itself scales it away, so hide `SpeedTrap_Flash` if no clip is playing.

There's no feature for the idea that the car sets off the flash, because that isn't approved.

## What the surfers do

![Caught, and guilty](renders/surfers.jpg)

None of the finished clips fits: the closest ones cower or get pushed. So there are two new ones on the crowd skeleton of 21 bones. All six looks can play them.

| Clip | Frames | What happens |
|---|---:|---|
| `Surfer_Caught` | 1–21, once | Starts on the first frame of `Run`. Heels in the sand, hands up, then the surfboard disappears behind his back |
| `Surfer_Guilty` | 1–97, loops | He draws in the sand with his toes, peeks up to see if anybody's still writing, and looks away again. Starts where `Surfer_Caught` ends |

- Start `Surfer_Caught` at the flash, 0 to 5 frames late for each surfer, then `Surfer_Guilty` at a different speed or starting point for each one. Together with a short blend back to `Run` that fills the 4 seconds.
- While they are caught, turn about half of them towards the tower and the others away from it. That's how the pictures do it, and you see more faces.
- Whoever stays guilty can wear `SurferTicket` on the forehead. Its origin is the middle of the upper edge, and it hangs down facing −Y. Nobody wears it in the pictures.

## Materials

Six materials. Three belong to the finished towers and use their maps, so load each only once: `M_Glare_Paint`, `M_Glare_Glow` and `M_Whistler_Enamel`. The new ones are `M_SpeedTrap_Paint` and `M_SpeedTrap_Glow`, on one 4096 colour map and one 2048 roughness/metal map (green is roughness, blue is metal), and the see-through `M_SpeedTrap_Flash`. Both maps are in `source/maps`.

## What was checked

- Every GLB was loaded again: triangles, materials, weights, skeleton and all five clips match the .blend, and both loops close.
- The way through was measured on every sixth frame of all three clips, on the whole surface.
- Kip, June and Bo were looked at in both surfer clips. The other three have the same skeleton, but I only saw them in the crowd.

**Not done:** Unreal is not tested. Whistler looks down at the road, so a driver sees his eyes from about 18 m away and further. Right below the gate his head is above the picture. The light of the flash in the picture is a lamp, so the game needs its own short light at `glare_bulb`. The clips for the surfers don't cover the big enemies. Theirs are in [big-enemy-moves](../../big-enemy-moves).

## Rebuild

With Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1). No graphics card needed. Run from `source`.

```sh
python mugshots.py               # the photos of the six surfers, for the wall
python paint.py                  # both maps
python package.py                # speed-trap.blend and its GLB files
python surfers.py                # surfer-guilty.blend and .glb
python verify.py                 # everything loaded again and compared
python icon.py
python studio.py 1600            # large pictures of every part. LOD=1 or 2 shows the lighter versions
python stage.py guilty 100 28    # on the coast map. Also road, flash and before
python pictures.py               # small JPGs for renders/
python strip.py SpeedTrap_Attack "-12,5,50,0,0,11" 1 18 43 76 116      # any moments of a clip side by side
```

It reads the finished parts of `lighthouse-tower` and `lifeguard-tower`, the crowd in `surfers` and the font in `screens`.

Everything is our own work, made in Blender from code. No downloaded models, no generated images.
