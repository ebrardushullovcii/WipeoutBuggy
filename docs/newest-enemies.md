# The ten newest enemies

The code for the enemies with a job of their own, from [new-enemies.md](new-enemies.md): beachcomber, melon dad, worried mum, cardboard sneak, hitchhiker, sandcastle builder, balloon seller, lullaby singer, get-along twins and tire roller.

**Not compiled in Unreal yet.** It was written where Unreal isn't available. What was checked is [below](#checked).

## Hooking it up

It builds on [the four newer enemies](newer-enemies.md), so their patch goes in first, if it isn't in yet:

```
git -c core.autocrlf=false apply --3way --ignore-whitespace docs/newer-enemies/hooks.patch
git -c core.autocrlf=false apply --3way --ignore-whitespace docs/newest-enemies/hooks.patch
```

Until the second patch is in, the new files compile to nothing and the game stays as it is.

Then:

1. **Art and sounds.** The five models and the sounds are on `main`, not on `towers`. Merge `main` first. Without them, a normal surfer stands in and stays silent.
2. **Data.** The patch adds ten rows to `data/enemies.csv`. The table on `package-c` has four more columns. There, end each of the ten rows with `,True,0,1,1`.
3. **Build,** then `Game\Tools\Import-Enemies.ps1`. It also bakes the weapons' things again, because melons, castles and the nightcap share their picture.

They don't come in any wave yet. The rows for that are ready in [new-enemies/waves.csv](new-enemies/waves.csv). Until then, drop them in from the F1 page "Newer enemies".

If the files have changed too much for the patch, here is every line by its place:

| File | Where | What |
|---|---|---|
| `Crowd.h` | Top | `#include "SpecialEnemies.h"` and `#define WITH_SPECIAL_ENEMIES 1`, which switches the new files on |
| | Class | `FSpecialEnemies Special;`, `Leave`, `BackToRoad` and `HasModel` |
| `Crowd.cpp` | `Ways` | How wide the five with a model are, and how long they lie there |
| | End of `Setup`, `Clear`, `Spawn` | `Special.Setup(...)`, `Special.Clear()`, `Special.Spawned(S)` |
| | `PickLook` | Counts a look only as far as there are looks |
| | `Advance` | `Special.Advance(Dt)` after `Newer.Advance`, and `Special.After(Dt)` once everyone has moved |
| | `Move` | `Special.Pace(S)` in the usual speed, and `if (Special.Move(S, Dt, Pace, Away)) return;` before `MoveTricked` |
| | `Swing` | The shouts of mum, tire roller and the others |
| | `Hurt` | `Special.Takes(...)` around `Newer.Takes`, and nobody is beaten whom `Special.Saves(S)` |
| | `Draw` | `BeginDraw` and `EndDraw` around it. For each surfer `Stand`, `SeenAt`, `Pose` and `Carry` |
| `RoundGame.h`, `RoundGame.cpp` | New `TakeXp` | The beachcomber picks up stars. Those already flying to the car stay yours |
| | `StartWave` | `Special.InWave(...)` around the count |
| | `CheckEnd` | A castle with guests left keeps the wave going |
| | `SurferBeaten` | `Special.Beaten(S, From)` |
| | `DriveIntoSurfers` | `Special.Rammed(*S, V)`, before the usual ram |
| `TowerActor.cpp` | `Think` | Nothing happens while `Special.Sleeps(*this)`, and whoever `Hides` isn't in range |
| | `Locked` | Lets go of whoever `Hides` |
| `TowerAct.cpp` | `Cluster` | Skips whoever `Hides` |
| `GameData.cpp` | `Load` | `enemy_moves`. The game also starts without it |
| `SoundBoard.cpp` | The list of sounds | 35 new ones |
| `RoundScreens.cpp` | `Edges`, `EnemyIcon`, `Many` | Arrows to melons, castles and sleeping towers far away, five pictures, and no second s on "twins" |
| `bake_props.py` | `PIECES`, `LOOPS` | Melons, castles, nightcap and snoring |
| `data/enemies.csv`, `data/README.md`, `how-to-run.md` | | The ten rows, the new table, and the F1 page |

## Who does what

| File | What is in it |
|---|---|
| `SpecialEnemies` | What all ten share: the list of who is busy with what, numbers, drawing, the F1 menu's questions |
| `SpecialJobs.cpp` | The ones who stop for their job: beachcomber, melon dad, mum, sneak, builder, lullaby singer |
| `SpecialStunts.cpp` | The ones who move in their own way: hitchhiker, balloon seller, twins, tire roller |
| `SpecialsPage.cpp` | Their lines on the F1 page "Newer enemies" |
| `data/enemy_moves.csv` | Every number of their jobs. Health, speed and damage are in `data/enemies.csv` like everyone's |

