# Captain Gorgeous finally has a ship

![Fresh, dented, broken and at the end](renders/captain-ship.jpg)

He comes back halfway through the cruise and has promoted himself. The cap says CAPTAIN, in case anybody asks. It is a size too small for the hair and a size too big for the ship.

Same captain, same skeleton, same moves, same fight.

| Step | What you see | Triangles, LOD0 / 1 / 2 |
|---|---|---:|
| 0 | White uniform, epaulettes, a lifebuoy around his mirror. Three medals: best hair, best smile, best hair again | 47,684 / 21,130 / 6,006 |
| 1 | The comb loses teeth, the uniform stays spotless | 48,150 / 21,326 / 6,066 |
| 2 | The cap has a dent and is held together with tape | 49,272 / 21,838 / 6,164 |
| 3 | The cap sits back to front, over the bathing cap | 49,116 / 21,774 / 6,152 |

## How it is made

- `captain-ship.blend` holds only the new parts, on his bones. His own file in [bosses](../../../bosses) isn't touched. `Game/Tools/boss_clothes.py` puts both together.
- His suit is his own picture in new colours, `source/maps/captain-ship-color.jpg`. `picture=` in `boss_clothes.py` says so. The new parts use a corner of it that was free. So it is still one paint and one draw call per captain, and the picture is only loaded on this map.
- The cap hangs on the bones of his hair, so it goes where the hair goes.

## Rebuild

```sh
python source/build.py          # Blender as a Python module
```

Then `Game/Tools/Import-Clothes.ps1`. In the game: F1, "Newer enemies", "The boss who comes back halfway wears new clothes" switches it on and off, and the boss page brings him.
