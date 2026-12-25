# Abandon Pool!

Unsinkable 7 · 14 seconds · Bring the missing duckling back for 30 XP.

![Abandon Pool! from the driving camera](drive.jpg)
![Abandon Pool! at the bumper](touch.jpg)

[Blender scene](abandon-pool.blend) · [GLB for the prop baker](abandon-pool.glb) · [Paint](abandon-pool-paint.png) · [Source](../source/abandon_pool.py) · [Build and check](../source/README.md)

| Piece | Near | Middle | Far |
| --- | ---: | ---: | ---: |
| `PoolCaptain` | 5,188 | 2,400 | 826 |
| `PoolDuckling` | 4,268 | 1,864 | 650 |

## Bind

```python
PIECES['abandon-pool'] = dict(PoolCaptain={}, PoolDuckling={})
```

Both pivot on the deck at the middle of the belly and face −Y. Use 1.63 scale for the captain, 1 for each of four ducklings. Allow 3.8 m of clear deck for the captain and 2.3 m for a duckling. Use three instances for the line, plus a fourth facing the buggy. Keep all five on the moving deck next to the pool, out of the rail and the ice trough.

## Play

- **0–1 s** · Lead the line away from the pool ladder. Loop `Captain_Idle` (1.2 s) and `Duckling_Idle` (1 s) at staggered phases. Space the first duckling 3.6 m behind the captain, the others 2.8 m apart. Leave the fourth 5 m to one side looking lost.
- **1–12.6 s** · Walk the line at 2 m/s along the pool. Sweep only the stray’s float, 1.14 m from centre, against the car. No steering or speed change.
- **Touch** · On the first nudge, end the trigger. Hop the stray into the last slot in 0.6 s, peaking 0.7 m above the deck. Award 30 XP as it lands and play `Captain_Salute` (0.8 s). Resume the idle if the group stays visible.
- **14 s** · Clear all five, with no reward or penalty on a miss.
