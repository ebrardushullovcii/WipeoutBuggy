# Wipeout Buggy · The crowd goes sandboarding

![The coast crowd above, the same six on Redwater below](renders/lineup.png)

The six surfers from [../crowd](../crowd/README.md), dressed for the second map, a red desert canyon with a sea of dunes. Same people, same body, same skeleton and the same 11 clips. The game only swaps the mesh and the picture.

| Look | In the desert | Triangles, LOD0 / 1 / 2 / 3 |
|---|---|---|
| `surfer-kip` | The original surfer heard "sea of dunes" and brought a diving mask and a snorkel | 13,432 / 4,272 / 1,390 / 428 |
| `surfer-coco` | A sun hat on her curls that is much too small, goggles, a dotted bandana | 13,598 / 3,995 / 1,284 / 392 |
| `surfer-finn` | Was sunburned yesterday, so today he used the whole bottle of sunscreen. The cactus on his board has his haircut | 10,736 / 3,999 / 1,163 / 371 |
| `surfer-luna` | Heard "boarding" and packed for snow: bobble hat, scarf, snowflake board | 12,532 / 3,997 / 1,322 / 456 |
| `surfer-bo` | His striped hat now has a neck flap, and there are little cacti on his shorts | 9,806 / 4,000 / 1,104 / 364 |
| `surfer-june` | A cocktail umbrella keeps her hair from melting. Her sandboard is an ironing board, with a mark from the day she forgot the iron | 10,934 / 4,000 / 1,265 / 389 |

All six together have 9% more triangles than the coast crowd. Skin, hair and faces are the same pictures as on the coast. Clothes and boards use white, turquoise, green, blue, yellow and black, because orange and red get lost on Redwater's ground.

![A hundred of them from the driver's seat](renders/driver.png)

More: [behind the car](renders/chase.png), [the desert lineup alone](renders/desert.png).

## For the game

- `surfer-desert.glb` holds 24 meshes named `surfer-<look>_LOD0` to `_LOD3`, the same names as on the coast, one skeleton with the same 21 bones, **one material for everybody** and the 11 clips. GLBs are not in git: `blender -b -P source/export.py` writes it.
- One 4096 colour picture and one 2048 roughness/metal picture. The original surfer's own picture sits in the top left quarter, copied pixel for pixel. His mask and board use the space that is free on the coast.
- Distances, spawning, speed, strength and collision stay as described for the coast crowd. Leave hats, snorkel and umbrella out of the collision.
- The sandboards are as long as the surfboards, so every grip and every clip still fits. While riding, everyone stands on the bindings.

## Checked

- The original surfer's body moves exactly as in `../animated/surfer.blend`. Bones and clips are the same as on the coast.
- The GLB was loaded again: meshes, triangles, bones and clips match, and poses are the same.
- `poke.py` played every frame of all 11 clips. Compared with the coast, nothing new goes through anything, except that feet press up to 2 cm into the bindings while riding.
- Unreal is not tested yet.

## Rebuild

```sh
python source/desert_paint.py       # pictures, needs Pillow and NumPy
blender -b -P source/build.py       # surfer-desert.blend, about a second
blender -b -P source/export.py
blender -b -P source/check.py
blender -b -P source/poke.py -- kip,coco,finn,luna,bo,june
blender -b -P source/shots.py -- lineup 100 40      # or driver, chase
python source/compare.py            # the coast lineup above the desert one
```

`gear.py` has the hats, goggles, scarves and boards, `layout.py` the two extra areas in the picture. Everything else comes from `../crowd/source`, which is only read. `borrow.py` runs the coast crowd's export and checks on these files.
