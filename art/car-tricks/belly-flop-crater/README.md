# The belly flop's crater

![10, 10 and 2](crater.jpg)

The monster truck lands on its belly and leaves a crater as wide as the truck is long. Three crabs were watching. 10. 10. And a 2.

HEADS UP! is painted under the truck, so now it's stamped into the ground, back to front.

## The files

**belly-flop-crater.blend** has the near version, **belly-flop-crater-lods.blend** the lighter ones, `_LOD1` to `_LOD3`.

| Mesh | Size, W × L × H | Triangles | Lighter versions |
|---|---|---:|---|
| `Belly Flop Crater` | 5.7 × 5.8 × 0.9 m above the ground | 3,661 | 2,091 · 526 · 279 |
| `Belly Flop Judges` | 7.6 × 3.1 × 2.2 m | 4,694 | 2,744 · 1,344 · 300 |

Metres, Z up. The truck faces −Y, and both origins are on the ground in the middle of the crater. Nothing here stops a car.

## In the game

1. **The moment the truck hits the ground:** show the crater at the truck's spot, with the truck's direction. The dust hides that it appears. Grow it from 70% to 100% in 0.1 seconds.
2. **0.25 seconds later the judges pop up:** move `Belly Flop Judges` from 2.3 m below to its place in 0.2 seconds, with a small bounce. They look back at the driver, because the camera follows behind the truck. They stand at the sides, 1.88 m from the middle, so the truck drives out between them.
3. **After about 4 seconds** the judges go down first, then the crater sinks 1 m in half a second.

**The ground.** The crater needs no hole in the map, because all of it lies above the ground. So a point's height means "height above the ground": **lift every point by the height of the ground below it.** In the near version no edge is longer than 0.6 m, and the outer edge goes 1 m into the ground. In 500 random places per map, the ground showed through in 1 to 2%, all beside ledges and steps.

If that's too much work, this also does: tilt the whole crater with the ground, measured 1.8 m to each side, then lift it over the highest of 8 more points, by 0.3 m at most. Then the ground shows through in 1 to 3% of places, and the edge hangs free in about 3%.

**The color.** `Crater top` and `Crater earth` are painted grey. Each is multiplied by one color, `Ground color` and `Soil color`. Set both for the ground it lies on. Good starting values:

| Ground | `Ground color` | `Soil color` |
|---|---|---|
| Sand | `e9bd7c` | `ed985f` |
| Dirt road | `e1b17b` | `ed985f` |
| Grass | `7fb548` | `c98a5a` |
| Mud | `8f5535` | `a8683f` |
| Redwater's desert | `d9825a` | `d0683f` |
| The dam's lake bed | `b9c4a6` | `8f9a8c` |

`Crater judges` keeps its own colors, also on the letters in the crater.

**Hide the footprint of `Meteor landing`** during a belly flop. It would lie in the same spot.

**For the F1 menu:** a button "belly flop here", how long the crater stays, its size, the judges on or off, and both colors.

## Build it again

```
python build.py
python check.py
python ../photo.py crater 100 40 work
```

## In the game since 26 December

`FlopCrater.cpp` does steps 1 to 3 and hides the meteor's footprint. `export_tricks.py` takes the crater in full and the judges as `_LOD1`, and `build_tricks.py` gives them three paints: `M_CraterGround`, `M_CraterSoil` and `M_CraterJudges`. The game sends both colours with each crater.

- **The ground** is done the simpler way: tilted with the ground, then lifted by 0.3 m at most.
- **The colour** follows the map, not the spot: Redwater and the dam have their rows of the table, every other map gets the dirt road. F1, page Trick, picks any row.
- **F1, page Trick:** the lines asked for above, with a choice of ground in place of two free colours.
- **For films:** `-FlopCrater=6` puts a crater under the car every six seconds.

**Not done:** nobody has seen it on a real graphics card. The cloud's Unreal draws it in a running round, but too coarsely to judge. The table's colors are my estimates, only the dirt road was tried in a picture.
