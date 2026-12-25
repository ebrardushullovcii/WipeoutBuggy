# What a race costs

The goal: races that never drop below 144 pictures a second on the owner's PC, and far more most of the time.
This page says what a race holds, what is measured, and which switches find the rest. Counted and measured on 24 December on `perf-all`.

**The short version.** Without drawing, a race needs 1 ms a frame, even on a slow cloud machine. So the game's own thinking is not what holds a race back. Whatever does is in the drawing, and drawing can only be measured on a real graphics card. That is why this work brings a price switch for each thing in a race, and four cheaper ways that are off until the PC has measured them.

## What a race holds

`wb.Census` in the console, `-Census=8` on the command line, or "Count what this race holds" on the F1 page "Race speed" writes `Saved/Census/<level>.txt`. It only counts. The numbers below are from 8 seconds into the speed test's race.

| | Salt Rush | Pipe Dream |
|---|---|---|
| Parts that are drawn | 449 | 344 |
| Draw orders at full detail, per pass | 570 | 546 |
| of which not Nanite, so the processor sends each one | 241 | 158 |
| Parts that can move | 220 | 80 |
| Triangles at full detail | 4.5 million | 4.2 million |
| Bodies with their own physics | 157 | 14 |
| Things that think every frame | 21 actors, 14 parts | 20 actors, 13 parts |

A draw order is one section of a model: a part of it with its own paint. **An earlier version of this page counted paint slots instead, 714 and 576.** That was too many, because a plant has one slot for each of its four detail levels and only draws one.

Where Salt Rush's 241 orders that are not Nanite come from:

| Thing | Orders | Triangles | What stands out |
|---|---|---|---|
| The player's car | 67 | 147,000 | 27 for the body, 9 for each wheel. PR 242 brings it to 10 |
| Spectators and their boards | 60 | 890,000 | 75 figures with 10,988 triangles and 17 paints each, no lighter versions, and each group spans the whole course, 1,071 m |
| Plants | 49 | | One for each kind of plant, at each detail level in view. PR 242 is on these |
| Rivals' wheels and propellers | 30 | 48,000 | 28 wheel models, of which 14 are doubles. See below |
| Rivals' bodies and riders, and the driver | 15 | | One paint for each rival |
| Item boxes | 4 | 115,000 | All 44 boxes are moved every frame, also the ones far away, and their frames cast shadows |
| Sea, sky, gulls, lights and the rest | 16 | | |

The other 329 orders are Nanite, which the graphics card sorts out itself: 141 cones and tires, each its own part with its own physics, and the ground, the road and the course.

Pipe Dream has no spectators and no cones. Its 158 are the car, the rivals, 10 kinds of plants and the shows along the course.

## Looked for: orders spent for nothing

The count also looks for waste, and both races were driven for 150 seconds with it:

| Looked for | Found |
|---|---|
| The same paint in several sections of one model | None, in either race |
| A thing placed twice on the same spot | None. Lights and gulls that wait for their turn are parked on one spot, but they share one order |
| A thing that never comes into view | None. The far ground is only ever seen from 300 to 900 m, but it is Nanite |
| Hidden things that still think | One hidden skeleton of the race director |
| **The same model under two names** | **Every rival's two left wheels are one model with one paint, and so are its two right ones.** 28 wheel models where 14 would do |

The last one is found by `Tools/find_twins.py`, which runs in the Unreal editor and lists every model under `/Game/Art/Race` whose shape matches another's. Besides the wheels it finds a few houses, sails and parasols of the courses. Those are Nanite, where it costs nothing.

`RaceTwinWheels` makes each pair of wheels wear the same model, so Unreal sends the two as one order. That is 14 orders less in each pass, with nothing changed for the eye: the shape, its size and the paint are compared before a wheel changes its model. Rivals of the same kind share the shape of their wheels too, but each rival has its own paint, so those can't go together.

## What is measured

On a cloud machine with four slow cores and no graphics card, so nothing is drawn:

| Race | Frames a second | Average frame | Slowest 1% |
|---|---|---|---|
| Salt Rush, 8 racers | 995 | 1.01 ms | 1.44 ms |
| Pipe Dream, 8 racers | 1,017 | 0.98 ms | 1.56 ms |

Of that, the race's own code takes 0.13 ms.

Every switch below was compared there against the race as it is, in blocks of 3 seconds in the order off, on, on, off. None changed the frame by more than 0.03 ms. So on the game's side, none of these things costs anything. Their cost, if they have one, is in the drawing.

