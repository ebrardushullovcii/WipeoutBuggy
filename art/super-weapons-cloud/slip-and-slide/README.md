# Wipeout Buggy · Slip and slide

A super weapon. Parents: **sunscreen slick + frost exhaust**. In the table: a trail behind the car, 10 m wide, for 8 seconds, "A frozen slide behind you that nobody can stand on".

**The joke:** the vampire with the sunscreen and the snowman with the cold can't stand the sun. He pumps sunscreen on the road, the snowman sneezes on it, and it freezes into a bob run. The surfers get start number 13 and race down it in coffins marked JUST BURIED, with empty sunscreen bottles rattling behind. The two sit on your car as the judges of the Winter Games. The vampire gives everything a 13. The snowman's score cards fly away whenever he sneezes.

| In action | From the building view |
|---|---|
| ![In action](renders/slip-and-slide.jpg) | ![From above](renders/slip-and-slide-from-above.jpg) |

| The coffin bobsleigh | What the player sees | The crash |
|---|---|---|
| ![Front](renders/coffin-front.jpg) | ![Back](renders/coffin-back.jpg) | ![Crash](renders/crash.jpg) |
| **The judges** | **The sneeze** | **The ice run** |
| ![Judges](renders/judges.jpg) | ![Sneeze](renders/sneeze.jpg) | ![Ice run](renders/ice-run.jpg) |

Next to the finished Sharknado, same light and camera:

![Slip and slide and Sharknado](renders/next-to-sharknado.jpg)

One unit is one metre, Z is up and everything faces −Y, like the buggy. In the GLB, up is +Y and forward is +Z. Every piece has its own root empty. The roots stand in a row for inspection, so set the root position when spawning. The icon is `icons/slip-and-slide.png`, 512 × 512, transparent, with the super weapon seal.

## Pieces

All clips run at 30 fps, stay in place and loop on a copy of frame 1, unless they say once.

| Piece | What | Size, m | Origin | Triangles, full / LOD1 / LOD2 | Bones |
|---|---|---|---|---:|---:|
| `IceRun_Mesh`, `IceRun_Frozen` | One tile of the run, 10 m wide with walls of 1.1 m. `IceRun_Frozen` has lost holiday things in the ice | 10.2 × 2.0 × 1.9, of which 0.7 under the ground | On the ground, middle of the tile | 1,232 / 160 / 24 | 4 |
| `IceRun_End` | Rounded end that drips | 10.0 × 1.3 × 1.7 | Where it joins a tile | 904 / 288 / 64 | 1 |
| `CoffinBob` | Coffin bobsleigh with three seats | 4.8 with wings × 7.8 with nose and bottles × 2.2 | On the ice, middle of the coffin | 15,992 / 5,110 / 1,418 | 15 |
| `JudgeDesk` | Car part. `JudgeDesk_HitchArms` (496 / 158 / 42 triangles) only for its place on the rear bumper | 1.07 × 1.03 × 1.51 | Middle of its foot | 12,618 / 4,030 / 1,086 | 25 |
| `Extra_Bib` | Start number 13 for the riders, in `surfer-bob.blend` | | On the surfer's own skeleton | 1,072 / 112 / – | |

| Clip | Frames | |
|---|---:|---|
| `IceRun_Freeze` | 22, once | A flat splat of sunscreen. A sneeze on frame 9, and the walls shoot up |
| `IceRun_Melt` | 31, once | The walls sag, then all of it sinks into the road |
| `IceRun_End_Freeze`, `IceRun_End_Melt` | 22 and 31, once | The same for the end piece |
| `Bob_Ride` | 25 | Leans from side to side, bottles rattling. The normal clip |
| `Bob_Jump` | 37 | Over the end of the run: nose up, the seats empty for a moment, wings flapping |
| `Bob_Appear` | 23, once | Climbs out of the snow nose first and flops down |
| `Bob_Crash` | 61, once | Digs its nose in, throws all three out, turns to face the player and stands there like a tombstone with a 13. Sinks at the end |
| `Judges_Score` | 73 | He pumps, holds up the 13 and grins |
| `Judges_Sneeze` | 49 | The sneeze is on frame 17, and the cards fly |
| `Surfer_BobRide`, `Surfer_BobCling` | 25 | On the coffin's seats: arms up, or holding on for dear life |
| `Surfer_CamelSpin` | 25 | A skating pirouette, on the ground |

**Lighter versions.** The .blend holds them as `<piece>_LOD1` and `_LOD2`, on the same skeleton. `package.py` also writes them as `slip-and-slide-lod1.glb` and `-lod2.glb`. The lighter ice tiles are built by hand, so the edges of two neighbours still meet.

## In the game

