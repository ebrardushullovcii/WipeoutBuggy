# Bases for towers on slopes

You can build towers nearly anywhere, also on a hillside. Each map has its own base that keeps them level: 8 × 8 m on top, and legs or walls that disappear into the ground.

![Glare on a steep slope in Redwater](renders/redwater-steep.jpg)

| Steep, 3.4 to 3.7 m from the highest to the lowest point | Half of it buried, 1.9 to 2 m | Flat, only the edge shows |
|---|---|---|
| ![Coast, steep](renders/coast-base.jpg) | ![Coast, half buried](renders/coast-half.jpg) | ![Coast, flat](renders/coast-flat.jpg) |
| ![Redwater, steep](renders/redwater-base.jpg) | ![Redwater, half buried](renders/redwater-half.jpg) | ![Redwater, flat](renders/redwater-flat.jpg) |
| ![Dam, steep](renders/dam-base.jpg) | ![Dam, half buried](renders/dam-half.jpg) | ![Dam, flat](renders/dam-flat.jpg) |

- **Sunbreak Cay:** a small jetty on thick wooden posts, with a lifebuoy and a rope
- **Redwater:** a harbour wall with mooring rings and fender posts. The painted wave shows where the sea should be
- **The giant dam:** a dam of its own, just a very small one, with a gauge and a rusty pipe

The paint on top follows the marked tower squares of each map. The jokes sit below the edge and there's no lettering, so the tower stays what you look at.

[Riptide on the coast](renders/coast-steep.jpg) · [Brain Freeze at the dam](renders/dam-steep.jpg) · [The lighter versions](renders/lighter.jpg)

## For merged towers

Two towers that merge need more room. On a slope they get a wide base from the same parts, 30 × 12 m, one for each map. Some of them have a sign that sticks out on one side, so the game moves or stretches the base a little to reach under it.

| Coast | Redwater | Dam |
|---|---|---|
| ![Slushie Machine on the coast](renders/coast-wide.jpg) | ![Speed Trap in Redwater](renders/redwater-wide.jpg) | ![Frankenfridge at the dam](renders/dam-wide.jpg) |
| ![Without the tower](renders/coast-wide-base.jpg) | ![Without the tower](renders/redwater-wide-base.jpg) | ![Without the tower](renders/dam-wide-base.jpg) |

The ground falls 3.3 to 3.7 m in these pictures.

## The files

How they get into the game: [docs/tower-bases.md](../../docs/tower-bases.md).

**tower-bases.blend** is for the game. **tower-bases-lods.blend** has the lighter versions, `Tower Base Coast_LOD1` to `_LOD3` and so on. **wide-bases.blend** and **wide-bases-lods.blend** are the same for merged towers.

| Mesh | Triangles | Lighter versions | Materials |
|---|---:|---|---|
| `Tower Base Coast` | 2,484 | 1,772 · 314 · 100 | `Salted cedar`, `Marine enamel` |
| `Tower Base Redwater` | 2,786 | 1,450 · 264 · 74 | `Redwater stone`, `Redwater enamel`, `Redwater cedar`, `Redwater brass` |
| `Tower Base Dam` | 2,706 | 1,553 · 298 · 42 | `Concrete • wet`, `Dam enamel`, `Rusty steel` |
| `Tower Base Coast Wide` | 5,160 | 3,636 · 620 · 218 | the same as the small one |
| `Tower Base Redwater Wide` | 6,574 | 3,186 · 542 · 128 | the same as the small one |
| `Tower Base Dam Wide` | 5,312 | 2,983 · 718 · 42 | the same as the small one |
| `… Solid`, one for each | 22 | | What cars, surfers and shots touch. Never drawn |

- **Units:** metres, Z up, front −Y.
- **Origin:** in the middle of the top, exactly where the tower's origin goes. Everything else is below it.
- **Depth:** 6.2 m below the top. The first 4.4 m have the details, the rest is plain and only shows in the steepest places.
- **No floor:** the bottom is open, because it's always underground.
- **Materials** have the names and numbers of the maps. The paint is in the points, in `Dye`. No textures.

## Placing one

1. Measure the ground under the 8 × 8 m, turned like the tower. A grid of 2 m is enough.
2. Put the base and the tower 0.12 m above the highest point.
3. Turn the base in steps of 90°, or 180° for a wide one, until its front looks downhill. That's where the lifebuoy, the gauge and the pipe are. The tower can look anywhere, as long as it stays on the same square.
4. If the lowest point is more than 6.2 m below the top, the spot is too steep.
5. Hide plants and loose things under the base.

**How long the legs have to be,** measured at 20,000 random places on each map, turned any way, roads and all:

| | Half of all places need | 90% need | 4.4 m is enough for | 6.2 m is enough for |
|---|---:|---:|---:|---:|
| Coast | 2.3 m | 4.6 m | 88% | 98% |
| Redwater | 2.8 m | 5.5 m | 75% | 97% |
| Dam | 2.2 m | 5.3 m | 79% | 98% |

**Under merged towers:** 4,000 pairs on each map, 18 m apart, each half on ground that is at most 2.5 m uneven, as the game allows. 6.2 m is enough for 96% on the coast, 95% in Redwater and 98% at the dam.

That's why they are longer than the 4 m that were asked for. A stricter limit in the game is fine, the rest just stays in the ground.

## What's weak or not tested

- **Not tried in Unreal yet:** neither the import, nor the solid shape with a real car, nor the frame rate.
- **The jetty is open underneath,** but its solid shape is a full block. Cars and shots stop at the edge, not between the posts.
- **Half buried things look a bit odd:** on some slopes the pipe or a mooring ring sticks halfway out of the ground.
- **The seam with the ground is a hard line.** There's no sand or grass piled up against the walls.
- **The wide ones block the way through a merged tower.** Cars can't drive up from below, and Flume of Doom doesn't fit on it.
- **From far away** the third version loses the arches and the slanted boards.
- **The flat coast picture** stands on a road, where the game won't let you build. It only shows the edge.

## Build it again

```
python build.py
python check.py          size, backs of faces, slopes on the real maps, GLB there and back
python photo.py          all pictures, or for example: python photo.py coast-steep
```

They need Blender 5.3.1 as a Python module, and the tools in `../map-dam/pieces` and `../map-redwater/look`.
