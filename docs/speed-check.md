# Speed check: stopping a change that makes the game slower

**Built by an agent in the cloud on 24 December 2026, because the owner asked for it. How it works is the agent's choice, and nothing here is decided.** It ran in the cloud only. The end of this page says what was tried and what wasn't.

The speed that's being won on `perf-all` is easy to lose again: one more part per tower, one more paint per model, one more thing that ticks. This check notices that before the change is merged. It has three parts.

| Part | Where it runs | How long | What it says |
|---|---|---|---|
| `speed_check.py count` | Anywhere Unreal is, also without a graphics card | About 2 minutes for all 91 scenes, 20 seconds for one tower | Counts what every scene asks of the processor and compares that with limits |
| `speed_check.py time` | On the PC | About 6 minutes | Real frame times in the three fixed scenes, compared with the last saved run on that computer |
| `speed_check.py lint` | On GitHub for every pull request, at no cost, without Unreal | About 15 seconds | A limit that was raised says why, and what the change adds to the code |

## Why counting

The cloud has no graphics card, so it can't measure frame rates. The PC can, but its numbers move by a few percent from run to run, and only one agent sits there.

What can be counted is what makes the frame rate: how many draw orders go to the graphics card, how many parts exist, how many things think in every picture. [speed-findings.md](speed-findings.md) says the processor is the wall on the owner's PC, so these count for more than triangles. The counts come from the world by rules of their own and never from the graphics card, so they are the same on every computer.

## What's counted

`FSpeedCount` in `SpeedCount.cpp` looks at the world in every twelfth measured picture of a scene and takes the middle value.

| Count | The rule |
|---|---|
| `draw_orders` | For every part in view: one per paint of the model, for every lighter version of it that's in use. A group of instances counts once per lighter version in use, however many instances it has. The map's own ground isn't in it, because Unreal picks its triangles itself (Nanite) |
| `shadow_orders` | The same for parts that cast a shadow and are in view or close enough behind it to throw one in |
| `drawn_parts` | Parts that are shown and have something to show |
| `groups`, `instances` | Groups of instances with at least one live instance, and their live instances. What the pools park under the map isn't live |
| `parts` | Parts in use: everything that isn't a picture part, plus the shown ones. Hidden parts that the pools keep for later are left out, because how many there are depends on what was played before. They are in the report as `parts_kept` |
| `actors`, `ticking_actors`, `ticking_parts` | Actors in the world, and the actors and parts that think in every picture |
| `lights` | Lights that are on |
| `triangles` | Triangles of the parts in view, by the lighter version that Unreal's own rule would pick at that distance |
| `picture_mb` | The pictures that the paints of the parts in view use, each one once, at full size: one byte per dot and a third more for the smaller copies. Only the game's own pictures |
| `instances_sent`, `groups_rebuilt` | Per picture: instances whose place was sent to the graphics card again, and groups that had to be built again. From the counters the game already had |

Everything is also split by the kind of actor it belongs to (`RoundGame`, `Crowd`, `Arsenal`, `BuggyPawn` and so on). When a count goes up, the check says whose it is.

## The scenes

They are scenes of the [fixed speed test](speed-test.md), with the same seed, place and camera every time.

