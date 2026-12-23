# The Dam Horn

![From the road over the bridge](from-the-road.jpg)

A foghorn as big as a truck, for the moment when the lake falls. DO NOT BLOW. KELVIN, THIS MEANS YOU. The back of the sign is for everyone else: NOT YOU EITHER. EYES ON THE ROAD, PLEASE. The mouthpiece is chained up, corked, and labelled NICE TRY. A gull breeds inside the bell. She wears ear protection, and so do her eggs.

[From below, with the buggy](from-below.jpg)

## The files

**dam-horn.blend** is the map version. **dam-horn-lods.blend** has the lighter versions, `Dam Horn_LOD1` to `_LOD3`.

| Mesh | Stops the car | Size, W × L × H | Triangles | Lighter versions |
| --- | --- | --- | ---: | --- |
| `Dam Horn` | No | 6.2 × 9.5 × 6.4 m | 11,238 | 6,811 · 2,849 · 939 |
| `Dam Horn Solid` | Yes | The same without the nest | 148 | |

- **Origin:** in the middle between the two brackets, on the side of the bridge, 1 m below its road. The bell looks along −Y, out over the lake, and all of it is outside the bridge.
- **Heights:** 2.6 m below the origin to 3.8 m above it.
- **Materials:** `Dam enamel`, `Rusty steel`, `Soaked timber`, and `Signal lamp` for the red light on the tank. Paint is in the points, in `Dye`. No textures, no fonts.

## Placing it

- **In the pictures** it hangs in the middle of the bridge at 20°, on the lake side: X 152.8, Y −159.9, Z 44.35, turned by 200°. There it fits between the posts of the sluice gate and under the gate.
- **For the finale:** rings of sound can start in the middle of the bell, at (0, −9, 0.36). The bell is 3.9 m wide.
- **It doesn't move.** For the honk, scale the whole piece up by about 3% for a moment. The gull will understand.

## Build it again

```
python build.py
python check.py
python photo.py
```
