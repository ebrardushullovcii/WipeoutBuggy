# A bad test stops a new version

`Build.ps1` uses `Game/Tools/Version.ps1` to check a build before it replaces the desktop version. See [What was tried](#what-was-tried).

## Title screen

For a numbered release, set `$env:WB_DISPLAY_VERSION = '13.8'` once in the shell that runs the build, using the actual release number. `Set-Version` writes it to the optional `displayVersion` field in `version.json`. Desktop and friends builds show that number with the local build date. `Build.ps1` refuses to package Shipping without it. A Development build may go without, and then the title leaves the corner clear. The full `version` field still identifies the build in F3 reports and play logs.

## Shipping on the desktop

From a clean checkout with the imported content ready, run this in `Game\Tools`.

```powershell
.\Build.ps1 -Package -DesktopShipping -NoSwap
```

It builds one configuration at a time. Development runs the normal checks, including the engine log checks, and stays in `Game\PackagedDev` for tools. Shipping gets its own drive, round and ghost checks in `Game\PackagedNew`. Both builds must come from the same clean commit. The script checks the revision before and after packaging. A different commit, failed check, missing result or mismatched symbol file stops the handoff. Keep both packages for `-Check`. The paired check writes its result into the Shipping package, so a verified copy can be swapped on the desktop without copying the Development package there.

Leave out `-NoSwap` to include the desktop swap in that command. With it, run `.\Build.ps1 -Swap` when the game is closed. The desktop remains in `Packaged` and the previous game remains in `PackagedOld`. A failed paired recheck invalidates the prior pass. The paired desktop check is required even with `-Anyway`. Plain `-Package` still makes Development. Plain `-Shipping` builds a single package and does not certify a pair.

### What must match

* Both packages run a short check with 700 surfers and 35 towers in separate fresh user folders at 1920×1080, Ultra, native input and TSR history, Fast mode off, no frame limit or V-Sync. `-NoSpeed` skips the long benchmark. The short check still runs because it verifies settings. It makes no claim about FPS.
* Every speed report now includes `picture`, `requested`, `look_one` and `fast_mode` on each completed scene. The snapshot reads the live console variables after measurement. It includes the shared settings that won, so two builds ignoring the same requested value cannot both pass. The check also requires the expected Look 1 values for occlusion, Nanite, ambient occlusion and reused shadow cascades. Compare the scene before comparing FPS. These are game-thread values, not a GPU capture.
* Shipping opens and closes F1 and changes setup with F2. The existing menu test presses F3, types a note, checks the pause and picture, and returns to the saved moment. The package check reads the report and PNG, parses the moment, matches the round file through `play_report.py` and checks the fields used by `problems.py`. See the fresh `Desktop-*` folder inside that version's `Checks`. Recheck those files with `python check_package.py --desktop <Development> <Shipping> <Desktop-folder>`. The normal content and tar checks are unchanged.

### Files through a swap

The player files already live in `%LOCALAPPDATA%\WipeoutBuggy\Saved` in Development. The same folder serves Shipping, including Profile, Round, Hats, Settings, DrivingTune, race records, Runs, Problems and Moments. No first-run copy, synchronization or cleanup happens there. Starting the earlier desktop version sees the same files. An earlier game may still lack support for newer gameplay features.

The engine's display settings are separate. The swap copies and verifies the latest `Windows\WipeoutBuggy\Saved\Config\Windows\GameUserSettings.ini` immediately before replacing the game. The shortcut passes `-NotInstalled` for Shipping. The Windows Shipping game also selects this layout early for direct starts, before engine configuration loads. That keeps engine logs and crashes in the package. A [friends' zip](for-friends.md) selects a separate location. Explicit `-UserDir=` remains available to the lab for engine files. Use `-ProfileDir=` for a private copy of the player files. The F1 file follows that folder unless `-TuneFile=` names a separate file.

### Start options and logs

