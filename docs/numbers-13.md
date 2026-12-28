# How hard version 13 is

*27 and 28 December 2026. The owner decided the direction (see [decisions.md](decisions.md)), the numbers are the agents' choice. Everything here comes from simulated players in the game's own code, and nobody has played it yet.*

## In short

- **Medium is a flood of weaker surfers.** At least one and a half times as many as in version 12 are on the island at once from wave 9 on, up to about 1,000. Together they are weaker than before, see [The flood](#the-flood). A decent player with an empty garage wins the first map in about seven of ten rounds. Before, that player never did.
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

## How many surfers, before the flood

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

- **F1, page Balance, Crowd size** makes the crowd bigger or smaller and keeps the round as hard: at 200 % twice as many plain surfers come, each with half the health, half the hits and half the XP. For a slower computer turn it down, together with "Most surfers at once" on the page Crowd.

## The flood

*Added on 28 December. The counts above are from before it, and the difficulty is the same with it.*

The owner judges a flood by how many are on the island at once, and that had hardly grown: surfers fell as fast as they landed, and the ship waited at 600. Now:

- **2.2 times as many plain surfers from wave 7 on,** half of that step in wave 6. Each has that much less health, hits that much softer, costs the car that much less when rammed and brings that much less XP. Riders are whole surfers again. The special ones and bosses aren't multiplied.
- **They land in 45 % of the time.**
- **Up to 950 wait for nobody** (`MostEnemiesAlive`), and 600 with the picture quality Fast.
- **On the coast 90,800 surfers come in a round on Medium,** next to 31,500 in version 12.

**Most at once in each wave,** the middle of all rounds, Medium, before → now. The coast is version 12 with an empty garage. The other maps are the numbers of version 12 with the riders and chests of version 13.

| Wave | Coast | Redwater | Dam | Ship | Corn | Airport | Ski valley | Moon |
|---|---|---|---|---|---|---|---|---|
| 8 | 54 → 72 | 30 → 58 | 50 → 130 | 59 → 252 | 32 → 54 | 37 → 62 | 33 → 54 | 43 → 142 |
| 9 | 56 → 122 | 52 → 133 | 67 → 276 | 71 → 342 | 43 → 88 | 42 → 120 | 42 → 98 | 68 → 192 |
| 10 | 71 → 219 | 72 → 230 | 104 → 390 | 100 → 458 | 40 → 130 | 50 → 210 | 50 → 134 | 68 → 298 |
| 11 | 154 → 404 | 96 → 313 | 198 → 712 | 228 → 682 | 54 → 171 | 81 → 326 | 43 → 114 | 116 → 323 |
| 12 | 171 → 358 | 90 → 273 | 230 → 602 | 190 → 666 | 64 → 190 | 68 → 234 | 42 → 88 | 110 → 322 |
| 13 | 189 → 689 | 156 → 524 | 226 → 854 | 147 → 606 | 106 → 439 | 143 → 582 | 110 → 445 | 166 → 729 |
| 14 | 137 → 408 | 84 → 292 | 170 → 723 | 156 → 683 | 60 → 190 | 85 → 388 | 66 → 150 | 98 → 396 |
| 15 | 150 → 418 | 86 → 246 | 198 → 656 | 189 → 608 | 76 → 216 | 84 → 292 | 60 → 134 | 120 → 482 |
| 16 | 112 → 579 | 84 → 358 | 124 → 646 | 136 → 430 | 151 → 254 | 148 → 266 | 74 → 290 | 112 → 392 |
| 17 | 187 → 505 | 116 → 328 | 302 → 892 | 166 → 689 | 108 → 315 | 118 → 412 | 82 → 126 | 228 → 651 |
| 18 | 216 → 380 | 132 → 428 | 364 → 963 | 201 → 726 | 111 → 358 | 132 → 441 | 95 → 219 | 274 → 834 |
| 19 | 369 → 970 | 236 → 961 | 537 → 974 | 250 → 800 | 216 → 604 | 200 → 714 | 191 → 459 | 386 → 973 |
| 20 | 344 → 973 | 300 → 960 | 568 → 974 | 237 → 856 | 216 → 534 | 200 → 768 | 172 → 444 | 418 → 973 |
| 21 | 472 → 964 | 258 → 757 | 615 → 967 | 286 → 962 | 235 → 738 | 238 → 879 | 193 → 410 | 502 → 964 |
| 22 | 450 → 963 | 298 → 856 | 615 → 967 | 323 → 966 | 256 → 714 | 260 → 960 | 202 → 584 | 503 → 966 |
| 23 | 618 → 968 | 614 → 965 | 616 → 968 | 500 → 968 | 506 → 964 | 536 → 967 | 441 → 960 | 615 → 965 |
| 24 | 618 → 971 | 614 → 965 | 620 → 980 | 611 → 968 | 580 → 967 | 574 → 968 | 494 → 968 | 618 → 970 |
| 25 | 634 → 985 | 634 → 984 | 634 → 982 | 634 → 987 | 634 → 984 | 634 → 984 | 634 → 984 | 632 → 981 |
| 26 | 634 → 984 | 633 → 983 | 627 → 977 | 634 → 984 | 634 → 984 | 634 → 984 | 634 → 984 | 627 → 977 |
| 27 | 639 → 989 | 633 → 983 | 636 → 980 | 639 → 989 | 639 → 989 | 641 → 989 | 639 → 989 | 630 → 980 |
| 28 | 639 → 993 | 636 → 991 | 636 → 988 | 646 → 995 | 643 → 989 | 641 → 995 | 642 → 994 | 634 → 984 |
| 29 | 646 → 1002 | 639 → 1000 | 632 → 984 | 651 → 1001 | 648 → 1000 | 654 → 1002 | 651 → 1002 | 630 → 981 |
| 30 | 662 → 1011 | 638 → 996 | 632 → 988 | 646 → 1002 | 649 → 1004 | 654 → 1008 | 648 → 1004 | 632 → 982 |

That's at least 1.5 times as many everywhere, except in wave 8 on the coast (1.3 times). The highest of any round was 1,203.

**Rounds won with the flood:**

| | Before the flood | With it |
|---|---:|---:|
| Medium, all eight maps | 368 of 608, 61 % | 99 of 160, 62 % |
| Hard, all eight maps | 31 of 232, 13 % | 10 of 80, 13 % |

- **By map on Medium,** 20 rounds each, so only a hint: Coast 9, Redwater 15, Dam 14, Ship 14, Corn 9, Airport 15, ski valley 15, Moon 8. The coast was between 9 of 20 and 24 of 32 in the counts on the way here.
- **XP up to wave 20 and chests in a won round** stay within 4 % and 4 chests of what they were.
- **Easy** won 16 of 16 on all maps, with the bosses as they still are there.

**The last wave is a finale and not a wall.** Of the rounds that get to wave 30, 86 % win it. It ends 10 % of all rounds on Medium instead of 18 %, because the final boss used to stand at the tank and empty it alone. Now a boss in the last wave hits the tank with a quarter of his strength (`LastBossTankHits`), all bosses have about a third less health, and 40 % fewer of the big special surfers come with him. The waves before make up for it.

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
| Health | 0.12 → 0.1 | 1.05 → 1.06 | 1.5 → 1.6 |
| Bosses' health | 0.2 | 1 → 0.45 | 1.5 → 1 |
| Damage | 0.15 → 0.12 | 1 → 0.87 | 1.6 → 1.35 |
| XP at the start | 170 | 140 → 170 | 140 |
| Harder end from wave 22 | none | 4 → 2.95 times | 4 → 4.5 times |
| Rise from wave 6, health and damage | none | 1.2 and 1.3 → 1.1 and 1.1 | 1.1 and 1.15 → 1.2 and 1.3 |

- **`waves.csv`:** the numbers of plain, noodle and kitchen surfers in waves 5 to 30 are a weighted mean of the wave and its two neighbors on each side, on a log scale, on every map. Special surfers who came in big numbers for the first time come in fewer. One leader per wave at most.
- **`wave_scaling.csv`:** health, damage and XP per wave are smoothed the same way, and XP so that a wave pays what it did for the old number of surfers.
- **`Tougher` in `maps.csv`:** everybody's health on that map, and the square root of it for their hits. It counts on every difficulty. Coast 1, Redwater 1.3, Dam 1.7, Ship 2.7, Corn 1.4, Airport 1.7, ski valley 1.8, Moon 2.4. It doesn't rise from map to map, because some maps are easier to defend. The Ship has only half the surfers.
- **Plain surfers have this health and damage divided by 2.2** once the flood is there. The table above is for all others.
- **`rules.csv`:** the flood and the last boss, two prizes in each of waves 4 to 18, and unmarked surfers bring fewer.

## What isn't proven

- No human has played these numbers, and nothing was compiled or filmed in Unreal.
- The buggy is the only car that was counted, and Nana the only driver.
- What players own is an assumption, not a measurement.
- Goals for towers aren't used by the robot.
