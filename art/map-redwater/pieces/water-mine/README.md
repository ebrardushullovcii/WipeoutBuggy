# The Water Mine · both mouths of Redwater's mine

![The Water Mine in its hill](renders/overview.jpg)

They've been digging for water since 1911. WATER MINE No. 1. FOUND SO FAR: SAND. The plaque with the answer gets replaced every time. The miner is a mole who wears his mask and snorkel to work, just in case.

[From the driver's seat](renders/driver.jpg)

## The meshes

Open **water-mine.blend** in Blender 5.3.1. Both meshes share one origin and have a scale of 1 and no rotation.

| Mesh | What it is | Triangles | Size X × Y × Z |
| --- | --- | ---: | --- |
| `Water mine portal` | Stops the car: posts, beam, stone base, the tower's timbers, the upright pipe | 1,280 | 4.7 × 29.7 × 19.2 m |
| `Water mine portal • trim` | Only to look at: signs, wheel, rope, bucket and mole, diver's helmet, bent pipe, sand | 7,577 | 5.9 × 30.2 × 16.7 m |

The heights include foundations that go 3 m below the ground. The tower's wheel ends 18.5 m above it. There are no animations and no textures. The materials are Redwater enamel, brass, cedar and stone, with the numbers from `look/build.py`.

## Where it goes

- **The origin** is on the ground, in the middle of the hall's mouth. The hall begins at X 0, and everything stands in front of it, at X below 0. **Cars drive in along +X.**
- **On today's map:** (−171, 67, 5.4) without a turn for the west mouth, and (−103, 67, 5.4) turned by 180° for the east mouth. They replace the plain `Mine portal • flag` boxes.
- **The winding tower** stands at +Y, so it's on the left when you drive in. Its stone base sits in the hill beside the road, where the ground may be anything from 0 to 7.8 m high.
- **The beam's top slopes** from 7.7 m at the hall down to 7.3 m, so a car that comes off the roof doesn't catch on it. The sign in front of it ends at 8.1 m and is trim.
- **The way out** has its own sign: NO WATER OUT HERE EITHER.

## Checked by script

`check.py` measures the finished file against the brief:

- Nothing is in the opening, 22 m wide and 5 m high. The frame starts at 11.04 m from the middle, and the lowest point over the road is at 5.06 m.
- Nothing is above 8.2 m within 8 m of the middle.
- The winding tower and its bucket start at Y 9.04.
- The frame is 1.49 m deep over the road. The tower and the pipe stand at the sides and are deeper.
- All faces point outwards, and every part that stops the car is closed.
- The GLB comes back in with the same triangles and its colors.

## Build it again

```
blender -b --factory-startup --python-exit-code 1 -P build.py
blender -b --factory-startup --python-exit-code 1 -P check.py
blender -b --factory-startup --python-exit-code 1 -P photo.py
```
