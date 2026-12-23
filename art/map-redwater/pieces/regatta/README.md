# The Redwater Regatta

![From the driver's seat](driver.jpg)

A rowing race in a desert, POSTPONED UNTIL FURTHER NOTICE. It starts in 5 minutes, and has done since 1911. The stand is SOLD OUT and empty, except for a cactus and one skeleton. He brought a flag that says SOON!, wears rubber boots just in case, and keeps a seat RESERVED for somebody.

[Past the start line](track.jpg)

## The file

`regatta.blend` holds twelve meshes. One unit is one metre, Z up, scale 1, all origins on the ground.

| Mesh | Stops the car | What it is | Triangles |
| --- | --- | --- | ---: |
| `Regatta stand` | Yes | Steps, walls, posts, roof. 18 × 7 m, faces −Y | 454 |
| `Regatta stand • trim` | No | Seats, signs, flags, bunting, the skeleton | 4,727 |
| `Regatta start` | Yes | Two posts, and a racing boat for eight as the beam. Cars drive through along X | 528 |
| `Regatta start • trim` | No | START IN 5 MINUTES on both sides, eight raised oars, lifebuoys | 1,100 |
| `Regatta boat 1` to `Regatta boat 8` | No | The starting grid. Bow along +X, about 5.4 m long, 5 m wide with the oars | 5,184 |
| **Together** | | | **11,993** |

- **The start** is free 22 m wide, and 7.25 m high in the middle. Its origin is in the middle of the track. The posts are 0.68 m thick, stand at Y ±11.75 and go 4 m below the origin, because the banks of the track are uneven.
- **The stand** is 8.0 m high with its sign. Two pennants go up to 9.3 m. Its walls go 3 m below the origin.
- **The boats** are one mesh each, so every boat can sit on its own piece of ground. They wait beside the track, four on each side with their noses in, so the 22 m between them stay free. Number 8, LOST, points the wrong way.
- **Everything stands where it belongs.** Seen from the start, the object positions in the file are the suggested places for the stand and the boats.
- **Materials:** Redwater enamel, cedar, brass and clay, with the numbers from `look/build.py`. Paint is in `Dye`. No textures, no fonts, no animation. There are no lighter versions yet.

| | Boat | What happened to it |
| ---: | --- | --- |
| 1 | DRY RUN | Has a sail, mended |
| 2 | NO HURRY | A cactus moved in |
| 3 | SUNK COST | Planks over the holes, and a bucket |
| 4 | OAR ELSE | Six oars, all of them up |
| 5 | FLAT OUT | Has a flat tyre |
| 6 | BUOY RACER | Lifebuoys for wheels, and two exhausts without an engine |
| 7 | SEA YOU | Took a parasol |
| 8 | LOST | Has a treasure map |

## Placing it

The pictures show it at (−131, −142), turned by −31°, on the flat stretch of the dry river south-west of the town. **The stand needs a level shelf** of about 21 × 9 m, 3.5 m above the middle of the track. `photo.py` levels one, only for the pictures.

There, the kicker cone at (−93, −125) ends only about 3 m from the stand. A car that jumps off it towards the south-west would hit the back of the stand, so the map may want another stretch of the track.

The boats don't stop a car, like the rowing boats in the harbour. Their hulls are closed and face outwards, so they can also become solid, or something to knock over.

**Nobody has driven through it in the game yet.**

## Build it again

```
blender -b --factory-startup --python-exit-code 1 -P build.py
blender -b --factory-startup --python-exit-code 1 -P check.py
blender -b --factory-startup --python-exit-code 1 -P photo.py
```

`build.py` borrows the letters and boards from `../harbour-lock/build.py`. `check.py` measures the finished file: the free opening, the sizes, the boats' places, with 179,000 rays that only front faces show on what stops the car (in the trim, up to 0.25% of the rays may slip behind a thin edge), and that a GLB comes back with the same triangles.
