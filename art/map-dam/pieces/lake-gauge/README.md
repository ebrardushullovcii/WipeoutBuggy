# The Lake Gauge

![Wave 1: the board, the duck and a lookout who is still optimistic](full-lake.jpg)

A giant ruler in the lake bed that shows how much lake is left: LAKE, LESS LAKE, PUDDLE, BATHTUB, and OOPS on the foot. A grumpy duck in a swim ring sinks with the water. Its ring says NOT FUNNY, and KELVIN'S FAULT at the back. On the back of the ruler are the king's height marks: age 6, age 7 and today. On top, a fish with a telescope is looking for the lake.

[The empty lake, with the buggy](empty-lake.jpg)

## The files

**lake-gauge.blend** is the map version. **lake-gauge-lods.blend** has the lighter versions, `Lake Gauge_LOD1` to `_LOD3` and the same for the duck.

| Mesh | Stops the car | Size, W × L × H | Triangles | Lighter versions |
| --- | --- | --- | ---: | --- |
| `Lake Gauge` | No | 3.9 × 2.5 × 22 m | 9,912 | 6,106 · 1,962 · 466 |
| `Lake Gauge Solid` | Yes | Foot 2.4 m thick, ruler 1.75 × 0.6 m, board from 19.2 m up | 116 | |
| `Lake Gauge Duck` | No | 3.0 × 3.1 × 2.3 m | 3,917 | 2,211 · 810 · 398 |

- **Origin of the gauge:** on the ground in the middle of the foot. The foot goes 1.5 m deeper, for uneven ground.
- **Origin of the duck:** in the middle of its ring at the waterline.
- **Materials:** `Dam enamel`, `Concrete • wet` and `Rusty steel`, with the numbers from `source/look.py`. Paint is in the points, in `Dye`. No textures, no fonts.

## Placing it

- **Put the origin at Z 3.** Then the marks at 17, 12, 7 and 2 m are exactly the lake at 20, 15, 10 and 5, and the old water line fits.
- **Give the duck the gauge's X, Y and turn, and the lake's Z.** The ruler goes right through its body. When the lake is empty, let it stop 1.8 m above the gauge's origin, where it sits on the foot.
- **Turn the front to the west-south-west** if you can. The sun stands in the west-north-west, so a front facing south is always in the shade. The back has the same words.
- **The pictures** show it at (30, 240), turned by −45°. That is only a suggestion, 20 to 30 m west of the King's Road.

## Build it again

```
python build.py
python check.py
python photo.py
```

This needs Python with `bpy` 5.3.1, or run them with `blender -b --factory-startup --python-exit-code 1 -P`. The tools for all pieces are next to this folder: `kit.py` (shapes, letters, saving), `check.py`, `scene.py` (pictures on the map) and `studio.py` (close-ups).
