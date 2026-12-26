# Tiny at the airport: OVERSIZE BAGGAGE

![Fresh, cracked, burst open, blocking, going down, and from behind](renders/oversize.jpg)

The board giant comes back halfway through the airport. He never got on a plane, because he doesn't fit into anything. So his board is now an enormous suitcase.

Same giant, same skeleton, same moves, same fight. Only the board and the whistle go, and these come:

| Step | What you see | Triangles, coast | At the airport |
|---|---|---:|---:|
| 0 | A suitcase as tall as he is, with a strap, wheels and a sticker that says OVERSIZE BAGGAGE | 61,622 | 64,107 |
| 1 | Parcel tape, and a sock looks out | 59,860 | 64,455 |
| 2 | The lid is gone. Everything he packed swells out, his spare trunks hang over the edge | 58,438 | 63,050 |
| 3 | Both halves fly off in Wipeout, and he surfs the big one | 61,834 | 67,161 |

In every step he also wears a neck pillow, a luggage tag (TINY, 1.2 T) and a paper loop on his wrist. **The gull on his head wears the captain's cap.** The KICK ME note and his sunburned back stay as they are, because that's where you have to hit him.

## How it is made

- `tiny-airport.blend` holds only the new parts. `Game/Tools/boss_clothes.py` says which boss they go on and what he takes off. The giant's own file in [bosses](../../bosses/README.md) isn't touched.
- The case hangs on the board's two bones and fills the same space, up to 9 cm thicker in front. The lid snaps off exactly where the board did.
- Solid parts take the nearest colour in the giant's own picture, at most 4% off. No new paint, no new picture, no extra draw call.
- While he blocks, he peeks over the handle.

Not checked yet: how it looks in the game's own light.

## Rebuild

```sh
blender -b --factory-startup -P source/oversize.py
```

Then `Game/Tools/Import-Clothes.ps1`. In the game: F1, "Newer enemies", "The boss who comes back halfway wears new clothes" switches it on and off, and the boss page brings him.
