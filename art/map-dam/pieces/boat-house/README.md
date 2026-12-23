# The Boat House

![The buggy jumps off the roof](jump.jpg)

BOATS FOR RENT. PLEASE RETURN WITH LAKE. The deposit is one lake. A frog in a captain's cap has been at the counter since the water left, next to the last bit of it, which is not for rent. The boats that are left are called LEAKS and LEAKS TOO. The pedal duck is OUT OF LAKE. On the price board, water is sold out: ask Kelvin.

The boat ramp at the back leads onto the flat roof, and the roof ends in the air. BOATS GO UP. CARS TOO, APPARENTLY.

[The ramp, with the buggy](ramp.jpg)

## The files

**boat-house.blend** is the map version. **boat-house-lods.blend** has the lighter versions, `Boat House_LOD1` to `_LOD3`.

| Mesh | Stops the car | Size, W × L × H | Triangles | Lighter versions |
| --- | --- | --- | ---: | --- |
| `Boat House` | No | 14.7 × 11.1 × 8 m | 12,279 | 8,070 · 3,188 · 1,110 |
| `Boat House Solid` | Yes | 14.2 × 10 × 5.5 m | 50 | |

- **Origin:** on the ground in the middle. The front looks along −Y, the ramp comes up from +Y.
- **The way over it:** 27.4° up to a flat roof at 3.4 m, 8.2 m wide on the roof and 14 m at the foot. The boards lie 3 cm above the solid shape at most.
- **Underground:** the ramp and the walls go on to 1.5 m below the ground, so small bumps leave no gap.
- **The garage is closed for cars.** The solid front is a flat wall, so nobody gets stuck between the boats. The counter with the frog sticks out 0.7 m and doesn't stop anything.
- **Materials:** `Dam enamel`, `Soaked timber`, and `Signal lamp` for the two lamps. Paint is in the points, in `Dye`. No textures, no fonts.

## Placing it

- **In the pictures** it stands at the start of road 1, at X −214, Y 92, turned by −62°, on ground that was levelled for the picture. In the game it needs level ground of about 26 × 30 m, or a spot that already is.
- **Leave room to land.** The coast's test car, on flat ground, jumps 6 m at 29 km/h, 16 m at 45, 26 m at 61, and 51 m at 94.
- **It was never under water,** so there is no water line on it.

## Build it again

```
python build.py
python check.py        the test drives need numba
python photo.py
```
