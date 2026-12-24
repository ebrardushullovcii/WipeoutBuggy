# The sneaking forest

The second surprise in the mountain half of [Pipe Dream](../../README.md). In the long bend after the entrance to Open Pipe, five firs in board shorts tiptoe along the road. When they see you, they freeze, one foot in the air, and shut their eyes: if they can't see you, you can't see them. When you still come closer, they run. Behind the next hill they plop down, and they have always been trees. Only drivers who skip Open Pipe meet them.

![They sneak](renders/sneak.jpg)
![They freeze](renders/freeze.jpg)
![They run](renders/run.jpg)
![From the driver's seat](renders/from-the-car.jpg)

## What's in here

| File | What |
|---|---|
| `sneaking-forest.blend` | Three firs that share one set of bones and clips |
| `sneaking-forest-lods.blend` | Three lighter versions of each, `LOD1` to `LOD3`, on the same bones |
| `sneaking-forest.json` | Who sneaks where, how fast, and at which distances they freeze and run |
| `source/` | The scripts that make all of it. `python package.py`, then `python check.py` |

Metres, Z up, walking towards −Y, 30 frames a second. The crowns are the [finished firs](../../../plants-dam/README.md) with their own lighter versions, so a planted sneaky fir looks like any other. Color is painted into the layer `Dye`, there are no textures.

**The material `Fir leaves two-sided` has to be two-sided in the game**, like the plants' own, because the crowns are thin leaves. All others are drawn from the front only.

| Fir | Triangles, near to far |
|---|---:|
| `Sneaky Fir Flowers`: red shorts with flowers, barefoot | 9,682 / 3,932 / 1,575 / 518 |
| `Sneaky Fir Stripes`: striped shorts and flip-flops | 7,578 / 3,024 / 1,225 / 394 |
| `Sneaky Fir Kid`: yellow shorts, a swim ring with a duck, always last | 8,722 / 3,526 / 1,450 / 473 |

They are 14.4 m high on their feet. `size` in the JSON makes them 9 to 15 m. The origin is on the ground between the feet.

## Clips

| Clip | Frames | Use |
|---|---:|---|
| `Fir_Sneak` | 1–41, loop | Tiptoe, 3.4 m per loop at full size |
| `Fir_Freeze` | 1–31, once | Stops, eyes wide, looks both ways, eyes shut |
| `Fir_Frozen` | 1–61, loop | Wobbles on one foot, and peeks with one eye |
| `Fir_Panic` | 1–15, once | Jumps. Turn the fir to its escape between frames 4 and 13 |
| `Fir_Run` | 1–15, loop | 5 m per loop at full size |
| `Fir_Plant` | 1–31, once | One hop, the legs are gone, the trunk is back |
| `Fir_Peek` | 1–91, loop | A tree. Once per loop two eyes come out and look around |

All walking happens on the spot, and the game moves the fir. With the speeds in the JSON the feet don't slide. A blend of 0.1 seconds between clips is enough.

## What the game does

Distances run along the road, from the first car on it to `station`. Cars in Open Pipe don't count.

1. Before that, the firs stand hidden or in `Fir_Peek` at `start`.
2. Closer than `sneak_at` (132 m): each one walks from `start` in the direction `sneak_yaw`, at `sneak_speed`.
3. Closer than `freeze_at` (64 m), each one `late` seconds later: `Fir_Freeze`, then `Fir_Frozen`. The kid notices last.
4. Closer than `panic_at` (37 m), after half of `late`: `Fir_Panic`, then `Fir_Run` straight to `run_to` at `run_speed`, then `Fir_Plant`, and `Fir_Peek` for the rest of the race.

Heights come from the ground. `state` in `source/act.py` has these rules as code. The firs have no collision. No foot comes closer than 4 m to the edge of the road.

## Worth adding to the F1 menu

- Set off the sneaking forest now
- Sneaking forest: on or off
- Distance where they freeze: 64 m
- Distance where they run: 37 m
- How many: 0 to 5
- Size: 1

## What was checked

`check.py`: both files go through a GLB and come back the same, the loops close, no foot slides or goes into the ground, a planted fir covers the finished one, and at 54, 95 and 130 km/h no fir runs into another, into a plant, onto the road or up a slope steeper than 38 degrees. Seen from anywhere, no version shows holes. The pictures use the game's camera at 95 km/h, and the dam's finished plants. It has not been in Unreal yet.
