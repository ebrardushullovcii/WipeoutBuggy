# Wipeout Buggy · The crowd missed its flight nine years ago

![The six at the airport](renders/lineup.jpg)

The six surfers from [../crowd](../crowd/README.md), dressed for the airport. Same people, same body, same skeleton and the same 11 clips. The game only swaps the mesh and the picture.

**The joke.** Everybody has been waiting here for nine years. They wear what they had with them and ride what the airport had left. The looks come from [docs/next-maps/airport.md](../../../docs/next-maps/airport.md).

| Look | On them | What they ride | Triangles, LOD0 / 1 / 2 / 3 |
|---|---|---|---|
| `surfer-kip` | A travel pillow with stars, worn on the head | His suitcase | 12,864 / 4,230 / 1,276 / 422 |
| `surfer-coco` | A security tray with an alarm clock, a bottle and a duck. It says NO DUCKS | The belt of the X-ray machine, with what it found | 13,895 / 3,996 / 1,262 / 374 |
| `surfer-finn` | Eleven jackets and three hats, to save on luggage | An ironing board | 12,533 / 3,999 / 1,300 / 439 |
| `surfer-luna` | Wrapped in luggage film. FRAGILE | A baggage trolley. NO RIDING | 12,860 / 3,995 / 1,334 / 484 |
| `surfer-bo` | A captain's uniform. He isn't a pilot, his tie says PILOT | A piece of wing. NO STEP | 11,194 / 3,998 / 1,140 / 330 |
| `surfer-june` | Headphones, a sleep mask and pyjamas | Seats 12A, 12B and 12C | 12,450 / 3,997 / 1,305 / 461 |

All six together have 14% more triangles than the coast crowd up close, and hardly more at the far distances.

## For the game

- `surfer-airport.glb` holds 24 meshes named `surfer-<look>_LOD0` to `_LOD3`, the same names as on the other maps, one skeleton with the same 21 bones, **one material for everybody** and the 11 clips. GLBs of crowds are not in Git: `source/export.py` writes it.
- In the game they are `KipAirport`, `CocoAirport` and so on. `Import-Clothes.ps1` brings them in, and `Game/Tools/clothes.py` knows the file.
- One 4096 colour picture and one 2048 roughness/metal picture. The original surfer's own picture sits in the top left quarter.
- Leave everything on their heads out of the collision.

## Checked

- `check.py` loads the GLB again: skeleton, bones and clips are the same as on the coast.
- `poke.py` played every frame of all 11 clips. No board ever touches a face. Kip's pillow touches his board while he cheers and runs, up to 13 cm for a few frames. In single frames of a wipeout, Coco's and Finn's arms go through what they wear on their heads.
- How they look in the game's light, from the car and in a crowd, only the game can show.

## Rebuild

```sh
python source/airport_paint.py      # pictures, needs Pillow and NumPy
blender -b -P source/build.py       # surfer-airport.blend
blender -b -P source/export.py
blender -b -P source/check.py
blender -b -P source/poke.py -- kip,coco,finn,luna,bo,june
blender -b -P source/view.py -- Run 5 board 0 700
```

`gear.py` has the hats and the boards. Everything else comes from `../crowd/source`, which is only read.
