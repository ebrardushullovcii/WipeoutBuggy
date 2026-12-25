# Mint Condition

Moon Beach · 10 seconds · Twang five ordinary surfers back up the road.

![Mint Condition from the driving camera](drive.jpg)
![Mint Condition at the bumper](touch.jpg)

[Blender scene](mint-condition.blend) · [GLB for the prop baker](mint-condition.glb) · [Paint](mint-condition-paint.png) · [Source](../source/mint_condition.py) · [Build and check](../source/README.md)

| Piece | Near | Middle | Far |
| --- | ---: | ---: | ---: |
| `MintBox` | 812 | 672 | 232 |
| `MintStrand` | 60 | 40 | 24 |
| `MintPick` | 1,224 | 648 | 144 |

## Bind

```python
PIECES['mint-condition'] = dict(MintBox={}, MintPick=dict(root='MintPick_LOD0'), MintStrand=dict(root='MintStrand_LOD0', shadow=0))
```

Use the Big Cheese’s own grin and teeth. They are [raised terrain](../../../map-moon/source/land.py), 13 m across the top, not loose props. The first two tooth centres are on the 196 m grin arc around (0, 40) at −108° and −85°. Sample the actual ground. Put the trap on a clear stretch in the gap near the first tooth, with +Y away from the approach. Run two decorative leads from the box and pick out to the neighbouring tooth shoulders. Split long leads at bends to follow the ground.

Set the ground pivots of `MintBox` and `MintPick` 4.8 m to either side of the midpoint. The open box feeds out at local (0.76, 0, 2.38) and the pick eye is at (0, 0, 1.82). `MintStrand` is a solid tube from X 0 to 1 m. Place its origin at the first endpoint, aim +X at the second and scale only local X by their distance in metres. Reuse it for each half of three horizontal runs between the props, 1.05–1.55 m above the ground. Keep collision off.

## Play

- **0–0.4 s** · Play `Mint_Open` once and hold its last frame. Draw the strands and gather up to five ordinary surfers behind them. Space them 1.53 m apart in `Idle` with boards hidden.
- **0.4–9 s** · Sweep the bumper across the segment between the box and pick. On the first pass, pull the three midpoints 2.2 m away from the car over 0.16 s. Return the midpoints in 0.12 s and hide the strands.
- **Release** · As the string snaps, fling the trapped runners 10 m back along their route over 0.65 s, with a 1.5 m hop and a wipeout. Restore their boards and let survivors resume. Keep the buggy moving.
- **10 s** · Withdraw the kit. On a miss release everyone in place.
