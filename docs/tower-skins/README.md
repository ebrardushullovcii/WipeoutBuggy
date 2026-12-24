# Whole towers as one mesh each

A finished tower shows 24 to 63 parts, and today every kind of part and paint is a draw of its own. Here all of them lie in one mesh. Every point knows its part, and the graphics card moves it with a small picture of where each part is right now. The game works out the same poses as before.

**State: it compiles, and the tool joins the towers. How it looks and what it saves is not checked yet.** Next: compare pictures, measure 45 towers.

- `Game/Source/WipeoutBuggy/TowerSkin.h/.cpp` draws the joined towers while playing.
- `Game/Source/WipeoutBuggy/TowerSkinTools.h/.cpp` joins the parts, in the editor only.
- `Game/Tools/build_tower_skins.py` makes the meshes and materials, about 10 minutes for all towers.
- `hooks.patch` connects both to the existing files: `TowerArt`, `TowerActor`, `SpeedSwitches`, `SpeedTestPage`, `RoundPreload` and `WipeoutBuggy.Build.cs`. It also holds a fix for `SignKit.cpp` that the Linux compiler needs.
- Still to come: the test for the PC.

`wb.TowerSkins 0` brings back the old way at any time.