UE 5.9 Shipping omits the interactive console, the native `-ExecCmds` and `-dpcvars` overrides and the engine CSV profiler. The game handles `-SpeedTest=`, `-SpeedOn=`, `-SpeedCompare=`, `-ThreadWork`, `-vsync`, `-novsync` and simple console variable assignments such as `-ExecCmds="t.MaxFPS 0,r.VSync 0,r.ScreenPercentage 100"` itself. Use a single quoted list. Console queries, arbitrary commands and `-csvExecCmds` need Development. Speed tests skip the normal player menu settings. Use matching engine settings in separate test folders.

Look 1 and the shared shadow settings use game code. A render-thread-safe variable can be set on the game thread. The visibility, Nanite, ambient occlusion and synchronization variables used here are writable in Shipping. The Shipping command parser skips cheat and read-only variables. Project features such as Nanite support, static lighting, DBuffer, virtual textures, shader support and some PSO precache choices belong in the engine configuration and cook. A live command cannot replace those build choices.

| Tool | Evidence to use |
|---|---|
| `Version.ps1` | Development log for paint warnings, ensures and new errors. Both builds write drive, round and weapon results. Shipping also writes crash text, a startup line and speed summary when given `-abslog`. |
| `Test-Menus.ps1` | A fresh menu result file and exit status. Development also reports individual stops in its log. |
| `Test-Tour.ps1` | A fresh result file from `-TourResult=` and the exit status, in Shipping too with `-Exe`. The file is JSON: `maps` and `races` that ran, `maps_in_all` and `races_in_all`, what `failed`, and `finished`. The game writes it after every step, so after a crash `finished` is false and `last` says where it was. |
| `speed_check.py`, `compare_looks.py` | Speed JSON and the speed summary. Use Development for extra engine diagnostics, console echoes and profiling. |
| `new_pc.py`, `xray.py`, `Test-Pointer.ps1` | Shader and CSV evidence and live pointer coordinates need Development or the editor. `new_pc.py` finds `PackagedDev` automatically. Supply that executable to tools that take `-Exe`. |
| F1 lists | The held settings and memory lists also write `Saved/Logs/SharedSettings.txt` and `Saved/Logs/Memory.txt` on demand. |
| Player reports | F3 and play logs use the [game's own files](play-log.md). Shipping never puts a leftover Development log into an F3 zip. |

### Crash symbols

Before releasing Shipping, `python check_package.py --symbols <package>` checks the Windows executable's CodeView GUID and age against the PDB's information stream. The script copies the program, PDB and version stamp to `%LOCALAPPDATA%\WipeoutBuggy\Versions\Symbols\<version>` (or `WB_VERSIONS\Symbols\<version>`) and verifies each copy. That archive is outside the rolling cleanup. Keep it for as long as that version might report a crash. Match the version in the crash text to this folder. The friends' zip excludes symbols.

## Why

Previously `Build.ps1` only looked whether three drives and a round **exist**. A car that got stuck, a drive that never arrived or a round in which nothing happened still replaced the desktop version. Windows PowerShell also often returns no exit code the way `Build.ps1` starts the game, so even a crash may have gone unnoticed.

## What stops a new version

The same two tests as before, now read properly:

| Test | Stops when |
|---|---|
| Three drives (`garage`, `weave_keys`, `trick_backflip`) | One is missing, didn't reach its finish, the car hardly moved, was put back on the road, or stood still with the gas down |
| 45 seconds of a round | There's no result, nobody was knocked out, or the car hardly moved |
| The ghost cars, twice: the buggy's own and with the tow truck's sheet | There's no result, or nobody was knocked out. They draw the car's wheels and their sheets many at once, which nothing else in the check does, so a paint that isn't allowed for that only shows here |
| Every one of these | The log says a paint isn't allowed on its model (`missing usage flag`, `Default Material will be used`). Such a piece is gray in the packed game and looks right in the editor |
| Both | The game crashed, hung for 4 minutes, or the log has a kind of error that the desktop version doesn't have |
| Speed test (`-SpeedTest=all`) | The game crashed |

- **A crash stops at once. Everything else gets a second try,** because Unreal now and then hangs while another program works hard. A test that needed two tries is mentioned.
- **`weave_keys` always ends "out of time".** It has no finish, so that doesn't count.
- **Camera jumps, rollovers and missing towers are only mentioned.** They're worth a look, but no reason to stop.
- **Known errors:** the first version that reaches the desktop fills the list. From then on, only new kinds count.

It then says why, for example:

```
THE NEW VERSION FAILED ITS CHECK
  - The drive "garage" didn't reach its finish (out of time after 8 s and 90.5 m).
  - In the drive "garage" the car had to be put back on the road 2x (stuck at 32, 95 (height 3.1, touched Palm)).
  Logs and results: ...\Versions\2026-12-23_184950_afe2b6d\Checks
  Check it again without packaging:   .\Build.ps1 -Check
  Put it on the desktop all the same: .\Build.ps1 -Swap -Anyway
```

The desktop version stays as it was, and the new one waits in `PackagedNew`. **`-Swap` refuses it too.** The same goes for versions that were never checked, so a build waiting there without results needs one `.\Build.ps1 -Check`.

## Speed

After both tests pass, the old and the new version play `-SpeedTest=all` by turns, two times each (five fixed scenes — the fullest wave on each map, 35 finished towers in one picture, and six merged weapons in the thickest crowd; ~2 minutes per run, ~8 minutes total). See [speed-test.md](speed-test.md). `-NoSpeed` leaves it out.

- **It only warns, it never stops.** Each scene is compared on its own. A warning needs both: more than 5% slower on average, or 10% in the slowest 1% of the pictures, **and** more than the old version's own ups and downs. Every scene also prints game, drawing and GPU frame times.
- Both use the desktop version's picture settings, without a limit on frames.
- If the old desktop version is from before `-SpeedTest`, the new version runs once to check for crashes and record a baseline; side-by-side comparison starts on the next version.
- It's skipped with a message while the game is open.
- Every scene result goes into `speed-scenes.csv` (and one overall summary row into `speed.csv`), together with the size of the content. Ten small losses in a row show up there.

## Logs and crash files

They're in `%LOCALAPPDATA%\WipeoutBuggy\Versions`, which no new version deletes. Another place: set `WB_VERSIONS`.

| What | How long |
|---|---|
| Logs, crash files and test results, one folder for each version | The last 20 versions |
| Extra program copies kept with recent crashes | The last 2. They can be large |
| Shipping executable, PDB and stamp under `Symbols` | Kept separately for each Shipping build |
| `speed.csv` and `known-errors.txt` | Always |

- Each version's folder has the date, the commit, and `-changed` if something wasn't committed.
- They're copied when a newer version replaces the old one. Until then, they're in `Game\Packaged\Windows\WipeoutBuggy\Saved`.
- **`-CrashReporter`** also packs Unreal's crash tool. Nobody has tried it here, so it's off.

## What was tried

The real `Build.ps1` ran in PowerShell 7 on Linux, with a small script in place of the game and of Unreal's packaging:

- **Stopped, with the right reason:** stuck car, missing drive, dead round, crash in each of the three tests, hang, no result, closed too early, new error in the log.
- **Passed, with a note:** a good version, a car stuck only in the first try, a camera jump, a game that closes with an error code after its test.
- **Warned:** a version that's 15% slower.
- **`-Swap`** refused a failed version, an unchecked one, and one while the game was open. `-Anyway` took it.
- **A player's log and crash file** were still there after two more versions.
- The syntax was checked for Windows PowerShell 5.1.

**Still to check on the PC, once:** that a good version passes, that the three drives normally end without a rescue, that a game that hangs really closes, and how long the speed comparison takes. If a good version gets stopped, `-Anyway` helps for now, and the limits are in `Test-Drives` and `Test-Round` in `Version.ps1`.
