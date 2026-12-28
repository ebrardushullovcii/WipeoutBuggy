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

*Added on 28 December. Everything above it is from before. The first try had the numbers, but the Mac's rounds in the real game showed four problems: up to 710 people stood in 10 by 10 metres, hardly anybody was near the car, a crowd wrecked the car in 2.2 seconds, and waves took too long. This is how it is after the repair.*

- **Five times as many plain surfers from wave 7 to 16,** falling to 0.9 times in wave 25, because late waves have thousands of their own. Each of them hits that much softer and brings that much less XP. Up to wave 16 they have 4.5 times the health of an even share, or the car clears them faster than they come, and they hit the tank that much softer. Special surfers and bosses aren't multiplied.
- **Up to 950 wait for nobody** (`MostEnemiesAlive`), and 600 with the picture quality Fast.
- **A group lands only where there is room:** at most 60 in the fullest 10 by 10 metres near the landing, and 120 within 25 m of it. Otherwise it takes another landing or waits.
- **Nothing that sends people back makes a heap.** Most of the last piles came from finished towers: the giant fan's hurricane dropped a whole road on the last 14 metres, and the water cannon's flood pushed everybody to the waterline. Now they come down where there is room. Only the Tsunami still makes one heap, because that's its joke, and it comes apart after a few seconds.
- **Plain groups ride in.** Up to wave 16 all of them, at the end half, take their boards to a fixed place on their way to the tank, near where the player has been. They never follow the car, and nobody gets off within 25 m of it.
- **The car lasts at least** 10 seconds on Easy, 8 on Medium and 6.5 on Hard, however many surround it. Bosses aren't held back.
- **Surfers hit the tank three times as hard as the car and towers,** and a crowd needs at least 90 seconds for a full tank instead of 60.

**Before and now, Medium.** "Before" is the first flood, 10 rounds a map. "Now" is the last count, 12 rounds a map, with `expert` and what players own on each map. The Tsunami's own heaps are in these numbers.

| Waves 23 to 30 | Coast | Dam | Moon |
|---|---|---|---|
| Most in 10 by 10 m, on average | 131 → 39 | 114 → 35 | 148 → 40 |
| Time with more than 80 there | 79 → 2.5 % | 73 → 0.8 % | 83 → 0.4 % |
| Within 40 m of the car, on average | 7 → 16 | 12 → 23 | 14 → 18 |
| In view ahead, up to 90 m | 26 → 52 | 29 → 51 | 27 → 39 |
| **Waves 10 to 24:** within 40 m of the car, on average | 5 → 19 | 7 → 16 | 9 → 16 |
| Time with more than 15 there | 29 % | 25 % | 25 % |
| Time with more than 50 there | 11 % | 9 % | 10 % |

On the other five maps it's 10 to 14 near the car in waves 10 to 24: Redwater 10, Ship 13, Corn 12, Airport 14, ski valley 12.

**Rounds won:**

| | Before the flood | Now |
|---|---:|---:|
| Medium, all eight maps | 368 of 608, 61 % | 64 of 96, 67 % |
| Hard, all eight maps | 31 of 232, 13 % | 7 of 48, 15 % |

- **By map on Medium,** 12 rounds each, so only a hint: Coast 9, Redwater 7, Dam 8, Ship 8, Corn 10, Airport 8, ski valley 9, Moon 5.
- **Easy** won 8 of 8 a few steps earlier and wasn't counted again after that.
- **How rounds are lost:** by the tank. The car was lost in none of 96 rounds on Medium and in 1 of 48 on Hard. Before, it was 12 of 60.
- **The tank after a won round** is 78 % full on average on Medium and 45 % on Hard. Around half was the wish for Medium. In the simulation most rounds are either held well or lost, and harder hits on the tank didn't change that much.
- **Length:** on Medium, waves 23 to 30 are shorter than in version 12 on every map (505 to 901 s, before 670 to 1,205 s). On Hard they are a little longer on the coast (1,000 instead of 957 s) and in the ski valley (727 instead of 670 s).
- **On the coast 70,200 surfers are beaten in a won round on Medium.** The first flood had 90,800, and many of them only waited on the ship.
- **Chests in a won round: 44,** two to four fewer than before the flood. XP up to wave 20 on the coast is 12,200 instead of 13,200.
- **More riding in isn't better.** With 80 % of the groups riding in and landing on the car's side until the end, instead of half, the coast had 10 near the car in waves 10 to 24 and more crowded spots. Longer lives for early surfers did more.

