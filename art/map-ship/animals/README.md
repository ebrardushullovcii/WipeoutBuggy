# Penguins, pelicans and dolphins

![A penguin stands, waves, slides and walks, a pelican stands, flies and glides, and a dolphin leaps](renders/animals.jpg)

Only to look at. Nobody here stops a car or a shot, and none of them can be hurt.

| Model | What it does | Triangles | Size in the game |
|---|---|---:|---|
| `Penguin` | Booked the other pole. Twelve of them stroll about in three groups. When a car comes or the deck leans they drop on their bellies and slide, always downhill | 3,094 | 2.6 m |
| `Pelican` | Room service the other way round: five of them with half the buffet in their pouches. They stand beside the roads, fly a wide circle at 13 m and come back to the same place, or do it at once when a car comes | 3,656 | 4.7 m, wings 9.8 m |
| `Dolphin` | Dressed for dinner. Two groups of three jump beside the ship, one on each side, high enough to be seen over the rail | 2,068 | 10.6 m |

Their places are the rows `Ship_Penguins…` and `Ship_Pelican…` in `data/map_zones.csv`. How many there are and how near they let the car come is in `data/map_tricks.csv`, and on the F1 page **Ship**. `Game/Source/WipeoutBuggy/ShipAnimals.h` runs them.

All three use the small paint that the ship's own models share, `../pieces/source/paint.py`, and each has one level of detail, like the other models of the maps. Penguins are left out beyond 200 m from the car, pelicans beyond 240 m and dolphins beyond 320 m. The dolphins cast no shadow.

Chasing 30 penguins in one round wins one of [the ship's hats](../ship-hats/README.md).

## Rebuild

```sh
python build.py          # Blender as a Python module. Writes ship-animals.blend and ship-animals.glb
```

Then `Game/Tools/Import-Pieces.ps1 -Map Ship`.
