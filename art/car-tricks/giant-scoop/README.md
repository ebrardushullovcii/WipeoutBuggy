# The giant scoop

![Serves 1](fight.jpg)

The ice cream truck drops a giant scoop. The flag says SERVES 1, and that's the whole problem. When it bursts, somebody corrects the flag: SERVES 0.

![Three stages and the splat](stages.jpg)

You can tell from far away how much is left: strawberry outside, vanilla in the bites, mint in the core.

## The files

**giant-scoop.blend** has the near versions, **giant-scoop-lods.blend** the lighter ones, `_LOD1` to `_LOD3`.

| Mesh | What | Size, W × L × H | Triangles | Lighter versions |
|---|---|---|---:|---|
| `Giant Scoop 1` | Fresh | 4.5 × 4.4 × 4.9 m | 8,034 | 4,467 · 1,392 · 667 |
| `Giant Scoop 2` | Half eaten | 4.7 × 5.5 × 4.5 m | 8,384 | 5,123 · 1,380 · 731 |
| `Giant Scoop 3` | Nearly gone, like an apple core | 5.9 × 5.6 × 4.2 m | 5,952 | 3,691 · 1,526 · 613 |
| `Giant Scoop Splat` | The end | 7.9 × 7.4 × 2.2 m | 5,899 | 3,603 · 952 · 494 |
| `Giant Scoop Blob` | One blob to throw around when it bursts | 0.5 m | 120 | 56 · 20 · 12 |

Metres, Z up, the front with the flag looks along −Y. All origins are on the ground in the middle, so the stages swap in place. Materials: `Ice cream`, `Waffle` and `Scoop flag`, painted in the points, in `Dye`. No textures. It stops no car.

## In the game

**The surfers** play `Surfer_Tug` from [`road-items`](../../road-items), without boards, facing the middle, about 0.4 m from the side as at the handbag. The scoop gets smaller, so they move closer:

| Stage | Show it while this much health is left | Distance from the middle |
|---|---|---:|
| 1 | 100 to 66% | 1.95 m |
| 2 | 66 to 33% | 1.75 m |
| 3 | 33 to 0% | 1.2 m |

1. **Drop:** let stage 1 fall from 6 m behind the truck. On landing, squash it to 75% height for 0.1 seconds. Turn the front to the camera, up to about 25° off.
2. **While they pull:** tilt it 4° left and right around its origin, two pulls every 24 frames, like the clip. In stage 3 make it 9°.
3. **Next stage:** swap the mesh and let it jump from 110% to 100%. Throw 3 blobs.
4. **Burst:** hide stage 3, let the splat grow from 20% to 100% in 0.12 seconds and throw about 12 blobs. Everybody within `TrickRadius` falls over: `Wipeout_A` to `_C`. The splat stays 4 seconds, then it sinks 0.6 m.

**On slopes** lift every point by the height of the ground below it, as with the [crater](../belly-flop-crater). So the scoop stays upright. The puddles go 0.6 m into the ground. In 500 random places per map, the ground showed through the puddle in 2 to 4%, mostly beside ledges.

**For the F1 menu:** a button "drop a scoop here", one button for each stage and the burst, how long it lasts, how many can pull, and the number of blobs.

## Build it again

```
python build.py
python check.py
python ../photo.py scoop 100 40 work
```

**Not done:** Unreal is not tested. There are no bones, the game does all the movement. Hands don't hold on to the ice cream exactly. Stages 1 and 2 are a little over 8,000 triangles, because the flag's letters are real shapes.
