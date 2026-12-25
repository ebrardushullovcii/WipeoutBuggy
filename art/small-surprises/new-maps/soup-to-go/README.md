# Soup to Go

Off-Piste · 15 seconds · Reach the mug for 25% of maximum car health.

![Soup to Go from the driving camera](drive.jpg)
![Soup to Go at the bumper](touch.jpg)

[Blender scene](soup-to-go.blend) · [GLB for the prop baker](soup-to-go.glb) · [Paint](soup-to-go-paint.png) · [Source](../source/soup_to_go.py) · [Build and check](../source/README.md)

| Piece | Near | Middle | Far |
| --- | ---: | ---: | ---: |
| `SoupSkier` | 9,720 | 4,040 | 1,496 |

## Bind

```python
PIECES['soup-to-go'] = dict(SoupSkier={})
```

One moving version of the [valley’s soup dog](../../../map-ski/look/small.py), with his brown coat, white muzzle, flapping ears and red collar. Leave the stationary dogs at their picnic spots. The skis point down −Y. Place the origin between them at snow height. The tips dip 4.5 cm into the snow. The dog is 3.07 m wide across the ears and 4.44 m tall including the pompom. The cup sits ahead at (0, −1.77, 1.03).

## Play

- **0–1 s** · Start on the shoulder of an open downhill run ahead of the buggy. Face downhill. Ease up to 8 m/s.
- **1–14.4 s** · Follow the snow and arc gently across the run. Loop `Soup_Idle` (1.2 s). The dog laps the soup and wags his tail. Ground travel and banking come from the path.
- **Touch** · Sweep the buggy footprint within 1 m of the mug’s ground projection. On the first catch, restore 25% of maximum car health up to full and turn the trigger off. Play `Soup_Serve` (0.6 s). His head lifts, the cup tips forward at 0.2 s and disappears by 0.6 s. Coast off the shoulder and retire the dog. Leave speed and steering alone.
- **Miss** · At 14.4 s close the trigger and use the same last slurp without healing. Remove the dog by 15 s. He keeps the leftovers.
