# The other five on the cruise ship

![Breaker, carrier, small surfer, kite and goose, from the front and from behind](renders/lineup.jpg)

They go with the [six surfers](../surfers/crowd-ship/README.md): everybody on board believes that they belong to the staff. Same bodies, skeletons and clips as on the coast. The game only swaps the mesh and the picture.

| | On the ship | Triangles, LOD0 / 1 / 2 / 3 |
|---|---|---:|
| `tower-breaker` | The waiter. A lobster on each fist, and both are having a lovely evening. TONIGHT: TOWER in front, ROOM SERVICE behind | 16,976 / 3,969 / 1,116 / 360 |
| `small-surfer` | Carries the rubber ring overhead as a cocktail: umbrella, orange slice, cherry. Three looks | 2,300 / 880 / 279 |
| `kite-surfer` | Hangs on a swan that somebody folded out of a napkin, with olives for eyes. The board is the menu: DRESS CODE: FORMAL | 4,950 / 3,135 / 1,069 |
| `crowd-carrier` | Nine kids in one captain's coat, with a ship's wheel that belongs to nothing. HELLO, I AM TALL AND ONE PERSON. REAL CAPTAIN | 13,112 / 4,897 / 1,295 |
| `car-hunter` | Housekeeping folds a towel animal for every cabin. This one says NOT A GOOSE. The bellboy on it wears the bell from the reception and charges with a boat hook | 7,236 / 3,528 / 973 / 354 |

One picture and one paint each, small surfers one more for each look (`small-surfer-ship-color-b.png` and `-c.png` beside the .blend).

## Checked

- `check.py` and `goose_check.py`: skeleton, clips, names, limits and every frame's poses are the coast's, and the exported files match.
- `poke.py` played every frame of every clip of the first four. What remains is short and mostly in the wipeouts: the breaker's lobsters go up to 19 cm into his hair and the bib up to 30 cm into his chin, the carrier's badge sinks into the coat, and the swan's cords go through it when it crashes, as they do on the coast. The goose was looked at in all four of its clips.
- In Tumble the cocktail umbrella hangs up to 42 cm below the origin. The dam's sock on its mast does the same.

## Rebuild

`source/ship_paint.py` paints the pictures (Pillow and NumPy). Then in Blender:

```sh
blender -b -P source/make.py -- small          # also kite and carrier
blender -b -P source/breaker.py
blender -b -P source/goose.py
```

`Game/Tools/Import-Clothes.ps1` brings them into the game. The scripts load those of the desert, the dam and the car hunters with a few lines swapped, and never change them.
