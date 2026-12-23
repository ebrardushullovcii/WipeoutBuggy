# Wipeout Buggy · Hall of Mirrors

The mini evolution of the **laser headlights** (level 5 + Bounce). The beam is no longer straight. **It bends,** and jumps from surfer to surfer in a zigzag, even behind you. The design is in [`docs/weapon-evolutions.md`](../../../docs/weapon-evolutions.md). The finished [laser headlights](../../more-weapons/README.md) aren't changed.

**The joke:** the ants have put away the magnifying glass and hold up fairground mirrors, each as big as the ant. One mirror makes them tall and thin, the other short and wide with a crown, and they admire themselves whenever there's nothing to do. The sign says WHO'S TINY NOW? And why does the beam bounce off surfers? Because every surfer has a little mirror in the shorts and can't resist a look.

![Hall of Mirrors on the coast](renders/hall-of-mirrors.jpg)

| Close-up | The driver's view when they don't fire |
|---|---|
| ![A mirror ant](renders/mirror-ant.jpg) | ![The other ant admires itself](renders/mirror-ant-vain.jpg) |

| Level 5 and the evolution, both as they stand on the buggy | A surfer who has to look |
|---|---|
| ![Ants at level 5 and with mirrors](renders/level-5-and-hall-of-mirrors.jpg) | ![Surfer with a hand mirror](renders/admirer.jpg) |

![The beam changes colour at every jump](renders/beam.jpg)

<img src="renders/mirror-ant-back.jpg" alt="What the driver sees while they aim" width="480">

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. All clips run at 24 fps and stay in place, and loops end on a copy of frame 1. The roots stand in a row for inspection, so set the root position when spawning. The icon is `icons/hall-of-mirrors.png`, the weapon's own icon in the purple ring.

## Pieces

| Piece | What | Size | Origin | Triangles, full / LOD1 / LOD2 | Bones |
|---|---|---|---|---:|---:|
| `MirrorAnt_L`, `MirrorAnt_R` | On the headlights, **instead of `Ant_L` and `Ant_R`** | 1.95 m high above the lamp | Middle of the headlight's glass, like before | 7,340 / 2,612 / 894 and 7,292 / 2,566 / 848 | 9 each |
| `RainbowBeam_1` to `_6` | One stretch of the beam: red, orange, yellow, green, blue, violet | 8 m along −Y | Start of the stretch | 888 / 376 / 182 | –, the arrows turn as a whole |
| `BounceFlash` | Where it bounces | 2.4 m at scale 1 | Middle, faces −Y | 956 / 324 / 87 | 3 |

| Clip | Frames | What |
|---|---:|---|
| `MirrorAnt_L_Preen` | 73, loop | Nothing to shoot at. The mirror is turned to the driver, who sees the reflection |
| `MirrorAnt_L_Flip` | 13, once | From `Preen` to `Aim`. Play it backwards for the way back |
| `MirrorAnt_L_Aim` | 49, loop | Mirror to the front, looks for a victim |
| `MirrorAnt_L_Flash` | 13, once | The beam leaves the mirror. Starts and ends on frame 1 of `Aim` |
| `Beam_Run` | 13, loop | The arrows run along the beam |
| `Flash_Pop` | 13, once | |

The right ant has the same clips as `MirrorAnt_R_…`. `surfer-mirror.blend` holds two clips on the finished surfer skeleton, and one extra mesh, `Extra_PocketMirror`, on the bone `hand.R`:

| Clip | Frames | What |
|---|---:|---|
| `Surfer_Admire` | 49, loop | Holds up the hand mirror and fixes the hair. The mirror faces away from you, so the beam can bounce off it |
| `Surfer_Dazzled` | 37, once | The beam came back. Staggers, sees stars. Hide the mirror |

The .blend files hold the lighter meshes as `_LOD1` and `_LOD2`. `package.py` also writes the .glb files. They aren't in Git, because they can be made again in a few seconds.

## In the game

