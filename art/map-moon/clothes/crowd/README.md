# The six surfers on the moon

![The six on moon dust](renders/lineup.jpg)

The six from [the coast](../../../surfers/crowd/README.md), dressed for the moon. Same people, same body, same skeleton and the same 11 clips. The game only swaps the mesh and the picture.

**The joke.** Everybody heard that you need a helmet up there, and nobody owns one. So each of them took what was at home.

| Look | On their head | What they ride | Triangles, LOD0 / 1 / 2 / 3 |
|---|---|---|---|
| `surfer-kip` | The goldfish bowl. The goldfish came along and looks over the edge | A solar panel, cable included | 13,684 / 4,242 / 1,336 / 447 |
| `surfer-coco` | The big cooking pot with an antenna. It gets three stations | The oven door, with the chicken still behind it | 13,668 / 3,997 / 1,230 / 416 |
| `surfer-finn` | The dryer hood from the hairdresser's | The flag, stiff as they are up there: FIRST (ISH) | 10,649 / 4,000 / 1,087 / 363 |
| `surfer-luna` | Kitchen foil, all over. It keeps a sandwich fresh | A slice of cheese in its wrapper | 10,616 / 3,999 / 1,100 / 388 |
| `surfer-bo` | The door of the washing machine. Somebody's sock got stuck | The wing of a satellite: NOT SPACE JUNK | 10,232 / 3,999 / 1,081 / 379 |
| `surfer-june` | Her sun hat. She has nothing against space, as long as she stays in the shade | Her beach towel, frozen stiff, with icicles | 10,538 / 3,999 / 1,067 / 354 |

One colour picture and one for roughness and metal, laid out like the other maps' ones, so one paint for everybody. Skin, hair and faces are the same pixels as on the coast.

## Checked

- Meshes, bones, clips and poses in the exported file match the `.blend`, and the original surfer's body moves exactly as before (`check.py`).
- `poke.py` played every frame of all 11 clips. Boards press up to 5 cm into the arm that holds them and up to 2 cm into a leg while running, Finn's flagpole up to 4 cm into his shorts.
- Weak spots: raised hands go through Coco's pot and hair in the wipeouts. The goldfish is hard to see from behind. At the farthest distance Luna's hat is only a grey cone.

## Rebuild

```sh
python source/moon_paint.py         # pictures, needs Pillow and NumPy
blender -b -P source/build.py
blender -b -P source/export.py
blender -b -P source/check.py
blender -b -P source/poke.py -- kip,coco,finn,luna,bo,june
blender -b -P source/portraits.py
```

`gear.py` has the hats, the hair under them and the boards. The rest comes from the coast's and the dam's scripts, which are only read. `Game/Tools/Import-Clothes.ps1` brings them into the game.
