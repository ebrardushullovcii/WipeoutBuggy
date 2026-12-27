# How hard version 13 is

*27 December 2026. The owner decided the direction (see [decisions.md](decisions.md)), the numbers are the agents' choice. Everything here comes from simulated players in the game's own code, and nobody has played it yet.*

## In short

- **Medium is a flood of weaker surfers.** About 35 % more come over a round, each with about a quarter less health than before and softer hits. A decent player with an empty garage wins the first map in about seven of ten rounds. Before, that player never did.
- **Hard is about what Medium was,** a bit harder on the first map.
- **Easy stays easy,** with more surfers too.
- **Waves grow without steps.** The jumps in waves 11, 17, 21, 23, 25 and 27 are gone.
- **Each map is a bit harder than the one before,** measured with what players own by then.
- **About ten more chests,** most of them in waves 4 to 18, from marked surfers in the fight.

## Who plays

The owner's own round on version 12 (coast, Medium, buggy with an empty garage) was the measure: a full tank until wave 12, 74 % after wave 16, 55 % after wave 17, 36 % after wave 24.

| Same map, version 12 | After wave 12 | After 16 | After 17 | After 24 | Lowest car health |
|---|---:|---:|---:|---:|---:|
| The owner | 100 % | 74 % | 55 % | 36 % | 1 % |
| **`expert`, empty garage (40 rounds, median)** | 100 % | 71 % | 78 % | 42 % | 28 % |
| `mixed, skill 0.85` | 100 % | 61 % | 70 % | 39 % | 22 % |
| `tower, skill 0.85` | 100 % | 16 % | 48 % | 3 % | 18 % |

Numbers after a wave count only the rounds that got that far. **`expert` is closest,** so it plays everything below, with the buggy, Nana and 120 pictures a second. It isn't the owner: it builds steadily instead of 19 towers in waves 7 and 8, and it looks after its car better. None of nine simulated players won one of 40 such rounds on version 12.

## What a player owns on each map

Assumed for somebody who plays on Medium, wins each map once, loses about every second try before that, wins the race to the next map, and spends a quarter of the points on other cars: about 1,200 points for the buggy per map, always on the cheapest upgrade, and two stars per map.

| Map | Garage points in the buggy | Levels of 40 | Kinds of towers to pick from | Tower spots |
|---|---:|---:|---:|---:|
| 1 Coast | 0 | 0 | 4 | 4 |
| 2 Redwater | 1,400 | 16 | 7 | 4 |
| 3 Dam | 2,600 | 21 | 10 | 5 |
| 4 Ship | 3,800 | 26 | 12 | 6 |
| 5 Corn | 5,000 | 29 | 14 | 6 |
| 6 Airport | 6,200 | 32 | 15 | 7 |
| 7 Ski valley | 7,400 | 34 | 15 | 7 |
| 8 Moon | 8,600 | 37 | 15 | 8 |

From the second map on the simulated player brings a water cannon, a freezer and two or three others by chance from what is open. It brings at most five kinds, because it plays worse with more.

## Rounds won, before → now

With what players own on that map. "Before" is `next` at 8bc53972, with the new riders, chests and tower prices of version 13 but the old numbers.

| Map | Easy | Medium | Medium now | Hard | Hard now |
|---|---|---|---:|---|---:|
| Coast | 4 of 4 → 8 of 8 | 0 of 24 → **49 of 64** | 77 % | 1 of 16 → 4 of 32 | 13 % |
| Redwater | 4 of 4 → 8 of 8 | 5 of 24 → **70 of 96** | 73 % | 1 of 16 → 5 of 32 | 16 % |
| Dam | 4 of 4 → 8 of 8 | 7 of 24 → **35 of 64** | 55 % | 5 of 16 → 3 of 24 | 13 % |
| Ship | 4 of 4 → 8 of 8 | 13 of 24 → **51 of 96** | 53 % | 5 of 16 → 7 of 32 | 22 % |
| Corn | 4 of 4 → 8 of 8 | 8 of 24 → **58 of 96** | 60 % | 3 of 16 → 1 of 32 | 3 % |
| Airport | 4 of 4 → 8 of 8 | 10 of 24 → **40 of 64** | 63 % | 5 of 16 → 4 of 24 | 17 % |
| Ski valley | 4 of 4 → 8 of 8 | 6 of 24 → **37 of 64** | 58 % | 6 of 16 → 5 of 24 | 21 % |
| Moon | 4 of 4 → 8 of 8 | 7 of 24 → **28 of 64** | 44 % | 0 of 16 → 2 of 24 | 8 % |

