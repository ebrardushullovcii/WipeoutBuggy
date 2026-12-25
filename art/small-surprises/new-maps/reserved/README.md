# Reserved

Unsinkable 7 · 10 seconds · Four deck towels turn sunbathers into bowling pins.

![Reserved from the driving camera](drive.jpg)
![Reserved at the bumper](touch.jpg)

[Blender scene](reserved.blend) · [GLB for the prop baker](reserved.glb) · [Paint](reserved-paint.png) · [Source](../source/reserved.py) · [Build and check](../source/README.md)

| Piece | Near | Middle | Far |
| --- | ---: | ---: | ---: |
| `DeckRollCoral` | 2,448 | 760 | 388 |
| `DeckRollPool` | 2,448 | 760 | 388 |
| `DeckRollBerry` | 2,448 | 760 | 388 |
| `DeckRollSun` | 2,448 | 760 | 388 |

## Bind

```python
PIECES['reserved'] = {'DeckRoll'+c: dict(root='DeckRoll'+c+'_LOD0')
                      for c in ('Coral','Pool','Berry','Sun')}
```

Pick one colour per chair. Each origin sits on the axis at the middle of a 1.12 m roll. Local +Z points to the rider’s head. The projecting flap is on −Y. Roll the whole assembly around local Z. The GLB contains four alternatives sharing one paint, with no copied riders or furniture.

Reuse four [deck loungers](../../../map-ship/source/ship_kit.py) (`Drum • Lounger a` or `b`), scaled to 1.32 as in the pictures. Their +X is the pillow end. Place them in open space off the pool lip and keep them clear of the rail. Use ordinary surfers in `Idle` with boards hidden. To mount one, turn the chair’s frame −90° around Z so +Y now points to the pillow. From deck height move (0, 0.20, 1.31) m in this new unscaled frame, then tip −49° around local X. That is the roll’s pivot. Put the rider’s feet at local (0, 0, −0.79) in the roll.

## Play

- **0–0.4 s** · Fold each seated surfer into a towel by growing its length along local Z from 5% to full. Retain the chair transform throughout any deck lean.
- **0.4–9 s** · Sweep the bumper against each occupied chair within 1.2 m of its centre. A chair pays once. Ignore launched bundles and empty chairs.
- **Touch** · Release passenger and towel together. In 0.2 s lay the roll on its side across the travel direction, centre 0.60 m off the deck. Roll it away from the car for 0.8 s at 12 m/s, one revolution per 3.46 m. Knock over ordinary surfers in its path once apiece. Release the passenger into the usual wipeout and remove the towel.
- **9–10 s** · Unwrap remaining passengers and return their boards, steering and normal targeting. Remove temporary chairs or restore the original transforms. Nothing blocks the buggy.