**In the real game,** on the Mac, coast, Medium, seed 7, one round each. The strength and the Tsunami changed after the last one:

| Waves 23 to 30 | First flood | Beach limit only | With every way back spread out |
|---|---:|---:|---:|
| Most in 10 by 10 m, worst moment | not noted | 259 | 78 |
| Time with more than 80 there | 99.4 % | 67 % | 0 % |
| Within 40 m of the car, on average | 6.9 | 22.5 | 12.3 |
| **Waves 10 to 15:** within 40 m of the car | 2.4 | 4.8 | 6.0 |

The real game had fewer near the car in the early waves than the simulation. Early surfers got sturdier after that, so it should be more now, but nobody has measured it.

**The most at once,** the middle of 12 rounds, Medium:

| Wave | Coast | Redwater | Dam | Ship | Corn | Airport | Ski valley | Moon |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | 92 | 76 | 186 | 698 | 66 | 128 | 71 | 320 |
| 10 | 398 | 348 | 777 | 912 | 204 | 302 | 296 | 860 |
| 12 | 962 | 876 | 962 | 963 | 374 | 962 | 587 | 962 |
| 14 | 963 | 960 | 963 | 963 | 822 | 960 | 830 | 963 |
| 16 | 722 | 506 | 874 | 818 | 505 | 698 | 440 | 751 |
| 18 | 964 | 962 | 963 | 962 | 788 | 963 | 824 | 963 |
| 20 | 974 | 973 | 974 | 974 | 970 | 974 | 972 | 974 |
| 25 | 985 | 981 | 978 | 984 | 984 | 984 | 983 | 977 |
| 30 | 994 | 985 | 984 | 996 | 878 | 1000 | 940 | 978 |

**The last wave is a finale and not a wall.** A boss in the last wave hits the tank with a quarter of his strength (`LastBossTankHits`), or he would stand there and empty it alone.

## Past the first towers (13.1)

*Added on 28 December, for the version after 13. Simulated players on the coast, the dam and the moon, Medium, 24 rounds for each variant. Their giant fans have the hurricane, and in half of the rounds the car gets a Tsunami in wave 13, like in the real game.*

The goal was that in waves 10 to 30 fewer than 10 surfers are near the car in less than a third of the time. **None of the variants came close.** Won rounds only, waves 10 to 30:

| | Won | Fewer than 10 within 40 m | Near, on average |
|---|---:|---:|---:|
| Version 13 (48 rounds) | 32 of 48 | 75 % | 12.6 |
| Along the roads, fewer and sturdier | 18 of 24 | 74 % | 12.4 |
| The same, strung out along the road | 18 of 24 | 76 % | 10.7 |
| **The values now:** the same with a hurricane that blows (36 rounds, 24 with a Tsunami) | 27 of 36 | 77 % | 10.3 |
| The same, all four roads used more evenly | 16 of 24 | 75 % | 12.0 |
| Along the roads, the car does half to plain surfers | 11 of 24 | 78 % | 10.9 |
| Along the roads, the car does a quarter | 13 of 24 | 64 % | 19.1 |
| Along the roads, the car does a tenth | 10 of 24 | 62 % | 22.8 |

**In all other rows of the road version the giant fans' hurricane hardly carried anybody off.** The fan's own small gusts had used up the rest that protects surfers from being thrown back twice. That is repaired, and only the row with the values now has it.

**What did change** in waves 25 to 30, version 13 (24 rounds) → the values now: surfers get 88 m from the landing instead of 46 and live 31 s instead of 23. 47 % are beaten in the first 75 m instead of 76 %. About 275 are on the roads past the beach instead of 90, and a crowd stands along 53 % of the road instead of 28 %. On Hard 2 of 12 rounds were won.

**Why the player's surroundings stay empty:**

