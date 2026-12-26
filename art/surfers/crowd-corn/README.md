# Wipeout Buggy · The crowd dresses up as a farm

![The six side by side](renders/lineup.jpg)

The six surfers from [../crowd](../crowd/README.md), dressed for Crop Circle County. Same people, same body, same skeleton and the same 11 clips. The game only swaps the mesh and the picture.

**The joke.** Everybody knows somebody is watching this field from above, so they came disguised as a farm. Nobody checked what a farm looks like. What they ride has been unscrewed from the farm itself.

| Look | On their head | What they ride | Triangles, LOD0 / 1 / 2 / 3 |
|---|---|---|---|
| `surfer-kip` | A rake. He stepped on it | The farm's own sign: FOR SALE, 1 field, round holes included, ask cow | 12,644 / 3,914 / 1,260 / 390 |
| `surfer-coco` | A nest with the hen still on it | A ladder | 14,693 / 3,974 / 1,382 / 462 |
| `surfer-finn` | A hat of tin foil, so nobody reads his thoughts | The satellite dish. It says THEY KNOW | 9,645 / 4,000 / 1,103 / 357 |
| `surfer-luna` | A whole corn cob, leaves and all | The barn door | 11,500 / 3,999 / 1,308 / 386 |
| `surfer-bo` | A scarecrow's hat, and the crow it should scare | A pew from the village church | 11,450 / 3,998 / 1,144 / 334 |
| `surfer-june` | The milk bucket, in cow spots | The gate, so now the cows are out | 10,539 / 4,000 / 1,141 / 391 |

Skin, hair and faces are the same pictures as on the coast. [All six from behind](renders/backs.jpg).

Every one has a hat shape and a board of their own, so they stay apart in front of yellow corn.

## For the game

- `surfer-corn.blend` holds 24 meshes named `surfer-<look>_LOD0` to `_LOD3`, the same names as on the coast, one skeleton with the same 21 bones, one material for everybody and the 11 clips.
- `Import-Clothes.ps1` makes the Unreal files, called `KipCorn_0` to `JuneCorn_3`. No code is needed.
- See them on the corn map. F1, "Newer enemies" has the switch between the farm's clothes and the coast's.
- Distances, spawning, speed, strength and collision stay as on the coast.

## Checked

- `check.py`: the body moves exactly as in `../animated/surfer.blend`, with the same bones and clips as on the coast, and the GLB matches the file.
- `poke.py` played every frame of all 11 clips. What is new and touches: the wide brim of Bo's hat goes up to 16 cm into the top edge of his pew while he runs and stands. In pictures it looks as if the hat leans on it. In the wipeouts Finn's hands go into his tin foil and Coco's into her nest, where the coast's hands go into hair.
- Not checked here: how they look in the game's light, and frames per second.

The sources are in `source/`: `gear.py` has everything they wear and ride, `farm_paint.py` paints it, `build.py` puts the file together, and `borrow.py` reuses the coast's scripts with small changes.
