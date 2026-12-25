# Hot Buttered

Crop Circle County · 16 seconds · Pop three cobs to knock down nearby surfers.

![Hot Buttered from the driving camera](drive.jpg)
![Hot Buttered at the bumper](touch.jpg)

[Blender scene](hot-buttered.blend) · [GLB for the prop baker](hot-buttered.glb) · [Paint](hot-buttered-paint.png) · [Source](../source/hot_buttered.py) · [Build and check](../source/README.md)

| Piece | Near | Middle | Far |
| --- | ---: | ---: | ---: |
| `HotEar` | 3,496 | 1,982 | 1,208 |
| `ButterFlake` | 554 | 180 | 160 |

## Bind

```python
PIECES['hot-buttered'] = dict(HotEar={}, ButterFlake=dict(root='ButterFlake_LOD0', shadow=0))
```

Plant `HotEar` at ground level. Its red kernels stick out over the field. The leaves reach about 1.4 m from the stem. The pale flake is a single closed-lobe mesh sharing the cob’s paint. Its origin is the buttery centre. Rotate and reuse the same flake for the burst. Use the existing crowd’s wipeout and keep the popcorn weapon separate.

## Play

- **0–0.4 s** · Grow three cobs out of unflattened rows beside a lane, 7 m apart or more. Loop `HotEar_Idle` (0.8 s) offset per ear. Keep ordinary lane flattening active beneath the props.
- **0.4–15.2 s** · Sweep the tyre footprint within 1.05 m of a stem. Each cob can pop once. Do this check before flattening removes the crop.
- **Touch** · Play `HotEar_Pop` (0.4 s). At 0.13 s knock down ordinary surfers within 4 m and spawn up to eight `ButterFlake` instances from 1 m above the stem. Send them 1–2 m outward on arcs peaking 1–3 m above ground, shrinking in the last 0.15 s. Remove flakes at 0.8 s. The burst costs no speed and leaves no projectile behind.
- **15.2–16 s** · Sink untouched cobs into their rows. Release all event pieces, leaving the lane in its normal state.
