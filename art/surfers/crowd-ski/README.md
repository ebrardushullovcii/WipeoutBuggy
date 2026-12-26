# The crowd raided the ski hotel

**Models by an agent, 26 December 2026.** The six surfers from [../crowd](../crowd/README.md), dressed for the ski valley. Same people, body, skeleton and clips as on the coast. The game only swaps the mesh and the picture.

![All six](renders/six.jpg)

[From behind](renders/back.jpg)

| Look | On their head | What they ride | Triangles, LOD0 / 1 / 2 / 3 |
|---|---|---|---|
| `surfer-kip` | Ski goggles. He came to ski, in swimming trunks | A slab of cheese | 13,080 / 3,960 / 1,270 / 380 |
| `surfer-coco` | All of the hotel's towels | A sledge, upside down | 11,526 / 3,996 / 1,200 / 368 |
| `surfer-finn` | A hot-water bottle, tied on with a cord | The doormat: SKIS OFF PLEASE | 10,249 / 3,978 / 1,121 / 389 |
| `surfer-luna` | A fondue pot, with lunch still in it | The table for two, already laid | 11,810 / 3,997 / 1,140 / 382 |
| `surfer-bo` | He stood still for a moment and froze. Only his arms and legs are free | A block of ice with a fish in it | 9,486 / 3,999 / 1,222 / 428 |
| `surfer-june` | The cuckoo clock, bird included | Its door | 11,638 / 3,997 / 1,153 / 381 |

- One material for everybody and one 4096 picture, laid out like the dam's. The original surfer's own picture sits in the top left quarter, copied pixel for pixel.
- In the game they're called `KipSki`, `CocoSki` and so on. `Game/Tools/clothes.py` has the line.

## Not checked yet

- Every frame of every clip. Running, standing and one wipeout were looked at.
- How they look in the game, from the driver's seat on white snow.

## Rebuild

```sh
cd source
python ski_paint.py     # the pictures, needs Pillow and NumPy
python build.py         # surfer-ski.blend, with Blender's Python
python view.py ../surfer-ski.blend picture.jpg Run 6
```

`gear.py` has the hats and boards. The bodies come from `../crowd/source`, some helpers from `../crowd-dam/source`. Both are only read.
