# A bad test stops a new version

`Build.ps1` uses `Game/Tools/Version.ps1` to check a build before it replaces the desktop version. See [What was tried](#what-was-tried).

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
| The program with its debug file, only if that desktop version crashed | The last 2. They can be large |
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