- **One number can be off by 10 to 12 points on Medium** and by more on Hard. So the way down from the first map to the last is real, the order of the maps in between isn't proven.
- **Checked again with the riders who cross the road ahead of you** (they came after these counts): Medium 162 of 256 on all maps, 63 % instead of 61 %, and Hard 9 of 96, 9 % instead of 13 %. That's within luck.
- **Hard next to the old Medium, on the coast:** with a garage of about 60 % the old Medium was won 22 of 48 times and the new Hard 18 of 48. With an empty garage it was 0 of 24 and 4 of 32, because the old walls ended those rounds earlier.
- **Little spent on the garage** (30 % of the points above): Easy won 64 of 64 on all maps. On Medium 11 of 24 in Redwater, 14 of 24 at the Dam and 9 of 24 on the Moon. Redwater was a little tougher in that count than it is now.
- **A full garage isn't a walk on the last maps:** Medium won 12 of 24 at the Airport, 14 of 24 in the ski valley, 9 of 24 on the Moon. On Hard 4 and 5 of 24 on the last two.
- **The garage matters less than one would think.** In the simulation, full and nearly empty cars win about equally often. For real players it's probably worth more, since these robots don't use what a fast car can do.

## How a round on the coast goes now

What the tank loses on average, Medium, empty garage, of 1,000:

| Waves | 1 to 10 | 11 to 15 | 16 and 17 | 18 to 22 | 23 to 25 | 26 to 29 | 30 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Before | 2 | 26 | 32 | 173 | 411 | 208 | 79 |
| Now | 0 | 7 | 23 | 25 | 68 | 138 | 192 |

Before, only the few rounds that got far count for the late waves.

**The last wave decides.** On Medium 111 of 240 lost rounds end in wave 30, and hardly any before wave 23. Bosses cost 6 to 35 % of what the tank loses, most on the coast and in the ski valley.

## How many surfers

| Map | In a whole round, Medium | Most at once: waves 1 to 10 | Waves 11 to 20 | Whole round | Highest of any round |
|---|---|---|---|---|---|
| Coast | 31,500 → 42,400 | 68 → 79 | 434 → 470 | 639 → 658 | 661 → 815 |
| Redwater | 24,400 → 32,700 | 72 → 76 | 310 → 360 | 641 → 648 | 670 → 813 |
| Dam | 37,500 → 50,500 | 104 → 146 | 612 → 624 | 638 → 642 | 652 → 682 |
| Ship | 18,800 → 25,300 | 100 → 156 | 271 → 356 | 652 → 653 | 689 → 685 |
| Corn | 26,900 → 36,100 | 50 → 58 | 268 → 316 | 648 → 660 | 738 → 815 |
| Airport | 29,900 → 40,200 | 50 → 70 | 230 → 320 | 653 → 654 | 759 → 762 |
| Ski valley | 24,000 → 32,300 | 52 → 58 | 214 → 274 | 648 → 656 | 717 → 719 |
| Moon | 37,500 → 50,400 | 73 → 98 | 483 → 621 | 634 → 638 | 646 → 690 |

- **The usual peak stays the same,** because the ship still waits at 600 (`MostEnemiesAlive`). More surfers means more to beat per minute and a fuller island from wave 10 to 24, not a new record. A few rounds go over 800 for a moment, when crowd carriers burst on a full island. That already happened before, once with 1,037.
- **It's inside what [speed-map.md](speed-map.md) measured:** 700 surfers are its biggest scene.
- **F1, page Balance, Crowd size** makes the crowd bigger or smaller and keeps the round as hard: at 200 % twice as many plain surfers come, each with half the health, half the hits and half the XP. For a slower computer turn it down, together with "Most surfers at once" on the page Crowd.

## Towers, chests and weapons

**More XP:** the player has 170 at the start of Medium instead of 140, and about 40 % more comes in. On the coast that's 4,750 by wave 10 instead of 3,400, and 13,200 by wave 20 instead of 9,600. The robot builds as many towers as before, because its plan sets the number, and has more of them finished: 5 to 8 after wave 20 instead of 3 to 5.

**Chests opened up to a wave, and the wave of the first merged weapon** (the middle one of all rounds), Medium, before → now:

