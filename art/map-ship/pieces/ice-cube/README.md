# UNSINKABLE 7 · The Ice Cube and the loose things on deck

![The Ice Cube, property of the bar](renders/cube.jpg)

The models for what was still made of plain shapes in the ship's trick: the Ice Cube with the chest frozen inside, the loungers and beach balls that slide with every lean, and the melted cube in the closed pool.

One unit is one metre, Z is up. Everything wears the ship's shared paint from [../source](../source/paint.py), so it's one draw call for each piece.

| Piece | What it is | Triangles |
|---|---|---|
| `Ice_Cube_0` to `_4` | The cube with no crack up to four. 12 m wide, its foot in the middle | 8,590 to 8,862 |
| `Ice_Inside` | The chest with its sunglasses on, a slice of lemon and bubbles. It glows a little, because the cube keeps the sun off it | 10,356 |
| `Lounger_Aqua`, `Lounger_Coral` | 2.1 m long. A rubber duck has reserved it | 1,664 |
| `Loose_Ball` | 1.2 m, its middle is its origin | 212 |
| `Pool_Melt` | Water with the last lumps, 48 x 24 m | 624 |

![Both loungers and a ball](renders/things.jpg)

**The cube has a groove now.** The two worn sides used to end 6.5 m up at a wall of ice, so nobody could get over it. In the model they lead into a melted groove, 7 m wide, that runs right through. Drive up one side and out the other. That doesn't count as a bump. Ramming one of the two windows does.

`Ice Cube Solid` in the .blend shows the shape that cars touch. The game builds it from ten boxes in `ShipTrick.cpp`, so it needs no import.

## Into the game

`Import-Pieces.ps1 -Map Ship`. The list is [Game/Tools/pieces/Ship.py](../../../../Game/Tools/pieces/Ship.py), the guide is [docs/map-pieces.md](../../../../docs/map-pieces.md). Until then, and with F1, page "Ship", "The map's own models" off, the plain shapes and their old walls are back.

## Rebuild

With Blender 5.3 as a Python module (`pip install bpy`):

```sh
python source/build.py      # ice-cube.blend
python source/pack.py       # ice-cube.glb, in the ship's paint and with the game's names
python source/look.py renders/cube.jpg cube 16      # or things, melt, cracks, cube-front, lods
```
