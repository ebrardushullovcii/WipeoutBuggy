# The other five on the moon

![Breaker, carrier, small surfer, kite and goose, from the front and from behind](renders/lineup.jpg)

They go with the [six surfers](../crowd/README.md): everybody heard that there is no air up there, and everybody solved it at home. Same bodies, skeletons and clips as on the coast. The game only swaps the mesh and the picture.

| | On the moon | Triangles, LOD0 / 1 / 2 / 3 |
|---|---|---:|
| `tower-breaker` | Believes that the moon is cheese and came prepared: a grater on his head, a lump in each fist. YUM in front, SAY CHEESE behind | 16,183 / 3,969 / 1,044 / 354 |
| `small-surfer` | Blew a bubble round his head, so now he can breathe gum. Surfs on the pack. Three looks | 2,079 / 880 / 279 |
| `kite-surfer` | Hangs on a satellite that somebody unplugged. The board is its dish: WHICH WAY IS DOWN? | 5,122 / 3,136 / 1,073 |
| `crowd-carrier` | Nine kids in one spacesuit: ONE ASTRONAUT | 12,730 / 4,900 / 1,300 |
| `car-hunter` | A knight in a toaster, on a goose with two fire extinguishers. A goose needs no rocket | 7,193 / 3,528 / 951 / 349 |

No enemy has more triangles than its coast version. One picture and one paint each, small surfers one more for each look (`small-surfer-moon-color-b.png` and `-c.png` beside the .blend).

## Checked

- `check.py` and `goose_check.py`: skeleton, clips, names, limits and every frame's poses are the coast's, and the exported files match.
- `poke.py` played every frame of every clip. What remains is short and mostly in the wipeouts: the breaker's lumps go up to 13 cm into his hair and his arms into the grater, the balloon goes 12 cm through the little one's head, the badge sinks into the carrier's coat, and the kite's cords go through the satellite when it crashes, as they do on the coast.
- In Tumble the balloon hangs up to 56 cm below the origin. The dam's sock on its mast does the same.

## Rebuild

`source/moon_paint.py` paints the pictures (Pillow and NumPy). Then in Blender:

```sh
blender -b -P source/make.py -- small          # also kite and carrier
blender -b -P source/breaker.py
blender -b -P source/goose.py
```

`Game/Tools/Import-Clothes.ps1` brings them into the game. The scripts load those of the desert, the dam and the car hunters with a few lines swapped, and never change them.
