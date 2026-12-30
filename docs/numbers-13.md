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
- **`Tougher` in `maps.csv`:** everybody's health on that map, and the square root of it for their hits. It counts on every difficulty. Coast 1, [Redwater 1](#redwater-corn-and-the-ski-valley-with-breaking-waves), Dam 1.9, Ship 2.4, Corn 1.6, [Airport 1.5](#redwater-corn-and-the-ski-valley-with-breaking-waves), [ski valley 1.4](#redwater-corn-and-the-ski-valley-with-breaking-waves), [Moon 1.3](#moon-beach-with-breaking-waves). It doesn't rise from map to map, because some maps are easier to defend. The Ship has only half the surfers.
- **Plain surfers have this health and damage divided by the flood's times.** The table above is for all others. The tank takes three times this damage.
- **`rules.csv`:** the flood and the last boss, two prizes in each of waves 4 to 18, and unmarked surfers bring fewer.

## Redwater, Corn and the ski valley with breaking waves

Counted on 29 December like the Moon below: the expert and the goal builder, the same seeds from 745000 on, and the garage and towers expected on each map. The goal is to win 60 to 67 % on Medium. With breaking waves Redwater and the ski valley were too hard, Corn looked a little too easy, and the Airport was right at 32 of 48.

| Medium, rounds won | Number before | Also tried | Chosen |
|---|---:|---:|---:|
| Redwater | 1.3: 25 of 48, 52 % | 1.15: 28 of 48, 58 % | **1: 61 of 96, 64 %** |
| Corn | 1.6: 66 of 96, 69 % | 1.7: 56 of 96, 58 % | **stays at 1.6** |
| Ski valley | 1.8: 23 of 48, 48 % | 1.6: 43 of 72, 60 % | **1.4: 59 of 96, 61 %** |
| Airport, surfers rejoin the road where the belt takes them | 1.7: 51 of 96, 53 % | 1.35: 66 of 96, 69 % | **1.5: 61 of 96, 64 %** |

- **Corn stays as it is.** Every higher number falls below 60 %: 1.9 won 57 of 96 rounds (59 %) and 2.2 won 54 of 96 (56 %).
- **The Airport got harder without anyone changing its number.** With surfers stuck on the luggage belts it was won in 60 of 96 rounds (62 %) at 1.7. Now they get off the belts and reach the tank, so its number goes down with that fix. Easy and Hard weren't counted with 1.5.
- **Luck is still large:** with 48 rounds a share can be off by about 14 points, with 96 by about 10.
- The numbers count on Easy and Hard too.

## The first breaking waves, and the chests

Counted on 30 December with the usual two players and what they own on each map.

**The start.** Until now one small pack rode in every 16 to 19 seconds up to wave 9, and from wave 10 whole packs every few seconds with extra riders. Now the packs grow in equal steps and are whole from wave 9. Surfers within 40 m of the car on average, all eight maps:

| Wave | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---:|---:|---:|---:|---:|---:|
| Medium, before | 11 | 19 | 16 | 17 | 48 | 54 |
| **Medium, now** | 11 | 19 | 20 | 35 | 49 | 55 |
| Easy, before | 4 | 5 | 5 | 6 | 20 | 25 |
| **Easy, now** | 4 | 6 | 9 | 18 | 20 | 24 |

| Rounds won, same seeds | Before | Now |
|---|---:|---:|
| Medium, all eight maps | 94 of 128, 73 % | 91 of 128, 71 % |
| Easy, all eight maps | 32 of 32 | 32 of 32 |
| Easy, sixteen weak starts with seven seeds each | 91 of 112, 81 % | 90 of 112, 80 % |

- **Chests and XP** in a won round on Medium: 34.7 and 29,000 before, 35.5 and 29,400 now.
- **The Dam is the hardest for weak starts on Easy,** with and without this: 7 and 5 of 14 won. Coast, Ship and ski valley were always won.

**The chests.** With breaking waves the robots open fewer on Redwater, Corn, the Airport and in the ski valley. A robot that wants chests above all shows whether they are harder to get. Opened in a won round:

| | Without breaking waves | With |
|---|---:|---:|
| Easy, wants chests above all | 53.6 of 56.5 | 54.4 of 56.8 |
| Medium, wants chests above all | 55.8 of 58.1 | 55.8 of 58.0 |
| Easy, expert | 46.3 | 39.8 |
| Medium, expert | 46.3 | 39.3 |

- **Nothing keeps anybody from the chests.** They lie there as long as before, and those that ran out had been in reach for over a minute.
- **The robots choose the fight more often,** because a bigger pack is worth more to them. That's also why they're a little slower and jump less. Their car didn't lose more health in these rounds.
- **So the chests stay as they are.** Somebody who goes for them gets as many as before. Somebody who'd rather fight opens fewer.

## Moon Beach with breaking waves

On 29 December we counted again with breaking waves and special tower squares. The expert and the goal builder each played the same 24 seeds on Medium and the first eight on Hard, starting at 745000, with the garage and towers expected by the eighth map.

| Moon Beach | 1.15 | 1.3 | 1.45 |
| --- | ---: | ---: | ---: |
| Medium wins out of 48 | 38 | 31 | 31 |
| Mean tank left on Medium | 58.7 % | 51.7 % | 45.3 % |
| Hard wins out of 16 | 7 | 6 | 4 |

We chose **1.3**. Both increases brought Medium to 64.6 %. The smaller one left more water in the tank and kept Hard close to the Ship's five wins in 16. The factor also affects Easy.

## The moon after 13.1

Counted again on 29 December with everything in 13.1, on Medium, with two kinds of players and what they own on each map. Six maps are won in about 52 to 65 % of the rounds and the coast in about 55 %. Only the moon stood out. So its `Tougher` goes from 2.1 to 1.15, and nothing else changes.

| Moon | 2.1 | 1.15 | 1 |
|---|---:|---:|---:|
| Medium | 20 of 64, 31 % | **40 of 64, 63 %** | 67 of 112, 60 % |
| Hard | 0 of 32 | **15 of 64, 23 %** | 23 of 64, 36 % |

- **1.15 instead of 1,** because Hard would be too easy with 1. On Medium the two are the same within luck.
- **Between 1.3 and 2.1 the number hardly matters:** 14 to 19 of 48 rounds won on Medium, whatever it was.
- **Why the moon is so hard isn't known.** Each of these alone changed nothing beyond luck: three roads instead of four, 30 or 50 % fewer armored surfers, weaker waves from 18 on, softer hits on the tank, and normal gravity for the car or the surfers.
- **What stands out there:** fewer chests are opened (about half of those that appear, at the Dam about two of three), weapons evolve later and the car does less of the damage. Missed jumps aren't the reason. Most missed chests are never driven to, and at the Airport it's the same.
- **Easy wasn't counted again.** It was won in 31 of 32 rounds with 2.1 and only gets easier.

## What isn't proven

- No human has played these numbers. The last strength, the sturdier early surfers and the scattering after a Tsunami haven't run in Unreal yet.
- The buggy is the only car that was counted, and Nana the only driver.
- What players own is an assumption, not a measurement.
- Goals for towers aren't used by the robot.
