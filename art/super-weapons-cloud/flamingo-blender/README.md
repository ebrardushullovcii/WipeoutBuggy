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

## The smoothie

![The jug goes over, and the Board Giant is a milkshake](renders/smoothie-coast.jpg)

Everyone you blend ends up in the boss's face. It is fruit, flip-flops and sunscreen, nothing worse. All of it is in **`smoothie.blend`**, made for `docs/merge-effects.md`. The jug, the splash and the puddle were asked for. The flying gulp and the hat are extras.

| Piece | What | Size, m | Origin | Triangles, full / LOD1 / LOD2 | Bones |
|---|---|---|---|---:|---:|
| `SmoothieJug` | The measuring jug around the blender's glass, with 12 marks, a mark for each glass | 0.59 × 0.52 × 0.39 | Middle of the foot of `MusicBlender`: draw it with the blender's own transform | 4,888 / 1,930 / 853 | 9 |
| `SmoothieSplash` | The splash in his face, with toppings | 4 wide at scale 1 | Where it hits. It bursts towards −Y | 4,406 / 1,761 / 611 | 28 |
| `SmoothieBlob` | The gulp in the air | 1.8 × 3.6 × 2.0 | Its middle. It flies towards −Y | 1,926 / 770 / 267 | 9 |
| `SmoothiePuddle` | On the road, flat | Radius exactly 1, 0.16 high | Middle, on the ground | 880 / 351 / 175 | none |
| `SmoothieHat` | Smoothie, whipped cream, cherry, straw, umbrella and lemon: he becomes the milkshake | Opening of 1 m radius at scale 1 | Middle of the opening | 3,702 / 1,465 / 500 | 16 |

| Clip | Frames | |
|---|---:|---|
| `SmoothieJug_Fill` | 31 | Not to play, but to jump to: frame 1 is empty, frame 31 is brim-full with froth and a FULL! sign. It rises evenly |
| `SmoothieJug_Pour` | 25, once | Starts full. The smoothie leaves at frame 6 |
| `SmoothieBlob_Fly` | 13 | Wobbles, loops |
| `SmoothieSplash_Burst` | 30, once | Hits on the first frame. At the end nothing is bigger than 3 cm |
| `SmoothieHat_On` | 25, once | Starts right with the splash |
| `SmoothieHat_Idle` | 49 | Loops |
| `SmoothieHat_Off` | 31, once | At the end nothing is bigger than 3 cm |

![Jug, gulp and splash](renders/smoothie-pieces.jpg)

**In the game**

- Glasses in the jug go from 0 to 12: show frame 1 + 30 × glasses / 12 of `SmoothieJug_Fill`.
- One pour: `SmoothieJug_Pour`, at frame 6 the `SmoothieBlob` leaves the blender's lid, −Y along its path. Where it lands, `SmoothieSplash` faces the car, scaled 0.6 to 1.6 by the size of the pour.
- For the hat, play `On`, `Idle` as long as he should wear it, then `Off`. It hangs on his head bone. The places below are in the boss's own space in his rest pose, so convert them to the head bone once.
- The jug takes no more room than the blender already sweeps, and `mount.py check smoothie` finds nothing that it touches on the roof.
- At most three bones per vertex, no shape keys. Every piece has its own root empty with its name.

| Boss | Place of the hat, X, Y, Z | Scale | Nods forward |
|---|---|---:|---:|
| Surf van, on the roof | 0, −1.0, 7.15 | 2.3 | 0° |
| Board giant | 0, −0.35, 13.1 | 2.35 | −4° |
| Shark rider, on the shark | 0, −3.9, 4.75 | 1.9 | 8° |
| Kite captain, over the wig | 0, −0.05, 5.2 | 0.95 | 0° |
| Surfer king, over the crown | 0, 0.05, 16.5 | 2.0 | 0° |

![The hat on all five bosses](renders/smoothie-bosses.jpg)

**For the F1 menu:** glasses in the jug (0 to 12), pour now, size of the splash, and how long the hat stays on.

**Weak spots:** the hat was tried on the bosses in their rest pose only. On the kite captain it touches the lines of his kite, and on the shark rider it hides part of the rider from the front. From the driving camera the jug is small, so the FULL! sign says more than the marks.

`M_Smoothie_Paint` and `M_Smoothie_Glass` have their own 2048 colour map and roughness/metal map, `source/maps/Smoothie_*.png`.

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

python source/smoothie_paint.py && python source/run.py package.py smoothie     # smoothie.blend and its .glb files
python source/run.py verify.py none smoothie          # calls the clips that play once a "seam", which is fine
python source/run.py mount.py check smoothie
python source/run.py shot.py smoothie 100 24          # the coast, into work/
python source/smoothie_pictures.py splash,surf-van,jug-14 760 20       # single pieces, bosses with the hat, and the jug at a frame of Fill
```

## Known limits

- LOD2 loses the saw teeth, so do not use it closer than 20 m. In LOD1 one of the six saws has already lost most of them, which does not show while she spins.
- The Unreal side is open: the rings, the curtsy for dancers in the way and the F1 menu lines.
