# The start of Pipe Dream

![The start arch in the race](in-the-race.jpg)

The arch is one enormous water pipe. On top stands a brass tap, and under it a duck in a shower cap waits with its beak open. DRIPS SO FAR: 000. The washing on the line dries very fast up here. That's the problem.

The gauge on the right post says how much WATER there is. The posters below: LOST, ALL OUR WATER. REWARD, SOME WATER. Whoever drives the wrong way reads WRONG WAY. STILL DRY. The [finish](../finish/README.md) answers all of it.

![The tap, the duck and the lamps](close-up.jpg)

## The files

**start-arch.blend** is the race version. **start-arch-lods.blend** has the lighter versions, `_LOD1` to `_LOD3`.

| Mesh | Stops the car | Triangles | Lighter versions |
| --- | --- | ---: | --- |
| `Race derby • START` | Yes | 4,176 | 2,948 · 1,732 · 1,194 |
| `Start arch • trim` | No | 14,554 | 7,544 · 3,504 · 1,816 |
| `Start lamp 1` to `3` | No | 138 each | 96 · 61 · 40 |

- **Size:** 37.8 m wide and 20.6 m high. The opening is 32.4 × 10.5 m, exactly like the plain arch. The posts go 4 m into the ground, so the ground at the start can still change.
- **Origin:** on the road, in the middle under the arch. The front looks along −Y, at the cars that arrive.
- **Name:** `Race derby • START` stays, for the object and its mesh, because it decides what's solid. The other names avoid every word that makes things solid.
- **Materials:** `Redwater enamel`, `Redwater brass`, `Redwater stone`, `Redwater cedar` and `Signal lamp`. Paint is in the points, in `Dye`. No textures, no fonts.

## For the game

- **Start lamps:** READY, THIRSTY and GO! are three meshes, so the countdown can light them one after the other. Until then all three glow.
- **Place:** collection 07, at station 4. `../place.py` does it.

## Build it again

```
python build.py
python ../check.py
```
