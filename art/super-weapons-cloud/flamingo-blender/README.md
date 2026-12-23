# Wipeout Buggy · Flamingo blender

A super weapon. Parents: **inflatable flamingo + saw wheels**. In the table: always around the car, reach 14 m, 190 damage every 0.35 s, "Spinning flamingos shred everyone around you".

**The joke:** the flamingos auditioned for Swan Lake and were too pink. Now they dance it around your car anyway, with a home-made "100% SWAN" sash over the feathers and swan wings strapped to the goggles. Each tutu is made of six saw fish who are very, very dizzy. On the car stands a kitchen blender that thinks it is a music box. Surfers who get caught leave twirling, in a tutu of their own.

She turns like a real ballerina: her head stays on the audience and whips round at the last moment.

| In action | From the building view |
|---|---|
| ![In action](renders/flamingo-blender.jpg) | ![From above](renders/flamingo-blender-from-above.jpg) |

| The ballerina | Her face | The tutu |
|---|---|---|
| ![Front](renders/ballerina-front.jpg) | ![Face](renders/ballerina-face.jpg) | ![Tutu](renders/tutu.jpg) |
| **From the side** | **The blender for the car** | **A caught surfer** |
| ![Side](renders/ballerina-side.jpg) | ![Blender](renders/blender-on-the-car.jpg) | ![Surfer](renders/caught-surfer.jpg) |

Next to the finished Sharknado, same light and camera:

![Flamingo and Sharknado](renders/next-to-sharknado.jpg)

One unit is one metre, Z is up and everything faces −Y, like the buggy. In the GLB, up is +Y and forward is +Z. Every piece has its own root empty. The roots stand in a row for inspection, so set the root position when spawning. The icon is `icons/flamingo-blender.png`, 512 × 512, transparent, with the super weapon seal.

## Pieces

All clips run at 30 fps, stay in place and loop on a copy of frame 1, unless they say once.

| Piece | What | Size, m | Origin | Triangles, full / LOD1 / LOD2 | Bones |
|---|---|---|---|---:|---:|
| `SawBallerina` | One dancer. The saws reach 2.9 m from her middle | 5.1 × 5.7 × 5.7 | On the ground under her toe | 17,132 / 5,054 / 1,667 | 27 |
| `MusicBlender` | Car part. `MusicBlender_HitchArms` (496 / 248 / 124 triangles) only for its place on the rear bumper | 0.65 × 0.70 × 1.24 | Middle of its foot | 11,096 / 3,628 / 1,741 | 13 |
| `Extra_Tutu` | Tutu for a caught surfer, in `surfer-ballet.blend` | | On the surfer's own skeleton | 1,652 / 140 / – | |

| Clip | Frames | |
|---|---:|---|
| `Ballerina_Pirouette` | 25 | One turn on the toe. The normal clip |
| `Ballerina_Leap` | 33 | A turning jump, now and then |
| `Ballerina_Curtsy` | 49 | Bends down flat, 3 m tall, and keeps cutting. For dancers in front of the player's view |
| `Ballerina_Appear` | 31, once | Blows herself up from the toe |
| `Ballerina_Vanish` | 31, once | The valve pops, she whizzes off like a balloon and the tutu spins on without her |
| `MusicBlender_Idle` | 49 | The little dancer turns slowly, as in a music box |
| `MusicBlender_Blend` | 25 | Full speed |
| `Surfer_Pirouette` | 25 | In `surfer-ballet.blend`, on the surfer's own skeleton |

**Lighter versions.** The .blend holds them as `<piece>_LOD1` and `_LOD2`, on the same skeleton. `package.py` also writes them as `flamingo-blender-lod1.glb` and `-lod2.glb`.

## In the game

