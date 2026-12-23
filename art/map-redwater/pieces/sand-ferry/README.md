# The Sand Ferry

![Next to the fishing boat Hope, with The Drip behind it](harbour.jpg)

A landing ferry that had to get here without a sea, so it now runs on two giant caterpillar tracks. The wheels are lifebuoys, because something had to be round. A vulture nests in the funnel, which has never been lit, and a spare outboard motor hangs at the stern.

[From the driver's seat](driver.jpg) · [Up close, before and after](up-close.jpg)

## In the file

`sand-ferry.blend` holds two meshes at the origin. One unit is one metre, Z up, bow along +X, origin on the ground in the middle.

| Mesh | Stops the car | Triangles | Materials |
| --- | --- | ---: | --- |
| `Sand ferry` | Yes, with its own mesh | 2,786 | Redwater enamel, cedar |
| `Sand ferry • trim` | No | 23,013 | Redwater enamel, cedar, brass |

`sand-ferry-lods.blend` holds `Sand ferry • trim_LOD1` with 9,991 triangles, for when the ferry is further away. The solid part is light enough to stay as it is.

- **Size:** 33.9 m long and 12.6 m wide on flat ground. The bridge and the flag lean out further, 15.5 m in all, from about 5 m up. The flag's pole ends at 14.1 m.
- **Paint** is in the vertex color layer `Dye`. No textures, no fonts, no animation.
- **Placing:** level the ground under it, about 36 × 13 m. The hull goes 1 m below the origin, so small dips don't show. The ramps' ends dip into the ground, so there's no edge to hit.

## How it drives

Up either ramp, over the deck and off the other end. The stern has a small kick, so that's the big jump. Because the ferry can be driven both ways, the stern also has a ramp.

| Measured by `check.py` | |
| --- | --- |
| Steepest slope of the deck | 19.0° |
| Steps | None |
| Flat, free width | 8.1 m, with nothing above it at any height |
| Height of the deck | 4.0 m, 4.3 m at the kick |
| Bridge and funnel | At least 4.8 m from the middle |
| Straight over it, 29 to 95 km/h, both ways, up to 2.7 m off the middle | 0 of 190 runs stopped |
| Onto a ramp at an angle of up to 30° | 102 of 11,200 runs stopped, 0.9% |
| Against the sides at 4 to 30° | 247 of 18,200 runs stopped, 1.4% |
| Longest jump off the stern | 20 m at 60 km/h, 31 m at 76, 45 m at 95 |

The runs use the coast's test car on flat ground. **Nobody has driven it in the game yet.**

The first version stopped 9.0% on the ramps and 2.2% along the sides in the same test. Most of what is left happens amidships, to cars that jump against the bridge or the funnel, or that end up on top of the rail. At 95 km/h along the sides it's still 2.7%.

The high painted bulwarks at the bow and stern are trim. Behind them, a solid rail 0.9 m high keeps the car on the deck. The wheelhouse is pointed at both ends and the rail starts low, so a car glances off. The tread at the very ends of the tracks is trim too, because a car could catch on it.

## Build it again

From `art/map-redwater`:

```
blender -b --python-exit-code 1 -P pieces/sand-ferry/ferry.py
blender -b --python-exit-code 1 -P pieces/sand-ferry/check.py
blender -b redwater-look.blend --python-exit-code 1 -P pieces/sand-ferry/photo.py
```

`ferry.py` builds the model and its lighter trim, `check.py` measures it in about a minute (it needs numba and scipy), and `photo.py` takes the two pictures.
