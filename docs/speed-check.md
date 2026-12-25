# Speed check: stopping a change that makes the game slower

**Built by an agent in the cloud on 24 December 2026, because the owner asked for it. How it works is the agent's choice, and nothing here is decided.** The races came the same evening, from the agent that works on race speed, and the late rounds that night, from the agent that guards the new maps. It ran in the cloud only. The end of this page says what was tried and what wasn't.

The speed that's been won on `next` is easy to lose again: one more part per tower, one more paint per model, one more thing that ticks. This check notices that before the change is merged. It has three parts.

| Part | Where it runs | How long | What it says |
|---|---|---|---|
| `speed_check.py count` | Anywhere Unreal is, also without a graphics card | About 2 minutes for the 91 scenes of the tower game, half a minute more for the races, 3 minutes more for the eight late rounds, 20 seconds for one tower | Counts what every scene asks of the processor and compares that with limits |
| `speed_check.py time` | On the PC | About 6 minutes | Real frame times in the three fixed scenes, compared with the last saved run on that computer |
| `speed_check.py lint` | On GitHub for every pull request, at no cost, without Unreal | About 15 seconds | A limit that was raised says why, and what the change adds to the code |

## Why counting

The cloud has no graphics card, so it can't measure frame rates. The PC can, but its numbers move by a few percent from run to run, and only one agent sits there.

What can be counted is what makes the frame rate: how many draw orders go to the graphics card, how many parts exist, how many things think in every picture. [speed-findings.md](speed-findings.md) says the processor is the wall on the owner's PC, so these count for more than triangles. The counts come from the world by rules of their own and never from the graphics card, so they are the same on every computer.

## What's counted

`FSpeedCount` in `SpeedCount.cpp` looks at the world in every twelfth measured picture of a scene and takes the middle value.

| Count | The rule |
|---|---|
| `draw_orders` | For every part in view: one per paint of the model, for every lighter version of it that's in use. A group of instances counts once per lighter version in use, however many instances it has. A part that is told which lighter version to draw counts with that one, whatever its distance. The map's own ground isn't in it, because Unreal picks its triangles itself (Nanite) |
| `shadow_orders` | The same for parts that cast a shadow and are in view or close enough behind it to throw one in |
| `drawn_parts` | Parts that are shown and have something to show |
| `movable_parts` | The shown parts that may move. Each one is sent to the graphics card by itself whenever it moves, and its shadow can't be kept from the last picture |
| `bodies` | The shown parts that fall and roll by themselves, like the cones and tires of a race |
| `groups`, `instances` | Groups of instances with at least one live instance, and their live instances. What the pools park under the map isn't live |
| `parts` | Parts in use: everything that isn't a picture part, plus the shown ones. Hidden parts that the pools keep for later are left out, because how many there are depends on what was played before. They are in the report as `parts_kept` |
| `actors`, `ticking_actors`, `ticking_parts` | Actors in the world, and the actors and parts that think in every picture |
| `lights` | Lights that are on |
| `triangles` | Triangles of the parts in view, by the lighter version the part is told to draw, or else the one Unreal's own rule would pick at that distance |
| `picture_mb` | The pictures that the paints of the parts in view use, each one once, at full size: one byte per dot and a third more for the smaller copies. Only the game's own pictures |
| `instances_sent`, `groups_rebuilt` | Per picture: instances whose place was sent to the graphics card again, and groups that had to be built again. From the counters the game already had |
| `blocking_loads` | Files the game stopped and waited for while the scene was measured. Each one holds up the picture, often for a tenth of a second, so there's no room: the limit is what was counted, and for the races that's none. The check names the files. Loads in the background don't count |

Everything is also split by the kind of actor it belongs to (`RoundGame`, `Crowd`, `Arsenal`, `BuggyPawn` and so on). When a count goes up, the check says whose it is.

## The scenes

They are scenes of the [fixed speed test](speed-test.md), with the same seed, place and camera every time.