All ten still want the tank, and hit the car when it's close, each with its own `CarDamage`.

- **Worried mum.** Every 5 s she stops and dresses up to 3 normal surfers near her. The gear appears on frame 34 of her 45 frames, with half their health on top. It's the same gear the tough ones wear, so noodles first, then the pot. Those who already have both are left alone.
- **Beachcomber.** Picks up stars. With a full sack he runs home, and is gone with it. Beaten, he drops a quarter more than he took.
- **Melon dad.** Stops 80 m from the tank and throws. The melon leaves his hand on frame 28. Now and then he throws at a car nearby, and a ring shows where it lands.
- **Cardboard sneak.** Towers don't aim at him, but what they fire at others still hits. A car within 4 m knocks the cardboard away.
- **Hitchhiker.** Up to 4 ride on a slow car, and each makes it slower. A big jump or a long drift throws them off, onto others if you aim well.
- **Sandcastle builder.** Builds one hotel, and 12 small surfers come out one by one. Drive through it fast to break it.
- **Balloon seller.** Every hit pops one of 8 balloons. After the last one he falls on whoever is below.
- **Lullaby singer.** Sings for 3 s, and the tower sleeps for 12 s with a nightcap on. Drive past to wake it.
- **Get-along twins.** Beat both within 4 s, or the second wakes the first with a slap. The health comes back on frame 38, with the slap.
- **Tire roller.** Ram him, and he rolls back and knocks others over. Then he's dizzy for a moment.

## When a model is finished

Five are in: worried mum, melon dad, twins, builder and lullaby singer. For each of the other five:

1. One line in `FILES` of `export_enemies.py`, for the three maps.
2. One line in `JOBS` of `bake_enemies.py`: its file, its body, which of its movements stand for `Run`, `Attack`, `Hit`, `Idle` and `Wipeout`, and what it carries.
3. Its picture as `art/screens/img/icons/enemy-<name>.png`, and its name in `EnemyIcon`.

The code then uses the model by itself. These are the names it looks for. Whatever is missing is skipped:

| Enemy | Movements | Things it carries | Things of their own |
|---|---|---|---|
| Beachcomber | `Comb_Beep`, `Comb_Full`, `Comb_Flee` | `Sack1` to `Sack4` | |
| Cardboard sneak | `Sneak_Freeze`, `Sneak_Caught`, `Sneak_Shame` | `Goods` | `SneakBoard` |
| Hitchhiker | `Hitch_Jump`, `Hitch_Ride_A`, `Hitch_Ride_B`, `Hitch_Thanks`, `Hitch_Off` | `Goods` | |
| Balloon seller | `Float_Pop`, `Float_Last` | `Balloon1` to `Balloon8` | `BalloonPop` |
| Tire roller | `Tire_Wobble`, `Tire_Dizzy`, `Tire_Up` | `Goods` | |

If the finished model calls something differently, rename it in `JOBS`.

## Chosen here, easy to change

- **Without a model, a normal surfer with a few simple shapes stands in.** A switch in F1 turns the shapes off, another leaves those enemies out of the waves.
- **A dead beachcomber drops 1.25 times his sack**, so chasing him pays.
- **A castle keeps the wave open** until its guests are out or it's broken.
- **Castles only stand on level ground,** away from the tank, tower squares and water. That rules out ramps and bridges too.
- **Steady hits pop balloons slower.** Beams and fire hit every frame, so they count as one hit every half second.
- **The worried mum is 1.25 times as big** as a normal surfer. The number is in the table.

## Not in yet

- **Sounds that loop,** such as digging, balloons and snoring, don't play.
- **Weapons that take things.** `Special.Rob(S)` is ready, but no weapon calls it. F1 can try it out.
- **The nightcap doesn't follow** a tower's turning head, and nobody's eyes close.

## Checked

- **Every new file and the changed `Crowd.cpp`** against the project's real headers, with stand-ins for Unreal's. The one error left is in a line of `Crowd.cpp` that was there before, and comes from the stand-ins.
- **In a small test world** with the game's real surfer code on flat ground: each job by itself, with and without models, and 450 at once for 4 minutes with random hits. No crash, no memory error, nobody left over.
- **Speed there:** 600 surfers take 0.60 ms per step with drawing. With 150 special ones among them, 0.88 ms.
- **Export and bake** with Blender 5.3 on the real art of all five models. Drawn from the result, bodies, things, castle and nightcap sit right.
- **`node sim/check-data.mjs`** only misses the 35 sounds, which are on `main`.
- **Only read, not run:** `RoundGame.cpp`, `RoundScreens.cpp`, `TowerActor.cpp`, `TowerAct.cpp`, `SoundBoard.cpp`, the PowerShell scripts, and the import into Unreal.
