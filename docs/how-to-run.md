# How to run it

**Just play:** double-click **Wipeout Buggy** on the PC's desktop. It opens straight into driving. Alt+F4 closes it, Alt+Enter switches between full screen and a window.

## Controls

| | Keyboard | Gamepad |
|---|---|---|
| Gas, brake and reverse | W, S | RT, LT |
| Steer | A, D | Left stick |
| Boost | Shift | A |
| Brake, and drift with steering | Space | X or RB |
| Flip, in the air | Hold W for forward, S for backward | Hold RT or LT |
| Steer a little, in the air | A, D | Left stick |
| Back on track | R | Y |
| Show or hide controls | H | Menu |
| Tuning panel | F1 | |

The arrow keys work too. Landing flips and holding drifts fill the boost bar. A drift also slows you down, so you can brake into a bend with it. Keep Space held and steer the other way to swing from one drift into the next.

Hold W or S over a big jump and the car flips by itself, also when you were holding it since the ground. It only starts a turn it can finish, so small hops stay level and holding W never ends on the roof. Let go and it straightens out. The other key stops the turn. Space does nothing in the air. To swap the direction of the flips, set `bGasFlipsForward=False` in `Game\Config\DefaultBuggy.ini`.

## Tuning panel

F1 opens a small list of driving numbers. Up and Down pick a line, Left and Right change it, and the car reacts right away. Keep driving with W, A, S and D. Backspace resets everything.

The top line switches between a new buggy, today's and a fully upgraded one. The other two have fixed numbers from `data/README.md`, so your changes only count for today's.

Changed values are saved by themselves in `%LOCALAPPDATA%\WipeoutBuggy\Saved\DrivingTune.json`. That's outside the game's folder, so a new version never touches them. Test drives ignore the file.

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