- **The run.** Tiles join front to back, 2 m each, with `IceRun_End` at both ends. Its origin is the join and it points along −Y. Bend the tiles along the road as a spline mesh, as in the pictures. Rigid tiles leave steps on hills and wedges in curves. The bottom of the walls is 0.7 m under the ground, which hides slopes. Use `IceRun_Frozen`, with flip-flops, a pineapple and a goldfish in the ice, for about one tile in four. Hide flowers and grass under the run.
- **Freeze and melt.** Play `IceRun_Freeze` on each new tile and `IceRun_Melt` when its 8 seconds are over. A spline mesh has no bones, so scale its height there instead: 0.1 to 1.1 to 1 in 0.7 seconds.
- **Coffins** race down the run and overtake the car. That way the weapon is in view although it lies behind the car. Scale them 1.25, riders included. Four at a time fill the picture. At the end of the run they play `Bob_Jump`, or `Bob_Crash` beside it.
- **Riders.** Attach a surfer to each of the bones `seat_1` to `seat_3`, root on the bone, and play `Surfer_BobRide` or `Surfer_BobCling` from different frames. The seat bones also throw them out in `Bob_Crash`. They land on the ground around frame 28, then swap to a normal wipeout.
- **Everybody else** on the ice plays `Surfer_CamelSpin`, or `Surfer_Slide` from `last-weapons/surfer-last.blend`. The skeleton is the same as in `surfers/animated` and `surfers/crowd`, so all six looks can use it. Hide the board. `Extra_Bib` is a second mesh that follows the pose. The tower breaker, car hunter, kite surfer, small surfers and crowd carrier have other skeletons.
- Bones `spray`, `pile` and `card` hold the snow clouds, the heap of snow and the 13. Scale them to 0 to hide them.
- The judges play `Judges_Score` while the run is there, and `Judges_Sneeze` for each new stretch. Lotion comes from the empty `Lotion_Spot`, the sneeze from `Sneeze_Spot`. The desk is LOD1 while driving.
- **How many triangles:** the nearest coffin full, LOD1 up to 25 m, then LOD2. Ice tiles are LOD1 from 26 m. That is about 50,000 for five coffins, the desk and 56 m of run, without the surfers. This is a suggestion, not measured in Unreal.

## Fit on the car

![On the buggy](renders/on-the-buggy.jpg)

The desk takes the places of the `Coffin` and `Snowman` it replaces. Use the first one that is free. All are turned 180° about Z, so both faces and the sign look at the player behind the car.

| Place | X, Y, Z in buggy space |
|---|---|
| Roof, middle | 0, 0.30, 2.18 |
| Rear bumper, with `JudgeDesk_HitchArms` | 0, 2.60, 0.50 |
| Hood, middle | 0, −1.12, 1.06 |
| Front bumper | 0, −2.52, 0.60 |
| Rear wing, edge | 0, 1.98, 1.53 |
| Left and right rear fender | ±1.18, 1.72, 1.36 |

`mount.py check` tests every frame on the roof against the weapons and the driver: nothing touches. The beach blaster and the washer also sit there and move to their next place. `fit_sets.py` tries all 129,405 sets of six weapons with the desk in them, with Kraken, Dance floor, Flamingo blender and Alien abduction included. Every one fits.

## Materials

`M_Slide_Paint` and `M_Slide_Glow` share one 4096 colour map and one 4096 roughness/metal map, both in `source/maps` and packed in the .blend. The maps also hold the parents' own paint. Lettering is the game's own Bowlby One. `M_Surfer` is the surfers' own material.

## Checks and rebuild

`verify.py` and `verify_surfers.py` import each GLB again and compare triangles, materials, weights and every clip with the .blend. All passed, with 0.0000 m difference. Every clip was looked at as a row of pictures. **Unreal is not tested yet**, and there are no collision shapes.

This was built with the bpy module, without a graphics card. `run.py` runs the scripts here and the shared ones in `super-weapons/source` with this folder as their root, and changes nothing there. It works with Blender too. Set `CPU=0` to use the graphics card.

```sh
pip install bpy==5.3.1 pillow scipy       # Python 3.13
python source/paint.py
python source/run.py package.py slip-and-slide        # the .blend and three .glb files
python source/run.py surfer_bob.py                    # surfer-bob
python source/run.py verify.py none slip-and-slide
python source/run.py film.py slip-and-slide           # films into work/film
python source/run.py mount.py check slip-and-slide
python source/run.py fit_sets.py                      # about 5 minutes
python source/run.py shot.py slip-and-slide-all 100 40 work
python source/run.py icon.py slip-and-slide && python source/run.py finish_icon.py slip-and-slide
python source/run.py portrait.py 1800 40 work/full "name|file|mesh[+riders]|clip|frame|azimuth|height"   # single pieces
```

## Known limits

- The surfers keep the faces of the crowd, so they grin where the idea asked for a scream.
- LOD2 of the desk loses the small details of both faces. Do not use it closer than 25 m.
- With the Catcher on the roof, its glove stands in front of the snowman when seen from behind. Nothing touches, and the vampire and his 13 stay in view.
- The Unreal side is open: the spline, the coffins that overtake, and the F1 menu lines. Useful there: how many coffins, their size and speed, the height of the walls, and buttons for the jump, the crash and the sneeze.