- **Eleven dancers in two rings around the car**, turning in opposite directions: four at 5.9 m and seven at 11.1 m. With saws of 2.9 m they cover everything from 3 to 14 m. If `Reach` changes, scale both distances with it.
- Turn each root so its −Y looks at the camera. The clips do the spinning, and that way the faces stay on the player. Start each dancer at another point of the loop.
- **Keep the view free.** Dancers between the camera and the car play `Ballerina_Curtsy`, and any nearer than about 5 m to the camera are hidden.
- Every full turn of `Ballerina_Pirouette` takes 0.8 s. Damage comes every 0.35 s, so it does not have to match the clip.
- **How many triangles:** two full, the rest LOD1 up to 20 m and LOD2 beyond. That is about 45,000 for all eleven, the same as the other super weapons. This is a suggestion, not measured in Unreal.
- Bones `streaks` holds the white wind lines of the saws. Scale it to 0 to hide them.
- The car part plays `MusicBlender_Blend` while the dancers cut, else `MusicBlender_Idle`. It is LOD1 while driving.

**Surfers.** A caught surfer plays `Surfer_Pirouette` with `Extra_Tutu` as a second mesh that follows the pose, root on the ground, and spins off out of reach. The skeleton is the same as in `surfers/animated` and `surfers/crowd`, so all six looks can use it. Hide the board. The tower breaker, car hunter, kite surfer, small surfers and crowd carrier have other skeletons.

## Fit on the car

![With the other weapons](renders/flamingo-blender-on-the-buggy.jpg)

It takes the places of the inflatable flamingo it replaces, plus the left rear fender for when Pinball needs the roof. Use the first one that is free. All are turned 180° about Z, so the dancer and the sign face the player behind the car.

| Place | X, Y, Z in buggy space |
|---|---|
| Roof, middle | 0, 0.28, 2.18 |
| Hood, middle | 0, −1.02, 1.045 |
| Rear wing, middle | 0, 1.62, 1.505 |
| Rear bumper, with `MusicBlender_HitchArms` | 0, 2.38, 0.50 |
| Left rear fender | 1.04, 1.06, 1.31 |

`mount.py check` tests every frame against the parts of the first ten weapons and the driver: nothing touches. `fit_sets.py` runs the place solver of `more-weapons` with it: all 354,350 sets of six weapons fit. The parts of Kraken and Dance floor are not in that list yet.

## Materials

`M_Flamingo_Paint`, `M_Flamingo_Glow` and `M_Flamingo_Glass` share one 4096 colour map and one 4096 roughness/metal map, both in `source/maps` and packed in the .blend. The maps also hold the parents' own paint. Lettering is the game's own Bowlby One. `M_Surfer` is the surfers' own material.

## Checks and rebuild

`verify.py` and `verify_surfers.py` import each GLB again and compare triangles, materials, weights and every clip with the .blend. All passed, with 0.0000 m difference. `ground.py`: she stands on the ground in all dances, and dips at most 5 cm while she appears or leaves. `film.py` films every clip, and every film was looked at as a row of pictures. **Unreal is not tested yet**, and there are no collision shapes.

This was built with the bpy module, without a graphics card. `run.py` runs the scripts here and the shared ones in `super-weapons/source` with this folder as their root, and changes nothing there. It works with Blender too. Set `CPU=0` to use the graphics card.

```sh
pip install bpy==5.3.1 pillow scipy       # Python 3.13
python source/paint.py
python source/run.py package.py flamingo-blender      # the .blend and three .glb files
python source/run.py surfer_ballet.py                 # surfer-ballet
python source/run.py verify.py none flamingo-blender
python source/run.py film.py flamingo-blender         # films into work/film
python source/run.py mount.py check flamingo-blender
python source/run.py fit_sets.py
python source/run.py icon.py flamingo-blender && python source/run.py finish_icon.py flamingo-blender
python source/run.py portrait.py 1800 48 work/full "name|file|mesh|clip|frame|azimuth|height"   # single pieces
```

## Known limits

- LOD2 loses the saw teeth, so do not use it closer than 20 m. In LOD1 one of the six saws has already lost most of them, which does not show while she spins.
- The Unreal side is open: the rings, the curtsy for dancers in the way and the F1 menu lines.
