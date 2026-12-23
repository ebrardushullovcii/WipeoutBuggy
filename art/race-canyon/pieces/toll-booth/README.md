# The dam's toll booth

The third surprise in the mountain half of [Pipe Dream](../../README.md). The guard of the dam has a second job, and he does it the same way. His sign says "GUARD: ASLEEP". When the first car comes, the bubble at his nose pops, he jumps up, the sign turns to "GUARD: AWAKE", and he salutes, the wrong way. From behind you see that his uniform is only a front. Then the first car goes through the barrier, which is made of paper. One scrap lands on his cap. He keeps saluting until he falls asleep again, and the sign turns back.

![Stop! 1 shell](renders/stop.jpg)
![Nobody paid](renders/torn.jpg)

| Before | When you come | From the other side |
|---|---|---|
| ![Asleep](renders/asleep.jpg) | ![The salute](renders/salute.jpg) | ![Still saluting](renders/after.jpg) |

## What's in here

| File | What |
|---|---|
| `toll-booth.blend` | `Toll Booth`, with the guard and the sign in it, and `Toll Paper`, the barrier. Each with its own bones and clips |
| `toll-booth-lods.blend` | Three lighter versions of each, `LOD1` to `LOD3`, on the same bones |
| `toll-booth.json` | Where both stand, when the clips start, and the seconds for sounds |
| `source/` | The scripts that make all of it. `python package.py`, then `python check.py` |

Metres, Z up, fronts facing −Y towards the cars, 30 frames a second. Color is painted into the layer `Dye`, there are no textures.

| Piece | Size | Triangles, near to far |
|---|---|---:|
| `Toll Booth` | 8.0 × 6.5 m, 8.4 m high with the sign. The guard is 5 m tall with his cap | 16,397 / 8,197 / 3,265 / 1,297 |
| `Toll Paper` | 26.3 m wide with its posts, 4.2 m high | 3,687 / 2,705 / 2,097 / 2,097 |

## Clips

| Clip | Frames | Use |
|---|---:|---|
| `Toll_Sleep` | 1–91, loop | He breathes, the bubble grows and shrinks, the Zs rise |
| `Toll_Wake` | 1–211, once | From the pop to sleeping again. Starts and ends in the first frame of `Toll_Sleep` |
| `Toll_Paper` | 1–61, loop | The barrier moves a little in the wind |
| `Toll_Paper_Burst` | 1–61, once | It flies apart between the letters |
| `Toll_Paper_Torn` | 1–61, loop | The two ends still hang on their posts. For the rest of the race |

## What the game does

1. Put both at their places from `toll-booth.json`, playing `Toll_Sleep` and `Toll_Paper`. The barrier's place is the middle of the road at station 1831, with a small `roll`, because the road leans there.
2. 2.1 seconds before the first car reaches the paper, that is its speed × 2.1 before station 1831: `Toll_Wake`, then `Toll_Sleep`.
3. When the front of the first car touches the paper: `Toll_Paper_Burst`, then `Toll_Paper_Torn`. It works wherever the car goes through. The scraps fly to both sides, and after a third of a second nothing is in front of the driver.

The paper has no collision and takes no speed. The posts stand outside the road, the booth 1.1 m beside it. If the booth should be solid, use a box from (−3.65, −3.92) to (4.35, 2.61) in its own space, 8 m high.

The road climbs here, and after the jump over the leak you land in the dip in front of it. So you look straight up at the booth.

## Worth adding to the F1 menu

- Wake the guard now
- New paper: put the barrier back
- Toll booth: on or off
- Seconds before the paper when he wakes up: 2.1

## What was checked

`check.py`: both files go through a GLB and come back the same, all clips join without a jump, his feet stay above the boards, the paper is wider than the road and out of the driver's way after ten frames, the booth stands beside the road with its legs in the ground, and no version shows the back of a face. The pictures use the game's camera at 95 km/h, and the dam's finished plants. It has not been in Unreal yet.
