# Short Cut, imported in the cloud

**Files to fetch, not to merge.** The race from PR 171, imported into Unreal, so nobody has to do it on the PC or the Mac.

- **Built from:** `after` at `96faec33`, which already has PR 175, then PR 150 at `c9053bc5` and PR 171 at `2483d415`
- **Engine:** 5.9.0, changelist 61469031. The branch name is `UE5`, because it's Epic's Linux container

## Put it in

1. **The corn field first,** see `from-cloud/corn-field`. The race uses its corn plants.
2. **Code, settings and tables,** from the top folder: `git -c core.autocrlf=false apply --3way --ignore-whitespace from-cloud/short-cut/for-the-game.patch`. It holds everything PR 171 changes outside of `art`, already fitted to `after`.
3. **The art:** take only `art/race-corn` from PR 171: `git checkout 2483d415 -- art/race-corn`. Merging the whole pull request clashes with `after`, see below.
4. **The imported files:** unpack `short-cut.tar` in `Game/Content`. It only holds new files, see `short-cut-new-files.txt`, so nothing gets overwritten.

The race also uses materials the game already has. They're listed in `short-cut-shared-files.txt` and aren't in here.

## Where PR 171 clashes, and what the patch does

- **`BuggySim.h`:** keeps both new lines, `Boss` and `Through`
- **`TrackSign` in `RaceScreens.cpp`:** the corn's dots and the laps from PR 171, with the sizes that grow with the screen from `next`. On a very small map the two texts may get close
- **`export_race.py`:** the pier's ribbon keeps `next`'s open ends and PR 171's wood
- **`Build.ps1`, `CornField` and `CornLanes`:** stay as they are in `after`

## New: `Game/Tools/races/ShortCut.json`

Without it, the race's paints overwrite Salt Rush's paints of the same name, and it gets the coast's sea and 64 gulls. The exported shapes are the same with and without it.

**Not in the patch: a `Race` row for the airport in `unlocks.csv`,** because the airport (PR 168) isn't in `after`.

## Checked in the cloud, without pictures

- **It compiles** without errors, and no local name in the changed files hides a member or global variable
- **13 races with the seven rivals and a simulated average player:** the game never crashed, and the player never fell off or got stuck. The winners took 2:19 to 2:43, and the player won 4. Rivals got stuck twice, at 442 m and 2,027 m, and left the course once, at 584 m
- **Two races alone:** 2:15 and 2:19
- **The corn works:** it slows down whoever drives into it, and both laps are counted
- **These packed files** were unpacked over the game's content and raced again

## Look at this on the PC

1. How it looks and feels, above all the standing corn and the flat lanes in lap 2.
2. The small map with the lap number.
3. The Visual Studio build, frame rate and packaging.
