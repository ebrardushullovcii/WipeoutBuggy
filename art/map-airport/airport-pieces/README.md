# The airport's own small models

![Suitcases, belt arrows, the button in its two states, a pigeon and a mole](renders/all.jpg)

What the airport's trick shows and what only lives there. [docs/map-pieces.md](../../../docs/map-pieces.md) says how it gets into the game, `Game/Tools/pieces/Airport.py` is the list.

| Piece | What it is | Triangles |
|---|---|---:|
| `Suitcase_1` to `_5` | What falls out of Flight 9: a hard shell with stickers, a trunk, a beach bag that is too full, one closed by sitting on it, one tied up with rope. 2.1 m wide, their origin is their middle, because they tumble | 992 to 1,492 |
| `Belt_Arrow`, `Belt_Arrow_Back` | Yellow runs to the tank, red runs back. 6 m wide, flat on the belt | 40 |
| `Button_Base`, `Button_Ready`, `Button_Rest` | The floor plate, and the cap in red or in grey while it rests | 1,436 and 1,314 |
| `Pigeon` | Neck pillow, sleep mask, hand luggage. Clips `Pigeon_Walk`, `Pigeon_Idle`, `Pigeon_Fly` go round | 4,370 |
| `Mole` | Ground crew: hi-vis vest, ear defenders and a mug. Clips `Mole_Up`, `Mole_Idle`, `Mole_Down` | 3,788 |
| `Mole_Hill` | Its hill with a traffic cone | 1,210 |

All of them share one 512 picture, `airport-pieces-paint.png`, so they are one paint. The import makes the lighter versions. Metres, Z up, front is −Y, 30 pictures a second.

## Make it again

```sh
blender -b --factory-startup -P build.py            # the .blend, the .glb and the picture
python pictures.py out.jpg Pigeon:Pigeon_Fly:0.1    # a quick look. NICE=1 for better light
```
