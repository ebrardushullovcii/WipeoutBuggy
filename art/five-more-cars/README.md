# Five more cars and their drivers

Snow Cat, Popcorn Harvester, Runaway Piano, Lost Luggage and Flying Saucer, each with a driver of its own. How they drive, what they're good at and what every file in the game does is in [docs/home-cars.md](../../docs/home-cars.md). This page is about the models.

![The five cars and their drivers](../../docs/home-cars/cars.jpg)

## The cars

| Car | File | Triangles | From about 20 m | From about 45 m | Pieces that move |
|---|---|---:|---:|---:|---|
| Snow Cat | [snow-cat.blend](../snow-cat/snow-cat.blend) | 61,926 | 21,052 | 5,564 | `Head`, `Tail` |
| Popcorn Harvester | [popcorn-harvester.blend](../popcorn-harvester/popcorn-harvester.blend) | 41,660 | 14,161 | 3,824 | `Reel`, `Popcorn` |
| Runaway Piano | [runaway-piano.blend](../runaway-piano/runaway-piano.blend) | 28,920 | 9,866 | 2,623 | `Lid`, `Pendulum` |
| Lost Luggage | [lost-luggage.blend](../lost-luggage/lost-luggage.blend) | 36,722 | 12,482 | 3,337 | `Lid`, `Tag` |
| Flying Saucer | [flying-saucer.blend](../flying-saucer/flying-saucer.blend) | 30,966 | 10,523 | 2,853 | `Spoon`, `TeaTag` |

- **7 pieces and one material per car:** `Body`, four wheels and the two pieces above. The paint is one 4096 picture, with 2048 for normal and ORM. In ORM, green is roughness and blue is metal.
- **Lighter versions** are in the same file, named `<piece>_LOD1` and `_LOD2`, with the same pivots, UVs and material.
- One unit is a metre, Z is up, the car faces −Y, and the origin is on the ground between the axles. Like in the other cars' files, `L` is at −X.
- `Spot_Driver` is where a driver's own origin goes.

## The drivers

Brrnard, Scaredy Crow, Bella Forte, Captain Jetlag and Auntie Gravity are in [../drivers](../drivers), each in a folder of its own. They use the skeleton of the other drivers, one skin and one material with 2048 pictures. Clips: `Drive`, `Garage`, `Ride`, `Saddle` and `Seated`.

## Weapons

`places.json` in each car's folder says where every weapon may stand, in the format of [../car-places](../car-places/README.md). `source/weapons.py` makes these lists with that folder's own test.

The piano is too narrow for six big weapons. It has two shelves for them, `Rack_Back` and `Rack_Side`, which stay hidden until something stands on them. In `places.json` they're listed under `needs`.

## Make them again

From `source`, with Blender 5.3 or its Python package `bpy`:

```sh
python maps.py                      # signs and letters, only for new art
python package.py snow_cat          # bakes the paint, makes the lighter versions, writes ../../snow-cat/snow-cat.blend
python racks.py                     # only the piano: its two shelves
python photos.py snow-cat side hero driver      # the pictures for the garage and the driver's page
python ../../dragster/source/sweep.py           # the room that weapons and drivers need, once
for s in car fit write play; do python weapons.py snow-cat $s; done
python armed.py snow-cat            # a picture with six weapons, where the game puts them
```

The drivers come from `drivers/people.py` (shapes) and `drivers/cast.py` (skeleton, clips and paint). `look.py`, `shots.py` and `sheet.py` are for quick pictures while working.
