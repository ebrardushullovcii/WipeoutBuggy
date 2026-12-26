# What moves on the slopes of the ski valley

**Models by an agent, 26 December 2026.** They take the place of the plain shapes that `SkiTrick.cpp` drew for the avalanches and behind the snowman's head. How the tricks work hasn't changed.

![The pieces](renders/pieces.jpg)

[An avalanche coming down](renders/avalanche.jpg) · [A full slope](renders/crack.jpg), both in the real valley, in Blender

| Piece | What it is | Size | Triangles |
|---|---|---|---|
| `Avalanche_Front_A`, `_B` | One piece of the wall of snow, which curls over like a wave. The two take turns, each heaves in its own time, and they duck under a car that surfs on them | 12 × 12 × 6 m | 3,000 |
| `Avalanche_Lump` | Hops along in front of the wall. Casts no shadow | 1.8 m | 620 |
| `Avalanche_Catch` | Every sixth lump took something along: a fir, skis, half a sledge and somebody's legs | 4 m | 1,310 |
| `Slope_Crack` | The blue crack across the top of a full slope. Casts no shadow | 4.2 m wide | 564 |
| `Slope_Pennant` | Ten stand around a full slope, twice as big as here, so that it can be told from far away: four at the crack and three down each side. They tremble while the car is within 90 m. The sign says "SHH!" | 4.9 m high | 1,029 |
| `Head_Groove` | The trail of the snowman's head, rolled flat, with raised edges. It gets wider as the head grows | 7.4 × 9.2 m | 396 |

The snowman's own head already rolls as a model: the game takes it off the level's snowman.

- **One paint and one small picture** for everything, `../pieces/ski-colours.png`. More pieces for this map can share it: `dress()` in [paint.py](../pieces/paint.py) turns painted colours into places in it.
- **Nothing here has clips.** `SkiTrick.cpp` moves the pieces. Downhill is +X in Blender and in the game, so they don't need `FPropArt::Facing`.
- **An avalanche on a 46 m wide slope** is 6 pieces of wall and 11 lumps. The import makes lighter versions for far away.

## Get them into the game

No Blender needed. On the PC, in `Game\Tools`:

```powershell
.\Import-Pieces.ps1 -Map Ski
```

**See it:** F1 → Ski → "Start the nearest avalanche" or "Start all six avalanches". "The map's own models" switches between them and the plain shapes while you play.

## Change them

```bash
python build.py                    # writes events.blend and the shared picture
python photo.py pieces scene       # renders/
blender -b --factory-startup -P ../../../Game/Tools/export_pieces.py -- ../.. --beside Ski    # events.glb
```

**Weak spots:** seen from behind, the wall is a plain slope of snow. The snow that flies up around it is still missing.
