# Runs that only a real Windows PC can do

Written by an agent on 25 December 2026 for the version that goes to friends. **None of these scripts has run yet.** The small programs that read their results are tried on real files from earlier runs.

One script for each thing the cloud can't try. Each starts everything by itself, writes into `Game/Saved/PcRuns/<name>/` and ends with one line: `PASSED` or `FAILED` and why. That line is also the last one of `result.txt` there.

```
bash Game/Tools/pc-runs/1-first-start.sh
```

| Script | What it answers | Needs | About |
|---|---|---|---|
| `0-start-stop.sh` | The check before the others: the real game starts without a window, gets to its title, and is really gone seconds after it was stopped | Any build | 1 minute |
| `1-first-start.sh` | What a first start measures on this PC and which quality it picks. A second start changes nothing. Three pretend computers, a weak one, one in the middle and a strong one, get what the table says | Development build, PR 499 | 6 minutes |
| `2-weak-pcs.sh` | Frames a second, drawing thread and card for each of the five qualities, for Ultra drawn at 80% and Fast at 75%, and what cheaper shadows would bring Low and Medium. Says plainly when High is slower than Ultra | Development build | 8 minutes |
| `4-long-pictures.sh` | Abandon Ship, Final Boarding Call and the dam's finale, as they are and with the game stopping for a quarter of a second every second. The race may take 5% longer at most | Development build, PR 500 | 16 minutes |
| `5-tank-topps.sh` | Tank Topps' six start files once more, with what his team did in each round | Development build, PR 502, the start files | 7 minutes |
| `6-problem-report.sh` | The zip a friend sends: F3, a crash, F3 after the crash, F3 twice quickly. No name and no folder path in it | Shipping build, the owner's word about the firewall window | 8 minutes |
| `9-special-letters.sh` | Saving, loading, going on with a round and F3, with everything the game writes in a folder called "Åsa Müller" | Development or Shipping build | 8 minutes |
| `11-memory.sh` | Three maps and a race opened ten times over: is anything left in memory by a change of level? | Development build | 15 minutes |

The numbers are the ones in `PC-RUNS.md`. 3 and 7 belong to somebody else, and 8, 10 and 12 need a person, see the end.

`chain.sh` runs several of them one after the other in a slot that somebody else opens: it waits for a file that names the build, starts a script only when its minutes still fit, stops whatever is still running when the slot ends, and always writes a file with one line for each script.

**Every script has a hard limit of its own,** counted from the moment it gets its turn in the line. When it's over, the script and its game are stopped whatever they were doing, and the last line says so. So the line can never stand still behind one of these.

**Windows' own programs get their options with one slash, and `MSYS_NO_PATHCONV=1` in front** (`taskkill /T /F /PID`, `robocopy /E`). With two slashes and that variable set, the program gets the two slashes and refuses them. That once left a game running that the script then waited for, for half an hour.

## The owner's own files

Every script looks at three things before it starts anything and again at the end, and fails when one of them differs:

- **his save folder,** `%LOCALAPPDATA%\WipeoutBuggy`, every file, byte for byte
- **the picture settings of the copy he plays**
- **his desktop,** by the names of what lies on it

Nothing is ever written there. Every start of the game gets a save folder of its own, and:

- **Every start gets `-UserDir=` into the test's own folder.** A Shipping build would otherwise keep its settings, logs and crashes in the same folder as the owner's save, and a Development build inside the package that is tested. So results land in `<name>/user/Saved`, and every start begins with the settings a new computer has.
- **The first start** also gets `-GameUserSettingsINI=` with a file of its own, and `6-problem-report.sh` sends the zip to `-ReportTo=` instead of the desktop.
- **A test never reads anybody's F1 file,** so the frame rates and rounds are the game's own values.
- **No script runs from the copy the owner plays.** `WB_OWNER_GAME` names it, and a script that is pointed at it stops.
- **No script starts while a game runs that it didn't start itself.**

If he starts playing in the middle, the guard reports his own save as changed. It says so when a game is running at that moment.

## Where things are on a PC

From the environment, or from `notes/local.sh` beside the scripts, which Git ignores:

