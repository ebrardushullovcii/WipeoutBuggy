# Three tank hats from the ski valley

**Models by an agent, 26 December 2026.** They're won on this map, like the [nine others](../../tank-hats/README.md) on theirs.

![The three hats](renders/hats.jpg)

| Hat | What you see | How you win it | Size, W × D × H in m | Triangles |
|---|---|---|---|---|
| `Hat_FonduePot` | Upside down, and the cheese runs out below. Two forks and a piece of bread are still in it | Knock 5 surfers out of the chairlift in one round | 17.9 × 14.8 × 16.3 | 2,240 |
| `Hat_SnowmanHead` | A small copy of the one that rolls through the valley | Let 30 surfers stick to the snowman's head | 12.2 × 16.4 × 17.7 | 3,186 |
| `Hat_SnowyPeak` | A whole mountain with a hut, and somebody who came down the wrong side | Bury 80 surfers under avalanches in one round | 14.0 × 14.5 × 15.5 | 1,245 |

- **Bones, clip and origin** are like the other nine: `Root` and `Hat`, and `Hat_Bounce` with 30 frames, so they sit in the same three places.
- **Icons** are in [`art/tank-hats/icons`](../../tank-hats/icons), called `ski-…`.
- Goals and texts are rows in `data/tank_hats.csv`, and `SkiTrick.cpp` counts them.

`.\Import-Pieces.ps1 -Map Ski` brings the models in, `.\Import-Art.ps1 -Only screens` the icons. To look at them, pick one for the tank in F1 or in the garage.

```bash
python build.py pictures           # ski-hats.blend and the picture
python icons.py                    # the three icons
blender -b --factory-startup -P ../../../Game/Tools/export_pieces.py -- ../.. --beside Ski    # ski-hats.glb
```

**Weak spots:** the clearance to the wave, the duck and the lifebuoy wasn't measured for these three, only their size compared. The snowman's head and the fondue pot are as high as the tallest of the nine, the ice cream.