- **Hills are too big.** 480 people spread over them are 6 to 16 within 40 m, on the roads they'd be 37 to 50. So about four of five stay on the roads.
- **The car clears a place faster than people arrive.** At the places the robot drives to, there was a crowd 5 seconds earlier in almost half of the time.
- **The roads have gaps,** and the robot spends a third of the late waves near the tank.
- **More hits by the crowd don't lose more rounds, the tank's limit does:** a crowd at the tank always reaches it. It's 240 seconds for a full tank now.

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
| Health | 0.12 → 0.1 | 1.05 → 0.53 | 1.5 → 0.84 |
| Bosses' health | 0.2 | 1 → 0.45 | 1.5 → 0.85 |
| Damage | 0.15 → 0.12 | 1 → 0.63 | 1.6 → 1 |
| XP at the start | 170 | 140 → 170 | 140 |
| Harder end from wave 22 | none | 4 → 1.7 times | 4 → 3.2 times |
| Rise from wave 6, health and damage | none | 1.2 and 1.3 → 1.1 and 1.1 | 1.1 and 1.15 → 1.2 and 1.3 |

- **`waves.csv`:** the numbers of plain, noodle and kitchen surfers in waves 5 to 30 are a weighted mean of the wave and its two neighbors on each side, on a log scale, on every map. Special surfers who came in big numbers for the first time come in fewer. One leader per wave at most.
- **`wave_scaling.csv`:** health, damage and XP per wave are smoothed the same way, and XP so that a wave pays what it did for the old number of surfers.
- **`Tougher` in `maps.csv`:** everybody's health on that map, and the square root of it for their hits. It counts on every difficulty. Coast 1, Redwater 1.3, Dam 1.9, Ship 2.4, Corn 1.6, Airport 1.7, ski valley 1.8, Moon 2.1. It doesn't rise from map to map, because some maps are easier to defend. The Ship has only half the surfers.
- **Plain surfers have this health and damage divided by the flood's times.** The table above is for all others. The tank takes three times this damage.
- **`rules.csv`:** the flood and the last boss, two prizes in each of waves 4 to 18, and unmarked surfers bring fewer.

## What isn't proven

- No human has played these numbers. The last strength, the sturdier early surfers and the scattering after a Tsunami haven't run in Unreal yet.
- The buggy is the only car that was counted, and Nana the only driver.
- What players own is an assumption, not a measurement.
- Goals for towers aren't used by the robot.

## The car in the flood (13.1)

With the flood around it, the car became the end of many rounds: 14 of 50 lost rounds on Hard and 4 of 18 on Medium, and none in version 13. Three quarters of what it lost came from driving into them, mostly armored surfers and crowd carriers. Some broke within the first 15 seconds of a wave. Two changes together fix it, and the flood is as thick as before:

- **Driving into many costs less for each** (`RamCrowd` 0.15 in `rules.csv`). The first bump costs all of it.
- **A full car lasts at least 12 seconds in the thickest crowd** on Medium and Hard (`CarLasts` in `difficulties.csv`), instead of 8 and 6.5. That's the time to drive out.

Hard, 64 rounds each on the coast, Redwater, the dam and the moon:

| | Won | Lost by the car |
|---|---:|---:|
| Neither | 14 | 13 of 50 |
| Only `RamCrowd` 0.15 | 15 | 12 of 49 |
| Only `RamCrowd` 0.3 | 14 | 10 of 50 |
| 9 seconds and `RamCrowd` 0.15 | 12 | 11 of 52 |
| Only 12 seconds | 13 | 8 of 51 |
| **12 seconds and `RamCrowd` 0.15** | 12 | **4 of 52** |

On Medium, 32 rounds each, 0 or 1 rounds were lost by the car with any of them, with up to 10 seconds there.

**Counted again with 12 seconds on both,** after the build view, the cards for a full car, the little Dustins and the proposed difficulty had been merged (64 rounds each, the same maps):

| | Won | Lost by the car |
|---|---:|---:|
| Medium | 49 (77 %) | 0 of 15 |
| Hard | 18 (28 %) | 5 of 46, 2 of them by the coast's last boss |

Both are easier now than the goal of 60 to 67 % and 15 to 20 %. That is tuned once, when everything that helps the player is in.