**Never measured so far: any race on a real graphics card.** [speed-map.md](speed-map.md) has numbers for rounds only.

## The switches

All of them are on the F1 page "Race speed", which shows up in a race, and on "What costs speed", which saves them. `wb.RaceSpeed <switch> <choice>` sets one from the console.

**Prices.** Each hides one kind of thing, so the speed test can say what it costs to have it. They are never saved.

| Switch | Hides |
|---|---|
| `RaceNoPeople` | Spectators and their boards |
| `RaceNoLoose` | Cones and tires |
| `RaceNoWheels` | Rivals' wheels and propellers |
| `RaceNoRiders` | Rivals' riders |
| `RaceNoBodies` | Rivals' bodies |
| `RaceNoBoxes` | Item boxes |
| `RaceNoPlants` | Plants |
| `RaceNoCopies` | Everything else that stands there as copies |

**Cheaper ways.** All off, which is the race exactly as it was. Two of them change the look a little, so the owner decides once the PC knows what they bring.

| Switch | What it does | What it changes for the eye |
|---|---|---|
| `RaceWheelShadows` | Rivals' wheels and propellers cast no shadow. The body still does | The shadow under a rival loses its wheels |
| `RaceBoxShadows` | Item boxes cast no shadow | No shadow under the floating boxes |
| `RaceTwinWheels` | A rival's two left wheels wear one model, and its two right ones | Nothing |
| `RaceLightPeople` | Far spectators are drawn in their lighter versions | Nothing up close. See below |

**On from the start,** because it changes nothing for the eye:

| Switch | What it does |
|---|---|
| `RaceLoadFirst` | The seagull, the items and the pictures of the race's screens are loaded before the start, not when somebody first uses one, and one of each item, the seagull and the car's board is made ready, hidden. At the start signal the race waits for whatever is still arriving. See below |
| `RaceOwnArt` | A race's level leaves out the models and pictures that only the tower game's finale shows. Counts from the next race. See below |
| `RaceClearMemory` | Unreal clears memory at the start signal and after the finish, not while the cars drive. See below |

## Measuring on the PC

At 1920x1080 and 100%, with nothing else running:

```
-SpeedTest=race_saltrush -SpeedCsv -SpeedTag=race-before
-SpeedTest=race_saltrush -SpeedCompare=RacePrices -SpeedCompareSeconds=4
-SpeedTest=race_saltrush -SpeedCompare=RaceSpeed -SpeedCompareSeconds=4
```

The same with `race_pipedream`, one race per start. The first run of both races in one start gave the second race the first one's numbers in the cloud. That is worth a look before trusting a run of several races.

The prices say where to work next. A thing whose price is below what the test can tell apart needs no work at all.

## Loading before the start

The Mac measured it first: 22 to 24 times per race the game stopped and waited for a file in the first minute, with stops of 100 to 308 ms. That's what the slowest 1% of a race is made of.

A file the game waits for is easy to count, because Unreal says so every time (`FCoreDelegates::OnSyncLoadPackage`). The [speed check](speed-check.md) now counts them in every scene as `blocking_loads`, and names them.

| Race, 150 seconds of driving, in the cloud without pictures or sound | Files waited for, as before | With `RaceLoadFirst` |
|---|---:|---:|
| Salt Rush | 2 | 0 |
| Pipe Dream | 2 | 0 |

Both are the seagull: its model and its flying, loaded the first time a racer throws one. `RaceArt.cpp` asks for everything in `Art/Race/Seagull` and `Art/Race/Items` in the background as soon as the race's level is open, and waits at the start signal for whatever is still missing. It has its own handle and doesn't lean on the round's loading, which lets go of its things when a race opens.

The cloud sees only these two, because it plays no sound and draws nothing. Sounds and screen pictures are most of the Mac's 22, and the thread that owns the round's loading moves those into the background. To add a folder, put its name into `Folders` in `RaceArt.cpp`.

Once the files are there, the race also makes one of each, hidden: the three items that lie or fly around, the seagull, and the board and foam under the player's car. See "Shaders" below. The log says when (`RaceArt: made the items ... ready`).

The F1 page **Race speed** shows how many files the race has waited for since its start signal, and Enter writes their names into the log.

The Mac then found 13 of its 14 remaining waits in `Art/Screens` and added the race's screen pictures to the list. A race now loads 101 files before its start and none while driving.

