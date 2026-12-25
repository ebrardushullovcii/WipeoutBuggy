# Return to Sender

Crop Circle County · 12 seconds · One airborne cow, 40 XP for a clean return.

![Return to Sender from the driving camera](drive.jpg)
![Return to Sender at the bumper](touch.jpg)

[Blender scene](return-to-sender.blend) · [GLB for the prop baker](return-to-sender.glb) · [Paint](return-to-sender-paint.png) · [Source](../source/return_to_sender.py) · [Build and check](../source/README.md)

| Piece | Near | Middle | Far |
| --- | ---: | ---: | ---: |
| `ReturnCow` | 4,504 | 2,140 | 810 |
| `ReturnSaucer` | 3,672 | 2,100 | 1,554 |
| `CowTarget` | 888 | 496 | 376 |

## Pieces

```python
PIECES['return-to-sender'] = dict(ReturnCow={}, ReturnSaucer=dict(root='ReturnSaucer_LOD0'), CowTarget=dict(root='CowTarget_LOD0', shadow=0))
```

The map's `UFO` already contains the cow as part of its mesh. Temporarily hide that instance and `UFO • light` together. Use `ReturnSaucer` in their place. The generator calls the same [county UFO builder](../../../map-corn/look/county.py) with its three judges, removing the fixed cow and the long beam. Its flying size is 7.29 m across, at 27% of the original. The judges face −Y. At the original mooring use scale 1/0.27 and add 90° to the original Blender heading. Restore both map instances on every exit.

The saucer origin is the centre of the disc. The cow pivots about her belly, hooves 1.41 m below. Face her muzzle toward the approach, with the long side across the road. The target origin is ground centre. The mint ring has radius 2.08 m. These are visual pieces with no blocking collision.

## Play

- **0–2 s** · From the first crop circle (−134, 200, 36 m above the field) bring the saucer down to 6 m above a clear lane near the car, easing to flying size. Keep the cow under the disc, looping `Cow_Float` (1.6 s). Put the target on the ground below her.
- **2–10 s** · Let the cow bob at 4 m, then fall to a belly height of 1.45 m at seconds 4, 7 and 10. Give each descent 1 s. Bounce her back up over 0.6 s after a miss. Leave the ring on the ground throughout.
- **Touch** · Sweep the car through the ring during the final 0.5 s of any descent. Pay 40 XP once, retire the target and place her hooves on the roof. Play `Cow_Bounce` once (0.4 s). Keep the belly high enough for the hooves as she compresses. At 0.2 s send her straight back up to the disc in 0.7 s. Travel is external to the clip.
- **Exit** · Fly home immediately on success, or after the last miss. Restore the map by 12 s. No damage or lost speed on a miss.
