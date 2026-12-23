# The bathtub gets its water

The first surprise in the mountain half of [Pipe Dream](../../README.md). At the start a tub waits under a dry tap, next to the sign "H2O?". Just before the jump over the leak, the burst pipe swallows, and out comes the tub, with a surfer in it. The shower curtain opens like a parachute and holds for a second. He waves, looks down, gulps, and is gone. Only the duck stays in the air. Then a geyser comes up, higher than the road, with the duck on top.

![The curtain holds, for now](renders/parachute.jpg)
![The duck on the geyser](renders/geyser.jpg)

| On the way down | And if you look back |
|---|---|
| ![Close-up](renders/close.jpg) | ![Afloat](renders/afloat.jpg) |

## What's in here

| File | What |
|---|---|
| `bathtub.blend` | `Pipe Tub` with its bones and two clips. The water, the geyser and the pipe's bulge are part of it |
| `bathtub-lods.blend` | Three lighter versions, `LOD1` to `LOD3`, on the same bones |
| `surfer-bathtub.blend` | Kip with the surfer's two clips. All surfers share these bones, so anyone can take the bath |
| `bathtub.json` | Where it goes, when it starts, and the seconds for sounds |
| `source/` | The scripts that make all of it. `python package.py`, then `python check.py` |

Metres, Z up, front facing −Y, 30 frames a second. Color is painted into the layer `Dye`, there are no textures.

| | |
|---|---|
| Tub | 2.9 × 5.3 m as built, a third bigger in the air so you can read it from 50 m. "H2O!" on the end you see |
| Triangles, near to far | 38,734 / 19,367 / 8,517 / 4,149 |
| Bones | `root`, `tub`, `seat`, `suds`, `duck`, `bundle` (the rolled-up curtain), `chute`, `lip`, `bulge`, `burst`, `splash`, `ring` |

## Place

The origin is the middle of the pipe's mouth, and −Y is where the pipe points. `place` in `bathtub.json` has the position and yaw in the space of `race-canyon.blend`. The race's own broken pipe end stays. `lip` is a sleeve over it that shakes and spits.

Put the surfer on the bone `seat` with the turn and size from `seat` in `bathtub.json`. He has to take the bone's scale too, because the tub comes out small and grows.

## Clips

| Clip | Frames | Use |
|---|---:|---|
| `Tub_Launch` with `Tub_Rider_Launch` | 1–151, once | Everything from the bulge to the tub floating in the gorge |
| `Tub_Float` with `Tub_Rider_Float` | 1–61, loop | Afterwards, until the race is over |

Start both on the same frame. Hide the tub before, because the bulge is already there on the second frame. Hidden parts are scaled to almost nothing.

| Second | What happens |
|---:|---|
| 0 | The bulge comes down the pipe |
| 0.5 | Water bursts out, the tub right behind it |
| 1.2 | The tub hangs in the air, the curtain opens |
| 2.1 | He looks down |
| 2.5 | He falls, the duck doesn't |
| 3.0 | Splash. The geyser is at its highest at 3.4 |
| 5.0 | Afloat, feet up, as if it had been planned |

## When it starts

Once per race, for the first car: **3.7 seconds before it reaches the lip** of the jump at station 1745, that is its speed × 3.7, but at least 55 m and at most 95 m before it. Measure along the way the car is on. The shortcut Open Pipe ends 44 m before the lip, so cars in it start the tub while they're still in the pipe, and they see it too.

It has no collision. Everything above the road stays at least 13 m left of its middle, outside the lane of the jump.

## Worth adding to the F1 menu

- Set off the bathtub now
- Bathtub: on or off
- Seconds before the jump: 3.7
- Who takes the bath: Kip, or any other surfer
- Size: 1

## What was checked

`check.py`: both files go through a GLB and come back the same, the loops close, the launch goes over into the float without a jump, nothing sticks out of the pipe before the mouth, he stays inside the tub, and you only see front faces on all four versions. The pictures use the game's camera, 6.6 m behind and 2.9 m above the car, at 95 km/h. It has not been in Unreal yet.
