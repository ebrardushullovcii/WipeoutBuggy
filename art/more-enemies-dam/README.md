# Wipeout Buggy · Four more enemies, dressed for the dam

![All four on the dry lake bed, beside the original surfer in his dam gear and the buggy](renders/lineup.jpg)

The tower breaker, small surfer, kite surfer and crowd carrier for the third map, the dam with the emptied lake. They go with the six dam surfers from [../surfers/crowd-dam](../surfers/crowd-dam/README.md): the crowd has looted the drowned town. Same bodies, same skeletons, same clips as on the coast. The game only swaps the mesh and the picture.

| | At the dam | Size W × L × H | Triangles, LOD0 / 1 / 2 / 3 | Coast |
|---|---|---|---|---|
| `tower-breaker` | Was asleep until somebody pulled the plug. Striped pyjamas, bunny slippers, a nightcap and two pillows for fists: NIGHT NIGHT. The sign on his chest says DO NOT DISTURB, his back says TOO LATE | 2.9 × 1.5 × 3.1 m | 18,182 / 3,970 / 1,136 / 360 | 23,356 / 3,994 / 1,142 / 360 |
| `small-surfer` | Raided the laundry. Surfs an ironing board with the hot iron still on it, and wears underpants on the head. The wind sock is a sock | 1.0 × 1.2 × 2.0 m | 2,292 / 878 / 278 | 2,300 / 899 / 291 |
| `kite-surfer` | The kite is a giant clothes moth, and it is eating the underpants that hold the surfer up. A grub helps. The board is a SOCKS drawer | 5.5 × 5.6 × 5.5 m | 5,672 / 3,134 / 1,064 | 5,674 / 3,199 / 1,098 |
| `crowd-carrier` | Nine kids in one hi-vis coat, pretending to be the DAM INSPECTOR. Hard hat, radio, a clipboard and a badge: VERY REAL ADULT | 3.3 × 2.5 × 4.2 m | 12,665 / 4,899 / 1,298 | 14,900 / 4,998 / 1,375 |

