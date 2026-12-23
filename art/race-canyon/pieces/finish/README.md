# The finish of Pipe Dream

![The finish in the race](in-the-race.jpg)

A sluice gate of the dam, pulled up high enough to drive under. The water that Redwater is looking for is here. On top a duck with a crown sits in a golden bathtub that runs over. FOUND IT! DRIPS SO FAR: 999.

The dam is in autumn, so two small maples grow out of the posts, leaves lie on the walkway and red vine climbs up the right post. WATER THIS WAY, says one post. TOWELS SOLD OUT, says the other. The back asks: BACK SO SOON?

![The bathtub and a post](close-up.jpg)

## The files

**finish.blend** is the race version. **finish-lods.blend** has the lighter versions, `_LOD1` to `_LOD3`. The word FINISH stays in all of them, because you see it from the last jump, 165 m away.

| Mesh | Stops the car | Triangles | Lighter versions |
| --- | --- | ---: | --- |
| `Race derby • FINISH` | Yes | 1,144 | 1,144 · 632 · 632 |
| `Finish • trim` | No | 25,776 | 11,374 · 3,988 · 2,339 |

- **Size:** the solid part is 38.4 m wide, the flags reach 47 m, higher than 12 m. 20.8 m high. The opening is 32.4 × 10.5 m, exactly like the plain arch. The posts go 4 m into the ground, so the ground at the finish can still change.
- **Origin:** on the road, in the middle under the gate. The front looks along −Y, at the cars that arrive.
- **Name:** `Race derby • FINISH` stays, for the object and its mesh, because it decides what's solid.
- **Materials:** `Concrete • wet`, `Dam enamel`, `Rusty steel`, `Autumn leaves`, `Signal lamp`, `Redwater brass` and `Lagoon • ripples` for the bath water. Paint is in the points, in `Dye`. No textures, no fonts.

## For the game

- **Place:** collection 07, 1.5 m after the finish line. `../place.py` does it. The dam's own gate behind it is not touched.

## Build it again

```
python build.py
python ../check.py
```
