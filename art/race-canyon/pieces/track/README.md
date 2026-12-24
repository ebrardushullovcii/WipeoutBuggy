# The last plain spots of Pipe Dream

![The ramp of the last jump](the-ramp.jpg)

Everything along the road that was still a plain shape after the canyon, the start, the finish and the spillway were done.

- **The ramp of the last jump** has real planks, a steel edge and three arrows that grow. Two of its planks have been repaired with whatever was lying around.
- **The two signs of the shortcuts.** POOL ROOFS: NO RUNNING. DRIVING IS FINE. A duck with a swimming cap sits on the diving board. OPEN PIPE: WATER: ANY DAY NOW. The pipe on top has been watching the road for a while.
- **The slopes above and between the cliffs** have ledges of red rock that follow the hill, with broken stones below them. The mountains have grey ones.
- **The hills of the mountain half** have grass, fallen leaves and stones.
- **The dam's gate behind the finish** says THE DAM. SORRY, IT'S STUCK.
- **Small things:** the posts beside the road, the arrows on the wood at Open Pipe, and a bank of earth where the road used to end in the air.

| | |
| --- | --- |
| ![Pool Roofs](pool-roofs.jpg) | ![Open Pipe](open-pipe.jpg) |
| ![The slopes](slopes.jpg) | ![The hills](hills.jpg) |
| ![The dam's gate](dam-gate.jpg) | ![Close-ups](close-up.jpg) |

## The files

**track.blend** is the race version. **track-lods.blend** has the lighter versions, `_LOD1` to `_LOD3`. For names with numbers, the table shows all of them together.

| Mesh | Replaces | Collection | Stops the car | Triangles | Lighter versions |
| --- | --- | --- | --- | ---: | --- |
| `Kick 4 • deck` | the plain ramp of the last jump | 02 | Yes, you drive on it | 2,400 | 600 · 120 · 20 |
| `Kick 4 • trim` | new: arrows, joints, steel edge | 08 | No | 1,300 | 1,052 · 134 · 74 |
| `Course sign` | the plain sign POOL ROOFS | 08 | No | 3,698 | 2,270 · 1,064 · 556 |
| `Course sign.001` | the plain sign OPEN PIPE | 08 | No | 2,929 | 1,934 · 943 · 430 |
| `PASS_Post` | the small post, 458 times the same mesh | 08 | No | 148 | 103 · 73 · 58 |
| `Dam derby • gate` | the dam's gate behind the finish | 07 | Yes | 732 | 732 · 380 · 380 |
| `Dam gate • winches` | new | 08 | No | 3,016 | 1,894 · 726 · 456 |
| `LOCK • rising barrier` | the plain barrier, still open | 08 | No | 520 | 520 · 168 · 32 |
| `Dam sign` | the plain sign | 08 | No | 465 | 394 · 193 · 77 |
| `Open Pipe • planks` | new: 2 cm above both wooden ends | 08 | No | 4,432 | 4,336 · 1,504 · 800 |
| `Slope rocks 1` to `8` | new | 08 | No, the next line does | 49,544 | 36,680 · 16,583 · 5,545 |
| `Slope rocks 1_Solid` to `8_Solid` | new: simple shapes that nobody sees | 04 | Yes | 14,014 | |
| `Hill grass 1` to `4` | new | 08 | No | 65,607 | 49,551 · 10,396 · 2,409 |
| `Road edge 1` to `8` | new | 08 | No | 8,568 | 5,612 · 1,658 · 926 |

- **Origins:** what replaces a plain shape has the same origin, so the game can swap the mesh. `Kick 4`, `Open Pipe • planks`, the rocks, the grass and the road's edge are in the race's own coordinates, with the origin at 0.
- **You drive on the same shape.** The ramp has the plain ramp's points. The arrows and planks on top are at most 12 cm high and only there to look at.
- **Rocks and grass stay off the road:** at least 80 cm from the shoulder of the road, of both shortcuts and of the landing strips. `check.py` measures it.
- **Materials:** `Redwater enamel`, `Redwater cedar`, `Redwater stone`, `Redwater brass`, `Concrete • wet`, `Dam enamel`, `Rusty steel`, `Signal lamp`, `Autumn leaves`, and the ground's own `Pigment • canyon` for the road's edge. Paint is in the points, in `Dye`. No textures, no fonts.

## For the game

- **The big rocks stop the car, up to 25 m beside a road.** 689 ledges and stones have a simple shape of their own in `Slope rocks 1_Solid` to `8_Solid`. These are hidden in pictures, and the name follows the maps: the import places `_Solid` invisibly. You drive through pebbles, grass and leaves, and through rocks farther out.
- **The import skips hidden objects,** so without its patch the rocks are only to look at.
- **The driving test with solid rocks** gives the same laps at 62 km/h and one more of 100 at 76 km/h. With boost held all lap, 33 instead of 37 of 100 arrive at 95 km/h. At 104 km/h, one of 45 cars that land far off line at jump 3 ends at a rock.
- **The barrier** keeps its settings `closed_z` and `blocking`, so it can still come down.
- **For the F1 menu:** a switch for `Slope rocks` and one for `Hill grass`, to compare the frame rate with and without them, and one that closes the dam's gate.

## Build it again

```
python build.py
python ../check.py
```

It needs scipy and scikit-image. The rocks, the grass and the road's edge follow the ground in `race-canyon.blend` and the road in `source/route.py`. If one of them changes, run it again.
