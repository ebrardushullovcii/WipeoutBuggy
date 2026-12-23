# How to run it

**Just play:** double-click **Wipeout Buggy** on the PC's desktop. It opens straight into driving. Alt+F4 closes it, Alt+Enter switches between full screen and a window.

## Controls

| | Keyboard | Gamepad |
|---|---|---|
| Gas, brake and reverse | W, S | RT, LT |
| Steer | A, D | Left stick |
| Boost | Shift | A |
| Drift | Space while turning | X or RB while turning |
| Tricks, in the air | Hold Space + W or S to flip, A or D to spin | Hold X or RB + left stick |
| Back on track | R | Y |
| Show or hide controls | H | Menu |

The arrow keys work too. Landing tricks and holding drifts fill the boost bar. Let go of the trick button before you land and the car straightens itself out.

## What you need to build it

- Unreal Engine 5.9 (on this PC: `D:\Epic Games\UE_5.9`)
- Visual Studio 2022 Build Tools with the C++ workload, and a Windows 11 SDK
- Blender 5.3
- The private `WipeoutBuggy-art` repo, next to this one

If Unreal is somewhere else, set `UE_ROOT` to its folder.

## Build it

All of these are in `Game\Tools`. Run them in PowerShell.

| Do this | With |
|---|---|
| First time, or when the art changes | `.\Build.ps1`, then `.\Import-Art.ps1` |
| Only the map changed | `.\Import-Art.ps1 -Only map` |
| Changed light or colors in `map_settings.json` | `.\Import-Art.ps1 -Only look` |
| Changed the code | `.\Build.ps1` |
| Make the playable game and the desktop shortcut | `.\Build.ps1 -Package` |
| Open the editor | `Game\WipeoutBuggy.uproject` |

Importing never edits the art repo. It exports from Blender into `Game\ArtCache`, then rebuilds `Game\Content`. Both folders are ignored by Git because this repo is public and the art isn't. Don't edit anything in `Content` by hand, since the next import replaces it.

If scripts are blocked, start them with `powershell -ExecutionPolicy Bypass -File .\Build.ps1`.

## Tune the driving

Every number is in `Game\Config\DefaultBuggy.ini`, with names and defaults in `BuggyTuning.h`: speed, grip, each kind of ground, suspension, tricks, boost and camera. Changes work after a restart, without compiling. For the desktop version, run `.\Build.ps1 -Package` again.

## Test the driving

`.\Test-Drive.ps1` drives every jump, road and way out of the gorge, plus some careless random driving, and prints what happened. No window needed. `.\Test-Drive.ps1 -Runs 'show_*' -Video D:\drive.mp4` films it.