- **When it evolves,** hide `Ant_L` and `Ant_R` and show `MirrorAnt_L` and `MirrorAnt_R` in the same places. On the buggy they stand at 80%.
- **Firing:** `Flip`, then `Aim`. Play `Flash` when the beam starts, and show `MirrorAnt_L_Light` and `MirrorAnt_R_Light` only while it fires. That's the light from the lamp up to the mirror.
- **The beam** starts at `MirrorAnt_L_Beam` or `MirrorAnt_R_Beam`, in the middle of the mirror. In the picture both ants fire. One zigzag with the full number of jumps, or two with half each, looks equally right.
- **Every stretch is one `RainbowBeam`:** stand it at the start, turn −Y to the next surfer, and scale Y to the distance ÷ 8. X and Z are its width, 0.55 in the picture. **Take the next colour at every jump,** and start again with red after violet.
- **A jump may go in any direction,** also behind the car. Don't go back to a surfer it has already hit, and stop when nobody is close enough.
- **The surfer it jumps from** plays `Surfer_Admire` for a moment, with the pocket mirror shown. End the stretch at the mirror, about 2 m up and in front of the face. When the beam leaves, hide the mirror and play `Surfer_Dazzled`, or `Surfer_Scurry` from `more-weapons`, like before.
- **`BounceFlash`** goes on every bend, turned to the camera, a little in front of the mirror. At 0.34 the surfer stays visible. At 0.5 and above it hides the face.
- **The tower breaker and bosses** have no mirror. Bounce the beam off the chest. In the picture the tower breaker plays `Breaker_Pose` from `last-weapons`, because he likes being looked at.
- **F1 menu,** suggestions: evolve now, number of jumps, how far a jump can be, width of the beam, size of the flash, mirrors for the surfers on or off, and a button for each clip.

## Where the ants stand, on every car

Metres, in each car's own space. The left ant stands at +X and the right one at −X. There's only one place on each car. [`places.json`](places.json) has the same list for the game, with the parts of other weapons that block it.

| Car | Position, m | Scale |
|---|---|---:|
| Buggy | ±0.493, −1.709, 0.953 | 0.8 |
| Motorcycle, Scorchfin | ±0.174, −1.045, 1.093 | 0.68 |
| Monster truck, Cannonball | ±1, −2.72, 2.06 | 1.1 |
| Ice cream truck | ±0.63, −2.3, 1.15 | 1 |
| Tow truck | ±0.61, −2.56, 1.36 | 0.85 |

![The puffed-up cat and the mirror ants on all five cars](renders/cars.jpg)

![The same from the front](renders/cars-front.jpg)

- **At full size they take the hood away from the octopus** on the buggy, and 320 sets of six weapons no longer fit. At 80% every set fits. The mirrors are still as big as the ants.
- They are tall. On the monster truck they reach 4.2 m, and on every car they stand in the lower part of the view ahead, left and right of the middle.
- **On the monster truck they block places on the front fenders** for the bigger parts, so put the ants on first and look for the others' places after that. On the ice cream truck only the puffed-up cat has to stay off the front fenders.

## What I made up

The design says bending beam, a rainbow that changes colour at every jump, and ants with hand mirrors as big as themselves. These are my own additions and easy to leave out: the surfers' own hand mirrors, the funny reflections, the crowns on the frames, the sign, and that the ants preen when there's nothing to do.

## Materials

`M_Bounce_Paint`, `M_Bounce_Glow`, `M_Bounce_Hot` and `M_Bounce_Glass` share the two 2048 maps of [Static Cling](../static-cling/README.md#materials). The beam's outer tube is `M_Bounce_Glass`, a see-through glow. In the game, additive looks best.

## Checks

- Every GLB was imported again. Triangles, materials, weights, skeleton and every clip match the .blend, with 0.000 m difference, and every loop closes.
- Both ants were tested in all their clips, on real triangles, against each car, its driver and the parts of the other weapons.
- On the buggy, all 287,212 sets of six weapons with one of the two evolutions were tried. **Every set fits.** On the other cars only the single places were tested, not whole sets.

**Not done, and weak spots:** Unreal isn't tested, and there are no collision shapes. The reflections are painted and don't show what's really in front of the mirror. The beam is a simple tube that is meant to glow in the game. Without bloom it looks a little flat, as in the picture. On the monster truck and the tow truck the clamp cuts a little into the bodywork around the lamp. With 30 surfers around, a zigzag gets busy, so more than about eight jumps at once are hard to follow. No sounds were made.

## Rebuild

The tools and the colour maps are in [`static-cling/source`](../static-cling/README.md#rebuild) and make both evolutions. Run from there.

```sh
python package.py hall-of-mirrors                      # hall-of-mirrors.blend and three .glb files
python surfers.py hall-of-mirrors                      # surfer-mirror
python check.py hall-of-mirrors
python stage.py hall-of-mirrors hall-of-mirrors 100 24 # on the coast
python studio.py hall-of-mirrors mirror-ant beam cars  # on a plain background, all views are listed in the file
python ../../tools/evolution_icon.py ../../../more-weapons/icons/laser-headlights.png ../../hall-of-mirrors/icons/hall-of-mirrors.png
```
