# The Express Ferry · Redwater's cannon

![The Express Ferry on its hill](renders/overview.jpg)

A car cannon made from an old ship's funnel. EXPRESS FERRY. 6 SECONDS. NO WATER NEEDED. The ticket seller is BACK IN 6 SECONDS, the timetable has one departure, and one seagull bought a ticket although it can fly.

[From the driver's seat](renders/driver.jpg)

## The meshes

Open **express-ferry.blend** in Blender 5.3.1. All three have a scale of 1, no rotation, and their origin on the ground.

| Mesh | What it is | Triangles | Size X × Y × Z |
| --- | --- | ---: | --- |
| `Express ferry` | Stops the car: barrel, carriage, wheels, booth, and the floor you get fired from | 1,976 | 19.9 × 17.8 × 13.4 m |
| `Express ferry • trim` | Only to look at: letters, signs, luggage, ropes, anchor, seagull | 5,934 | 19.9 × 28.5 × 16.0 m |
| `Express ferry landing` | The landing pad, ARRIVALS, 12 m across | 848 | 12 × 12 × 2.7 m |

Heights include the foundations, which go 3 m below the ground, and 2.6 m at the landing pad. In the file the landing pad stands 26 m to the side, so the two don't overlap. There are no animations and no textures. The materials are Redwater enamel, brass and cedar, with the numbers from `look/build.py`.

## Where things are

- **Both meshes of the cannon share one origin:** the spot where the car gets fired, in the middle of the STAND HERE circle. The car flies off along +X.
- **The barrel stands behind that spot** and points along +X, 55° up. It is 9 m long and 6 m thick. The middle of its muzzle is at (−7.62, 0, 8.70), for smoke and sparks. The lit fuse is at the back.
- **The floors** rise 10 cm above the ground, with a sloped edge. They are part of what the car touches.
- **The landing pad** is the same from all sides, except for the skid marks, which run along X.

## Checked by script

`check.py` measures the finished file against the brief:

- Within 5 m of the origin nothing is higher than 13 cm. The first thing above knee height is 5.2 m away.
- Booth, luggage and signs are at least 9.8 m away.
- The barrel is at 55.00°, measured on its rings.
- The flying car stays 6.5 m clear of everything, at the speed the layout fires it.
- All faces point outwards.
- The GLB comes back in with the same triangles and its colors.

## Build it again

```
blender -b --factory-startup --python-exit-code 1 -P build.py
blender -b --factory-startup --python-exit-code 1 -P check.py
blender -b --factory-startup --python-exit-code 1 -P photo.py
```
