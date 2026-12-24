# The airport, imported in the cloud

The plain gray airport from [#168](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/168) as finished Unreal files, so the PC and the Mac don't have to import it.

- **Built from:** #168 at `988517e5` with a new landing for the engine test, which is in the folder `map-airport`. Imported and tested on `after` at `96faec33`, which has [#175](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/175), with the full game content
- **Engine:** 5.9.0, changelist 61469031, Epic's build for Linux

## Put it in

1. Merge #168. #175 has to be in too, because it holds the airport's belts and Flight 9.
2. Apply `airport.patch`: `git -c core.autocrlf=false apply --3way --ignore-whitespace from-cloud/airport/airport.patch`. It holds the import's settings (`Game/Tools/maps/Airport.json`, which #168 doesn't have), the map's rows in five tables, its line in `grid.py`, the note that its ground was checked, and 100 test drives.
3. Copy the folder `from-cloud/airport/map-airport` over `art/map-airport`. It has the nine files of #168 that the new landing changed. Then copy `ground-airport.bin.gz` and `ground-airport-flight9.bin.gz` from `art/map-airport/data` to `data`.
4. Check `airport.tar` against `airport.tar.sha256` and unpack it in `Game`. All 51 files are new, see `new-files.txt`. What the level uses besides them is in `shared-files.txt`: the game has it already, so none of it is in here.

**#175 takes care of the rest:** the list of maps to package, the card in the menu and the small map.

## What the tests in the cloud showed

**The engine test no longer throws cars off the map.** Before, the ground behind the landing worked like a ramp, and 5 of 5 cars flew over the edge. Now the engine drops you 22 m earlier, at (139, -3), and behind that lie 154 m of level ground, 34 m wide. I tried 29 flights from all sides at three speeds: nobody left the map. 24 of them I followed until the end, and those were below 80 km/h by x = 259. The edge is at 340. If you never brake, you can still roll that far.

**100 test drives with the game's car:** 82 arrived and 18 ran out of time, 8 of those because random drives always run for their full 60 seconds. All four roads work in both directions, the garage and the runway too, and no car got stuck for good. One random drive left the map in the north and was put back: nothing stops you at the edge.

**Robot rounds, 15 waves, Medium.** The first line is on the new ground, the others on the ground before the change. No robot stood still, and one needed a reset (seed 134 with the full content).

| Seed | With the full game content | Without it |
| ---: | --- | --- |
| 100, new ground | won, tank 100%, 31 min | not run |
| 100 | won, tank 90%, 20 min | won, tank 100%, 21 min |
| 117 | won, tank 86%, 18 min | won, tank 100%, 18 min |
| 134 | tank burst, tank 0%, 22 min | won, tank 23%, 22 min |
| 151 | not run | won, tank 99%, 19 min |
| 168 | not run | won, tank 100%, 21 min |
| 185 | won, tank 100%, 24 min | won, tank 25%, 24 min |

One round on Hard, seed 100, without the full content: lost in wave 15.

## What to check

- The level opens, and the tank looks like the coast's.
- Colours and frame rate. Neither can be judged in the cloud.
- `Test-Drive.ps1 -Map Airport` gives about the numbers above.
- Park in front of the engine at (-250, -132) and see how the landing feels.
- The pictures in `art/map-airport/renders` still show the old landing.
- Flight 9's landing in wave 11. It ran without errors here, but nobody watched it.
