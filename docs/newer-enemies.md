# The newer enemies: rubber surfer, leader, chain and tough ones

The code for the four enemies whose models already exist. The rules and numbers are the ones in `data/enemies.csv`, `data/rules.csv` and `data/README.md`.

**Not compiled in Unreal yet.** It was written where Unreal isn't available. What was checked is [below](#checked).

## Hooking it up

The new files change nothing by themselves. This puts in the lines that call them:

```
git apply --3way docs/newer-enemies/hooks.patch
```

If the files have changed too much for that, here is every line by its place:

| File | Where | What |
|---|---|---|
| `Crowd.h` | Includes, and next to `Surfers` | `#include "NewerEnemies.h"` and `FNewerEnemies Newer;` |
| `Crowd.cpp` | `Ways` | How wide the rubber surfer and the leader are, and how long they lie there |
| | End of `Setup`, end of `Clear`, end of `Spawn` | `Newer.Setup(*this, *Round, Meshes);`, `Newer.Clear();`, `Newer.Spawned(S);` |
| | `Advance`, where births spawn | `Newer.Health(B.Enemy, B.Health)` instead of `B.Health` |
| | `Advance`, after `Allure()` | `Newer.Advance(Dt);` |
| | `Advance`, the burning | Its name is `FNewerEnemies::Burning()` when a tower lit the fire, so rubber can tell it from small hits |
| | `Move`, before `MoveTricked` | `if (Newer.Move(S, Dt, Pace, Away)) return;` |
| | `Move`, before "at the tank" | The hit in passing, with `Newer.HitsCar(S)` |
| | `Hurt`, after `BossTakes` | `Damage = Newer.Takes(S, Damage, From);` |
| | `Draw` | `Newer.Dress.Begin()` and `End()` around it. For each surfer `Jiggle`, `Pose` and `Add` |
| `RoundGame.cpp` | `Fight`, where the queue spawns | `Surfers->Newer.Health(G.Enemy, ...)` around the health |
| | `SurferBeaten`, the chests | `Surfers->Newer.Chests(S, Dice.FRand(), XpShare())` |
| | `DriveIntoSurfers` | Skips whoever `InRing` |
| `RoundScreens.cpp` | `EnemyIcon` | The four pictures |
| `build_round.py`, `Import-Art.ps1`, `Import-Weapons.ps1` | | Their models come along with everything else |
| `how-to-run.md` | | The enemies, the F1 page and the import |

The data has to know them too. Their rows and columns are on `package-c`. Without them nothing changes, and the F1 page says so.

Then bring in the models with `Game\Tools\Import-Enemies.ps1`. Without them, a normal surfer stands in.

## Who does what

| File | What is in it |
|---|---|
| `NewerEnemies` | Rubber, tough health, the leader's chest, hits in passing |
| `ChainRings` | The chain |
| `EnemyDress` | The gear, and movements that only one enemy has |
| `EnemiesPage` | The F1 page "Newer enemies" |
| `export_enemies.py`, `bake_enemies.py`, `build_enemies.py`, `Import-Enemies.ps1` | From Blender into the game |

**All four** still want the tank. They hit the car when it comes within their reach, each with its own `CarDamage`, and then walk on. `CarHitLimit` counts for them too.

**Rubber surfer.** A hit from a tower loses `ShrugsOff`, but `LeastDamage` always gets through. Water cannon and whirlpool only do `WaterTaken`. Burning and the car ignore all that. Once he is washed, he is a normal surfer and looks like one.

**Leader.** His chest always drops where he falls, also in early waves. If he reaches the tank, it goes up in foam.

**Tough ones.** Their health doesn't grow with the waves. Their gear is drawn on top of a normal surfer.

**Chain.** Up to 10 who start together on one road.

1. The car comes within `ChainRange` of `ChainLeast` of them. They run to where it is going to be.
2. The ring stops moving, they join hands and close it.
3. In the air when it closes: you're out. Through the weak one: it breaks, you lose 40% of your speed and they stumble for a second. Into anybody else, or still inside: it holds you for `ChainHoldSeconds` and hits once.
4. They go back to their road and leave you alone for `ChainRestSeconds`.

## Chosen here, easy to change

- **A chain of 8 to 10 is an arc in front of the car, open behind.** The buggy is too long for a whole ring of 10. So backing out works too.
- **A fast car gets away.** They run at most 4 times their usual speed. In the test, 15 m/s straight ahead was caught and 25 m/s wasn't.
- **The weak one is 35 to 75° to one side,** so you have to steer. A yellow ring marks him for a moment. The two on each side of him count as well if you aim at him.
- **Only one ring at a time,** and none close to the tank.
- **Only these four hit in passing.** The F1 page has a switch for everybody.
- **The chest rides without moving,** as part of the leader's mesh.

## Not in yet

- `Rubber_Pop`, `Rubber_Pump` and `Leader_Command` are in the game's picture of movements, but nothing plays them. `Chest_Ride` and `Chest_Free` move the chest's own bones and aren't brought in.
- The desert's version of the gear. The coast's is used everywhere.
- Sounds of their own. They borrow existing ones.

## Checked

- All new files and the changed `Crowd.cpp` against the project's real headers, with stand-ins for Unreal's. `RoundGame.cpp`, `RoundScreens.cpp` and the PowerShell and Unreal steps only by reading.
- The chain's code, unchanged, in a small simulation with 200 runs each: parked, straight ahead at 4 speeds, braking, jumping, and steering at the weak one. The car was never left stuck.
- Exporting and baking with Blender 5.3 on the real art. Drawn from the baked files, the chest and the gear sit right and the hands in the ring meet.
- **Look at first in the game:** whether the ring is fair at your usual speed, and how fast holding brings the car to a stop.
