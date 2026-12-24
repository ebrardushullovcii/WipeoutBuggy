# Whole towers as one mesh each

A finished tower shows 10 to 59 parts, and every kind of part and paint is a draw of its own: 19 to 73 per tower. Here all of them lie in one mesh with 1 to 3 materials. Every point knows its part, and the graphics card moves it with a small picture of where each part is right now. The game works out the same poses as before.

**State: runs in the cloud, ready to be measured on the PC.** Up close, 14 of the 15 kinds look the same as before: old and new pictures of the same moment differ visibly in less than 0.1 % of the points. Only Max Volume has 0.5 %, because the screen on it turned a page in between. The ramp tower is still missing in this check. The cloud's software graphics card can't read meshes with more than 21,845 points of this kind, so the close-up pictures were taken with a part of each tower joined. A real card reads all of it, but please have a look at a few whole towers on the PC.

## Put it in

1. `git -c core.autocrlf=false apply --3way --ignore-whitespace docs/tower-skins/hooks.patch`
2. Compile the editor, then make the meshes. They land in `Content/Art/TowerSkins`, 71 MB, in about 5 minutes, without Blender:
   `UnrealEditor-Cmd.exe Game/WipeoutBuggy.uproject -ExecutePythonScript=<repo>/Game/Tools/build_tower_skins.py -unattended -nosplash`
3. Look for `WB: OK tower skins` in the log.

## Measure it

One run switches between new and old by itself:

`-SpeedTest=towers_35+crowd_700 -SpeedCompare=TowerSkins`

By hand: `wb.TowerSkins 0` and `1`, or F1 > Speed test > "Each finished tower is one mesh".

Measured in the cloud, where the graphics card only pretends, switched live within one run. The PC decides:

| Scene | Game thread, old to new | Drawing thread, old to new |
|---|---|---|
| `towers_35` | 7.3 to 6.0 ms (± 0.4) | 5.7 to 4.6 ms (± 0.2) |
| `crowd_700`, 45 towers | 10.8 to 9.2 ms (± 0.8) | 6.2 to 4.8 ms (± 0.4) |
| `crowd_700` on the newest `perf-all` (fff76c7f) | 10.1 to 8.3 ms (± 0.9) | 6.4 to 5.0 ms (± 1.0) |

In an uncooked editor build, let the scene settle first: in the first half minute Unreal still prepares meshes in the background, which hides the difference.

## How it works

- `TowerSkin.h/.cpp` draws the joined towers while playing. One group per look and distance, one line per tower in the picture, two lines when you count the frame before.
- `TowerSkinTools.h/.cpp` joins the parts, in the editor only. `Game/Tools/build_tower_skins.py` tells it what to join and makes the materials.
- Two looks per tower are joined, 6/2 and 2/6. A tower on its way there uses the one that covers most of its parts, and what isn't in it is drawn the old way. Below 60 % it stays with single parts.
- Towers that had no lighter version for far away get them: 60 % of the triangles from 25 m, 30 % from 65 m, 12 % from 120 m. All towers get the last one. Doors, signs and table tops stay whole, and flat labels come out by a few centimetres, so nothing sinks into what's behind it.
- A tower keeps its single parts until the graphics card has the new materials ready.
- `hooks.patch` connects it to `TowerArt`, `TowerActor`, `SpeedSwitches`, `SpeedTestPage`, `RoundPreload`, `WipeoutBuggy.Build.cs` and `docs/how-to-run.md`.

## Known limits

- Merged towers, and parts that aren't built yet, stay as they were.
- Aiming and moving the parts is still worked out by the processor. Only drawing them got cheaper.
- The shadow is drawn anew in every picture, as before for a tower that moves.
