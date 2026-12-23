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

1. **Art and sounds.** The first five models and the sounds are on `main`, not on `towers`. Merge `main` first. The sneak, the hitchhiker, the beachcomber and the tire roller are finished in pull requests 127, 128, 130 and 141. Without them, a normal surfer stands in and stays silent.
2. **Data.** The patch adds ten rows to `data/enemies.csv`. The table on `package-c` has four more columns. There, end each of the ten rows with `,True,0,1,1`.
3. **Build,** then `Game\Tools\Import-Enemies.ps1`. It also bakes the weapons' things again, because melons, castles and the nightcap share their picture.

If an older version of the second patch is in already, take it out before you put this one in. Write the commit it came from instead of `7261f491`:

```
git show 7261f491:docs/newest-enemies/hooks.patch > old.patch
git -c core.autocrlf=false apply -R --3way --ignore-whitespace old.patch
```

## In the waves

The patch puts all ten in `data/waves.csv`. In every map a player meets only one of them for the first time in a wave, and the wave sign shows newcomers first.

| Map | New to the player, by wave | Come back |
|---|---|---|
| Coast | Beachcomber 9, melon dad 11, tire roller 13 | 10, 12, 14, 15 |
| Redwater | Cardboard sneak 6, hitchhiker 7, sandcastle builder 9, balloon seller 11 | 8, 10, 12 to 15, with those from the coast |
| Dam | Worried mum 6, twins 7, lullaby singer 9 | 5, 8, 10 to 15, with those from before |

**The four newer ones are in the waves of `package-c`.** Its `enemies.csv`, `rules.csv` and `waves.csv` belong together, so they come once those are in: on the coast tough ones with noodles in wave 3, the leader in 4, the pot in 6, chains in 7 and rubber in 10. The ten fit around them. The rows of the ten are at the top of `waves.csv`, so both fit together without a conflict.

The numbers are a first version. Nobody has balanced them.

**To leave somebody out,** because the model or the code doesn't work yet:

- **While playing:** F1, "Enemies in the waves". One switch for each of the fifteen kinds, one for all of them, and one for everybody without a model. It counts from the next wave on and is remembered.
- **For everyone:** set the enemy's `InWaves` in `data/enemy_moves.csv` to 0. For the four newer ones, add such a row.

Tough ones who are left out come as normal surfers, so the wave stays as big.

If the files have changed too much for the patch, here is every line by its place:

| File | Where | What |
|---|---|---|
| `Crowd.h` | Top | `#include "SpecialEnemies.h"` and `#define WITH_SPECIAL_ENEMIES 1`, which switches the new files on |
| | Class | `FSpecialEnemies Special;`, `Leave`, `BackToRoad` and `HasModel` |
| `Arsenal.h`, `Arsenal.cpp` | New `PartLabels` | Which weapon sits where on the car, so the hitchhiker finds a free place |
| `Crowd.cpp` | `Ways` | How wide the nine with a model are, when their hit lands, and how long they lie there |
| | End of `Setup`, `Clear`, `Spawn` | `Special.Setup(...)`, `Special.Clear()`, `Special.Spawned(S)` |
| | `PickLook` | Counts a look only as far as there are looks |
| | `Advance` | `Special.Advance(Dt)` after `Newer.Advance`, and `Special.After(Dt)` once everyone has moved |
| | `Move` | `Special.Pace(S)` in the usual speed, and `if (Special.Move(S, Dt, Pace, Away)) return;` before `MoveTricked` |
| | `Swing` | The shouts of mum, tire roller and the others |
| | `Hurt` | `Special.Takes(...)` around `Newer.Takes`, and nobody is beaten whom `Special.Saves(S)` |
| | `Draw` | `BeginDraw` and `EndDraw` around it. For each surfer `Stand`, `SeenAt`, `Pose` and `Carry` |
| `RoundGame.h`, `RoundGame.cpp` | New `TakeXp` | The beachcomber picks up stars. Those already flying to the car stay yours |
| | `StartWave` | `Special.InWave(...)` around the groups |
| | `CheckEnd` | A castle with guests left keeps the wave going |
| | `SurferBeaten` | `Special.Beaten(S, From)` |
| | `DriveIntoSurfers` | `Special.Rammed(*S, V)`, before the usual ram |
| `TowerActor.cpp` | `Think` | Nothing happens while `Special.Sleeps(*this)`, and whoever `Hides` isn't in range |
| | `Locked` | Lets go of whoever `Hides` |
| `TowerAct.cpp` | `Cluster` | Skips whoever `Hides` |
| `GameData.cpp` | `Load` | `enemy_moves`. The game also starts without it |
| `SoundBoard.cpp` | The list of sounds | 35 new ones |
| `RoundScreens.cpp` | `Edges`, `EnemyIcon`, `Many` | Arrows to melons, castles and sleeping towers far away, nine pictures, and no second s on "twins" |
| | `Banner` | Shows only who really comes, and newcomers before the others |
| `bake_props.py` | `PIECES`, `LOOPS` | Melons, castles, nightcap, snoring, the sneak's cardboard, the hitchhiker's tent and a loose tire |
| `data/enemies.csv`, `data/waves.csv`, `data/README.md`, `how-to-run.md` | | The ten rows, their waves, the new table, and the F1 pages |

## Who does what

| File | What is in it |
|---|---|
| `SpecialEnemies` | What all ten share: the list of who is busy with what, numbers, drawing, the F1 menu's questions |
| `SpecialJobs.cpp` | The ones who stop for their job: beachcomber, melon dad, mum, sneak, builder, lullaby singer |
| `SpecialStunts.cpp` | The ones who move in their own way: hitchhiker, balloon seller, twins, tire roller |
| `SpecialsPage.cpp` | Their lines on the F1 page "Newer enemies", and the page "Enemies in the waves" |
| `data/enemy_moves.csv` | Every number of their jobs. Health, speed and damage are in `data/enemies.csv` like everyone's |

