# The airport, imported in the cloud

The plain gray airport from [#168](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/168) as finished Unreal files, so the PC and the Mac don't have to import it.

- **Built from:** #168 at `988517e5`. Imported with the tools of `next` at `4dfb11a4`, then tested on `after` at `96faec33`, which has [#175](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/175), with the full game content
- **Engine:** 5.9.0, changelist 61469031, Epic's build for Linux

## Put it in

1. Merge #168. #175 has to be in too, because it holds the airport's belts and Flight 9.
2. Apply `airport.patch`: `git -c core.autocrlf=false apply --3way --ignore-whitespace from-cloud/airport/airport.patch`. It holds the import's settings (`Game/Tools/maps/Airport.json`, which #168 doesn't have), the map's rows in five tables, its line in `grid.py`, the note that its ground was checked, and 100 test drives.
3. Copy `ground-airport.bin.gz` and `ground-airport-flight9.bin.gz` from `art/map-airport/data` to `data`.
4. Check `airport.tar` against `airport.tar.sha256` and unpack it in `Game`. All 51 files are new, see `new-files.txt`. What the level uses besides them is in `shared-files.txt`: the game has it already, so none of it is in here.

**#175 takes care of the rest:** the list of maps to package, the card in the menu and the small map.

## What the tests in the cloud showed

**Robot rounds, 15 waves, Medium.** No robot stood still, and one needed a reset (seed 134 with the full content).

| Seed | With the full game content | Without it |
| ---: | --- | --- |
| 100 | won, tank 90%, 20 min | won, tank 100%, 21 min |
| 117 | won, tank 86%, 18 min | won, tank 100%, 18 min |
| 134 | tank burst, tank 0%, 22 min | won, tank 23%, 22 min |
| 151 | not run | won, tank 99%, 19 min |
| 168 | not run | won, tank 100%, 21 min |
| 185 | won, tank 100%, 24 min | won, tank 25%, 24 min |

One round on Hard, seed 100, without the full content: lost in wave 15.

**100 test drives with the game's car:** 80 arrived and 20 ran out of time, 8 of those because random drives always run for their full 60 seconds. All four roads work in both directions, the garage and the runway too, and no car got stuck for good.

**One thing to fix in #168: the engine test throws cars off the map.** It happened in all 3 tries at the engine and in both drives along the runway to the west, which end in the engine. The flight itself is fine: about 428 m, down to (160, 4). But right behind that, between x = 168 and 180, the ground climbs about 5 m and works like a ramp. Even with the brakes on, the car flies up another 40 m and over the edge at x = 334, and is put back. A flat lane, 25 m wide and 80 m long from (160, 4) to about (236, 30), should solve it, or a weaker engine.

## What to check

- The level opens, and the tank looks like the coast's.
- Colours and frame rate. Neither can be judged in the cloud.
- `Test-Drive.ps1 -Map Airport` gives about the numbers above.
- The landing behind the engine test, see above.
- Flight 9's landing in wave 11. It ran without errors here, but nobody watched it.
