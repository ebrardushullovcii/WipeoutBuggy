# The foam front of the breaking wave

When King Kelvin loses, his 90 m wave falls over and the lake comes back. These are the pieces for its edge: the foam that tumbles along at its foot, the crest that breaks, the carpet left on the water, and the foam that fills the screen before the ride.

**The joke:** he has been treating the lake as his bath, so it comes back as a bubble bath. It returns his bottle ("ONE CAP IS PLENTY" in front, "KELVIN USED ALL OF IT" behind), a fish in a shower cap surfing on his KING SIZE soap, and the map's own sign LOST: ONE LAKE, with FOUND! nailed over it.

![Second 7: the king in his puddle, the wave behind him](renders/king.jpg)

![Second 9.7: the wave reaches the sunken town](renders/town.jpg)

![In the fight: the lake floods back, half as big](renders/flood.jpg)

| Foam Roll, front | Foam Roll, back | Foam Crest |
|---|---|---|
| ![Front](renders/roll.jpg) | ![Back](renders/roll-back.jpg) | ![Crest](renders/crest.jpg) |

| Soap Surfer | Bubble Bath Bottle | Found Sign |
|---|---|---|
| ![Fish](renders/soap-surfer.jpg) | ![Bottle](renders/bottle.jpg) | ![Sign](renders/sign.jpg) |

![Three tiles next to each other, with the buggy](renders/row-with-buggy.jpg)

More pictures are in [renders](renders).

## Pieces

One unit is one metre, Z is up, the front is −Y. Color is painted into the points in a layer called `Dye`, no textures. `breaking-wave.blend` has the full pieces, `breaking-wave-light.blend` the lighter ones as `_LOD1` to `_LOD3`. Clips run at 30 fps.

| Piece | Size, W × L × H | Triangles, full / 1 / 2 / 3 | Clip | Origin |
|---|---|---:|---|---|
| `Foam Roll 1–3` | 30 × 32 × 16 m, 11 m of it above the ground | 27,970 / 10,618 / 3,962 / 1,152 | `Foam_Roll`, 72, loop | On the ground, at the foot of the wave |
| `Foam Crest 1, 2` | 31 × 35 × 25 m, from 15 to 40 m up | 20,034 / 8,346 / 3,546 / 954 | `Foam_Break`, 72, loop | On the ground below the crest line, 1.2 × H behind the foot |
| `Foam Trail Thick` | 24 × 24 × 0.4 m | 4,038 / 1,818 / 782 / 238 | – | Middle, on the water |
| `Foam Trail Thin` | 24 × 24 × 0.2 m | 3,748 / 1,798 / 744 / 222 | – | Middle, on the water |
| `Foam Curtain` | 22 × 6 × 13 m | 23,254 | `Curtain_Splash`, 1 to 48, once | The camera |
| `Soap Surfer` | 5.2 × 7.4 × 7.5 m | 15,459 / 9,373 / 2,358 / 516 | `Soap_Surf`, 60, loop | Middle of the soap |
| `Bubble Bath Bottle` | 6.1 × 4.6 × 8.8 m | 11,847 / 7,052 / 778 / 404 | – | Middle, at its waterline |
| `Found Sign` | 12.8 × 2.7 × 8.2 m | 11,726 / 7,510 / 2,486 / 88 | – | Middle, at its waterline |

- **Tiles:** `Foam Roll` and `Foam Crest` are 24 m wide and fit next to each other in any order. Clumps reach up to 4 m into the neighbor, that hides the seam. `Foam Trail` is 24 × 24 m and repeats both ways.
- **Loops** end on a copy of frame 1, so a loop of 72 has 73 keys. Start neighbors at different points of the loop.
- **`Curtain_Splash`** covers the whole picture from frame 10 to 28 and has left it by frame 48. It plays once. The origin is the camera, which looks along +Y. Checked for a 110° wide 16:9 picture.
- **Rides:** the bones `ride_1` to `ride_3` of a roll bob on top of its foam. Hang the fish, the bottle or the sign on one of them. The bottle and the sign have no clip of their own.
- **Materials:** `Flood foam` (roughness 0.62), `Flood water` (0.2) and `Bath enamel` (0.34).
- **Nothing is solid.** In the finale nothing may touch the car anyway, and the king's wave isn't solid either.

## Where they go

[source/place.py](source/place.py) works out every tile for any second of the finale from `finale.json`. The pictures use it. In short, with the wave's foot at `Y` and its height `H`:

- **Size** of all tiles: `s = H / 32`, at least 0.5. Tile `i` stands at `X = 24 × s × i`, counted from the middle, so the row shrinks together and no tile pops up.
- **Foam Roll:** at the foot, `Y − 330 × (X / 1000)²`, on the ground or the water, whichever is higher. Turn it along that curve and tilt it sideways with the ground.
- **Foam Crest:** `1.2 × H` behind the foot, at the height where the wave stands. It wraps the lip of the map's `Ultimate wave`. Raise it with the wave's own ups and downs, `swell(x)` in the script.
- **Foam Trail:** on the water behind the wave, two rows of `Thick`, then `Thin`.
- **Foam Curtain:** start it at second 6.7, so the picture is full from 7.0 to 7.6. Draw it bright, without shadows. The same clip fits when he wins, second 5.5.
- **While he is still healthy,** a few crest tiles already look right on the standing wave. Below 33% use the whole row.
- **The two floods in the fight:** a row of `Foam Roll` at about half size runs in with the water, `flood()` in the script. At that size it is about 6 m high.

**How many:** the map is 784 m wide. At second 7.6 that is 25 rolls and 25 crests, at second 15 it is 61 of each. Tiles never get smaller than half size, and the crest ends when the wave is less than 16 m high. Use the full roll only within about 60 m of the camera, crests from LOD1 on, and LOD2 or 3 for everything far away. That is a suggestion, not measured in Unreal.

## Worth knowing

- **The board hangs in the air at first.** In `finale.json` it rides at 27.4 m from second 7.6 on, but the water only reaches 14 m at 8.6 and 24 m at 12, and the breaking wave has already moved on. That leaves 10 to 17 m of air below the board until second 9.6, and 3 m at second 12. The king's own wave under it is 5 m high. Either the water rises faster where nobody looks, or the ride starts lower. This folder doesn't change it.
- **Seen from the ride** the front is far away soon: about 160 m at second 9 and 260 m at second 12. It is made for the king's last picture and for the floods. From behind you mostly see its long back and the carpet.
- **From very close** the foam shows its corners. The largest clumps have about 440 triangles.
- **Clumps that fall off the crest** end in the air and get small there. Up close that looks like little clouds.
- On steep ground the thin water in front of a roll can cut into a hill. Its edge goes 3 m deep, so no gap opens below it.
- Not tried in Unreal. The game's `bake_props.py` leaves out the painted colors today, so it needs `COLOR_0` for these pieces too.

## Rebuild

With Blender as a Python module (`pip install bpy pillow`, tested with 5.3.1). No graphics card needed. Run from this folder.

```sh
python source/build.py                      # both .blend files, about 40 seconds
python source/check.py                      # loops, tiles, weights, the curtain, and a GLB of every piece loaded again
python source/look.py                       # each piece on its own
python source/scene.py king 100 24          # or town, flood: on the map
python source/film.py 1 72 && ffmpeg -framerate 30 -i work/film/%04d.jpg -pix_fmt yuv420p work/loop.mp4
```

`foam.py` makes the foam, `toys.py` what floats on it. The scripts read the map, the king and the buggy and never change them.
