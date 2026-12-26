# Who sits in the chairlifts, and King Kelvin's ski school

**Models by an agent, 26 December 2026,** for the two jokes in [the ski valley's plan](../README.md) that had nobody in them yet. `SkiTrick.cpp` moves them. They're only for looks and cost surfers nothing.

![Riders, King Kelvin and three of his pupils](renders/people.jpg)

| Piece | What it is | Triangles | Bones | Clip |
|---|---|---|---|---|
| `Lift_Rider_A`, `_B`, `_C` | Coco, Luna and June in what they wear on this map, sitting and waving. The origin is where they touch the seat | 3,730 | 9 | `Wave`, 3 s, goes round |
| `Ski_Pupil_A`, `_B`, `_C` | A beginner in a penguin costume on skis, screaming, both arms up. About 1.2 m high | 3,228 | 5 | `Scream`, 2 s, goes round |
| `Ski_Teacher` | King Kelvin on skis with his plunger, 4 m high | 14,130 | 5 | `Teach`, 3 s, goes round |

- **The riders** sit in 60% of the chairs, one to three in each. Hit a chair in a jump and they fly out, land head first in the snow, and others sit there 40 seconds later. The chairs hang high, so that takes a good jump.
- **The ski school** goes down the slope that is nearest to the car, in long curves, the teacher in front. Whoever is hit by the car or an avalanche flies in an arc, lands and slides back into the line.
- **One paint for all seven,** `ski-people.png`, 2048 × 2048. The import makes lighter versions for far away.

## Get them into the game

With the map's other models: `.\Import-Pieces.ps1 -Map Ski`. No Blender needed.

**See it:** F1 → Ski → "Send the ski school down the nearest slope" and "Put surfers back into the chairlifts".

## Change them

```bash
python build.py                    # writes people.blend, ski-people.png and the picture
blender -b --factory-startup -P ../../../Game/Tools/export_pieces.py -- ../.. --beside Ski    # people.glb
```

## Weak spots

- King Kelvin's legs don't move, his skis just turn with him.
- Not seen in the running game yet, only in Blender.
