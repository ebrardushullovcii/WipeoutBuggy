# The moon map, imported in the cloud

**Files to fetch, not to merge.** The map from PR 165, imported into Unreal, so nobody has to do it on the PC or the Mac.

- **Built from:** T3's branch `after` at `96faec33`, which already has PR 175, then PR 177 at `6017f159` with its `fading-gravity.patch`, and PR 165 at `17e5d800`. The files were imported on `next` at `4dfb11a4`
- **Engine:** 5.9.0, changelist 61469031. The branch name is `UE5`, because it's Epic's Linux container

## Put it in

1. **First** `after`, then PR 165. It merges without conflicts.
2. **What PR 165 still lacks,** from the top folder: `git -c core.autocrlf=false apply --3way --ignore-whitespace from-cloud/moon-map/for-the-game.patch`. Other new maps add rows at the end of the same tables. If they clash, keep all rows.
3. **The ground:** copy `art/map-moon/data/ground-moon.bin.gz` to `data`. Without it the game still runs, but every surfer stays on the roads and only the log says so ("Walking grid: … is missing").
4. **The imported files:** unpack `moon-map.tar` in `Game/Content`. It only holds new files, see `moon-map-new-files.txt`, so nothing gets overwritten.

It uses three things the game already has: `Art/Map/Water_tank` and `Water_tank_trim`, the coast's tank, and `Art/Materials/M_Sky` and the other shared materials. They aren't in here.

## What's in the patch

- `Game/Tools/maps/Moon.json`, the import settings: plain colours, a dark sky, no water, and the burp hole's speed from `launch.json`
- The moon's and Black Run's rows in the tables, and a `Race` row in `unlocks.csv`. **The moon opens after the dam for now,** because the ski valley isn't in the game yet. Later it should be `Ski`
- `build_content.py` no longer needs plants on a map without any
- `grid.py` knows the moon, and `ground-checked.json` says it passed: no place is too steep, and the grid is the same as in PR 165
- 84 test drives in `Game/Tests/drives-Moon.json`, and `-DriveAir=0.4 -DriveFlip=4` for `-DriveTest`. Without them the moon has normal gravity in test drives, because its trick only runs in a round

## Checked in the cloud, without pictures

- **It compiles** without errors, and `MoonTrick.cpp` has no name that hides another one
- **Nine rounds with the game's real content,** all 15 waves on Medium, played by the robot, and the same nine on the giant dam, which has the same waves. No crash. On the moon the robot's car stood still once and was put back on the road twice. The numbers are below
- **Five earlier rounds without the content** ran through too. WHY came in wave 9 and its fall hurt surfers
- **84 test drives** with the moon's gravity: 171 clean landings, 2 crashes, never stuck. The burp hole throws 312 m far and 42 m high, in 9.3 seconds, into the right eye

## The moon is much harder than the dam

| Robot's style | Moon: won | Tank left | Dam: won | Tank left |
| --- | --- | --- | --- | --- |
| Mixed | 1 of 3 | 7% | 3 of 3 | 99% |
| Car | 2 of 3 | 22% | 3 of 3 | 94% |
| Towers | 2 of 3 | 48% | 3 of 3 | 99% |

Up to wave 13 the moon's tank loses little. Nearly all of it goes in waves 14 and 15. One possible reason is the shorter way to the tank, at most 463 m instead of 534 m or more on the dam, but nobody has tested that. The robot may also drive worse in low gravity than a person. These are the numbers from before PR 182, which changes the balance.

## Look at this on the PC

1. How it feels: 0.4 of gravity, the camera on long flights, the edge, WHY. None of that can be judged here.
2. **The small map shows the coast.** `MiniMapOf` in `RoundScreens.cpp` has no line for the moon, and `make_minimaps.py` no colours.
3. **The menu has no card for the moon** (`Maps` in `MenuPrep.cpp`). The F1 menu's list of maps can open it.
4. The Visual Studio build, frame rate and packaging.
