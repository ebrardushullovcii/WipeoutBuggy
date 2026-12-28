# Enemies off the road: how it plays and how to build it

**Since 28 December most surfers stay on the roads again** (`LeaveRoadShare` is 0.2, see [decisions.md](decisions.md)). About one of five leaves them, in groups that cross the hills together. What follows is how it was before.

**Built and switched on since 24 December,** in a simpler way than planned here: three of four basic surfers leave the roads (`LeaveRoadShare`), later waves have a main road whose crowd stays together, and towers kept their ranges. What was measured for that is in [balance-proposal.md](balance-proposal.md#crowds-from-all-sides-and-a-main-road). The rest of this page is the plan of 23 December 2026. What the owner decided is in [decisions.md](decisions.md). Everything else here is a suggestion from an agent.

**All numbers are simulated only.** They come from whole rounds with simulated players, and nobody has played with them. They show which of two setups is harder, not how often you'd win. Most tables use the game data of 23 December in the morning (`cc24f0f`), and the last test of [everything together](#the-whole-package-together) uses `59cd6a1` from that afternoon.

**Not in the simulation:** the driver bonuses, and the change that lets the Magnet and the UFO lift more surfers.

![Where they walk](enemies-off-road/where-they-walk.png)

## In short

- **Everyone still lands at the four places and wants the water tank.** About three quarters leave the road along the way, in groups of up to 8, and pick their own side to come from. The rest stay on the road.
- **It works on today's three maps.** From every landing place there's a dry way to the tank around houses, cliffs and water. No map has to be rebuilt.
- **Towers need about 15% more range, and they need it from the first day.** Without it, the dam gets clearly harder, and most lost rounds end in waves 4 and 5. With it, all three maps are fair again.
- **Your car really plugs the gaps.** Without driving, or without towers, simulated players lose nearly every round on Hard. A driver who only knows about crowds within 50 m does as well as one who sees the whole map.
- **Everything together makes the game easier, not harder,** because roaming surfers take longer to arrive and towers reach farther. On Hard, wins go from 67 to 82%. With 30 to 50% more enemy health they still win 77%, so there's plenty of room to turn it up.

## The rules

The owner decided these on 23 December, except for which strong enemies need a fixed path. That one is still open.

1. Enemies start at the four landing places. Most walk freely, and some basic ones follow the road. *Suggestion:* some strong ones need a fixed path, which is their weakness.
2. The water tank is everybody's goal, except for those who hunt the car.
3. Only things made to draw them in, like Big Phony, distract them, and only within reach.
4. Big enemies smash a tower only when they come close to it. That distance is clearly shorter than the tower's own range.
5. Car hunters are slower than the car. Their number is the danger.
6. Whoever has the car in reach hits it, with their own damage. Driving fast through small surfers costs little, getting stuck in a crowd costs a lot.
7. The game warns about what you can't see: someone at your tank, a tower under attack far away. It never warns about what's next to your car.

### Numbers for walking

| What | Value | Tested |
|---|---|---|
| Share who leave the road | 75% of basic surfers and tower breakers, 100% of small surfers | 25, 50, 75 and 100% |
| First waves | Waves 1 to 4 use 35, 45, 55 and 65% of that share, so a new player learns the roads first | yes |
| Where they leave it | Somewhere in the first half of the road, at least 3% in | |
| Which side they come from | One of 16 gates on a ring 80 m around the tank. Gates near their own side are likelier | 90° and 180° to each side |
| Longest detour | 1.7 x the direct way + 40 m | 1.0 x is clearly harder |
| Groups | Up to 8 from the same group in the wave plan share one plan | 4 and 8 |
| Weaving | About 30° to each side, slowly | |
| Tower breaker turns on a tower | within **18 m** | 10, 18 and 26 m |
| Board giant and Surfer king | within **22 m** of their path | 14, 22 and 28 m |
| Shark rider | within **20 m** | 12, 20 and 26 m |

The shortest tower range becomes 36 m, so a tower always shoots for at least 14 m before anyone turns on it. A longer distance (26 to 28 m) knocks out up to twice as many towers and helps nobody.

## How each enemy walks

Suggested. That some strong ones only use a road is [still open](#still-open-for-the-owner).

| Enemy | Way | Goal | What makes them beatable |
|---|---|---|---|
| Surfer | 3 in 4 roam in groups, 1 in 4 stays on the road | Tank | Numbers only |
| Small surfer | Always roams | Tank | Falls to anything, but slips through gaps |
| Tower breaker | Roams like surfers | Tank. Towers within 18 m | Put a cheap tower or Big Phony in the way |
| Car hunter | Straight at you, around houses and cliffs | Your car | Slower than you |
| Kite surfer | Through the air, from up to 90° beside their landing place | Tank | Jump into them, giant fan |
| **Crowd carrier** | **Road only.** Nine people in one coat can't see their feet | Tank | Fixed path. The small ones roam once it bursts |
| Rubber surfer | Like surfers | Tank | Strong hits |
| Surfer leader | Roams on the longest detour, with a group behind | Tank | Far from your towers, so the chest is a job for the car |
| Surfer chain | Roams until you're close, then around you | Your car | The weak spot in the chain |
| **Surf van** (boss) | **Road only.** It has wheels | Tank | Fixed path. The surfers it drops roam |
| Kite captain (boss) | Flies, changes sides as today | Tank | Giant fan, jumps |
| **Board giant** (boss) | **Road only** | Tank. Towers within 22 m of the road | Fixed path. Prepare it with single-target towers |
| Shark rider (boss) | Road in my tests. Can roam underground later | Tank. Comes up at towers within 20 m | You see the wake |
| **Surfer king** (boss) | **King's Road only** | Tank. Towers within 22 m | Fixed path |

Rubber surfers, leaders and chains aren't in the simulation yet, so their rows are proposals. The shark rider stayed on the road in every test.

## Car hunters: how many does it take?

The new buggy drives 17 m/s (21 with boost), less in bends. In these tests car hunters ran 13 m/s as they did that morning. The game has since moved to 10 m/s and 1.6 times as many, which this plan hasn't tested. I suggest going on to **8.5 m/s**: half the buggy's speed, about twice a surfer's.

A new buggy (108 health) drove for one minute without any weapons while hunters chased it. This is health lost, on average:

| Hunters at once, 8.5 m/s | 6 | 12 | 20 | 30 | 45 | 70 |
|---|---:|---:|---:|---:|---:|---:|
| Drives straight at what it wants | 5 | 14 | 25 | 38 | 65 | 153 |
| Steers around them | 2 | 3 | 7 | 8 | 15 | 19 |

- **Up to about 20** a moving car hardly notices.
- **30 to 45** is where trouble starts for someone who drives straight through. About 1 in 6 of them is wrecked within the minute at 45.
- **70** wrecks two in three of those, while someone who steers around them still gets away.

That's the feeling from Vampire Survivors: one never catches you, a crowd does, and driving well saves you. That morning no wave had more than 22 hunters, now it's up to 35. So: **up to 66 in the biggest wave (about twice as many as now, three times the morning's), 14 health instead of 32, and a third of the XP each.** In whole rounds this cost about as much health as the fast ones from that morning, so the first big hunts are safe to try. In endless and in goose stampedes the number can go up to 60 or 70.

## Everybody hurts the car

The owner's rule: whoever has the car in reach hits it, with their own range and damage, and otherwise keeps heading for the tank. In today's game only car hunters and people you've made angry do that, so your car can sit in a crowd nearly unhurt.

A hit lands 0.6 s after it starts, and only if the car is still there. At most 8 people hit at once, as today. That alone gives the feeling the owner described. Health a new buggy (108) loses at normal damage:

| Crowd of | 1 | 3 | 6 | 12 | 25 | 50 | 100 | Standing in 40 of them for 5 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Surfers, driving through once at full speed | 0.4 | 1 | 2 | 4 | 9 | 15 | 23 | **67** |
| Crowd carriers | 4 | 12 | 25 | 41 | 61 | 87 | 127 | 96 |
| Tower breakers (with 5 damage) | 2 | 7 | 18 | 40 | 65 | 97 | 141 | 171 |

Suggested values for `CarDamage` in `enemies.csv`:

| Enemy | Today | New | Why |
|---|---:|---:|---|
| Small surfer, surfer | 1, 1.5 | same | Harmless alone, dangerous when you're stuck |
| Kite surfer | 2 | same | Only when it's on the ground |
| Crowd carrier | 5.5 | same | Already hurts most to run into |
| **Tower breaker** | **0** | **5** | The one that hurts too little: today it can't hurt the car at all |
| Car hunter | 5 | same | The number of them does it |
| Bosses | 10 to 20 | same | They have their own attacks |

In whole rounds on Hard this adds about 40 damage per round (260 instead of 220), and it doesn't cost more cars (1% instead of 2%, within the noise). Doubling all of it was still fine, so there's room if it feels too soft. But simulated drivers circle a crowd at 7 m. People drive closer, so start with these numbers and change them with the F1 line.

**One extra rule for fast driving.** The owner wants speed to flatten small surfers. A hit at top speed does 8 damage and a small surfer has 9 x the wave's health, so from wave 3 on it survives. So: **at 12 m/s or faster, small surfers fall in one hit**, whatever their health. Slower than that, today's rules count. The last test of everything together includes this.

## New numbers for towers

The full list for `data/tower_stats.csv` is in [new-tower-numbers.csv](enemies-off-road/new-tower-numbers.csv).

| Tower | Range today | New range |
|---|---:|---:|
| Water cannon | 38 m | **44 m** |
| Freezer | 31 m | **36 m** |
| Giant fan | 31 m | **36 m** |
| Lightning tower | 34 m | **39 m** |
| Big Phony (decoy) | 30 m | **34 m** |
| Whirlpool | 36 m | **41 m** |
| Ramp tower | 36 m | **41 m** |
| Lighthouse | 40 m | **46 m** |
| Lifeguard post (Whistler) | 32 m | **37 m** |

| Upgrade | What | Today | New |
|---|---|---:|---:|
| Water cannon Pressure 1 | range | +14 | +16 |
| Water cannon Pressure 3 | length of the jet, m | 43 | 50 |
| Freezer Ice Beam 1 | range | +12 | +14 |
| Giant fan Hurricane 1 | range | +11 | +13 |
| Giant fan Tailwind 3 | pulls kites down within, m | 72 | 82 |
| Lightning tower Storm 4 | clouds reach, m | 54 | 62 |
| Lightning tower Storm 5 | clouds reach, m | 84 | 96 |
| Big Phony (decoy) | draws people in from, m | 50 | 75 |
| Whirlpool | pool radius, m | 5 | 6 |
| Whirlpool Spin cycle 1 | pool radius, m | 6.5 | 7.8 |
| Whirlpool Spin cycle 5 | pool radius, m | 8.5 | 10 |
| Whirlpool Plughole 5 | geyser radius, m | 5 | 6 |
| Ramp tower | your car can use the ramp from, m | 20 | 23 |
| Ramp tower Stunt show 3 | landing damage | 420 | 525 |
| Ramp tower Stunt show 3 | landing blast radius, m | 9 | 11 |
| Ramp tower Stunt show 3 | damage | x 2.6 | x 3 |
| Ramp tower Stunt show 4 | people stop to stare within, m | 28 | 34 |
| Ramp tower Stunt show 6 | landing blast radius, m | 13 | 16 |
| Ramp tower Kickboxer 1 | range | +12 | +14 |
| Lighthouse Lookout 6 | range | 70 | 80 |


What the tests say:

| Hard, simulated wins | Coast | Redwater | Dam |
|---|---:|---:|---:|
| Roads, today's numbers | 80% | 61% | 69% |
| 75% roam, today's numbers | 81% | 93% | **55%** |
| 75% roam, range + 15% | 89% | 95% | 85% |
| 75% roam, range + 30% | 96% | 99% | 89% |
| 75% roam, bigger splash circles only (+ 30%) | 76% | 90% | 62% |

102 rounds per number, about ± 4 points. Surfers had 1.8 x health on the coast, 1.5 x on Redwater and normal health on the dam, because otherwise nearly everybody wins and nothing can be compared. So compare within a column only.

- **Range matters, bigger splash circles don't.** Crowds do get thinner: about 30% fewer people inside a 6 m circle. But making the circles bigger didn't change who wins.
- **The dam suffers most,** in waves 4 and 5, when few towers stand and the straight way is much shorter than the road.
- **More tower squares help the dam as much as more range:** 8 extra ones about 50 m from the tank lift it from 55 to 83%. On the coast and Redwater they changed nothing clear. Today only 3 to 5 of the 35 squares per map are within 60 m of the tank.

### "A whole road" needs a new meaning

Some upgrades hit a whole road. Without roads, that becomes: **the thickest crowd the tower can see, and everyone within 26 m of it.** 34 m gave the same result.

| Upgrade | Today | New |
|---|---|---|
| Flood 4 and 5 (rolling wave) | 20 and 32 m back along the road | Same length, but it rolls the way the crowd came from, 13 m wide |
| Flood 6, Hurricane 6, Superstar 6, and the merged Slushie Machine, Car Wash, Frankenfridge and Speed Trap | Everybody on one road | The thickest crowd, 26 m |
| Hurricane 4 (tornado) | Runs back along the road | Runs back the way that person came |
| Blizzard 2 and 4 (icy road, snowmen) | Already by range | Snowmen stand in front of whoever is closest to the tank |
| Storm 4 and 5 (clouds) | One cloud per road | Clouds at least 12 m apart |
| Kickboxer | Kicks down the road | Kicks back the way they came |
| Lifeguards | Block a number of roads | Block the same number of groups, those closest to the tank |
| Plughole 6 | 90 m back along the road | 90 m back the way they came |

### Which towers win or lose

Share each path earns, where 1 is an average tower in the same round (160 rounds per column, coast and Redwater):

| Path | Roads | New table |
|---|---:|---:|
| Storm | 2.41 | 2.26 |
| Hurricane | 2.11 | 1.36 |
| Blizzard, Ice Beam | 1.92, 1.86 | 1.37, 1.47 |
| Pressure, Flood | 1.55, 1.59 | 1.78, 1.70 |
| Superstar, Stuntman | 1.75, 1.77 | 1.91, 1.84 |
| Kickboxer, Stunt show | 1.49, 1.38 | 1.70, 1.40 |
| Rescue, Beach patrol | 1.72, 1.37 | 1.47, 0.94 |
| Overcharge, Tailwind | 1.29, 1.65 | 1.20, 1.36 |
| Spin cycle, Plughole | 1.40, 1.28 | 1.12, 0.92 |
| Searchlight, Lookout | 1.07, 0.81 | 1.17, 0.95 |

Towers move closer together, which is good. Two things to watch: Whistler's Beach patrol fits the "middle strength" the owner wants, and the Whirlpool is now the weakest attacker. Raising the Plughole's damage by a quarter didn't clearly help, so its pools probably catch too few people. The Whirlpool isn't in the game yet, so there's time.

### Big Phony

**75 m instead of 50.** He fools a third more surfers per round (about 1,650 instead of 1,250), and players win as often as with 50 m. At 100 m, or if he holds more people at once, he fools even more but nobody wins more often. Keep 7 at once.

### Weapons

- **Ranges can stay.** Nearly all weapons aim around the car, and the car goes where the crowd is.
- **Coconuts and whales** guess along the road where somebody will be (`Arsenal::Lead`). They should use the direction that person really walks in.
- Another test spread surfers 25 m to each side of the road: Seagull swarm and Beach ball stay on top, Saw wheels and Flamingo fall to the middle, Lightning link stays last.

### Healing and boosting towers

Healing and boosting exist in part: Whistler repairs, Glare gives range, Overcharge 4 gives fire rate and Tailwind 5 gives range. So I'd add no healing tower. The support tower the owner wants is [Max Volume](max-volume.md). With the ranges above, 45 to 55 m is a good reach for a boost, because that covers 2 to 4 neighbours.

## Can one car cover the gaps?

| Hard, coast | Roads | 75% roam |
|---|---:|---:|
| Normal play | 98% | 99% |
| Towers only, the car stands still | 3% | 6% |
| Car only, no towers | 0% | 1% |

90 rounds per number, normal enemy health.

- With 1.5 to 1.8 x enemy health, a driver who only knows about crowds within 50 m, and about anybody within 45 m of the tank, still won 86 to 90% while they roam.
- With 8 towers of 38 m range, a typical surfer walks about 170 m under fire on the coast, against 200 m with roads. **The unluckiest tenth only gets about half as much as with roads.** Those are the gaps for your car.
- People rarely reach the tank from many sides at once. On average fewer than one eighth of the circle around it has four or more people within 90 m. That answers the "headless chicken" worry, as long as warnings point to the right side.

## Maps

- **No rebuild.** All three maps are connected everywhere: the walkable ground is 100% reachable on the coast and Redwater, and on the dam 96% while the lake is full and 100% when it's empty.
- **The dam changes its ground.** When the lake falls (waves 4, 7, 11, 15), the walking grid has to change too.
- **Empty areas:** the picture shows that the northeast of the coast and the north of the dam stay quiet, because no landing place is there. That's good for chests.
- **Eight more tower squares per map**, about 50 m from the tank. Do the dam first. Places that fit the ground, in map metres:

| Map | Squares |
|---|---|
| Coast | (76, 128) (51, 150) (13, 150) (-22, 115) (-5, 79) (21, 50) (46, 56) (78, 73) |
| Redwater | (46, 31) (24, 44) (-14, 48) (-46, 31) (-46, -31) (-19, -46) (19, -46) (44, -24) |
| Dam | (41, 17) (19, 46) (-19, 46) (-48, 14) (-46, -19) (-14, -48) (14, -48) (46, -19) |

They're flat enough, at least 11 m from other squares and 7 m from roads. Somebody has to check trees and props there.

## Seeing where danger is

- **Edge arrows by side, not by road.** Split the circle around the tank into eight. The arrow points to the group that is closest to the tank on each side, at most three at once, as today. Leave out anybody near the car.
- **Warn about what you can't see:** somebody at the tank, a tower under attack away from the car.
- **Map from above:** counts per 40 m square instead of per piece of road.
- **When you place a tower:** show today's roads plus thin lines where people will walk, and "sees 31 of 100". The simulation already works that out (`traffic` in `roam.mjs`).
- **Before a wave:** say which landing places open. That stays true.
- **No special warning for car hunters.** Spotting them is part of the skill.

## How to build it

### The walking grid

One file per map with height, blocked or not, and walking distance to the tank. The format is at the top of `sim/fields.mjs`, and `node sim/check-ground.mjs Coast write` makes an example file with 2 m cells once the patch is in. The game's own first measurement agrees: 47% walkable and 417 m longest walk on the coast (simulation: 49% and 416 m).

At the start of a map, and on the dam when the water falls, the game works out 16 more distance maps, one for each gate. With 2 m cells that took 0.3 to 0.6 s in JavaScript and 3.4 to 4.5 MB. Do it on another thread. Use 2 m cells for the gates even if the file has 1 m.

Each surfer then steps to lower numbers: first of their gate, and within 14 m of it, of the tank. **Walking costs nearly nothing:** 0.3 microseconds per person and frame in the simulation, about 0.14 ms for 450 people. Drawing them stays the expensive part.

Three traps I ran into:
- **People get stuck** when the smoothed direction points at a step they can't climb. If somebody moved less than a quarter of their pace in 3 s, send them to the middle of the lowest neighbouring cell. Without this, one surfer blocked a whole wave.
- **Trees:** leave tree crowns out of the heights, or forests become walls.
- **Y is flipped** between the map data and Unreal (`ToGame` in `RoadMap.h`).

### What changes in the code

| Where | Change |
|---|---|
| `Crowd.h` `FSurfer` | Add `bFree`, `Gate`, `LeaveAt`, and `Left` (metres to the tank). Update `Left` once per step for everybody |
| `Crowd.cpp`, `Move`, "along the road" | Add a mood for walking freely. Whoever passes `LeaveAt` switches to it |
| `Crowd.cpp`, `Move`, "back to the road" | Free walkers don't go back to a road. They walk on from where they are |
| `Crowd.cpp`, `Move`, and `RoundGame.cpp`, `TowerBeside` | Ask for the nearest standing tower within the enemy's own distance instead. New column `TowerAggroM` in `enemies.csv`: 18, 22, 20, 22, and 0 for everyone else |
| `Crowd.cpp`, `Move`, "after the car", and `Swing` | Everybody with `CarDamage` starts a swing when the car is in `AttackRange` and walks on after it, without chasing |
| `Crowd.cpp` chasing the car | Go around houses and cliffs: if the straight line is blocked, follow a small distance map around the car (40 m, new every 0.5 s) |
| `RoundGame.cpp`, `DriveIntoSurfers` | At 12 m/s or faster, small surfers fall in one hit |
| `Crowd.cpp`, `Push` | Push free walkers back the way they came |
| `TowerActor.cpp`, `First` | Sort by `Left` |
| `TowerActor.cpp`, `BusiestRoad` and every place that uses `T->Road` or `Row[0]->Road` | The thickest crowd (table above) |
| `RoundGame.cpp`, `MoveWaters` | A strip on the ground instead of a road and two distances |
| `StormTowers.cpp`, wherever `Road` is used | Hurricane, tornado and clouds, as above |
| `Bosses.cpp` | Bosses can stay on roads. Only the surfers they drop roam |
| `RoundScreens.cpp`, the arrows at the edge and the crowds on both maps | Arrows and counts by side |
| `Arsenal.cpp`, `Lead` | Aim with the direction people walk in |

`PickTankSlot` already spreads attackers around the tank, so it can stay.

**Order:** 1. Grid file and `Left`, still on roads. 2. Free walking for basic surfers behind an F1 slider at 0%, **together with the new tower numbers**. 3. Tower breakers and distances. 4. The "whole road" upgrades. 5. Hits on the car from everybody, and slow car hunters. 6. Arrows and building view. [Items](road-items.md) are thrown from the car now and don't need the roads. If something that attracts surfers comes back, as an item or as a tower, it needs the same check as Big Phony before a surfer chases the car.

Don't turn on free walking with today's ranges, not even for a first look at the dam: in two smaller checks on Hard, players won only 2 and 5 of 24 rounds there, and most lost around wave 4 or 5.

### F1 menu, new page "Crowd"

Each line shows its value, works right away, can be reset and is saved. Add the page to the table in `docs/how-to-run.md`.

| Line | Default | Range |
|---|---|---|
| Who leaves the road | 75% | 0 to 100% |
| Calmer first waves | On | On, off |
| How far around they go | 180° | 30 to 180° |
| Longest detour | 1.7 x | 1 to 2.5 x |
| Group size | 8 | 1 to 20 |
| Weaving | 30° | 0 to 60° |
| Towers draw big ones from | 1 x (18 to 22 m) | 0 to 2 x |
| Big Phony's reach | 75 m | 20 to 150 m |
| Range of all towers | 1 x the new numbers | 0.7 to 1.5 x |
| Car hunter speed | 8.5 m/s | 4 to 16 |
| Number of car hunters | 1 x the new numbers | 0 to 5 x |
| Damage when people hit your car | 1 x | 0 to 4 x |
| Fast driving flattens small surfers from | 12 m/s | 5 to 25, off |
| Health of all enemies | 1 x | 0.5 to 2 x |
| Show the walking grid | Off | Off, distance, gates |
| Send 100 surfers from one place | Button | |

## The whole package together

Everything at once, on the game data of that afternoon (`59cd6a1`): 75% roam, new tower numbers, everybody hits the car, tower breakers do 5 damage to it, slow car hunters in triple numbers, fast driving flattens small surfers, and the three effect fixes. Enemy health is today's unless the row says otherwise.

| Hard, simulated wins | Coast | Redwater | Dam | All |
|---|---:|---:|---:|---:|
| Roads, as today | 85% | 67% | 50% | **67%** |
| Free walking only, tower numbers as today | 82% | 73% | **38%** | 64% |
| Whole package | 95% | 87% | 65% | **82%** |
| Whole package, enemies + 15% health | 98% | 78% | 55% | 77% |
| Whole package, enemies + 30% health | 93% | 78% | 60% | 77% |
| Whole package, enemies + 50% health | 87% | 83% | 60% | 77% |

| Medium, simulated wins, new garage | Coast | Redwater | Dam | All |
|---|---:|---:|---:|---:|
| Roads, as today | 94% | 77% | 58% | **76%** |
| Whole package | 92% | 94% | 85% | **90%** |
| Whole package, enemies + 15% health | 98% | 96% | 77% | 90% |
| Whole package, enemies + 30% health | 96% | 90% | 77% | 88% |

60 rounds per number on Hard and 48 on Medium, so a single map can be off by about 6 points and the last column by about 3. The three health rows are too close together to tell apart.

At today's health the buggy does 32 to 42% of the damage in the package, against 33 to 44% with roads. A round takes 2 to 4 minutes longer, because people walk farther.

## Still open, for the owner

Neither of these is decided. Both can wait for a playtest.

1. **How hard should it be?** The whole package is easier than today's roads on both Medium and Hard. *Suggestion:* play it first with today's enemy health and the F1 health line at hand. If it's too easy, try + 30% on Hard, which still leaves it a bit easier than today.
2. **Do the surf van, the board giant and the surfer king stay on roads for good?** *Suggestion:* yes, because it lets you prepare for them. The shark rider could roam underground later.

## What this doesn't tell you

- Nobody has played it yet. Whether it's fun or confusing needs a playtest, which is why the F1 lines come early.
- The simulation is flat. Speed on slopes, jams at narrow places and how crowds look aren't in it.
- Simulated players put towers in good places. A new player will leave bigger gaps.
- Player results are for a buggy at "today's" garage level unless a table says otherwise.

## Files

In [enemies-off-road/](enemies-off-road/):

| File | What it is |
|---|---|
| `new-tower-numbers.csv` | Old and suggested value for every changed line in `data/tower_stats.csv`. The game doesn't read this file |
| `sim-roam.patch` | The simulation with free walking. Turn it on with `git apply --3way docs/enemies-off-road/sim-roam.patch`, then use the round option `roam: {share: 0.75}`. Without the option surfers stay on the roads as before. It only touches `sim/`, and it also has the three effect fixes: Bounce, Giant mode and Air time |
| `where-they-walk.png` | The picture above |

The tables were made with a few extra rules that make the simulation behave more like the game, such as hits that take time and pushes that slide. Those aren't in the patch, so your own runs give somewhat different win rates.
