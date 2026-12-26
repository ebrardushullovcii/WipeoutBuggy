# Animals of the ski valley

**Models by an agent, 26 December 2026.** Only to look at. `SkiTrick.cpp` moves them, and draws those within 140 m of the car.

![Marmot, hare, ibex and chough](renders/animals.jpg)

| Piece | What it does | How many | Triangles | Bones | Clip |
|---|---|---|---|---|---|
| `Ski_Marmot` | Sits in a hole in the snow, comes up, looks around, whistles and is gone. Ducks when a car comes | 10 | 3,394 | 5 | `Peek`, 6 s |
| `Ski_Hare` | Six hops round its circle, then a rest. Faster when a car is near | 6 | 3,052 | 6 | `Hop`, 0.7 s, only up and down |
| `Ski_Ibex` | Stands high up, chews and looks at you. Somebody hung a hat on its horn. Hit it and it flies, lands and goes on chewing | 5 | 3,660 | 3 | `Chew`, 4 s |
| `Ski_Chough` | Flies around with a stolen piece of cheese | 5 | 1,480 | 4 | `Fly`, 0.6 s |

- They're about twice as big as real ones, or nobody would see them from a car.
- **One paint** with everything else that moves on this map, [`../pieces/ski-colours.png`](../pieces/ski-colours.png).
- They stay away from the tank, the six slopes and towers. Whoever lives where you build moves out.

## Get them into the game

With the map's other models: `.\Import-Pieces.ps1 -Map Ski`. No Blender needed. F1 → Ski → "Marmots and other animals" switches them off and on.

## Change them

```bash
python build.py pictures           # writes animals.blend and the picture, with ../pieces/rigged.py
blender -b --factory-startup -P ../../../Game/Tools/export_pieces.py -- ../.. --beside Ski    # animals.glb
```

**Weak spots:** the ibex doesn't walk. Marmots may come up on a road. Not seen in the running game yet.
