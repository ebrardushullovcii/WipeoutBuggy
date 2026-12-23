# The Harbour Lock

![From the driver's seat](driver.jpg)

A canal lock in the middle of the desert, where the race to Redwater ends. It has been waiting for water since 1911. Both water gauges stand at zero, each with a duck that is meant to float up. The light is red, the barrier says SHIPS ONLY, and the keeper is BACK AT HIGH TIDE, although his boots are on the window sill.

[Beside finished pieces of the harbour](beside.jpg)

## The file

`harbour-lock.blend` holds three meshes. All origins are at 0, on the ground in the middle of the gate. Metres, Z up, cars drive through along X, and both sides look the same.

| Mesh | Stops the car | Size | Triangles |
| --- | --- | --- | ---: |
| `Harbour lock` | Yes | Two towers at Y −12 and +12, 3 × 3 m at the foot, 15.2 m high, with the bridge on top | 1,312 |
| `Harbour lock • trim` | No | Signs, gauges, dials, wheels, cabin, traffic light, fishing rod. Up to 17.3 m | 6,428 |
| `LOCK • rising barrier` | Yes | 1 × 21 × 4.5 m, bottom edge at 0 | 2,258 |

- **The opening** is 21 m wide and clear up to 11 m. The bridge starts at 11.12 m.
- **The barrier** is one mesh, so its letters and lifebuoys rise with it. Lifted by 6.2 m, its top is at 10.7 m, and 6.2 m stay free below it.
- **The towers** go on 4 m below the origin, for uneven ground. The barrier doesn't, so the road needs to be level across the opening.
- **Materials:** Redwater enamel, cedar, brass, stone and clay, with the numbers from `look/build.py`. Each mesh uses three. Paint is in `Dye`. No textures, and the letters are meshes made from the game's own font.
- Every object carries the property `solid`, like the rest of the map.

## Build it again

```
blender -b --factory-startup --python-exit-code 1 -P build.py
blender -b --factory-startup --python-exit-code 1 -P check.py
blender -b --factory-startup --python-exit-code 1 -P photo.py
```

`check.py` measures the finished file: the opening, the tower feet, the barrier on its whole way up, and with 260,000 rays from outside and from the road that only front faces show. `photo.py` levels the ground at the gate for the pictures, because the map still has a hump there.
