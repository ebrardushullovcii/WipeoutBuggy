# Goose Control

Lost Luggage International · 15 seconds · Steal a flight of five ordinary surfers.

![Goose Control from the driving camera](drive.jpg)
![Goose Control at the bumper](touch.jpg)

[Blender scene](goose-control.blend) · [GLB for the prop baker](goose-control.glb) · [Paint](goose-control-paint.png) · [Source](../source/goose_control.py) · [Build and check](../source/README.md)

| Piece | Near | Middle | Far |
| --- | ---: | ---: | ---: |
| `GooseMarshal` | 6,548 | 3,140 | 954 |
| `CardboardWings` | 772 | 684 | 148 |

## Bind

```python
PIECES['goose-control'] = dict(GooseMarshal={}, CardboardWings=dict(root='CardboardWings_LOD0', shadow=0))
```

The ground marshal faces −Y and stands 4.06 m tall. Keep him distinct from the mounted car hunter. The wands span 4.97 m at rest. The 3.38 m wings are one rigid accessory. Use the existing ordinary surfers and hide their boards while flying. Parent the accessory to the runner’s root, aligned forward, at (0, 0, 1.01) m. The harness is built into the wings. Leave their normal running clip and combat active.

## Play

- **0–1 s** · Place the goose on open tarmac by a populated approach, facing the car. Put wings on up to five nearby ordinary runners. Stay off the belt buttons. No waiting for a plane.
- **1–14.4 s** · Loop `Marshal_Idle` (1.2 s) while the flight runs behind him. Sweep the buggy against two 1 m ground discs centred at local (±2.1, −0.16, 0), beneath the orange wands.
- **First pass** · Disable both triggers, play `Marshal_Clear` (0.6 s) and turn the flight to follow the buggy. Hold that target for the remainder of the 15 s. Towers can hit the pilots as usual. Clear the marshal at the end of his salute.
- **15 s** · Take the wings off surviving pilots, show their own boards again and let them pick targets normally. Remove the goose if still present. No penalty for driving past.