## Long pictures

With the loading out of the way, single pictures of 121 to 237 ms were left on the Mac, with nothing in the log to explain them.

**The game now names them.** `LongPictures.cpp` writes a line for every picture over 60 ms:

```
Long picture: 26 ms, 180.0 s after SaltRush opened. no file arrived, 0 waited for, memory cleared for 9 ms
Long picture: 11 ms, 0.1 s after SaltRush opened. 128 files arrived in the background (music_race, music_title, ...), 0 waited for, memory cleared for 0 ms
```

It knows the three things that stop the game's own thread: files arriving that were asked for in the background, files the game stopped and waited for, and Unreal clearing memory. Where there is a graphics card, the line ends with the time of the game's thread, of the drawing and of the graphics card. A long picture with none of the three reasons and a short game thread is the graphics side. It's on in every speed test, with `-LongPictures` on the command line, and from the F1 page **Race speed**. `-LongPictures=8` sets another limit.

Three minutes of Salt Rush in the cloud, where a picture takes 1 ms and there is no graphics card, with a limit of 8 ms:

| When | Pictures over 8 ms | Why |
|---|---|---|
| The first 0.2 seconds after the level opens | 7 to 9, up to 50 ms | The level's own things arrive |
| The whole drive | none | |
| 180.0 seconds after the level opened | one of 26 ms | Unreal clears memory |

So the game's own side holds one stop while the cars drive. Two more things load around a race's start, and the cloud can't time them, because it builds no pictures and plays no sound.

**Memory clearing.** Unreal clears every 180 seconds, wherever the race is by then. The test's driver needs 113 seconds for Salt Rush, so the first race on a level is over before that. A slower driver, a longer track or a second race on the same level gets the stop while driving. The rounds clear between two waves for this reason, which a race doesn't have. `RaceMemory.cpp` clears at a start signal instead, unless the level has just opened and cleared anyway, and holds the clearing back until two seconds after the finish. A race throws away about 550 things of the 54,000 it holds, and after 15 minutes one clearing goes through anyway.

| Two races in a row on Salt Rush | Clearing |
|---|---|
| As before, `-SpeedOff=RaceClearMemory` | 26 ms, 67 seconds into the second race |
| With `RaceClearMemory` | 25 ms, at the second race's start signal |

**The tower finale's art.** Every level with water sets up the finale's set of props, for the board under a car on the water. Without a round, that set asked for all 60 of its models in the background as soon as the level opened: the surfer king, his riders, the foam of the big wave, the dam's flood. Four pictures of 4096 x 4096 are among them, and a race shows none of it. `RaceArt::Brings` now leaves out what only the finale shows. The boards, the wakes and Pipe Dream's shows still come.

| In memory on a race's level, in the cloud | As before | With `RaceOwnArt` |
|---|---:|---:|
| Salt Rush, art | 617 MB | 480 MB |
| Pipe Dream, art | 621 MB | 483 MB |
| Models of that set | 60 | 28 |
| The finale's pictures | 10, 109 MB | 2, 27 MB |

The cloud works these sizes out from each file's kind and size, because it has no graphics card. A new piece in `finale.json` comes along to races until somebody adds its name to `RaceArt::Brings`, because a piece that's missing makes the game stop and wait when it's first shown, and the speed check would count that.

**The start signal waits for everything.** A file that arrives in the background still takes its last step on the game's thread. So at the start signal the race now waits for whatever is still on its way, not only for its own list. The log then says how long it waited and for how many files (`RaceArt: waited ... at the start signal`), and F1 shows the same. In the cloud everything was there every time, so it has never waited here.

**Coming from the coast.** Unreal can't take back a file it has been asked for, and a level that opens finishes all of them first. A race that opened a second after the coast finished 2,494 files of the round it was leaving, which took 35 seconds on a cold start in the cloud. The Mac counted 3,712. `RoundArt.cpp` now keeps its long lists to itself and has 64 files on their way at a time, so a race waits for 64. The price is on the coast: with a warm disk the round's last sounds are there after 2.6 seconds instead of 1.9, and what the round shows first is there after 2.1 to 2.5 seconds either way. `-SpeedOff=LoadFewAtOnce` asks for everything at once, as before.

**Still open:** whether the Mac's long pictures are gone. If not, its log now says what each one was.

## Shaders

The first time the graphics card draws a material on a kind of model in a kind of pass, it needs the finished shaders for that. Unreal prepares them as soon as a part is made, and waits with showing the part until they're there. So whatever a race only makes in the middle of the driving gets its shaders there too.

