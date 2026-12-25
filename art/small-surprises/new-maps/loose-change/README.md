# Loose Change

Off-Piste · 12 seconds · Catch up to 30 XP under the moving chair.

![Loose Change from the driving camera](drive.jpg)
![Loose Change at the bumper](touch.jpg)

[Blender scene](loose-change.blend) · [GLB for the prop baker](loose-change.glb) · [Paint](loose-change-paint.png) · [Source](../source/loose_change.py) · [Build and check](../source/README.md)

| Piece | Near | Middle | Far |
| --- | ---: | ---: | ---: |
| `LiftSnag` | 1,316 | 722 | 324 |

## Bind

```python
PIECES['loose-change'] = dict(LiftSnag={})
```

Use three instances on one existing [Chair float](../../../map-ski/look/lifts.py). The chair faces +X. Its lower yellow footrest runs along Y at X 0.95 and Z −0.72. Put the clasp origins on that bar at (0.95, −1, −0.72), (0.95, 0, −0.72) and (0.95, 1, −0.72). Turn the binding frames +90° about Z relative to the chair, so the skis point forward. The seat stays on its own path. At the masts the seat is 7.9 m above snow, high enough to leave the camera. Pick a span where the snow rises toward the seat. Look for about 4–5 m of clearance near the approach, for example near the bump about 210 m from the tank on the northern lift. Measure seat Z against local snow while the chair moves. The pictures show 4.14 m.

Hide the three ordinary surfers’ boards. In each clasp frame hang one surfer from the `Bindings` pivot (0, 0, −0.126) with feet offset a further −0.071 on Z. Rotate the rider 180° around local X, then 180° around Z so the face points forward. The ankle clips move with the chair. Either sample the binding rotation or use the local X swings below on both skier and gear. Do not add a second chair or change the rope height.

## Play

- **0–1 s** · Hook up to three runners onto the passing chair. Use their `Idle` pose, upside down. Loop `Snag_Idle` (1.2 s), with each skier 0.11 s later. The pivot swings 0.137 radians about X and 0.077 about Y, both times the sine of one cycle.
- **1–11.4 s** · Sweep the car against each clasp’s moving projection on the snow within 0.65 m plus the buggy’s half width. Ignore height. There is no jump requirement. Trigger each rider once.
- **Touch** · Play `Snag_Shake` (0.6 s), swinging about X by 0.33 × sin(πt) × sin(4πt) radians for fraction t of the clip. Award 10 XP per rider caught, using existing XP stars from the pockets to the car. Resume the sway after the shake. Total cap 30 XP.
- **12 s** · Release riders onto valid snow under the chair, restore boards and normal targeting, and remove the bindings. No penalty for missing.