All ten still want the tank, and hit the car when it's close, each with its own `CarDamage`.

- **Worried mum.** Every 5 s she stops and dresses up to 3 normal surfers near her. The gear appears on frame 34 of her 45 frames, with half their health on top. It's the same gear the tough ones wear, so noodles first, then the pot. Those who already have both are left alone.
- **Beachcomber.** Stops to dig out stars, and his sack grows. When it's full he runs home, and is gone with it. Beaten, he drops a quarter more than he took and finds a spoon.
- **Melon dad.** Stops 80 m from the tank and throws. The melon leaves his hand on frame 28. Now and then he throws at a car nearby, and a ring shows where it lands.
- **Cardboard sneak.** Towers don't aim at him, but what they fire at others still hits. When a car comes within 18 m he stands still and plays a tree. Within 4 m it knocks the cardboard away, which stays there for 6 s, and he runs on in his underwear. At the tank he hits with the tree first.
- **Hitchhiker.** Waves, and jumps onto a slow car. Up to 4 ride along, and each makes it slower. A big jump or a long drift throws her off, onto others if you aim well, and she puts up her tent. At the tank she says thank you.
- **Sandcastle builder.** Builds one hotel, and 12 small surfers come out one by one. Drive through it fast to break it.
- **Balloon seller.** Every hit pops one of 8 balloons. After the last one he falls on whoever is below.
- **Lullaby singer.** Sings for 3 s, and the tower sleeps for 12 s with a nightcap on. Drive past to wake it.
- **Get-along twins.** Beat both within 4 s, or the second wakes the first with a slap. The health comes back on frame 38, with the slap.
- **Tire roller.** Ram him, and he rolls backwards and knocks others over. Then the tire falls over, he's dizzy for 3 s, and climbs back in. The tire turns exactly as far as he rolls.

## When a model is finished

Nine are in. Only the balloon seller is missing. For him:

1. One line in `FILES` of `export_enemies.py`, for the three maps.
2. One line in `JOBS` of `bake_enemies.py`: its file, its body, which of its movements stand for `Run`, `Attack`, `Hit`, `Idle` and `Wipeout`, and what it carries.
3. Its picture as `art/screens/img/icons/enemy-<name>.png`, and its name in `EnemyIcon`.

The code then uses the model by itself. These are the names it looks for. Whatever is missing is skipped:

| Enemy | Movements | Things it carries | Things of their own |
|---|---|---|---|
| Balloon seller | `Float_Pop`, `Float_Last` | `Balloon1` to `Balloon8` | `BalloonPop` |

If the finished model calls something differently, rename it in `JOBS`.

## Chosen here, easy to change

- **Without a model, a normal surfer with a few simple shapes stands in.** A switch in F1 turns the shapes off, another leaves those enemies out of the waves.
- **A dead beachcomber drops 1.25 times his sack**, so chasing him pays.
- **A castle keeps the wave open** until its guests are out or it's broken.
- **Castles only stand on level ground,** away from the tank, tower squares and water. That rules out ramps and bridges too.
- **Steady hits pop balloons slower.** Beams and fire hit every frame, so they count as one hit every half second.
- **The worried mum is 1.25 times as big** as a normal surfer. The number is in the table.

- **The hitchhiker rides where the art says,** from `places.json` beside her model: two to seven places on each car, and never where a weapon part is. When you pick a weapon for her place, she moves over. Places that would hide the road are off, with a switch in F1.
- **A short stop or ice leaves the tire roller standing.** Only a stop longer than 2.5 s makes him fall over.
- **While he dances or spins** because of a weapon, his tire is hidden. Those movements would swing it around like a surfboard.
- **The beachcomber stands still while he digs,** because his movement for it is made that way.

## Not in yet

- **Two places on the motorcycle** need luggage racks that it doesn't have yet. With "also sits where she hides the road" they are used anyway.
- **In a few weapon movements** what the sneak carries disappears for a moment, because those hide the surfboard.
- **Sounds that loop,** such as digging, balloons and snoring, don't play.
- **Weapons that take things.** `Special.Rob(S)` is ready, but no weapon calls it. F1 can try it out.
- **The nightcap doesn't follow** a tower's turning head, and nobody's eyes close.

## Checked

- **Every new file and the changed `Crowd.cpp`** against the project's real headers, with stand-ins for Unreal's. The one error left is in a line of `Crowd.cpp` that was there before, and comes from the stand-ins.
- **In a small test world** with the game's real surfer code on flat ground: each job by itself, with and without models, the hitchhiker's places on all five cars, the switches for the waves, and 450 at once for 4 minutes with random hits. No crash, no memory error, nobody left over.
- **Speed there:** 600 surfers take 0.60 ms per step with drawing. With 150 special ones among them, 0.88 ms.
- **Export and bake** with Blender 5.3 on the real art of all nine models. Drawn from the result, bodies, things, castle and nightcap sit right.
- **`node sim/check-data.mjs`** only misses the 35 sounds, which are on `main`.
- **The rounds of the simulator** run with the new waves. It treats the ten as normal surfers with their health and speed, so it says nothing about their jobs.
- **Only read, not run:** `Arsenal.cpp`, `RoundGame.cpp`, `RoundScreens.cpp`, `TowerActor.cpp`, `TowerAct.cpp`, `SoundBoard.cpp`, the PowerShell scripts, and the import into Unreal.
