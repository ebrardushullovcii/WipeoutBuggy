# Down the Drain, imported in the cloud

The race from [#173](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/173), still in plain shapes, as finished Unreal files, so the PC and the Mac don't have to import it.

- **Built from:** #173 at `dc3403ac`. Imported with the tools of `next` at `4dfb11a4`, then tested on `after` at `96faec33` with the full game content
- **Engine:** 5.9.0, changelist 61469031, Epic's build for Linux

## Put it in

1. Merge #173. Copy `DrainFlood.cpp`, `DrainFlood.h` and `DrainRules.h` from `art/race-drain/game` to `Game/Source/WipeoutBuggy` and apply `art/race-drain/game/hook-in.patch`. It compiles on `96faec33` without errors.
2. Apply `down-the-drain.patch`: `git -c core.autocrlf=false apply --3way --ignore-whitespace from-cloud/down-the-drain/down-the-drain.patch`. It adds the race's rows to `race_places.csv`, `race_tracks.csv` and `unlocks.csv`, and two lines to `Game/Tools/races/DownTheDrain.json`:
   - `"plants_from": ["plants-dam"]`. Without it an import doesn't find the race's 267 firs.
   - `"sea": true`. The race ends in a harbour and leaves the sea to the game.
3. Check `down-the-drain.tar` against `down-the-drain.tar.sha256` and unpack it in `Game`. All 324 files are new, see `new-files.txt`. What the level uses besides them is in `shared-files.txt`: the game has it already, so none of it is in here.

The `Race_Ship` row opens the cruise ship. Until that map is in the game, `sim/check-data.mjs` reports it as a mistake.

## What the tests in the cloud showed

| Player | Races against 7 rivals | Your time | Your places |
| --- | ---: | --- | --- |
| careful | 6 | 2:01 to 2:08 | 4, 4, 2, 6, 2, 2 |
| average | 6 | 1:57 to 2:10 | 1, 5, 8, 3, 5, 3 |
| good | 6 | 1:48 to 2:03 | 2, 1, 2, 1, 1, 1 |

- **Nobody got stuck** in 18 races with 144 cars. 27 times a car fell or left the road and was put back, mostly at jumps 1, 3 and 4, on the shortcuts and around the drain.
- One steady drive alone took 1:52 without a fall. #173 calculated 1:34 to 1:52 without shortcuts.

## What to check

- Looks and frame rate. Neither can be judged in the cloud.
- **The flood doesn't look like it moves.** It's a painted road that pushes the car.
- **The first finish** should float away and stay ahead of you. The cloud only shows that nobody gets stuck there.
- **The sea** should show in the harbour, but not in the drain or in the valley.
- **The crest 62 m after the start** throws nearly every car into the air for 0.9 seconds, longer than the other crests. Drive it once and see if you like it.
