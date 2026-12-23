# The spillway under the last jump

![What you see in the air](the-jump.jpg)

NO JUMPING, says the wall. You can only read it once you're in the air. Whoever looks back after the landing reads TOLD YOU SO. A jury of three beavers gives marks: 10, 9 and NO.

Five gates let the water in, and two old drains spit out more. A duck in a swim ring took one of them as a shortcut. A sign before the jump warns visitors from the desert: CAREFUL! REAL WATER.

| | |
| --- | --- |
| ![The jury and the gates](jury-and-gates.jpg) | ![Looking back](looking-back.jpg) |

![Close-ups](close-up.jpg)

## The files

**spillway.blend** is the race version. **spillway-lods.blend** has the lighter versions, `_LOD1` to `_LOD3`.

| Mesh | Replaces | Stops the car | Triangles | Lighter versions |
| --- | --- | --- | ---: | --- |
| `Timber face 3` | the planks under the lip and the far side | No | 9,170 | 5,614 · 1,495 · 782 |
| `Spillway • falls 2` | the plain curtain of water | No | 1,120 | 640 · 160 · 80 |
| `River • spillway` | the plain water | No | 6,960 | 1,856 · 522 · 100 |
| `Spillway • weir` | new: the gates | No | 8,870 | 6,060 · 2,278 · 558 |
| `Spillway • drains` | new: the drains' water and the duck | No | 4,144 | 1,686 · 602 · 266 |
| `Spillway • jury` | new | No | 5,783 | 3,678 · 1,364 · 980 |
| `Spillway jury • trestle` | new: the jury's stand | Yes | 956 | 816 · 192 · 168 |

- **Origin:** all seven share one, the middle of the jump's lip. +Y is the way the cars fly, +X is to their right.
- **Names:** `Timber face 3` keeps its name although it's concrete now. The new names say on purpose what's solid: only the stand has `trestle` in it.
- **The jump is the same.** The lip, the 26 m gap, the far side and the ground are not touched. Nothing here is higher than the road between the two edges, 30 m to each side. The jury sits 38 m to the right of the middle, outside the landing strip.
- **The walls stand up to a metre in front of the ground** that cars really hit, like the planks before.
- **Materials:** `Concrete • wet`, `Dam enamel`, `Rusty steel`, `Soaked timber`, `Autumn leaves`, and the race's own `Lagoon • ripples` and `Ice • backlit` for the water. Paint is in the points, in `Dye`. No textures, no fonts.

## For the game

- **The game skips water in collection 03** unless its mesh is called `curtain`. So `River • spillway` and `Spillway • falls 2` need a line in the race's import, or the gorge stays dry.
- **Don't rebuild the falls as one sheet.** They are five sheets between concrete piers. They bring the coordinates the game's falling water needs: `UVMap` in metres across and down, `Part` from 0 to 1 on each sheet.
- **Sounds:** a deep roar at the gates, 85 m to the right of the jump, and splashing at the two drains, 23 m to each side.
- **An idea:** the jury could hold up marks for the player's jump. The numbers are part of its mesh for now.

## Build it again

```
python build.py
python ../check.py
```

If the jump moves or the gorge gets another shape, the walls follow the numbers `near`, `far` and `rim` at the top of `build.py`.