| Map | 5 | 10 | 15 | 20 | 30 | First merge |
|---|---|---|---|---|---|---|
| Coast | 4 → 6 | 9 → 15 | 13 → 23 | 19 → 31 | 43 → 45 | 19 → 17 |
| Redwater | 4 → 6 | 8 → 14 | 14 → 23 | 19 → 31 | 36 → 46 | 20 → 14 |
| Dam | 4 → 6 | 9 → 15 | 14 → 24 | 20 → 34 | 41 → 53 | 18 → 15 |
| Ship | 4 → 5 | 7 → 11 | 12 → 18 | 17 → 25 | 27 → 37 | 24 → 16 |
| Corn | 4 → 6 | 9 → 15 | 14 → 24 | 20 → 32 | 41 → 46 | 20 → 14 |
| Airport | 5 → 6 | 9 → 15 | 15 → 24 | 22 → 34 | 43 → 51 | 18 → 14 |
| Ski valley | 4 → 6 | 9 → 15 | 15 → 24 | 21 → 35 | 40 → 50 | 19 → 13 |
| Moon | 3 → 5 | 8 → 14 | 12 → 21 | 18 → 30 | 37 → 45 | 22 → 16 |

**All weapon levels on the car together:**

| Map | 5 | 10 | 15 | 20 | 30 |
|---|---|---|---|---|---|
| Coast | 6 → 7 | 10 → 13 | 16 → 20 | 18 → 23 | 20 → 23 |
| Redwater | 6 → 7 | 11 → 13 | 16 → 18 | 18 → 21 | 20 → 22 |
| Dam | 6 → 7 | 11 → 14 | 15 → 20 | 18 → 24 | 22 → 23 |
| Ship | 6 → 7 | 10 → 12 | 15 → 17 | 19 → 21 | 23 → 22 |
| Corn | 6 → 7 | 10 → 13 | 15 → 18 | 18 → 23 | 21 → 22 |
| Airport | 5 → 7 | 11 → 14 | 16 → 19 | 20 → 23 | 23 → 22 |
| Ski valley | 6 → 7 | 11 → 13 | 16 → 18 | 22 → 24 | 23 → 22 |
| Moon | 5 → 6 | 10 → 14 | 14 → 18 | 20 → 24 | 20 → 22 |

- **A round that's won has 48 to 56 opened chests,** 39 on the Ship, where the robot misses many. Before it was 39 to 47, and 29 on the Ship.
- **A merge puts two finished weapons into one slot,** so the sum of levels stops growing late.
- **About one round in eight has no merged weapon.**

## Endless, the tutorial and points

- **Endless on the coast,** Medium, garage about 60 %: those who won the map got 9 to 14 waves further in the middle, up to 19, and everybody lost in the end. Before it was mostly 9, up to 14.
- **The tutorial** is won 16 of 16 times by a beginner, as before. It takes as long as before and at most 69 surfers are there at once instead of 50.
- **Garage points** are the same for each result. Winning more often brings more: a lost round on wave 28 pays about 380 on Medium and the first win 915.

## What changed in the tables

| | Easy | Medium | Hard |
|---|---|---|---|
| Surfers | 0.5 → 0.7 | 1 → 1.4 | 1.2 → 1.45 |
| Health | 0.12 → 0.1 | 1.05 → 0.78 | 1.5 → 1.15 |
| Bosses' health | 0.2 | 1 → 0.7 | 1.5 → 1.3 |
| Damage | 0.15 → 0.12 | 1 → 0.75 | 1.6 → 1.1 |
| XP at the start | 170 | 140 → 170 | 140 |
| Harder end from wave 22 | none | 4 → 2.5 times | 4 → 3.75 times |
| Rise from wave 6, health and damage | none | 1.2 and 1.3 → 1.1 and 1.1 | 1.1 and 1.15 → 1.2 and 1.3 |

- **`waves.csv`:** the numbers of plain, noodle and kitchen surfers in waves 5 to 30 are a weighted mean of the wave and its two neighbors on each side, on a log scale, on every map. Special surfers who came in big numbers for the first time come in fewer. One leader per wave at most.
- **`wave_scaling.csv`:** health, damage and XP per wave are smoothed the same way, and XP so that a wave pays what it did for the old number of surfers.
- **`Tougher` in `maps.csv`:** everybody's health on that map, and the square root of it for their hits. It counts on every difficulty. Coast 1, Redwater 1.3, Dam 1.7, Ship 2.7, Corn 1.4, Airport 1.7, ski valley 1.8, Moon 2.4. It doesn't rise from map to map, because some maps are easier to defend. The Ship has only half the surfers.
- **`rules.csv`:** two prizes in each of waves 4 to 18, and unmarked surfers bring fewer.

## What isn't proven

- No human has played these numbers, and nothing was compiled or filmed in Unreal.
- The buggy is the only car that was counted, and Nana the only driver.
- What players own is an assumption, not a measurement.
- Goals for towers aren't used by the robot.
