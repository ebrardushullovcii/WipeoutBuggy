# The scenes of `docs/real-game-scenes.md`, played in the real game

Played on the owner's PC on 25 December 2026, with the editor built from `next` b8c251bb, without a window, at 60 fixed pictures a second. 64 rounds in four starts of the game. Every round ended "time is up" on its second, and no start had an error in its log.

## What came out

- **Damage, each weapon and tower by itself:** 25 of 27 scenes lie inside the simulation's lowest and highest of six seeds. The Harpoon chain is 1% over the highest. **Tank Topps is outside.** [table-damage.md](table-damage.md)
- **Tank Topps on six seeds:** 17,734 in the real game against 12,747 in the simulation, +39%, higher in five of the six pairs. He takes 22.5 surfers out of a round, the simulation 13.7. [table-topps.md](table-topps.md)
- **The boss wave and the special enemies:** 25 of 26 numbers inside. The one outside is the Surfer leader's damage to the tank, one hit in one round and none in the other. [table-waves.md](table-waves.md)

## The reports

| File | What | Rounds |
|---|---|---:|
| `damage-1.json` | `real-damage.txt`, all 27 scenes, seeds 1 and 2 | 54 |
| `waves-1.json` | `real-waves.txt`, the boss wave | 2 |
| `waves-2.json` | `real-waves.txt`, the special enemies | 2 |
| `topps-1.json` | scene 23 of `real-damage.txt`, seeds 1 to 6 | 6 |

Every round names the start file it came from, so `harness.py real ... --results` finds its scene. Seeds 1 and 2 of Tank Topps gave the same numbers in `damage-1.json` and `topps-1.json`, to the last digit: the same start file plays the same round here.

## What was changed in the start files before they could be played

The start files and tables came from the simulation on `next` 190ce912. Two things had to change, in copies, and neither changes a number that is compared.

1. **`path_lines.csv` was added to each tables folder.** `next` got that table after the start files were made (PR 478), and the game doesn't load a tables folder without it. It holds the sentence under each tower's upgrade path and is the only table that differs between 190ce912 and b8c251bb.
2. **The 38 start files without a weapon say the car came with the Fire trail.** The real game can't start a round from a file with no weapon: `RoundSave.cpp` gives the car its own starting weapon at level 1 when the list is empty. With the Personal wave that was 1,901 damage in the scene "Nothing". The Fire trail does nothing from a standing car: no shot and no damage in any of those rounds. The 20 start files with a weapon are as they came.

The six start files for Tank Topps came later, on 01842407, with both already in them. Nothing in `data` differs between b8c251bb and 01842407.

## What these numbers can't say

- Two seeds for each scene, six for Tank Topps. Single rounds scatter: the Popcorn cannon did 11,414 and 9,282.
- The car stands still in all of them, so nothing here is about driving, the robot, or how anything looks.
