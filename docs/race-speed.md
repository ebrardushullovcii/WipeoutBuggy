# What a race costs

The goal: races that never drop below 144 pictures a second on the owner's PC, and far more most of the time.
This page says what a race holds, what is measured, and which switches find the rest. Counted and measured on 24 December on `perf-all`.

**The short version.** Without drawing, a race needs 1 ms a frame, even on a slow cloud machine. So the game's own thinking is not what holds a race back. Whatever does is in the drawing, and drawing can only be measured on a real graphics card. That is why this work brings a price switch for each thing in a race, and three cheaper ways that are off until the PC has measured them.

## What a race holds

`wb.Census` in the console, `-Census=8` on the command line, or "Count what this race holds" on the F1 page "Race speed" writes `Saved/Census/<level>.txt`. It only counts. The numbers below are from 8 seconds into the speed test's race.

| | Salt Rush | Pipe Dream |
|---|---|---|
| Parts that are drawn | 446 | 344 |
| Paints on them, each one draw order per pass | 714 | 576 |
| Parts that can move | 217 | 80 |
| Triangles at full detail | 4.4 million | 4.1 million |
| Bodies with their own physics | 157 | 14 |
| Things that think every frame | 21 actors, 13 parts | 20 actors, 13 parts |

Where Salt Rush's 714 paints are:

| Thing | Parts | Paints | Triangles | What stands out |
|---|---|---|---|---|
| Plants | 49 groups | 196 | | 4 paints each. PR 242 is on these |
| Cones and tires | 141 | 141 | 92,000 | Each one is its own part with its own physics. They are Nanite, and asleep until something hits them |
| The player's car | 5 | 63 | 147,000 | PR 242 brings it to 10 |
| Spectators and their boards | 6 groups | 60 | 890,000 | 75 figures with 10,988 triangles and 17 paints each. Not Nanite, no lighter versions, and each group spans the whole course |
| Rivals' wheels and propellers | 30 | 30 | 48,000 | 30 different models, all moving, all casting a shadow |
| Rivals' bodies and riders | 15 | 15 | | |
| Item boxes | 3 groups | 4 | 115,000 | All 44 boxes are moved every frame, also the ones far away, and their frames cast shadows |
| Ground, road and the course itself | about 190 | about 200 | 3.1 million | Almost all Nanite, where the number of paints says little |

Pipe Dream has no spectators and no cones.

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

**Cheaper ways.** All off, which is the race exactly as it was. Each one changes the look a little, so the owner decides once the PC knows what it brings.

| Switch | What it does | What it changes for the eye |
|---|---|---|
| `RaceWheelShadows` | Rivals' wheels and propellers cast no shadow. The body still does | The shadow under a rival loses its wheels |
| `RaceBoxShadows` | Item boxes cast no shadow | No shadow under the floating boxes |
| `RaceLightPeople` | Far spectators are drawn in their lighter versions | Nothing up close. See below |

## Measuring on the PC

At 1920x1080 and 100%, with nothing else running:

```
-SpeedTest=race_saltrush -SpeedCsv -SpeedTag=race-before
-SpeedTest=race_saltrush -SpeedCompare=RacePrices -SpeedCompareSeconds=4
-SpeedTest=race_saltrush -SpeedCompare=RaceSpeed -SpeedCompareSeconds=4
```

The same with `race_pipedream`, one race per start. The first run of both races in one start gave the second race the first one's numbers in the cloud. That is worth a look before trusting a run of several races.

The prices say where to work next. A thing whose price is below what the test can tell apart needs no work at all.

## Spectators

`Tools/Lighten-People.ps1` gives every spectator three lighter versions, and their boards too. Unreal makes them itself, so it needs no Blender. It takes a few seconds.

| | Full | Lighter | | |
|---|---|---|---|---|
| A spectator | 10,988 | 3,846 | 1,319 | 440 |
| A board | 872 | 306 | 104 | 64 |

Unreal 5.9 picks the version for each copy on the graphics card, so the groups can stay as they are. Without the switch the game holds them at full detail, as before.

**It may not pay off yet, and that is why it's a switch.** Each version in use needs its own 17 draw orders. With figures near and far in one picture, one spectator model costs up to 68 orders instead of 17, while its triangles drop to a fraction. That takes work off the graphics card and gives some to the processor, and on the owner's PC the processor is the wall.

**What would pay off: one paint for a spectator instead of 17.** Twelve of the 17 are plain colours, five are pictures (skin, shorts, face, eye, hair). Baked into one picture, as PR 242 does for the car, 60 orders become 6, and the lighter versions cost nothing extra. That needs Blender, so it belongs to the one-paint work, not here.

Two traps:

- Run the script after the level is placed. A model that has lighter versions when `build_race.py` places it gets the kind of group that plants use, which costs the processor more.
- After a fresh import of the spectators, run it again.

## Cones and tires

They are not rebuilt here. All 141 are Nanite and asleep, and hiding them changed nothing that can be measured without drawing. `RaceNoLoose` says what drawing them costs.

If that price shows: the ski valley's `LooseThings` (PR 221) keeps such things in the map's groups and lets up to twelve fly at once without the physics engine. For races it would still need two things. The rivals have to knock them over too, and today a tire weighs 14 kg and takes speed off a car, which `LooseThings` doesn't do.

## Tried and dropped

- **Rivals that stop asking what they overlap.** Nothing in a race uses the answer, and each of the 7 rivals asks with 9 parts. Measured over 61,000 frames: 0.02 ms slower with it, give or take 0.01. Taken out again.
- **Drawing in the cloud with a pretend graphics card.** It draws the screens, the lights and the water, but no solid models, with every setting tried. So the cloud can count draw orders but not time them.

## Still open

- The item boxes: `RaceDirector` moves all 132 copies every frame. Moving only the ones near the camera is a small change in that file, if `RaceNoBoxes` shows a price.
- The 30 wheel models: four different ones per rival, each its own part. Fewer parts per rival would be the way, if `RaceNoWheels` shows a price.
