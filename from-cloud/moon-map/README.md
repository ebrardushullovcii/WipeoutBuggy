# The moon map, imported in the cloud

**Files to fetch, not to merge.** The map from PR 165, imported into Unreal, so nobody has to do it on the PC or the Mac.

- **Built from:** `next` at `4dfb11a4`, then PR 175 with its `hooks.patch`, PR 177 with its `fading-gravity.patch`, and PR 165 at `17e5d800`
- **Also fits:** `next` at `1c1f064f`. The patches apply there the same way, but it was only compiled and played on `4dfb11a4`
- **Engine:** 5.9.0, changelist 61469031. The branch name is `UE5`, because it's Epic's Linux container

## Put it in

1. **Code first:** PR 175 with `hooks.patch`, then PR 165. `hooks.patch` leaves one conflict on `4dfb11a4`, two `#include` lines in `RoundScreens.cpp`: keep both.
2. **What PR 165 still lacks,** from the top folder: `git -c core.autocrlf=false apply --3way --ignore-whitespace from-cloud/moon-map/for-the-game.patch`. Other new maps add rows at the end of the same tables. If they clash, keep all rows.
3. **The ground:** copy `art/map-moon/data/ground-moon.bin.gz` to `data`.
4. **The imported files:** unpack `moon-map.tar` in `Game/Content`. It only holds new files, see `moon-map-new-files.txt`, so nothing gets overwritten.

It uses three things the game already has: `Art/Map/Water_tank` and `Water_tank_trim`, the coast's tank, and `Art/Materials/M_Sky` and the other shared materials. They aren't in here.

## What's in the patch

- `Game/Tools/maps/Moon.json`, the import settings: plain colours, a dark sky, no water, and the burp hole's speed from `launch.json`
- The moon's and Black Run's rows in the tables, a `Race` row in `unlocks.csv`, and both levels in `MapsToCook`. **The moon opens after the dam for now,** because the ski valley isn't in the game yet. Later it should be `Ski`
- `build_content.py` no longer needs plants on a map without any
- `grid.py` knows the moon, and `ground-checked.json` says it passed: no place is too steep, and the grid is the same as in PR 165
- 84 test drives in `Game/Tests/drives-Moon.json`, and `-DriveAir=0.4 -DriveFlip=4` for `-DriveTest`. Without them the moon has normal gravity in test drives, because its trick only runs in a round

## Checked in the cloud, without pictures

- **It compiles** without errors, and `MoonTrick.cpp` has no name that hides another one
- **Five rounds played by the robot,** one with 5 waves and four with 15, all on Medium. No crash and no reset. It won two, one of them the long round with the car style. In the short round it stood still for a moment at the tank twice. WHY came in wave 9 and its fall hurt surfers. These rounds ran without the surfers' models, so don't use them for balance
- **84 test drives** with the moon's gravity: 171 clean landings, 2 crashes, never stuck. The burp hole throws 312 m far and 42 m high, in 9.3 seconds, into the right eye

## Look at this on the PC

1. How it feels: 0.4 of gravity, the camera on long flights, the edge, WHY. None of that can be judged here.
2. **The small map shows the coast.** `MiniMapOf` in `RoundScreens.cpp` has no line for the moon, and `make_minimaps.py` no colours.
3. **The menu has no card for the moon** (`Maps` in `MenuPrep.cpp`). The F1 menu's list of maps can open it.
4. The Visual Studio build, frame rate and packaging.
