# Testing Tower Defense and Road Trip on a PC

Both modes are on hold. **This test has never run on Windows:** on 31 December it was stopped while waiting for the PC, before the checkout. The script was read line by line, and the copy was tried on made-up folders. Nothing has been compiled, there are no speed numbers and no pictures.

## Running it later

1. Decide which game it should be built on. The branch is based on 13.7 (73dc1ae5), and the art has to come from a folder at that commit. If the main folder has moved on, bring the modes up to date with `next` first, so code and art match.
2. Make a worktree of its own through the line: `LATER=1 ONCE=1 bash /d/UnrealSetup/turn.sh unreal 3000 git worktree add --detach D:/wipeout-modes <commit>`.
3. In that folder, from Git Bash: `FROM=<main folder> COMMIT=<its commit> bash Game/Tools/modes-pc/run.sh copy build`. If the art is a plain `Content` folder outside of any checkout, use `CONTENT=<that folder>` instead of `FROM` and `COMMIT`. After the copy, that folder isn't needed any more. `compile` only compiles, `levels` runs `Import-Art.ps1 -Only modes` for the modes' songs, pictures and levels, and `build` does both. The songs need Python with numpy, scipy and numba. `WB_PYTHON=<python.exe>` names it when the usual one hasn't got them.
4. `bash Game/Tools/modes-pc/run.sh look speed play`. Reports and logs are in `Game/Saved/modes-pc`, pictures in `Game/Saved/MenuTests`.
5. `LATER=1 bash /d/UnrealSetup/turn.sh unreal 4100 bash Game/Tools/modes-pc/film.sh tide`, then the same with `trip`, for silent films. `stuff` shows the things for the car in Road Trip's garage and on the road, and leaves a picture of each in Saved/MenuTests.
6. To play: `pwsh -NoProfile -File Game/Tools/modes-pc/Play-Modes.ps1`. It has a save, picture settings and F1 values of its own.

`OTHERS` is the command that tells the line whether somebody is playing. Set it to the current version builder's check, which also knows a League client that is only open.

## What reading showed

- `Test-Modes.ps1` only reads from the main folder. Saves, F1 values and picture settings of the tests are in the worktree, and it only ends processes it started itself.
- Its compile step was queued as an Unreal job, so it could run beside another compile while `turns/together` exists. Repaired on this branch.
- Its own copy (`-From`) isn't safe to restart. The line stops a job when somebody starts a game, and a file cut off by that looks newer than its source, so `robocopy /XO` skips it the next time. `copy.sh` compares size and time and copies such files again. Not repaired in the script itself.
- Each `-Only` writes over `Saved/modes-report.txt`. `run.sh` keeps one per step.
- Both speed runs are drawn without a window, at 1920 x 1080, Ultra and 100 %. The average is good for comparing. The slowest pictures aren't the same as in a real window, so measure those there before promising anything.
- `run.sh` won't measure speed while `turns/together` exists, because a compile could run beside it. `ALONE=0` measures anyway.
- When the line is limited to other folders (`turns/only`), a step waits three hours, or `ONLYWAIT` minutes, and then stops with a message. It used to wait forever.

## Look at these in the pictures

Merging, the signs, the arrows, the boss, and whether a late fight is still readable.