**The editor never prepares shaders, also not with `-game`.** Unreal's own check is off in every editor build. So a race started that way stops at every new material, and its long pictures say nothing about the finished game. Measure them in a packaged build, with `-LogCmds="LogPSOHitching Verbose"`, which names every material that was drawn unprepared. The graphics driver also remembers shaders from earlier runs, so only the first start after a driver update or a cleared cache shows all of them.

On NVIDIA cards, prepared shaders stay in memory as long as their material is loaded. What a race makes ready before its start is held by hidden parts, so it stays until the race's level closes. On other cards Unreal lets go of them after preparing, on purpose, and the driver keeps them on the disk.

What whole races of robots in the cloud drew for the first time after the start signal, two on each track, in an editor build with a pretend graphics card:

| What | Pipe Dream | Salt Rush | In the finished game |
|---|---|---|---|
| The mini wave (`M_Arsenal_Water`) | yes | yes | Was only made at the first throw. **Now ready before the start** |
| Mist and drops (`M_Mist`, `M_Drop`) | mist | both | Made when the level opens |
| Glass of the item boxes (`MI_Box_Glass`) | | yes | Made when the level opens |
| Paint in the shadow pass (`MI_F_Ride_paint`) | yes | | Made when the level opens |
| A dropped bridge once it moves (`MI_Redwater_enamel`, `MI_Marine_enamel`) | yes | yes | Made when the level opens. The bridge is marked as movable, and Unreal prepares the moving pass for those too |
| Plants, waterfall and seagulls far away | yes | yes | Made when the level opens. Only seen by the camera after the finish |

The balloon, the banana and the thieving seagull share shaders that are in use before the start. They're still made ready, because making a part costs a little too. The board and foam under the car didn't come up in these races. They were found by reading the code, because they too were only made at the first drive onto the water.

**Still open:** the list is from a build that never prepares anything, so the last column is read from the code. A race in the finished game with `LogPSOHitching` has to confirm it.

## Spectators

`Tools/Lighten-People.ps1` gives every spectator three lighter versions, and their boards too. Unreal makes them itself, so it needs no Blender. It takes a few seconds.

| | Full | Lighter | | |
|---|---|---|---|---|
| A spectator | 10,988 | 3,846 | 1,319 | 440 |
| A board | 872 | 306 | 104 | 64 |

Unreal 5.9 picks the version for each copy on the graphics card, so the groups can stay as they are. Without the switch the game holds them at full detail, as before.

**It may not pay off yet, and that is why it's a switch.** Each version in use needs its own 17 draw orders. With figures near and far in one picture, one spectator model costs up to 68 orders instead of 17, while its triangles drop to a fraction. That takes work off the graphics card and gives some to the processor, and on the owner's PC the processor is the wall.

**What would pay off: one paint for a spectator instead of 17.** Twelve of the 17 are plain colours, five are pictures (skin, shorts, face, eye, hair). Baked into one picture, as PR 242 does for the car, 60 orders become 6, and the lighter versions cost nothing extra. The thread that built that baking has taken it on.

Two traps:

- Run the script after the level is placed. A model that has lighter versions when `build_race.py` places it gets the kind of group that plants use, which costs the processor more.
- After a fresh import of the spectators, run it again.

## Cones and tires

They are not rebuilt here. All 141 are Nanite and asleep, and hiding them changed nothing that can be measured without drawing. `RaceNoLoose` says what drawing them costs.

If that price shows: the ski valley's `FlyAways` (PR 221, `LooseThings` until the speed side's file of that name came) keeps such things in the map's groups and lets up to twelve fly at once without the physics engine. For races it would still need two things. The rivals have to knock them over too, and today a tire weighs 14 kg and takes speed off a car, which `LooseThings` doesn't do.

## Tried and dropped

- **Rivals that stop asking what they overlap.** Nothing in a race uses the answer, and each of the 7 rivals asks with 9 parts. Measured over 61,000 frames: 0.02 ms slower with it, give or take 0.01. Taken out again.
- **Drawing in the cloud with a pretend graphics card.** It draws the screens, the lights and the water, but no solid models, with every setting tried. So the cloud can count draw orders but not time them.

## Still open

- The item boxes: `RaceDirector` moves all 132 copies every frame. Moving only the ones near the camera is a small change in that file, if `RaceNoBoxes` shows a price.
