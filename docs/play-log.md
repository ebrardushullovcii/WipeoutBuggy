# Your rounds and your problems, written down

**Built by agents, 23 December 2026. Checked with a stand-in compiler, but not compiled in Unreal yet, and nobody has seen it run.**

Both desktop configurations use `%LOCALAPPDATA%\WipeoutBuggy\Saved`. A new friends' zip uses `%LOCALAPPDATA%\WipeoutBuggyFriends\Saved`. To read that copy locally, pass its `Problems` folder to `problems.py --folder` and its `Runs` folder to `play_report.py --runs`. Both tools read game files directly and work without an engine log. See [the desktop checks](version-check.md#shipping-on-the-desktop) for the screenshot, saved moment and round link. **Nothing is ever sent anywhere.**

## F3: something is wrong, annoying or great

Press F3 at any moment, also in a race. The game keeps a picture, the last 15 seconds of driving in numbers and the exact moment. Then the world stands still and you can type a few words. Tab switches between problem, annoying, great and idea. Enter is done, Escape leaves it without words.

Each one gets its own folder in `Problems`, with `problem.json`, `picture.png` and `moment.json`. Agents read them like this, in `Game/Tools`:

```
python problems.py                                          what is still open
python problems.py show 2026-12-23_191405                   everything about one
python problems.py done 2026-12-23_191405 "fixed in abc1234"
```

**To go back to that moment,** pick it on the Problems page of the F1 menu. Agents can also photograph it without playing, see [moments.md](moments.md). A `.json` that somebody puts into the folder `Moments` shows up on the same page. A round started this way pays no garage points, and your own waiting round stays as it is.

### Reopening a race

Select a race report in F1 → Problems → Go back to a kept moment. The course loads and pauses so you can get ready. Choose Keep racing to drive on. A report from the results opens at the finish. This is practice. It cannot pay, set a best time, collect a wheel or open another map. Race again uses your own car. A course you haven't opened or a grid that differs from your race settings stays in practice. If a report no longer fits the course, its starting grid stays in practice too.

The summary names the course, driver, health, maximum health, elapsed time, place, distance and style points. Each row in the driving history uses the race clock and actual car health. The history starts fresh for each race. A race zip leaves out the log from the last defense.

The moment holds the grid, cars in motion, items, rival decisions, course progress, boxes, bridges, flattened corn and the boarding plane. It restores the state at the report. It does not replay the preceding inputs or guarantee the same outcome on the next physics step. The camera, effects and sound start on the receiving machine. Use the same game version and settings for a close comparison. The course and roster must be available. The command-line round photography tool is for defenses.

### The zip to send

In a copy for friends, F3 also puts **one zip on the desktop**, called "Wipeout Buggy problem" with the date. They send it themselves, however they like. In any other copy it's a switch on the Problems page of the F1 menu, next to a line that makes a zip of the last one.

| In the zip | What it is |
|---|---|
| `what-is-in-here.txt` | A list of the rest, in plain words |
| `problem.json`, `picture.png`, `moment.json` | The same as in the folder |
| `round.jsonl` | That round, or the last one of the last 24 hours |
| `settings.json`, `computer.txt` | Settings of the game, and processor, memory, graphics card, driver, Windows, quality, and how smooth the last minute of driving was: average and slowest second in FPS, how many pictures took longer than 50 ms, and the longest one |
| `crash-1.txt` to `crash-3.txt` | The last crashes of the last two weeks, as text, with the version, map, wave and car as they were at most a second before. Never the crash dump, since it holds a piece of the computer's memory. A Shipping build gives addresses, which the `.pdb` of that version turns into places in the code |
| `log.txt` | The end of the log, without the lines that hold a permanent number of the computer or an Epic account. A Shipping build writes none |

**The user name, the computer's name and every folder path are taken out** of all texts, also in the log and the crashes. `D:\Games\Buggy\x.exe` becomes `[folder]/x.exe`. In game data a short name stays outside of paths, because it could be a driver or a tower. Lines about headphones and other sound devices go, since those are often called after somebody. **Not found:** a name glued to other letters, like janem2, because cutting pieces out of words would make the log unreadable. The words somebody typed stay too, apart from paths. If the desktop is locked, the zip lands in `Saved\Reports` and that folder opens. The code is `ProblemZip.cpp`, and `python3 harness/harness.py problemzip` tests it with files full of names.

To read one, unpack it into a new folder in `Problems`. `problems.py` then shows it like your own.

## Every round you play

One file per round in `Runs`, one JSON object per line. `python play_report.py` lists the last ten and what they have in common, `python play_report.py -n 1 -w` tells the last one wave by wave.

| Line | What's in it |
|---|---|
| `start` | Version, map, difficulty, driver, car, seed, tower kinds, what differs in F1 |
| `wave` | Seconds of fighting and of building before it, tank and car with who hurt them, damage by weapon and tower, XP before and after, repairs, chests, speed, boost, drift and air, slow pictures with their place, how many surfers were within 40 m of the car (on average, percent of the time with fewer than 10, longest dry spell), and the way you drove, one point per second |
| `event` | A chest with what it offered, what you took and how long you thought. A tower built, upgraded or gone. A hard hit, a leak in the tank, stuck, put back on the road, an F1 line you used, a broken rule |
| `spike` | Written automatically by the always-on 10-second black box (<0.05 ms/frame) whenever a frame is much slower than its neighbours: timings (frame, game, draw, GPU, RHI, wait, top parts), counts (surfers alive/seen, towers, shots, effects, instances, proxy rebuilds, draw calls, triangles, memory), events (wave, boss, chest, merge, evolution, loading, shader, GC, menu), and the likely reason |
| `end` | Won, lost by the car, lost by the tank or left, with the totals, plus the round's full FPS spread (`fps_spread`) and the 20 worst moments with their diagnosed reasons (`worst_20_moments`) |

- **`counts` is false once F1 changed the rules of that round,** so those don't mix with real ones. Each line of the menu decides that for itself: camera, sound, signs, looks and numbers that are only shown don't matter. `f1_rules` in the `start` line lists what did, and every `f1` event says it as `rules`.
- **It costs almost nothing:** it looks four times a second and writes a few lines when a wave is over. The page "Your rounds" in F1 switches it off.
- **The number that matters most is car damage per minute.** Every simulated win rate depends on it.
- Robots write the same files with `-RoundTest=mixed -PlayLog`, into `Game/Saved/Runs`. That's how a robot and a person can be compared.

## Rules that must always be true

Once a second the game checks a few things, for you and for robots with `-PlayLog`: the car is on the map, health and XP make sense, what hurt the tank adds up, a wave ends when nobody is left, and no surfer stands around for 15 seconds without a reason. A broken rule becomes a problem of the kind "Rule" with a picture and a moment, once per round. New rules go into `RoundRules.cpp`.

## Later, with real players

Only an idea, and nothing of it is built. The game would first ask, clearly and with "no" as an equal choice, whether it may send these same files. They have no name in them, and they'd have to stay that way: no computer name, no address, no typed words. A small server would keep them for a limited time, and players could have them deleted. Steam's own playtest and its crash and hardware numbers come first, because they need no server.
