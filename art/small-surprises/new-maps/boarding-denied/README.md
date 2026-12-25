# Boarding Denied

Lost Luggage International · 12 seconds · Launch a jammed stack through a crowd.

![Boarding Denied from the driving camera](drive.jpg)
![Boarding Denied at the bumper](touch.jpg)

[Blender scene](boarding-denied.blend) · [GLB for the prop baker](boarding-denied.glb) · [Paint](boarding-denied-paint.png) · [Source](../source/boarding_denied.py) · [Build and check](../source/README.md)

| Piece | Near | Middle | Far |
| --- | ---: | ---: | ---: |
| `CarryOnGate` | 2,404 | 1,188 | 388 |
| `JammedRed` | 1,832 | 808 | 222 |
| `JammedBlue` | 1,832 | 808 | 222 |
| `JammedGold` | 1,832 | 808 | 222 |

## Bind

```python
PIECES['boarding-denied'] = dict(CarryOnGate={}, **{'Jammed'+c: dict(root='Jammed'+c+'_LOD0') for c in ('Red','Blue','Gold')})
```

Use a portable scanner on open apron near a lane. The map’s [security gate](../../../map-airport/look/pieces.py) is 25 m wide and marks the race exit, so keep that route clear. The portable gate is 4.93 m wide and faces −Y. Each oversize board pivots at its centre and extends 3.71 m either way on X. Assemble them relative to the gate.

| Name | Centre in metres | Rotation around local Y |
| --- | --- | ---: |
| JammedBlue | −0.43, −1.23, 0.755 | −7.45° |
| JammedRed | 0.45, −1.57, 1.253 | 6.30° |
| JammedGold | −0.22, −1.94, 1.824 | −8.02° |

## Play

- **0–0.4 s** · Raise the scanner, with an ordinary runner peering out from behind the pile. Loop `Gate_Spin` (0.6 s). All other runners keep moving. Hide the helper's normal board until the stack comes loose.
- **0.4–11 s** · Sweep the car against the stack footprint (8.3 × 1.2 m around Y −1.59). Ignore the posts. The first hit launches all three. Release the runner and restore the board.
- **Touch** · Send the boards away from the hitting side, fanned at −16°, 0° and 16°. Sweep each long edge along its path for 0.8 s at 24 m/s. Give each ordinary surfer caught one wipeout, even across overlapping paths. The boards pass through the posts and never hurt the buggy.
- **12 s** · Remove all pieces, releasing the runner even on a miss.