![A crowd from the driver's seat](renders/driver.jpg)

More: [behind the car](renders/chase.jpg), [from about 55 m, zoomed in](renders/far-zoom.jpg), [the same without zoom](renders/far.jpg), [the desert's four at the same place](renders/desert.jpg). Close: [tower breaker](renders/tower-breaker.jpg), [small surfers](renders/small-surfer-looks.jpg), [kite surfer](renders/kite-surfer.jpg), [crowd carrier](renders/crowd-carrier.jpg). There is a picture of every part in `renders`.

**Telling them apart:** pale blue and white with two big white pillows is the breaker, a pink and white sock on a mast, 2 m up, is a small surfer, plum wings with yellow eyes in the sky are the kite surfer, and a tall neon yellow shape is the carrier. They read from the front, the side and the back, because enemies come from everywhere now. The carrier's coat is yellow and not orange, because on this map only the big orange things are orange.

One unit is one metre, Z is up and **forward is −Y**. Origins are where they are on the coast: on the ground, or at the underside of the board for the kite surfer. In the GLB, up is +Y and forward is +Z.

## Files

- `<name>-dam.blend` has the meshes `<name>_LOD0` and so on, on one skeleton, with all clips. **Mesh, skeleton, bone and clip names are the same as on the coast**, only the file names end in `-dam`.
- GLBs are not in git: `blender -b -P source/export.py -- small-surfer kite-surfer crowd-carrier tower-breaker`. The first three give `<name>-dam.glb`, `-lod1.glb` and `-lod2.glb`. The breaker is one file with four meshes, as on the coast.
- One material each, with a colour and a roughness/metal picture, both packed: 2048 and 1024, 1024 and 512 for the small surfer, 2048 twice for the breaker.
- `small-surfer-dam.blend` also has the materials `small-surfer-dam-b` and `-c`: other skin, hair and ironing board covers on the same mesh. Their pictures are `source/maps/small-surfer-dam-color-b.png` and `-c.png`.

## Clips, 30 fps

Appended from the coast files, not made again. Frame numbers count from 1. Loops repeat their first frame at the end.

| Enemy | Clips and frames | Moments to know |
|---|---|---|
| Tower breaker, 20 bones | Run 20, Idle 66, Attack 54, Hit 10, Slide 24, GetUp 18, Cheer 36, Wipeout_A 36, Wipeout_B 39 | Hits on frame 25 of Attack |
| Small surfer, 9 bones | Run 10, Attack 28, Hit 12, Tumble 14, Wipeout 48 | Hits on frame 13 of Attack |
| Kite surfer, 22 bones | Fly 36, Attack 36, Hit 14, Fall 16, Crash 62 | Hits on frame 17 of Attack |
| Crowd carrier, 23 bones | Shuffle 16, Attack 42, Hit 14, Burst 62 | Hits on frame 21 of Attack. Spawn the 9 small surfers on frame 15 of Burst |

## For the game

- Heights, distances, speeds and strength stay as on the coast. See [../more-enemies](../more-enemies/README.md) and [../surfers/animated](../surfers/animated/README.md).
- The nine that jump out of the coat should be **dam** small surfers.
- Leave pillows, slippers' ears, nightcap, sign, iron, mast and sock, underpants, antennae, scarf, hard hat, radio and clipboard out of the collision.
- The moth's antennae stand up to 5.5 m above the origin, 0.2 m higher than the desert's kite. The wings are as wide as the coast's.
- For the F1 menu: a line that switches these four between coast, desert and dam while playing, and one for the small surfer's three looks.
- Nothing here needs a sound or a number of its own.

## Checked

- `check.py`: every bone is where it is on the coast in every frame of every clip, names and limits match, and the GLBs, loaded again, match the .blend files.
- `poke.py` played every frame of all 23 clips and measured gear against body, arms and head. What remains:
  - The breaker's hands go into his hair and head while he cheers and in both wipeouts. That is in the clips: his bare fists go 14 cm deep on the coast, the pillows 11 cm here. The nightcap gets the same, up to 14 cm from the pillows, and in both wipeouts a forearm goes through it for a few frames, like it goes through his hair on the coast. In Attack a pillow touches the cap for 4 frames, up to 8 cm.
  - When he runs his knees push the slippers up to 11 cm into the shorts, on the coast it is 8 cm.
  - He stays on the ground now, except in the wipeouts: a pillow goes 12 cm into it in Wipeout_B, the nightcap 8 cm for one frame of Wipeout_A.
  - The small surfer's board hits the head and the underpants for a few frames of Attack, up to 12 cm, and dips 5 cm into the ground. The sock goes up to 10 cm into the legs for a few frames of Wipeout.
  - In Tumble the mast reaches 43 cm below the origin. That is fine as long as Tumble starts around 2 m up, as planned.
  - One foot of the kite surfer passes through the edge of the drawer for a frame or two in Hit. In Crash the cords go through the moth.
  - The carrier's radio sinks into the coat for a moment in Attack and in Burst, up to 14 cm.
- From 50 to 60 m the small surfer is still the smallest, but the sock is as high as the others' heads and keeps its shape in LOD2. The body is rough there, because the sock uses a fifth of the triangles.
- From the front the ironing board hides part of the underpants, so they can look like a cap.
- Unreal is not tested yet.

## Rebuild

```sh
python source/dam_paint.py                        # flat art and the breaker's picture, needs Pillow and NumPy
blender -b -P source/make.py -- small             # or kite, carrier. Shapes, baked picture, LODs, .blend. 2 to 6 minutes on 4 cores
blender -b -P source/breaker.py                   # tower-breaker-dam.blend, a few seconds
blender -b -P source/export.py -- small-surfer kite-surfer crowd-carrier tower-breaker
blender -b -P source/check.py -- small-surfer     # one name at a time
blender -b -P source/poke.py -- small             # small, kite, carrier or breaker
blender -b -P source/shots.py -- lineup 100 24    # or driver, chase, far, far-zoom, desert, close breaker
```

`small.py`, `moth.py`, `inspector.py` and `pyjamas.py` have the gear. Everything else comes from the desert's and the coast's own scripts and files: `borrow.py` loads them with a few lines swapped and never changes them. The scripts also run with the `bpy` module of Blender 5.3.
