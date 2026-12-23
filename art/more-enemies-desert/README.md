# Wipeout Buggy · Four more enemies, dressed for the desert

![All four on Redwater, beside the original surfer in his desert gear and the buggy](renders/lineup.jpg)

The tower breaker, small surfer, kite surfer and crowd carrier for the second map, a red desert canyon with a sea of dunes. They go with the six desert surfers from [../surfers/crowd-desert](../surfers/crowd-desert/README.md). Same bodies, same skeletons, same clips as on the coast. The game only swaps the mesh and the picture.

| | In the desert | Size W × L × H | Triangles, LOD0 / 1 / 2 / 3 | Coast |
|---|---|---|---|---|
| `tower-breaker` | It is so hot here that he cooks on himself. "HOT STUFF" apron, oven mitts, a fried egg on his pompadour. On his back: "STILL HOT" | 3.1 × 1.5 × 2.9 m | 17,755 / 3,973 / 1,138 / 358 | 23,356 / 3,994 / 1,142 / 360 |
| `small-surfer` | Took an ice lolly as a board. It is melting and somebody already had a bite | 1.0 × 1.2 × 1.2 m | 2,282 / 880 / 277 | 2,300 / 899 / 291 |
| `kite-surfer` | His kite is a vulture with napkin, knife and fork. He stands on a serving platter and still hasn't noticed the lettuce in his hair | 5.5 × 5.5 × 5.2 m | 5,658 / 3,135 / 1,064 | 5,674 / 3,199 / 1,098 |
| `crowd-carrier` | Nine kids in one cactus, pretending to be a cactus. In flower, with a straw hat | 3.3 × 2.5 × 4.1 m | 14,129 / 4,899 / 1,300 | 14,900 / 4,998 / 1,375 |

![A crowd from the driver's seat](renders/driver.jpg)

More: [behind the car](renders/chase.jpg), [the coast's four at the same place](renders/coast.jpg). Close: [tower breaker](renders/tower-breaker.jpg), [small surfers](renders/small-surfer-looks.jpg), [kite surfer](renders/kite-surfer.jpg), [crowd carrier](renders/crowd-carrier.jpg).

**Telling them apart:** white, turquoise and yellow with huge round fists is the breaker, a stripe of colour at knee height is a small surfer, dark wings against the sky are the kite surfer, a tall green shape is the carrier. Orange and red get lost on Redwater's ground, so big areas avoid them.

One unit is one metre, Z is up and **forward is −Y**. Origins are where they are on the coast: on the ground, or at the underside of the board for the kite surfer. In the GLB, up is +Y and forward is +Z.

## Files

- `<name>-desert.blend` has the meshes `<name>_LOD0` and so on, on one skeleton, with all clips. **Mesh, skeleton, bone and clip names are the same as on the coast**, only the file names end in `-desert`.
- GLBs are not in git: `blender -b -P source/export.py -- small-surfer kite-surfer crowd-carrier tower-breaker`. The first three give `<name>-desert.glb`, `-lod1.glb` and `-lod2.glb`. The breaker is one file with four meshes, as on the coast.
- One material each, with a colour and a roughness/metal picture, both packed: 2048 and 1024, 1024 and 512 for the small surfer, 2048 twice for the breaker.
- `small-surfer-desert.blend` also has the materials `small-surfer-b` and `-c`: other skin, hair and lolly flavours on the same mesh. Their pictures are `source/maps/small-surfer-desert-color-b.png` and `-c.png`.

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
- The nine that jump out of the cactus should be **desert** small surfers.
- Leave cutlery, tail bows, hat, flowers, egg and apron out of the collision.
- The kite's knife and fork stand up to 5.3 m above the origin, 0.6 m higher than the coast's kite. The wings are as wide as the coast's.

## Checked

- `check.py`: every bone is where it is on the coast in every frame of every clip, names and limits match, and the GLBs, loaded again, match the .blend files.
- `poke.py` played every frame of all 23 clips and measured gear against body, arms and head. What remains:
  - The breaker's apron goes into his shorts and legs when he folds up in Wipeout_A and Wipeout_B. His mitts and thumbs press into his hair while he cheers, like his fists do on the coast.
  - One foot of the kite surfer passes through the edge of the platter for a frame or two in Hit and in Crash. In Crash the cords also go through the vulture's napkin and cutlery.
  - The lolly's drips go 13 cm into the ground when the small surfer slaps it down. One of the breaker's mitts goes 14 cm into the ground in Wipeout_B, because a mitt is bigger than a fist.
- Unreal is not tested yet.

## Rebuild

```sh
python source/desert_paint.py                     # flat art and the breaker's picture, needs Pillow and NumPy
blender -b -P source/make.py -- small             # or kite, carrier. Shapes, baked picture, LODs, .blend. 3 to 6 minutes on 4 cores
blender -b -P source/breaker.py                   # tower-breaker-desert.blend, a few seconds
blender -b -P source/export.py -- small-surfer kite-surfer crowd-carrier tower-breaker
blender -b -P source/check.py -- small-surfer     # one name at a time
blender -b -P source/poke.py -- small             # small, kite, carrier or breaker
blender -b -P source/shots.py -- lineup 100 32    # or driver, chase, coast, close breaker
```

`small.py`, `vulture.py`, `cactus.py` and `breaker.py` have the gear. Everything else comes from the coast's own scripts and files: `coast.py` loads them with a few lines swapped and never changes them. The scripts also run with the `bpy` module of Blender 5.3.
