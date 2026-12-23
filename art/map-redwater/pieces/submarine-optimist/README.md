# The submarine Optimist

![From the driver's seat](driver.jpg)

Surfaced in the great dune sea, where there's nothing to surface from. DIVES: 0. A line on the hull shows where the water should be, with FILL TO HERE below it. The hatch is open, and the lid says COME IN, IT'S DRY. The captain is a rubber duck, and the crew has had time to do the washing.

[Beside finished pieces of the harbour](beside.jpg)

## The file

`submarine-optimist.blend` holds two meshes. Both origins are at 0, on the sand in the middle of the hull. Metres, Z up, bow along +X.

| Mesh | Stops the car | What it is | Triangles |
| --- | --- | --- | ---: |
| `Submarine Optimist` | Yes | Hull and tower | 2,450 |
| `Submarine Optimist • trim` | No | Letters, periscope, hatch, duck, portholes, anchors, propellers, ladder, washing line. Up to 11.1 m | 5,512 |

- **The hull** is 32 m long, 12.2 m wide on the sand and 3.9 m high. It goes on 3 m below the origin.
- **It is wider than the 6 m in the list.** With 4 m of height on 6 m of width, the sides would rise at 53° on average, and the test car stops dead at anything steeper than 50°. So the round upper hull is 6.5 m wide at 2 m up, and below that the red belly runs out into the sand.
- **The tower** is 2.43 m wide, 5.3 m long and 7 m high. It stands at X −7.6 to −2.4.
- **On the hull, but only to look at:** the duck at X 10.6 and a thin pole for the washing line at X −13.9 stand in the middle lane. The two propellers stand at Y −3.1 and +3.1, so the middle of the stern is free.
- **Materials:** Redwater enamel, cedar and brass, with the numbers from `look/build.py`. Paint is in `Dye`. No textures, and the letters are meshes made from the game's own font.

## Where it fits

At (−300, −115), turned by 10°, with the bow raised by 2.8° and the origin at Z −2.3, the dunes come closest to the hull by themselves: at most 1.2 m off. That's where the picture above was taken. `photo.py` smooths the last bumps only for the pictures, so on the map the sand still has to be brought up to the hull's edge there.

## Build it again

```
blender -b --factory-startup --python-exit-code 1 -P build.py
blender -b --factory-startup --python-exit-code 1 -P check.py
python drive.py
blender -b --factory-startup --python-exit-code 1 -P photo.py
```

- **`check.py`** measures the finished file: size, slopes, creases and steps on the hull, the tower, which way the faces look, names, materials, and a GLB there and back.
- **`drive.py`** sends the coast's test car over it 12,000 times on level sand, from the sides, at an angle and lengthways, at 36 to 94 km/h. The hull never stops it, only the tower does. It needs numpy and numba.
