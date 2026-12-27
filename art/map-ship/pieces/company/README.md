# Who else is on board

![The band, the buffet, its queue, a curler, the umbrella and the counter's flap](renders/company.jpg)

Only to look at. Nobody here attacks, blocks the way or counts for anything.

| Model | What it does | Triangles |
|---|---|---:|
| `Quartet` | Four players in a lifeboat that drifts in the open pool. They play a waltz, and a faster one when the deck leans or a car comes. They never stop. A car pushes the boat, which has no walls | 16,813 |
| `Buffet`, `Queue_Sign` | QUEUE STARTS HERE SINCE 1987. The back says NO, HERE | 1,148 and 2,197 |
| `Guest_Robe`, `Guest_Ring`, `Guest_Hat`, `Guest_Camera` | Queue for it on the sun deck behind the port gangway. Every 14 seconds the first one is sent to the end. When a car comes they wave their arms, step aside and stay out of each other | 2,262 to 3,224 |
| `Sweeper` | Two of them sweep the deck in front of the Ice Cube, with great care | 3,092 |
| `Ice_Umbrella` | The Ice Cube comes down under it, 50 m above the deck, so you see it from the stern too. Its olives sit on the ice, so it [doesn't seem to float](renders/umbrella.jpg) where the pale cube fades into the sky (before on the left) | 1,552 |
| `Counter_Flap` | The counter on the funnel turns over after every wave: from 0 to 0 | 190 |

All of them use the small paint that the ship's own models share, `../source/paint.py`. Each has one level of detail, like the other models of the maps. The guests are left out when the car is more than 260 m away.

## Weak spots

- The quartet has no music of its own yet.
- The guests' arms are stiff, like toys.

## Rebuild

```sh
python source/build.py          # Blender as a Python module. Writes company.blend and company.glb
python source/look.py           # the picture
```

Then `Game/Tools/Import-Pieces.ps1 -Map Ship`. `Game/Source/WipeoutBuggy/ShipCompany.h` runs them.
