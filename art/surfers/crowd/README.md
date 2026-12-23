# Wipeout Buggy · A mixed crowd

![June, Finn, Coco, the original surfer, Bo and Luna](renders/lineup.png)

Six looks for the basic surfer, all on the original surfer's body, skeleton and 11 clips. The game only swaps the mesh. Speed, strength, timing and clip frames are the ones in [../animated/README.md](../animated/README.md).

| Look | Spot them by | Triangles, LOD0 / 1 / 2 / 3 |
|---|---|---|
| `surfer-kip` | The original surfer: blond, orange board, teal shorts. Only his mouth sits lower now | 11,860 / 3,998 / 1,198 / 364 |
| `surfer-coco` | Big round curls, coral swimsuit, coral and cream longboard | 12,140 / 3,997 / 1,062 / 344 |
| `surfer-finn` | Ginger top knot and beard, green shorts, green board with a fish tail, yesterday's tank top still visible as a tan line | 9,844 / 4,000 / 1,059 / 359 |
| `surfer-luna` | Pink bob, navy wetsuit, slim navy and pink board | 10,672 / 4,000 / 1,042 / 360 |
| `surfer-bo` | Striped blue and white hat, white and blue shirt, light blue board with a blunt nose | 9,510 / 4,000 / 1,036 / 342 |
| `surfer-june` | Silver hair whipped up like soft ice cream, yellow polka-dot swimsuit, checkerboard | 9,998 / 4,000 / 1,049 / 341 |

The bodies are the same size. Hair and hats make some up to 14 cm taller than the original surfer. No violet anywhere.

![A hundred of them from the driver's seat](renders/driver.png)

## For the game

- `surfer-crowd.glb` holds 24 meshes named `surfer-<look>_LOD0` to `_LOD3`, one skeleton with the same 21 bones, **one material for everybody** and the 11 clips. GLBs are not in git: `blender -b -P source/export.py` writes it.
- One shared 4096 colour picture and one 2048 roughness/metal picture replace six 2048 sets. The original surfer's own picture sits in the top left quarter, copied pixel for pixel with his corrected mouth. One 2048 × 1024 space is still free for a seventh look.
- **Dealing looks:** when a surfer spawns, skip the looks of the 4 nearest surfers and take the rarest one left. It only happens once per surfer. Pure random, or a shuffled bag of six, still gives visible twins.
- **Three more faces**, frozen, screaming and dizzy, are in [../faces](../faces/README.md): one small extra picture for all looks and maps.
- **Distances** used in the pictures: LOD0 to 12 m, LOD1 to 30 m, LOD2 to 60 m, LOD3 beyond. Tune them in Unreal.
- Start each surfer at a random point of the Run loop.
- Use the original surfer's collision for everyone. Leave hair and hats out of it.

## Checked

- The original surfer has identical vertices at all four distances and moves exactly as in `../animated/surfer.blend`. In that file only the face picture changed: meshes, weights, bones, clips and materials are identical to before.
- The GLB was loaded again: meshes, triangles, bones and clips match, and poses are the same.
- `poke.py` played every frame of all 11 clips. Hats and boards go through nothing. Raised arms press into hair in Slide, GetUp, Ride and the wipeouts, as they do on the original surfer, and slightly in Run (up to 2 cm). Coco's curls sink up to 6 cm into the sand when she lies down.
- Unreal is not tested yet.

## The original surfer's mouth

![Before and after](renders/face-before-after.png)

His upper teeth were painted right up against his nose, which looked like a light band. The same grin now sits lower, with a lip line and clear skin under the nose, like on his icon. Freckles, blush and everything else are the original. This is in `../animated/surfer.blend` and in the crowd.

The first model `../surfer.blend` and its pictures in `../source/maps` have it too, so no rebuild brings the old mouth back.

To use the corrected face in another file, put `source/maps/surfer-face.png` in place of `face0.png`, or `source/maps/surfer-base.png` in place of `surfer-base`. Both fit the old UVs exactly.

The five new looks have clear skin under the nose. The tower breaker's teeth start right under his dark mustache, not at his nose, so he is unchanged.

## Rebuild

```sh
python source/paint.py              # pictures, needs Pillow and NumPy. mouth.py makes the corrected face, only on a Mac because of its fonts
blender -b -P source/build.py       # surfer-crowd.blend, about 2 seconds
blender -b -P source/export.py
blender -b -P source/check.py
blender -b -P source/poke.py -- kip,coco,finn,luna,bo,june
blender -b -P source/shots.py -- driver 100 40      # or lineup, chase, top
```

`people.py` has the hair, swimwear and boards, `atlas.py` the picture layout, `film.sh` makes the film on the Mac. The scripts read `../animated`, `../source`, `../../bosses/source`, the coast map and the buggy, and never change them.

More: [behind the car](renders/chase.png), [building view](renders/top.png).