- **The three fixed moments:** `crowd_700` (700 surfers with 45 towers), `merged_crowd` (six merged weapons) and `redwater_wave` (Redwater's fullest wave).
- **One per map:** `map_coast`, `map_redwater`, `map_dam`. The five new maps get counted as soon as they are in the game's content. A map that isn't there is skipped and named.
- **One per tower and path:** `tower_Freezer_a`, `tower_Freezer_b` and so on, 30 scenes. One finished tower beside Coast's first road, with 140 surfers walking past.
- **One per merged tower:** `merged_CarWash` and so on, 14 scenes.
- **One per weapon:** `weapon_SharkPack` and so on, 41 scenes. The weapon at its last level with its mini evolution, or the merged weapon, in a crowd of 200. It's made to fire at two fixed moments, so slow weapons show up too.

For a tower or weapon the numbers are **what that thing adds**. The same scene runs once without it (`tower_none`, `weapon_none`), and the check takes the difference, kind of actor by kind of actor. The crowd is left out of the difference, because it's the same crowd that only stands somewhere else.

New towers and weapons get a scene by themselves, because the list comes from the game's data.

## The limits

`Game/Tests/speed-limits.json` has one line per scene. `Game/Tests/speed-counts.json` has what the scenes needed when the limits were last set, split by kind of actor. It's only there so the check can say what grew.

A limit is what was counted plus some room, because the same code doesn't count exactly the same twice: the game's threads don't always finish in the same order, and some parts sleep while there's nothing to do. Six runs of the same code differed by this much:

| Count | Biggest difference between six runs | Room: percent, but at least |
|---|---|---|
| Draw orders | 7 for one weapon, 5% in a full scene | 4%, 8 |
| Draw orders for shadows | 1, 4% | 5%, 4 |
| Parts drawn, groups, parts | 5, 3% | 3%, 6 |
| Instances | 178, 2% | 8%, 150 |
| Actors | 0 | 0%, 2 |
| Parts that tick | 1 | 0%, 1 |
| Actors that tick, lights | 0 | none: every single one counts |
| Triangles | 40,000, 2% | 12%, 40,000 |
| Pictures in view | 11 MB, 5% | 5%, 12 MB |
| Instances sent | 7% | 12%, 60 |

The biggest differences in draw orders, parts and triangles come from one weapon, Meteor Landing, whose meteors land inside the counted seconds in one run and just outside in the next. Every other tower and weapon differs by 3 draw orders at most.

Four things keep false alarms away:

- The room comes on top of the highest of five runs, not of one.
- While counting, every scene starts all of the game's chance from its own seed. Without that, weapon scenes differed twice as much.
- When a run is over a limit, the check counts those scenes a second time by itself and only complains about what is over both times.
- A tower or weapon gets one part that ticks for free in its own scene, because of the sleeping. The full scenes catch it anyway: one more ticking part per tower is 45 more in `crowd_700`.

Sixteen full runs have stayed within the limits of their code so far: ten before `perf-all` moved on, six after.

**Going over a limit on purpose** is fine, but it has to be said:

```
python Game/Tools/speed_check.py count --accept "The freezer got a second ice block, and it reads much better"
```

That raises the limits this run is over and writes the day, the old and new number and the sentence into the file. Commit both files with the change. A limit that was raised by hand, without such a line, fails the check on GitHub.

**The limits belong to the content they were counted with.** The cloud's models and maps can be older than the PC's. On a computer whose content differs, compare two runs with each other instead: count the code before the change, then the code with it.

```
python Game/Tools/speed_check.py count --tag before          on the branch without the change
python Game/Tools/speed_check.py count --against Game/Saved/SpeedTests/before-counts.json
```

**After a win**, `count --tighten` lowers every limit to what the run needs now, so the win can't be lost again. It never raises one. It also gives new scenes their first limit.

## Running it

In the cloud, with Unreal [set up](cloud-guide.md):

```
python3 Game/Tools/speed_check.py count                                  everything, about 2 minutes
python3 Game/Tools/speed_check.py count --only towers,merged_towers      only these parts: scenes, maps, towers, merged_towers, weapons
python3 Game/Tools/speed_check.py count --scenes tower_Freezer_a         only these scenes, about 20 seconds
python3 Game/Tools/speed_check.py count --table                          also prints a table for the pull request
```

On the PC it's the same command with `python`. It finds Unreal in the usual folders, or takes `--engine` or `UE_ROOT`. It starts the editor's game without a window and without pictures, so it doesn't need the graphics card. It still needs the processor for two minutes, so run it while the owner isn't playing.

Exit code 0 means fine, 1 means over a limit, 2 means it couldn't run.

The game's part is `-SpeedCount` next to `-SpeedTest=...`. It writes `Saved/SpeedTests/<tag>-counts.json`. `-SpeedTest=towers`, `merged_towers` and `weapons` are the new groups of scenes.

## Real frame times on the PC

```
python Game\Tools\speed_check.py time
```

It plays `crowd_700`, `merged_crowd` and `redwater_wave` three times, fullscreen at 1920 x 1080 with the frame rate open, 20 seconds each, and takes the best average and the middle one of the slowest 1%. Then it compares with the numbers saved on that computer and says `SLOWER`, `faster` or `no difference` per scene. Slower means more than 5% on average or 10% in the slowest 1%, and more than one and a half times what the three turns differ among themselves. It also says how far the slowest 1% is from 144 fps.

The first run saves its numbers. After that, `--save` makes the current run the one to compare with, so do that on `perf-all` before trying a change. `--exe Packaged\Windows\WipeoutBuggy.exe` measures the packaged game instead of the editor's, which is what the owner plays. The numbers are kept per computer and per way of running, and they are not in Git.

Close other programs first, and don't run it while the owner is playing.

## The check on GitHub

`.github/workflows/speed-check.yml` runs `speed_check.py lint` for every pull request that touches the game's code, the limits or the tool. It fetches only three folders, takes about 15 seconds, and costs nothing: GitHub's standard machines are free for public repos.

It can't count, because counting needs Unreal: 26 GB that only run with the owner's licence, and the maps aren't in Git. So it checks what can be checked from the files:

- **Fails** when a limit is higher than on the branch the change goes into and no `--accept` line says why, or when the saved counts are over their own limits.
- **Tells**, without failing, when the change adds an actor or part that can tick, a place that makes a part or a place that spawns an actor, and when a scene lost its limits.
- **Reminds** to run `count` where Unreal is, when the change touches the game's code and the limits weren't touched.

So the real gate is `count`, run by whoever has Unreal: an agent in the cloud before it opens a pull request, or the agent on the PC before it merges.

## In the F1 menu

On the page **Speed test**:

- **Show draw orders, parts and ticks of this moment:** counts the world twice a second while you play and shows the line on screen.
- **Speed tests also count:** every speed test started from the menu also writes its counts.
- **Run every tower by itself, both paths**, **Run every merged tower by itself**, **Run every weapon by itself, evolved:** the new groups of scenes.
- **Show last count on screen.**

## How it's hooked in

New files: `SpeedCount.h`, `SpeedCount.cpp`, `SpeedCountPage.cpp`, `Game/Tools/speed_check.py`, the two files in `Game/Tests` and the workflow. They build by themselves.

[speed-check/hooks.patch](speed-check/hooks.patch) connects them: nine places in `SpeedTest.cpp` (eleven lines) and a row for the F1 lines in `how-to-run.md`. Without it, `-SpeedCount` and the new groups do nothing. Apply it as [cloud-guide.md](cloud-guide.md) says.

## What the first count found

Counted on `perf-all` as it was on 24 December in the evening, on Linux without pictures. These are the highest of five runs.

| Scene | Draw orders | For shadows | Parts drawn | Groups | Instances | Things that tick | Triangles | Pictures in view |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `crowd_700` | 799 | 741 | 1,173 | 1,043 | 3,333 | 18 | 2,829,000 | 550 MB |
| `merged_crowd` | 222 | 129 | 490 | 403 | 5,584 | 22 | 861,000 | 387 MB |
| `redwater_wave` | 444 | 391 | 544 | 426 | 2,116 | 18 | 1,302,000 | 550 MB |
| `map_coast` | 585 | 501 | 628 | 539 | 5,952 | 19 | 1,955,000 | 517 MB |
| `map_redwater` | 509 | 457 | 648 | 528 | 2,297 | 18 | 1,505,000 | 550 MB |
| `map_dam` | 548 | 510 | 868 | 640 | 9,774 | 19 | 1,546,000 | 334 MB |

- **In `crowd_700` the towers are most of it:** 580 of the 799 draw orders belong to the 45 towers, 70 to the car, 48 to the water tank and 20 to all 700 surfers.
- **A finished tower adds 23 to 72 draw orders.** The heaviest are Max Volume and Bank on their second path (72 each), then Whirlpool (64) and Shirt Cannon (63). The lightest is the Freezer (23).
- **A merged tower adds 8 to 34,** so less than the two towers it's made of. Go With The Flow is the heaviest.
- **A weapon adds 2 to 25,** except Ghost Cars with 60, of which 37 are for shadows.
- **Few things tick, and no tower or weapon adds a ticking actor.** The check already showed a win while it was being built: `perf-all` moved on by about forty changes, and the parts that tick in `crowd_700` went from 12 to 5.

The cloud's content is older than the PC's. Changes that need new models, like joining a weapon's painted and glowing part into one draw order, aren't in these numbers yet.

## What was tried and what wasn't

Tried, all in the cloud on Linux without a graphics card:

- The game builds with the new files, with and without the hooks.
- Sixteen full counts, ten of the code before `perf-all` moved on and six after. All stayed within the limits of their code.
- A limit lowered by hand: the check counted a second time and failed. `--accept` with a sentence raised it and wrote the line. `--accept` with two words was refused.
- `--against` with two runs of the same code: no difference.
- `lint` on a copy: nothing changed passes, a limit raised by hand fails, raised with a reason passes and says so, a new ticking actor gets a note.
- `time` ran through twice with a pretend graphics card: three scenes, two turns, saved numbers, then "no difference". Its frame rates mean nothing there. The rule for slower was tried with made-up numbers.

Not tried:

- **Nothing ran on Windows.** The new code avoids names that hide other names, which is what stops Visual Studio, but only the PC's compiler can say.
- **`time` with a real graphics card,** and whether 5% and 10% are the right lines for the PC.
- **`count` on the PC.** It uses the same rules without pictures, so the same content should count the same, but nobody compared. The PC's content is newer than the cloud's, so some scenes will be over or well under at the first run. `count --accept "counted with the PC's content" --tighten` sets every limit to what the PC counts, once.
- **The five new maps,** which weren't in the cloud's content. They have no limits yet.
- **The F1 lines on a screen.** They build, and they call the same counting the runs used.
- **Counting with pictures on.** The rules don't ask the graphics card, but it never ran that way.
