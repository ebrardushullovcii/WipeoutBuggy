# Whole towers as one mesh each

A finished tower shows 10 to 59 parts, and every kind of part and paint is a draw of its own: 19 to 73 per tower. Here all of them lie in one mesh, with one material for 13 of the 15 towers and two for the fan and the signpost. Every point knows its part, and the graphics card moves it with a small picture of where each part is right now. The game works out the same poses as before.

**State: measured on the PC, and a second version is waiting for its check there.** On the PC, `towers_35` went from 56.5 to 80.6 FPS and `crowd_700` from 97.6 to 121.9 FPS. 11 of the 15 towers looked identical at 10 m. This version answers what was found:

| Found on the PC | Now |
|---|---|
| Glass looks different on the lightning tower, decoy and shirt cannon | The 1 to 3 parts per tower with glass aren't joined any more and are drawn as before. Only the order of whole parts can be sorted, not what lies inside one mesh. Two-sided glass and the glow color were not the cause: no glass was two-sided, and wherever something glows, the glow color is the same as the paint |
| Pictures stay blurry for a moment | Each joined mesh now asks for the sharpness its most demanding part needs. Before, the engine took the average of all parts, plain ones included |
| Softer shadow on the hermit crab's shell | Probably the shadow being drawn anew in every picture. That is gone, but the cloud can't show this kind of shadow. Please check |
| +0.5 ms on the graphics card with merged towers | A tower's shadow is only drawn again once a part moved 0.5 cm. In the cloud at 15 FPS that left 25 of 45 towers per picture, and it should be fewer at a higher rate, because parts move less from picture to picture |

The cloud's software graphics card can't read meshes with more than 21,845 points of this kind, so pictures from there show towers with only a part of them joined.

## Put it in

1. Compile the editor, then make the meshes. They land in `Content/Art/TowerSkins`, 154 MB, in about 10 minutes, without Blender. **Run it again after an update that changes `build_tower_skins.py`**, or towers on their way up are still drawn part by part:
   `UnrealEditor-Cmd.exe Game/WipeoutBuggy.uproject -ExecutePythonScript=<repo>/Game/Tools/build_tower_skins.py -unattended -nosplash`
2. Look for `WB: OK tower skins` in the log.
3. When only the paint changed, set `WB_SKINS=paints` first. That takes a minute and leaves the meshes as they are. Run `build_tower_fade.py` after it, for the see-through copy.

Tower defense joins its towers too. Each kind wears its own colour there, and that colour is a number per tower in the same paint (`Dye` in `M_TowerSkin`), so no tower goes back to parts for it. Without that number in the paint, tower defense draws its towers part by part.

## Measure it

One run switches between new and old by itself:

`-SpeedTest=towers_35+crowd_700 -SpeedCompare=TowerSkins`

By hand: `wb.TowerSkins 0` and `1`, or F1 > Speed test > "Each finished tower is one mesh".

The shadows have a switch of their own: `-SpeedTest=merged_14+towers_35 -SpeedCompare=SkinShadows`, or F1 > What costs speed.

One more way to save on shadows is off, because it could be visible: `wb.MergedLightShadows 1` lets a merged tower up close throw the shadow of its lighter version. To measure it: `-SpeedTest=merged_14 -SpeedCompare=MergedLightShadows`

Joined towers can also get lighter nearer: `wb.TowerSkinLodScale 0.5` starts the lighter versions from half as far. Measure with `-SpeedCompare=SkinNear`.

`wb.TowerShadowVersion 2` lets a normal tower up close throw the shadow of its third version, with a quarter to an eighth of the triangles. It's off, because the outline of a shadow could change a little. `wb.TowerSkinLast 3` leaves out the version from 200 m on. To measure both: `-SpeedTest=towers_35+crowd_700 -SpeedCompare=TowerShadowVersion+SkinLast`

## See it

[`Compare-Looks.ps1`](../compare-looks.md) films the same 8 seconds with two sets of settings and joins them into one video.

| What | Command |
|---|---|
| Towers as one mesh, with lighter versions far away | `.\Compare-Looks.ps1 -Scenes towers_35 -Looks 'Before: wb.TowerSkins=0; After: wb.TowerSkins=1'` |
| Getting lighter from half as far | `.\Compare-Looks.ps1 -Scenes towers_35 -Looks 'Before: wb.TowerSkins=0; After: wb.TowerSkins=1, wb.TowerSkinLodScale=0.5'` |
| Lighter shadows for merged towers | `.\Compare-Looks.ps1 -Scenes merged_14 -Looks 'Before: wb.MergedLightShadows=0; After: wb.MergedLightShadows=1'` |

Measured in the cloud, where the graphics card only pretends, switched live within one run:

| Scene | Game thread, old to new | Drawing thread, old to new |
|---|---|---|
| `towers_35` | 7.3 to 6.0 ms (± 0.4) | 5.7 to 4.6 ms (± 0.2) |
| `crowd_700`, 45 towers | 10.8 to 9.2 ms (± 0.8) | 6.2 to 4.8 ms (± 0.4) |
| `crowd_700` on the newest `perf-all` (fff76c7f) | 10.1 to 8.3 ms (± 0.9) | 6.4 to 5.0 ms (± 1.0) |
| The same with this version | 9.5 to 8.4 ms (± 0.3) | 5.9 to 4.9 ms (± 0.4) |

In an uncooked editor build, let the scene settle first: in the first half minute Unreal still prepares meshes in the background, which hides the difference.

## How it works

- `TowerSkin.h/.cpp` draws the joined towers while playing. One group per look and distance, one line per tower in the picture, two lines when you count the frame before.
- `TowerSkinTools.h/.cpp` joins the parts, in the editor only. `Game/Tools/build_tower_skins.py` tells it what to join and makes the materials.
- Three to six looks per tower are joined: the two finished ways, and the ones in between that those don't cover (`BETWEEN` in the script). A tower uses the one that covers most of its parts, and what isn't in it is drawn the old way. Of the 495 looks that the 15 kinds can have, endless included, 483 use a joined mesh, and 5 % of all visible parts are left as single ones. With only the two finished ways it was 298 looks and 41 %. The other 12 are the first levels of the water cannon and the freezer, which show 7 parts at most.
- Every tower has five versions, see `STEPS` in the script: all triangles, then 45 % from 25 m, about 20 % from 65 m, 8 % from 120 m and 5 % from 200 m on. Where the parts have lighter versions of their own, the second and third are made of those. Doors, signs and table tops stay whole, and flat labels come out by a few centimetres, so nothing sinks into what's behind it. The last two leave out what is smaller than 8 and 16 cm, which is less than a pixel from there.
- Thin planks and coils can vanish when they're thinned. A part that would lose more than a fifth of its surface keeps more triangles.
- A round disc, such as the brass ones on the water cannon's whale, gets corners from 65 m on, where it's 12 pixels wide. Three ways to keep such pieces round gave the freezer 32,000 to 43,000 triangles there instead of 20,000, so they were thrown away.
- A tower keeps its single parts until the graphics card has the new materials ready.
- `TowerShadows.h` holds how the shadows of towers are drawn.

## Known limits

- Merged towers stay as they were: they were one model already.
- Aiming and moving the parts is still worked out by the processor. Only drawing them got cheaper.
- A tower with one part that never stops turning still has its whole shadow drawn again each time.
