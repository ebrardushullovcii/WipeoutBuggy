# Wipeout Buggy · Frying Pan (fire trail, evolved)

Drive a circle with the fire trail, and the moment it closes a black iron pan stands inside it. The ring of fire stays and becomes the gas hob. A pat of butter has been waiting for this day: sunglasses, flip-flops, on his own wrapper as a beach towel. The surfers inside sit down, notice, and hop.

![In the game's setting](renders/in-the-game.jpg)
![Level 5 on the left, the evolution on the right](renders/level-5-and-evolution.jpg)

| | |
|---|---|
| ![Pan](renders/pan.jpg) | ![Butter](renders/butter.jpg) |
| ![Handle](renders/handle.jpg) | ![Three sizes](renders/sizes.jpg) |
| ![Bubbles and surfers](renders/sizzling.jpg) | ![The surfer's clip, frames 1, 4, 7, 12, 16 and 21](renders/surfer.jpg) |

One unit is one metre, Z up, front −Y, 24 fps. Made with the kit of `more-weapons`, with no downloaded models or generated images.

## Files

- `frying-pan.blend`: `Pan`, `Butter` and `Sizzle`, each with two lighter versions
- `surfer-sizzle.blend`: the clip `Surfer_Sizzle` on the shared surfer skeleton of 20 bones
- `icons/frying-pan.png`: the fire trail's icon in the purple ring
- `source/`: everything needed to rebuild it

The `.glb` files are not in Git. `package` below writes them.

## Pieces

| Piece | Origin | Size | Triangles (full, lighter, lightest) | Bones |
|---|---|---|---|---|
| `Pan` | Middle of the pan, on the ground. The handle points to −Y | Radius 4 to 16 m, by clip | 14,856 / 5,941 / 2,375 | 27 |
| `Butter` | Middle of the towel | 4.6 m wide, 2.1 m high | 8,990 / 3,146 / 1,078 | 13 |
| `Sizzle` | Middle of a patch of seven bubbles | 2 m wide | 1,750 / 700 / 350 | 15 |

| Clip | Frames | |
|---|---|---|
| `Pan_Size` | 25 | Not a movement but the size: see below |
| `Butter_Drop` | 25, once | Falls in, lands flat, puts his arms behind his head |
| `Butter_Rest` | 49, loop | Sunbathes |
| `Butter_Melt` | 37, once | Melts with a smile, sunglasses last |
| `Sizzle_Loop` | 25, loop | Bubbles swell and burst |
| `Surfer_Sizzle` | 25, loop | Sits (frames 1 to 5), hops up to 1.15 m high holding his bottom, sits again (from 21) |

![The butter drops in, rests and melts](renders/butter-clips.jpg)

## The size of the pan

The player draws the loop, so the size is a clip. Frame 1 is a radius of 4 m, every frame adds 0.5 m, and frame 25 is 16 m. The time to hold is

`seconds = (radius − 4) / 12`

The wall, the lip and the lettering keep their proportions this way. The wall only goes from 1.35 to 1.77 m, so you can look into a big pan too, and the handle grows from 5.6 to 12.4 m. Playing the clip from 0 up to that time in about a third of a second is also how the pan appears. The other way round is how it leaves. Below 4 m, shrink the whole piece with its scale.

## What the game has to do

None of this exists yet. The numbers are starting values.

1. **Notice the closed loop.** The fire trail already remembers its tiles (`Fires` in `MoveFire`). When a new tile touches one that's at least about 8 tiles older and still burning, the tiles in between are the loop. Skip loops with a radius under about 5.5 m.
2. **Place the pan.** Centre is the middle of the enclosed area. Loop radius is √(area / π), and the pan's radius is that minus 1.7 m, held between 4 and 16. For an oval loop, stretch `Pan` up to about 1.25 along the long side. Turn −Y to the spot where the loop closed, so the handle lies where the car came through.
3. **On a slope** use about half of the ground's tilt and raise the pan until its lowest rim is above the ground. A skirt of 1.6 m reaches down below it.
4. **Keep the fire burning** around the pan, as long as the pan is there.
5. **Butter and bubbles** go 0.28 m above the pan's origin, on the pan's tilt. `Butter` stands a little behind the middle and faces the camera (−Y), at size 0.55 + 0.06 × radius. Scatter one `Sizzle` per 5 m², each turned differently and started at another time.
6. **Surfers inside** stand 0.22 m above the origin and play `Surfer_Sizzle`, each from another moment. Tower breakers can use `Breaker_HotFeet`, which exists. Damage works as with the fire trail's tiles, but everywhere in the pan.
7. **At the end** play `Butter_Melt`, then `Pan_Size` backwards. Whoever is still standing can fly out with `Surfer_Blasted`.

For `PIECES` in `Game/Tools/bake_props.py`: `'frying-pan': dict(Pan={}, Butter={}, Sizzle=dict(shadow=0))`. `Pan_Size` must not loop, which its name takes care of.

**F1 menu:** a line that drops a pan in front of the car, its radius from 4 to 16 m, bubbles per m², seconds it lasts, and how close the loop has to come to itself to count as closed.

**Sounds still needed:** the loop closes (a heavy iron clang), sizzling as a loop, butter landing, butter melting.

## Checked

`check` runs the `.glb` through the game's own `bake_props.py`. Every pose matches the `.blend`, the loop closes, no point has more than three bones, and the lip was measured at all 25 sizes and is at most 0.16 m off. Not tested in Unreal.

## Known limits

- The pan is round. A long or dented loop gets a round or slightly oval pan that doesn't fill it.
- The handle is stiff and can stick into a steep slope or a rock.
- The butter pool is a picture on the pan's floor, so it doesn't flow.
- The lettering on the handle reads from beside the handle, not from every direction.

## Rebuild

```
cd source
python paint.py                      # the two maps
python run.py package                # frying-pan.blend and .glb
python run.py surfers                # surfer-sizzle.blend
python run.py check
python run.py pictures               # close-ups, into work/
python run.py stage frying_pan 100 32
```

Needs Blender 5.3 as a Python module (`bpy`), Pillow and NumPy. `walkies` uses the tools in this folder too.