- **The three fixed moments:** `crowd_700` (700 surfers with 45 towers), `merged_crowd` (six merged weapons) and `redwater_wave` (Redwater's fullest wave).
- **One per map:** `map_coast`, `map_redwater`, `map_dam`. The five new maps get counted as soon as they are in the game's content. A map that isn't there is skipped and named.
- **One per tower and path:** `tower_Freezer_a`, `tower_Freezer_b` and so on, 30 scenes. One finished tower beside Coast's first road, with 140 surfers walking past.
- **One per merged tower:** `merged_CarWash` and so on, 14 scenes.
- **One per weapon:** `weapon_SharkPack` and so on, 41 scenes. The weapon at its last level with its mini evolution, or the merged weapon, in a crowd of 200. It's made to fire at two fixed moments, so slow weapons show up too.
- **One late round per map:** `late_coast`, `late_redwater`, `late_dam`, `late_ship`, `late_corn`, `late_airport`, `late_ski` and `late_moon`. The hardest moment of a round, with the car driving through it. [The late rounds](#the-late-rounds) says what's in it.
- **One per race:** `race_saltrush`, `race_pipedream`, `race_downthedrain`, `race_abandonship`, `race_shortcut`, `race_finalboardingcall` and `race_blackrun`. Eight racers, 150 seconds of driving. [The races](#the-races) says how they are counted.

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
| Parts that may move | 4 in a race | 3%, 4 |
| Bodies that fall and roll | 0 | 0%, 2 |
| Instances | 178, 2% | 8%, 150 |
| Actors | 0 | 0%, 2 |
| Parts that tick | 1 | 0%, 1 |
| Actors that tick, lights | 0 | none: every single one counts |
| Triangles | 40,000, 2% | 12%, 40,000 |
| Pictures in view | 11 MB, 5% | 5%, 12 MB |
| Instances sent | 7% | 12%, 60 |
| Files waited for | 0 | none |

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

**The limits belong to the content they were counted with.** The cloud's models and maps can be older than the PC's, and one cloud machine's can be older than another's. The check says so when a scene has under a third of its draw orders: that is rarely a win, and usually a tower whose models aren't there. It happened on 24 December: ten merged-tower scenes were over their limits on a machine with content from the day before, and no change to the code had done it. The Decoy tower's and the handbag's models were missing, so the game drew stand-in cubes and balls with shadows, and `tower_Decoy_a` counted 6 draw orders of 67. On a computer whose content differs, compare two runs with each other instead: count the code before the change, then the code with it.

```
python Game/Tools/speed_check.py count --tag before          on the branch without the change
python Game/Tools/speed_check.py count --against Game/Saved/SpeedTests/before-counts.json
```

**After a win**, `count --tighten` lowers every limit to what the run needs now, so the win can't be lost again. It never raises one. It also gives new scenes their first limit.

## The races

A tower scene looks at one place for five seconds. A race doesn't hold still: the car drives through bends, past the spectators and into the pack, and the picture is light in one place and heavy in the next. So a race is counted differently in two ways.

- **It's counted for 150 seconds of driving** (`--lap`), which is 750 samples. The seven races play in a game start of their own, one level after the other. The two that are in the cloud's content take 35 seconds together.
- **Its limits are for its heavy places.** For every count the check takes the value that only one sample in twenty goes over, not the middle one. The goal is 144 pictures a second in the slowest moments, and the middle of a lap says nothing about those. The very highest sample isn't used, because one odd moment would decide it.

A race whose level isn't in the computer's content is skipped and named, like a map.

**A race doesn't go the same way twice,** even with the same seed: the cars bump into each other a little differently, and after a minute they are somewhere else. Seven runs of the same code differed by 5% in draw orders (240 to 252 in Salt Rush, 152 to 161 in Pipe Dream), by 14% in triangles, and by 1% in parts. The limits are the highest of five runs plus the usual room, so the check notices what makes a race about a tenth heavier, and anything that adds parts, things that tick, bodies or lights at once. It can't see a change of a few draw orders in a race. A tower or weapon scene can, because it holds still.

What the first count found, on `perf-all` as it was on 24 December at 20:00, on Linux without pictures. The highest of five runs, in the heavy places:

| Race | Draw orders | For shadows | Parts drawn | That may move | Bodies | Groups | Instances | Things that tick | Triangles | Pictures in view |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `race_saltrush` | 252 | 216 | 444 | 215 | 141 | 125 | 2,942 | 37 | 798,000 | 148 MB |
| `race_pipedream` | 161 | 142 | 339 | 75 | 0 | 176 | 1,715 | 33 | 599,000 | 188 MB |

- **The check sees the spectators.** With them hidden (`-SpeedOff=RaceNoPeople`), Salt Rush goes from 252 to 189 draw orders and from 798,000 to 616,000 triangles, and the check says it's well under its limit. When they get one paint, `count --tighten` keeps that win.
- **Salt Rush has 215 parts that may move, Pipe Dream 75.** The difference is the 141 cones and tires, each a part and a body of its own.
- **It doesn't see twin wheels.** Unreal draws two parts with the same model and the same paint with one order. The count takes every part by itself, so [`RaceTwinWheels`](race-speed.md) changes nothing here. Real draw calls on the PC show it.
- **A race waited for two files,** the seagull's model and its flying, the first time a racer threw one. [`RaceLoadFirst`](race-speed.md) loads them before the start, and the limit is none now.
- **Nine merged-tower scenes wait for 36 files,** all in `Art/Merged`, more than three seconds after the merge. No other scene waits for any. They have no limit for it until the limits are next set.
- The other five races have no limits yet, because their levels aren't in the cloud's content. `count --only races --tighten` on the PC gives them one.

## The late rounds

A map scene looks at one early wave. The moment that decides whether a round stays above 144 pictures a second comes at its end, so every map has a scene for that, and every new map gets one by itself, because the list comes from `data/maps.csv`.

What's in `late_<map>`:

- **The map's last wave on Hard** with its own kinds of surfers, at the health and damage of that wave. On the dam and at Redwater it's wave 28 of 30, where the speed test starts all its rounds on these two maps.
- **600 surfers alive, about 200 of them within 30 m of the car.** Whoever dies is replaced: near the car while fewer than 200 are there, on the map's roads otherwise. When the car's crowd needs room, the oldest surfers far away leave. Over a count 140 to 210 stood around the car on average.
- **35 finished towers** of every kind the game has, on the map's own squares nearest the fight first and on free ground around it after that.
- **Six merged weapons** at once, with five upgrades at level 3: Tsunami, Pinball, Storm Grid, Ghost Army, Meteor Shower and Sharknado.
- **The map's last boss,** who comes back when he dies.
- **The map's big event,** started again whenever it ends: the Ice Cube on the ship with its 12 degrees of lean, the Harvest in the corn, Flight 9 at the airport, the Snowman's head in the ski valley, WHY on the moon, the storm tide on the coast and the drop at Redwater. The dam has none.
- **The car drives a loop** around three quarters of the way down the first road, 18 m back and forth, and **the picture is the driving camera,** not a fixed one. So the towers come into view and leave it again, as they do when you play.

Like a race it's **counted for longer, 30 seconds (`--late`), and limited by its heavy places:** the value that only one sample in twenty goes over. The eight late rounds play in a game start of their own and take 3 minutes together. With the towers drawn piece by piece it was 7.

**A late round doesn't go the same way twice,** less so than a race, because 600 surfers, 35 towers and six weapons fight for half a minute. Five counts of the same code differed like this:

| What | Differed by | Room in the limit | So the check notices |
|---|---|---|---|
| Parts drawn, parts in use, groups, actors | 1 to 4%, nothing for actors | 3%, none for actors | One more part per tower, or per kind of surfer |
| Bodies, lights, actors that tick, files waited for | Nothing | None | Any new one, at once |
| Parts that tick | One or two came and went on two maps | 2 parts | Three more |
| Parts that may move | 1 to 6% | 5% | A tenth more |
| Draw orders, also for shadows | 2 to 12% | 8% | About a fifth more, in the heaviest places |
| Instances, pictures in view | 2 to 17% and 1 to 15% | 20% and 8% | A third more |
| Instances sent per picture | 4 to 34% | 30% | Half as many again |
| Triangles | 2 to 216% | 40% | Only what doubles them, and on some maps not even that |

That's from the five counts with every tower as one mesh. With the towers drawn piece by piece the same table read much the same, because their 1,200 parts never changed. **Redwater goes two ways** and isn't in the table's first, fourth and sixth lines: two of its five counts had 13% more parts drawn, 20% more groups and 37% more instances than the other three. Its limits are made from the heavier ones.

The limits are the highest of five counts plus that room, which is wider than a tower scene's where a late round differs more (`LATE_ROOM` in the tool). Each of the five counts stays within limits made from the other four. **So a late round guards parts, groups, ticking things, bodies, lights and waits well, draw orders roughly, and triangles hardly.** A change of a few draw orders shows in the tower and weapon scenes, which hold still.

What the counts found on `next` (407a335d, with PR 291's fix) with the maps' finished looks and every tower as one mesh, on Linux without pictures. The highest of five counts, in the heavy places:

| Late round | Draw orders | For shadows | Parts drawn | That may move | Bodies | Groups | Instances | Things that tick | Triangles | Pictures in view |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `late_coast` | 513 | 317 | 519 | 327 | 4 | 344 | 8,229 | 24 | 4,946,000 | 934 MB |
| `late_redwater` | 437 | 303 | 541 | 423 | 46 | 344 | 5,184 | 19 | 7,895,000 | 927 MB |
| `late_dam` | 437 | 313 | 804 | 478 | 143 | 493 | 13,398 | 20 | 10,248,000 | 899 MB |
| `late_ship` | 453 | 311 | 476 | 397 | 45 | 264 | 5,608 | 21 | 7,360,000 | 884 MB |
| `late_corn` | 585 | 255 | 908 | 822 | 40 | 746 | 29,989 | 19 | 6,112,000 | 884 MB |
| `late_airport` | 407 | 262 | 422 | 300 | 0 | 300 | 7,226 | 19 | 4,657,000 | 835 MB |
| `late_ski` | 384 | 284 | 416 | 303 | 0 | 305 | 6,154 | 19 | 5,718,000 | 828 MB |
| `late_moon` | 358 | 254 | 368 | 301 | 0 | 256 | 4,464 | 17 | 4,429,000 | 802 MB |

**The first limits were made a day earlier with the towers drawn piece by piece,** on c1f4ba8f: 1,084 to 1,415 draw orders and 1,534 to 2,082 parts drawn. PR 241's joined meshes took 1,150 parts out of every late round, so those limits guarded nothing any more and were lowered to these counts. One limit went up with a reason: the coast's triangles, which two of ten counts of the same code went 3% over.

No late round stopped and waited for a file. [map-speed.md](map-speed.md) says which map is heaviest and why.

**The same night gave first limits to everything else that had none,** from five counts on `next` (three for the weapons): the plain scenes of the five new maps, the five races whose levels weren't in the cloud's content before, and five weapons that came with `after` (Popcorn Cannon, Squirt Gun, Flip-Flop Launcher, Drive-In and Fire Brigade). 116 scenes have limits now.

**The other scenes' limits went down with the towers too.** Every scene with towers in it was mostly their pieces: the dam's plain scene had 448 of its 548 draw orders from them, and has 22 now. Five counts of the tower, weapon and map scenes on the same state lowered 98 limits, and each count stays within limits made from the other four:

| Scenes | Draw orders they may ask, before | Now | Parts drawn, before | Now |
|---|---:|---:|---:|---:|
| The 8 plain map scenes | 483 to 749 | 130 to 424 | 537 to 1,120 | 178 to 777 |
| `crowd_700` | 831 | 278 | 1,209 | 312 |
| `redwater_wave` | 462 | 242 | 561 | 286 |
| What one tower adds (30 scenes) | 31 to 80 | 11 to 37 | 20 to 75 | 9 to 33 |

The merged towers' and the races' limits stayed as they were, and the weapons' hardly moved. **The Inflatable Flamingo's limit went up, with its reason.** It was over in two of seven counts (216 instances where 207 were allowed, 66 MB of pictures in view where 59 were). Its merge, Gulp, got stronger numbers on purpose in d15d03c: a burp of 24 by 18 m instead of 7 by 5, twice the damage, a bite every 1.2 seconds instead of 2.9. It beats many more surfers in the scene, and every one leaves an XP gem, which is an instance of the effects: 160 where there were 34. With Gulp's old numbers the scene counts 92 instances and 46 MB again. Joyride (the UFO's) and Wobbly Tower (the crabs') grew the same way, from 127 and 71 instances to 170 to 220 and 150 to 180, and are still within their limits of 277 and 221. So a weapon scene also counts how much a weapon beats, not only what it draws.

**The check found something on `next` on its first run there:** `merged_crowd` sends 913 to 930 instances per picture, and its limit is 838. It's the tornado jets, about 200 instances more per picture in one pool: [map-speed.md](map-speed.md#why-merged_crowd-sends-more-than-its-limit-the-tornado-jets) has how that was found. The limit wasn't raised, because the owner is choosing between the jets and the clouds from before.

**A count that's over for a known reason says so.** While a decision like that is open, a line under "known" in `speed-limits.json` names the scene, the count and the reason, written by hand. `count` prints it next to the count that's over, so nobody hunts for it a second time, and `lint` checks that it names a scene and a count and gives a real sentence. Take the line out when it's decided.

**A count needs `CutWithoutPicture.cpp`.** Between 684d3f38 and PR 291 every count without pictures was about twice too heavy, because a game that draws nothing never took its first camera cut back and drew everything from then on. [rules-and-traps.md](rules-and-traps.md) has the trap.

## Running it

In the cloud, with Unreal [set up](cloud-guide.md):

```
python3 Game/Tools/speed_check.py count                                  everything, about 6 minutes, of which the late rounds take 3
python3 Game/Tools/speed_check.py count --only towers,merged_towers      only these parts: scenes, maps, towers, merged_towers, weapons, late, races
python3 Game/Tools/speed_check.py count --only races                     the seven races, 150 seconds of driving each (--lap)
python3 Game/Tools/speed_check.py count --only late                      the late round of every map, 30 seconds each (--late), about 3 minutes
python3 Game/Tools/speed_check.py count --scenes tower_Freezer_a         only these scenes, about 20 seconds
python3 Game/Tools/speed_check.py count --table                          also prints a table for the pull request
```

On the PC it's the same command with `python`. It finds Unreal in the usual folders, or takes `--engine` or `UE_ROOT`. It starts the editor's game without a window and without pictures, so it doesn't need the graphics card. It still needs the processor for six minutes, or two with `--only scenes,maps,towers,merged_towers,weapons`, so run it while the owner isn't playing.

Exit code 0 means fine, 1 means over a limit, 2 means it couldn't run.

The game's part is `-SpeedCount` next to `-SpeedTest=...`. It writes `Saved/SpeedTests/<tag>-counts.json`. `-SpeedTest=towers`, `merged_towers`, `weapons` and `late` are the new groups of scenes.

## Real frame times on the PC

```
python Game\Tools\speed_check.py time
```

It plays `crowd_700`, `merged_crowd` and `redwater_wave` three times, fullscreen at 1920 x 1080 with the frame rate open, 20 seconds each, and takes the best average and the middle one of the slowest 1%. Then it compares with the numbers saved on that computer and says `SLOWER`, `faster` or `no difference` per scene. Slower means more than 5% on average or 10% in the slowest 1%, and more than one and a half times what the three turns differ among themselves. It also says how far the slowest 1% is from 144 fps.

The first run saves its numbers. After that, `--save` makes the current run the one to compare with, so do that on `next` before trying a change. `--exe Packaged\Windows\WipeoutBuggy.exe` measures the packaged game instead of the editor's, which is what the owner plays. The numbers are kept per computer and per way of running, and they are not in Git.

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
- **Run the late round of this map** and **Run the late round of every map, one after the other:** [the late rounds](#the-late-rounds), with pictures, so you can see and feel the moment the check counts.
- **Show last count on screen.**

## How it's hooked in

New files: `SpeedCount.h`, `SpeedCount.cpp`, `SpeedCountPage.cpp`, `Game/Tools/speed_check.py`, the two files in `Game/Tests` and the workflow. They build by themselves.

[speed-check/hooks.patch](speed-check/hooks.patch) connects them: nine places in `SpeedTest.cpp` (eleven lines) and a row for the F1 lines in `how-to-run.md`. Without it, `-SpeedCount` and the new groups do nothing. Apply it as [cloud-guide.md](cloud-guide.md) says.

[speed-check/handbag-standins.patch](speed-check/handbag-standins.patch) is a fix that this found in `Handbag.cpp`: the handbag's stand-in shapes stayed where they were after a round ended, forever, and every new round made two more groups for them. It only happens where the handbag's models are missing. With the patch, eleven scenes in a row left nothing behind (the effect field went from 9 groups to 1 in the last one).

The races need no patch: the speed test already had them as scenes, and the tool only had to learn their names. [speed-check/linux-build.patch](speed-check/linux-build.patch) is one line in `SpeedSwitches.cpp` that stopped the Linux build on 24 December (a loop that can only run once, which Clang refuses).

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
- The races: seven counts of the same code, one with the spectators hidden, and a run of all seven names where five were skipped and named. The count now obeys a part that is told which lighter version to draw. That changed the draw orders of the full scenes by 5 at most (781 to 776 in `crowd_700`) and took 20,000 to 40,000 triangles off most tower scenes, because the towers pick lighter versions sooner than Unreal's own rule.
- `time` ran through twice with a pretend graphics card: three scenes, two turns, saved numbers, then "no difference". Its frame rates mean nothing there. The rule for slower was tried with made-up numbers.

Not tried:

- **Nothing ran on Windows.** The new code avoids names that hide other names, which is what stops Visual Studio, but only the PC's compiler can say.
- **The races' limits with the PC's content.**
- **`time` with a real graphics card,** and whether 5% and 10% are the right lines for the PC.
- **`count` on the PC.** It uses the same rules without pictures, so the same content should count the same, but nobody compared. The PC's content is newer than the cloud's, so some scenes will be over or well under at the first run. `count --accept "counted with the PC's content" --tighten` sets every limit to what the PC counts, once.
- **The late rounds with pictures.** They were counted and timed without a graphics card. On the PC they run like any speed scene: `-SpeedTest=late_ship`, or from the F1 page.
- **The new limits with the PC's content.** The cloud's has the old car and water tank, without PR 242's pieces with one paint, so a late round's limit is about 80 draw orders looser than the PC needs. `count --tighten` on the PC lowers them once.
- **The F1 lines on a screen.** They build, and they call the same counting the runs used.
- **Counting with pictures on.** The rules don't ask the graphics card, but it never ran that way.
