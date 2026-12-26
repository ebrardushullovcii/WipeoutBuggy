# King Kelvin in the security line

![Four moments: dressed, without the first crown, without the cape, and with only the last crown left](renders/line.jpg)

The gate beeps, so he takes off his crown, then his cape, then another crown. There's a third one below, and that one stays on. So it beeps forever.

| Piece | What it is | Size | Triangles |
|---|---|---|---:|
| `King` | King Kelvin, small enough to stand in line. Clips `King_Line` (14 s, loop) and `King_Bonk` (1.8 s, over and up again) | 2.9 × 2.8 × 4.8 m | 14,888 |
| `Security_Gate` | The gate with its crossed-out crown | 4.1 × 1.3 × 5.2 m | 1,596 |
| `Security_Table` | Rollers, the tray, and a rubber duck that somebody had to leave there | 1.5 × 2.6 × 1.4 m | 932 |

One picture and one paint for all three. Metres, Z up, front is −Y. The gate stands 3.6 m to his left and the table 2.35 m to his right. The import makes the lighter versions. No shape comes from the paint or the UVs.

Rebuild: `blender -b --factory-startup -P art/map-airport/airport-king/build.py`. `airport-king.glb` is in Git, because the import on the PC doesn't start Blender.
