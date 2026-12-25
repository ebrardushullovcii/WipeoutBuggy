# Crater Mice

Moon Beach · 18 seconds · Three thieves, 10 XP each.

![Crater Mice from the driving camera](drive.jpg)
![Crater Mice at the bumper](touch.jpg)

[Blender scene](crater-mice.blend) · [GLB for the prop baker](crater-mice.glb) · [Paint](crater-mice-paint.png) · [Source](../source/crater_mice.py) · [Build and check](../source/README.md)

| Piece | Near | Middle | Far |
| --- | ---: | ---: | ---: |
| `CraterMouse` | 6,482 | 2,896 | 950 |
| `MouseBurrow` | 1,144 | 528 | 340 |

## Bind the two pieces

```python
PIECES['crater-mice'] = dict(CraterMouse={}, MouseBurrow=dict(root='MouseBurrow_LOD0', shadow=0))
```

Put both origins on the cheese at the centre of the hole. Keep the burrow level with the local ground. Face the mouse toward the approaching car when it first comes up. The rim is 3 m across. The aerial reaches 3.51 m and the curling tail sticks out 2.04 m to the right. Neither prop blocks the car. The hole is a shallow solid cap, so the map needs no cut.

## Play

- **0–0.4 s** · Set three burrows on a clear stretch near the buggy, at least 6 m apart. Bring each mouse up from 3.75 m below its rim, staggering the starts by 0.2 s. Keep them off the edge, kickers and steep banks.
- **Until 17.4 s** · Loop `Mouse_Idle` (1.6 s, frames 1–49). Offset the three loops by a third each. The helmet nods, the cheese comes up and the tail curls. Repeat the first frame only once across the seam.
- **Bumper** · Sweep the buggy footprint against a 1.1 m disc centred on the burrow. On the first overlap disable that mouse’s trigger, award 10 XP and play `Mouse_Bonk` once (0.6 s, frames 1–19). The helmet squashes at 0.13 s. By 0.6 s the whole mouse is underground. The clip includes the dive, so keep its world origin still. Remove both pieces.
- **17.4–18 s** · Unclaimed mice slip straight down 3.75 m without the squish or XP. Clear the burrows. Leave the rest of the fight alone.