| | |
|---|---|
| `WB_GAME` | the folder `Windows` of a packaged Development build to test with |
| `WB_GAME_SHIPPING` | the same of a Shipping build |
| `WB_OWNER_GAME` | the folder `Windows` of the copy the owner plays. Only looked at |
| `WB_LINE` | the PC's line for heavy jobs. With it, a whole script is one job in the line: it waits its turn and starts nothing while he plays. If the line stops it, it starts over from the beginning |
| `WB_START_FILES` | for `5-tank-topps.sh`: the folder with `moments` and `data` |
| `WB_SHIPPING_OK=1` | for `6-problem-report.sh`: only once the owner has said what to do with the firewall's window |
| `WB_OUT` | another place for the results |

Every start has `-unattended`, so the line doesn't take a test for somebody playing.

## What each one counts as passed

**1, first start.** Its "FirstStart:" line came, with marks for the card and the processor. The choice is in `Settings.json` of the test's save folder. A second start with that folder wrote no such line and kept the choice. Card 60 and processor 120 gave "Fast, drawn at 50%", a card with 60% of an RTX 4060 for the screen gave "Ultra, drawn at 80%", and card 2000 with processor 400 gave Ultra at full size. What this PC itself gets is written down and not judged: an RTX 4060 should get Ultra at 1920 x 1080, Ultra drawn at 80% at 2560 x 1440 and Fast drawn smaller at 3840 x 2160, and its two marks are what `Gpu` and `Cpu` in `DefaultGame.ini` should become. The line also says which screen size the choice counted with.

**2, weak PCs.** Both comparisons are complete and were drawn at 100%, and the two plain runs of Fast were drawn at 100% and 75%. The numbers are for reading. The quality the game starts with has to be Ultra, and the first line of the table shows it. Ultra at 80% is measured against Ultra back and forth, like the qualities. Fast is no single setting, so Fast at 75% and at 100% are two plain runs: averages over 20 seconds, not the same kind of number as the others.

**4, long pictures.** Both races finished both ways, the robot at most 5% slower with long pictures and in trouble at most twice more often. The finale's test fails no more steps with them than without. The simulation had 12 to 15% without the repair and about 1% with it.

**5, Tank Topps.** Six rounds, all "time is up", no error, the car did nothing, and each round's report has the team's numbers. The damage stands beside 25 December's and the simulation's.

**6, problem report.** The zip opens and has its list, the problem, the picture and the computer's facts. No text in any zip has the Windows user's name, the computer's name or a folder path. After the crash the game wrote what happened and the next zip has `crash-1.txt`. F3 twice leaves the game running.

**9, special letters.** Four tests of the menus end with every stop good: `save`, then `load` on the same folder, `kept` with its zip, and `continue`. The save, the settings and the zip lie in the folder with the special letters, and nothing lies beside it under a mangled name.

**11, memory.** All forty visits are in the report. For each map the counts of objects and components are no higher on the last lap than on the second, and the memory in use climbs by less than 20 MB a lap. The 20 MB are the first guess from [before-friends-play.md](../../../docs/findings/before-friends-play.md). It opens levels and plays nothing.

## Two switches the problem report needs

`-CrashAfter=20` stops the game the hard way after that many seconds, and `-MenuTest=f3twice` presses F3 twice within one picture. Both came with PR 512. The crash only happens with a test's own `-ProfileDir=`, and never in the copy that `make_zip.py` packs for friends, so `6-problem-report.sh` needs the plain Shipping build.

A build from before still does the first step. The script looks into the program for the two names, says which steps it left out, and doesn't pass.

## Not covered

- **8, Alt+Tab while a map or race loads:** the game only notices that its window lost the front when it has a real window, and these scripts never open one. Nothing in the log says that the pause page came, so a script couldn't tell either.
- **10, started twice:** the second game only says "already running" when a person started it. With `-unattended`, a test or `-ProfileDir=` it is let through on purpose, and its message is a window that waits for a click. Both starts would also use the owner's real save.
- **12, the gamepad:** the owner's hands.

- **The message for a graphics card that is too old** and **DirectX 11**: a window somebody has to read and click.
- **The zip on the real desktop,** also where OneDrive keeps it: the scripts send it elsewhere on purpose. Once, by hand, with the owner's yes.
- **A PC that never had Unreal or Visual Studio.** That's a friend's computer or Windows Sandbox.
