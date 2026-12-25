# The balancing of 24 December

What changed in the numbers, how it was checked and what's still open. The numbers came with pull request 182, together with the weaker brand new cars from pull request 204. Every single one with its old value and the reason is in [balance_before.csv](../data/balance_before.csv), and F1, Balance, switches between old and new while you play. The goals behind it are in [balance-goals.md](balance-goals.md).

## In plain words

**It was too easy, and too much happened too early.** After the first whole round the owner asked for a slow start where every shot counts, a chaotic end, way more waves and about ten times the surfers.

**Now a map has 30 waves,** and the next one rolls in while the last surfers of the old one are still there. About 31,500 surfers come on the coast instead of 2,478, never more than about 650 at once.

**The car starts with one shot every few seconds.** Chests bring a second weapon from wave 3, a third from wave 7 and then one more every four waves. New weapons are slow and hit hard. Finished ones shoot up to 14 times as often.

**There are three times as many towers.** By the end about 30 stand, some fully upgraded and the rest about halfway. They cost less and each one does much less. The first waves are nearly free, and saving for a better late game works.

**You can lose now.** On medium, a good setup played by the simulation wins about half of its rounds, average play rarely, and random choices almost never. Real players find better plans than the simulation, so they should win more.

**Brand new cars are weaker,** so you feel every upgrade ([car-upgrades.md](car-upgrades.md), pull request 204). The crowds here are fitted to those cars.

## How it plays now

The game's own code played these rounds without pictures ([harness.md](harness.md)). A new car, no garage upgrades, all eight maps. "Good" is the layout the owner described: slowers and lasting damage near the start, area damage and towers for big targets behind them. "Average" builds as many towers in decent places without such a plan.

| | Player | Won |
|---|---|---:|
| **Easy** | Average | 23 of 24 |
| **Medium** | Good setup | 97 of 192 |
| Medium | Average | 1 of 24 |
| **Hard** | Good setup | 4 of 24 |

Read these as roughly, because 192 rounds can still be off by 7 of 100 either way, and 24 by 20. These are the numbers since the crowds come from all sides, see [below](#crowds-from-all-sides-and-a-main-road). Easy, hard and the average player were played on the coast, Redwater and the dam only.

**The eight maps are close for a good setup:** 8 to 18 of 24 won on each, with the coast and the ski valley the hardest and the corn field the easiest. Losses are spread over waves 15 to 30, and a good setup wins in about 25 minutes.

**From quiet to chaos.** A very good player on the coast, medium, minute by minute. "Before" is the version the owner played:

| Minutes | Wave now | Shots a second, before | now | Beaten a minute, before | now | Most at once, now |
|---|---:|---:|---:|---:|---:|---:|
| Start | 1 to 3 | 1.6 to 1.9 | 0.3 | 69 to 86 | 64 | 61 |
| 5 | 10 | | 3.4 | | 350 | 187 |
| 10 | 17 | | 9 | | 580 | 319 |
| 15 | 23 | | 16 | | 1,210 | 633 |
| 20 | 26 | | 33 | | 1,490 | 639 |
| The end | 30 | about 13 | 30 to 40 | 270 to 460 | 900 to 1,400 | 659 |

Shots are counted from the weapons the car carried, without those that burn or saw all the time.

## What changed

| | Before | Now | Why |
|---|---|---|---|
| **Waves** | 15 | 30. Bosses in 16 and 30, the storm tide in 21, the drop in 17 | The owner wants way more waves |
| **The next wave comes** when so much of the last one is left | 10%, after 6 s | 30%, after 3 s | Waves roll in instead of stopping and starting |
| **Surfers in a round:** coast, Redwater, dam | 2,478, 2,555, 2,557 | 31,533, 24,440, 37,517 | About ten times as many |
| **Most at once** | 450 | About 650. The ship waits at 600 | The owner's PC runs best below 700 |
| **Wave 1 and wave 30** on the coast | 54 and 397 in wave 15 | 41 and 3,976 | A calm start, and a flood at the end |
| **Kitchen surfers** | 900 health, 4 damage to the tank | 1,620 and 5 | Their health never grows with the waves, so finished towers beat them too easily. This is the one surfer who got tougher |
| **Speed** of everybody except bosses and car hunters | | 1.5 times. Car hunters 1.1 times | Crowds hardly ever reached the tank |
| **Roads** all open | From wave 11 of 15 | From wave 19 of 30, three from wave 13 | Several sides at once |
| **Weapons at level 1** | 1 to 3 shots at a time | One, 2.5 times as rarely, and each one hits harder | Every shot counts and can be seen |
| **Weapons at level 5** | | 15% more shots than their old plan, reach up to 1.3 times as far | The end should feel huge |
| **Room for weapons** | Six from the start | The second from wave 3, the third from 7, then one more every 4 waves | The first ones matter |
| **Coconut mortar and storm grid** | 120 and 100 m | 90 and 70 m, and much less damage | They shot across the map and did seven times the damage of others |
| **Weapons against each other** | Merged ones 5 times as strong as finished ones, the best 100 times the weakest | Strong ones down to a tenth, weak ones up to six times | Different choices should win about equally |
| **Chain Reaction** | 60 to 100% of a surfer's health | 35 to 55% | In such crowds it did a fifth of all damage |
| **Damage of towers** | | New ones do 5 to 10% of before, the upgrades add 1 to 5% | Three times as many stand, and one alone shouldn't hold a side |
| **Clamantha** | Holds 120, 300 and 500 XP, pays 10 and 30% | 150, 400 and 700, pays 20 and 40% | Buying her early cost more wins than it brought |
| **Bosses** | | 40% of the health | Crowds should decide a round, not only the last boss |
| **Slowing, pushing, stunning** | Up to 70% slower, 2.5 s rest | Up to 55% slower, 5 s rest | 30 towers froze everybody forever |
| **Easy:** health, bosses, damage, number | 0.75, 0.7, 0.7, 0.9 | 0.16, 0.25, 0.2, 0.5 | Everybody starts here with a weak new car, so also somebody who plays badly gets far |
| **Hard:** health, bosses, damage, number | 1.4, 1.4, 1.15, 1.1 | 1.4, 1.5, 1.6, 1.2 | Hard was far too easy |

## How strong the towers are

Damage for its price, 1 is average, from 198 exact rounds shortly before the last changes. Slowers and helpers aren't there for damage, so a low number alone says nothing about them.

| | First third | Second | Last |
|---|---:|---:|---:|
| Whirlpool (since then 20% less) | 1.5 | 1.5 | 1.5 |
| Lifeguard post | 1.3 | 1.4 | 1.6 |
| Auntie Ouch | 1.4 | 1.4 | |
| Freezer | 1.3 | 1.3 | 1.1 |
| Lighthouse | 1.1 | 1.3 | 1.3 |
| Tank Topps | 0.9 | 1.1 | 2.0 |
| Big Phony | 0.9 | 1.2 | 1.5 |
| Lightning tower | 1.2 | 1.0 | 0.7 |
| Ramp tower | 1.0 | 1.0 | 0.9 |
| Water cannon (since then 40% more) | 0.6 | 0.8 | 0.7 |
| Giant fan (since then 80% more from tier 3) | 0.8 | 0.6 | 0.3 |
| Norbert (since then twice as much) | 0.3 | 0.6 | 0.6 |
| Sublet (since then almost three times as much) | 0.3 | 0.4 | 0.3 |

So the lightning tower and the fan are early towers, Tank Topps and Big Phony late ones.

## What two teams found first

Two teams looked at the old numbers without seeing each other's results. **Both found the same:** too easy, harmless late waves, a far too strong storm lightning tower, whale, Cactus hug and Rescue. The owner's wishes from the evening then went further than both.

| Point | One team | The other | Taken |
|---|---|---|---|
| **How to make it harder** | More surfers, more armor | More health | More surfers, no extra health |
| **Whale drop** | Too strong | 26 to 115 damage | Smaller, full damage only under her belly (pull request 184) |
| **Meteor landing, UFO, seagulls** | Not looked at | Meteor landing by far the strongest | A bit weaker |
| **Shark pack** | Not looked at | Falls behind after wave 7 | Stronger |
| **Cactus hug** | Fine | 8, 16 and 25% of an enemy's health | 12, 22 and 35% instead of 30, 60 and 100% |
| **Storm lightning tower** | 18 points above the average | Half of all tower damage | Much weaker, its other path stronger |
| **Ramp tower** | 19 points below | Balanced | Stronger |
| **Lifeguard post, Rescue** | 24 points above | Second strongest path | Two rings instead of three, and smaller |
| **Max Volume, Clamantha, Auntie Ouch, Sublet, Norbert** | Not looked at | A few last upgrades far too strong | Lower caps |
| **Melon dad** | Four of them could empty the tank | Throws farther than any tower reaches | 52 m instead of 80, 9 damage instead of 14 |
| **One hit on a tower** | | A boss knocks out a full one | At most 60% of its health |

## XP, prices and unlocks

Two teams again. The thread for XP and prices decided, and its numbers for 30 towers are the ones in the game.

**For 30 towers and 30 waves:** building costs 45 to 55 XP, the six upgrades 30, 50, 90, 200, 350 and 600. A finished tower comes to 1,400 instead of 2,510. A whole map pays about as much as it did with 15 waves, so each surfer pays far less.

The points below were settled before that. Where one says first version, the numbers above replaced it. Side A is that thread, side B the second team, and the rounds are from the older simulation.

| Point | Side A | Side B | Taken | Why |
|---|---|---|---|---|
| **XP per wave, first version** | 81 in wave 1, up to about 1,020 in wave 15, 5,900 in all | 57 in wave 1, up to 874 in wave 15, 5,460 in all | Side A, already in | Both found the same curve on their own. Side A pays more in wave 1, so there's always something to buy |
| **Free upgrades, first version** | Unchanged | They're half of all tower value. Bars from 75 to 2,200 | Bars of 35, 60, 110, 200, 330 and 500 | Side B is right about the half. Its own bars made free upgrades nearly worthless, and never paying for upgrades won 17 of 100 rounds. In between, they're about 40% instead of 50%, and an average round is as hard as before: 65 of 100 won instead of 63 (108 rounds each) |
| **Upgrade prices, first version** | 50, 90, 180, then 400, 650 and 1,000 | 75, 140, 280, 520, 850 and 1,350 | Side A, already in | Dearer last upgrades only made players save longer |
| **Starting XP** | 140, two towers | 90, one tower | 140 | With 90 the average player won 75 instead of 82 of 100, which can be luck, and wave 1 has less to decide |
| **Building, first version** | 60 to 70 for every tower | 75 to 120 by role | 60 to 70 | A smaller spread of 60 to 95 won 72 instead of 82 of 100. Worth another look once all 15 towers are in the simulation |
| **Kills or stars** | 35% for beating surfers, 65% in stars | 56% and 44%, and a wider pickup | 35 and 65 | Both saw that about 60% of the star XP is lost. Dustin, the vacuum cleaner from pull request 193, brings part of it back, and the stars keep driving worth it |
| **Dustin** | Surfers pay a third less in return | Didn't know him | Nothing in return | He brings about 370 XP a visit and gets picked up about twice a round. That's 63 to 67 wins of 100, so no real difference |
| **Bosses** | 200 to 300 XP | 240 to 500 XP | 2.3 times as much in the table, already in | About 180 XP for the halfway boss on the coast, so beating him feels like something |
| **Hard** | Pays 10% more, because 10% more surfers come | Less XP per surfer | Nothing | Hard is at 30 to 45 of 100 now, so it doesn't need less XP |
| **Repairs** | 16 XP, fine as it is | 15% of what's in the tower, at least 40 | Open | Without breaks repairs matter more. Decide after real rounds |
| **Selling in a normal round** | No | 65% back | No | Nobody asked for it, and decisions.md has selling only in endless |
| **Leaving after wave 1** | 0 points for playing, 12 a wave | 25 and 16 | 0 and 16 | With 25, leaving early on hard would still pay best per minute. With 0 and 16, a full win does, and a long lost round pays more |
| **Garage prices** | 14,820 for a full car | 10,440 | 10,440 | A good car (26 levels) after about 4 hours instead of 8 and a half. Side B's 28 evenings come from an older version of the game |
| **Car prices** | 2,000 to 7,000 | 1,200 to 4,000 | 1,200 to 4,000 | The first new car after about 2 hours instead of 4 |
| **New cars** | Arrive half upgraded | Arrive with 65% of the best car's levels | Half, as progression.md already plans | Needs code. Not in the tables |
| **Stars for towers** | 1 to 11 | 1 to 9 | 1 to 9 | All towers after about 7 hours instead of 10. Somebody who only plays easy gets them after 9 instead of not at all on three maps |
| **Endless: selling** | Everything you paid comes back | 85% | Everything | That's decided. Free upgrades don't come back any more (pull request 179) |
| **Endless: XP** | Fine for the first ten waves | Grows without end, so each wave should pay 10% less | Later | Both are right: long rounds get too rich. Dividing by the growth in surfers (1.05 per wave) would keep it level, but it needs code |
| **Endless: new things to buy** | None | Extra ranks for finished towers, chests and tank repairs for XP | Later | A good idea, but new features come after the balance |

## The robot in the real game drove a better car

For a while the real Unreal looked much easier than the harness: its robot won 5 of 7 rounds on medium, and average play here only 8 of 42. **The reason was the car.** The game starts every robot round with a car that has about 60% of the garage upgrades (130 health), and the rounds here use a brand new one (91). With the same new car the robot won 1 of 6 there, and it's just as slow in both.

- **Say which car it was** next to every number. `-CarStage=0` is new, 1 the middle one, 2 a full garage. In the harness it's `--garage`.
- **The garage matters a lot.** On medium a good setup wins 60 of 100 with a new car and about 71 with the middle one.

## Since then (24 December)

| | Before | Now | Why |
|---|---|---|---|
| **The second road** in waves 7 to 10 | Half of everyone at once | 15%, 30%, 50% and 70% of its share, the rest takes the first road | Most early losses came along it, before any towers stood there. Doing the same for the third and fourth road made the end far too hard (2 of 12) |
| **Whirlpool** | One pool, two from Double flush | Two, three from Three of a kind (the old Double flush) or Plughole, four from tier 5. Surfers wade through while they can't be held again, and pools last 4 s | With it at the front a good setup won 8 of 21, with the freezer 17 of 21. Now it's 22 of 42 on all maps, but on the corn field and the ski valley it's still far behind, see below |
| **Freezer** | Slows 35%, its road 35% and 60% | 30%, 25% and 45% | So both are about equal |
| **Chests on the map** stay | 45 s | 75 s | A new car hardly reached them. Average play gets about a third more. Bringing them closer to the tank added nothing |
| **Corn field** | The coast's waves | Its own: 30% fewer of the crowd, fewer noodles in waves 9 to 14, fewer rubber surfers late | Its tower squares are 26 m from the road, on the coast it's 17. A good setup with a new car won 1 of 8, now 23 of 40. Eight more squares far out or seven near the tank changed nothing (23 and 24 of 40) |
| **Moon** | The dam's waves | Its own mode with the dam's full crowd from wave 8 on, and ten tower squares closer to the roads | 29 of 40 won instead of 7 of 40, mostly thanks to the whirlpool |
| **Ski valley, airport** | The coast's waves | Their own, about a quarter fewer of the crowd | 17 of 40 and 6 of 12 won, before that 1 of 8 and 4 of 6. Squares at 37 and 30 m. With ten closer squares the ski valley is easier for good players (24 of 40), but the game's own robot got less far, so the old ones stay |
| **Ship** | The coast's crowd | Up to 42% fewer from wave 12, a quarter less health from 13, and every gangway opens slowly | 3 of 12 won instead of 1 of 8. Its chests lie at the bow, at the stern and in the nets, and the robot hardly ever gets there (6 chests a round, 16 on the coast). People probably will, so it's likely easier than that |

**If somebody changes these maps:** six to ten squares closer to the roads would help more than any number here.

**The last bosses stay as they are for now.** The Surfer King empties a full tank with 8 hits in 28 seconds once he gets there. How often he decides a round depends on the player. With good towers it's rare: on the moon with the closer squares, 1 of 33 rounds that got to him. For the robot with mixed towers and the middle car it was 3 of 8 (1 of 5 in the simulation, 2 of 3 in the real game, both of those with the same seed). Half his damage saved neither of the 2 rounds lost to him with good towers, but it did save the simulated one with mixed towers. So it's the first thing to try if losing a nearly perfect round to him feels unfair.

### The afternoon of 24 December

| | Before | Now | Why |
|---|---|---|---|
| **Ice Age** | Every finished freezer freezes the whole map for 4 of every 20 seconds, so five of them never let anybody move | They take turns, at least 12 s apart (`IceAgeRestSeconds`) | With the freezer at the front a good setup won 66 of 88, with the whirlpool 34 of 72. Over the last 400 rounds it's 121 of 207 and 99 of 193 |
| **Whirlpool** | Slows big ones 50%, its Spin Cycle path does little | 65%, about twice the pool damage in tiers 1 and 2 | The same |
| **Big surfers' health** from wave 11 on | The same step for most maps | One for each map: up to 2.2 times on the dam, 1.85 on the coast and Redwater, 1.45 on the moon, 0.78 on the ship, the rest nearly unchanged | So every map is about equally hard |
| **All surfers' health** | Easy 0.16, medium 1, hard 1.4 | 0.24, 1.05 and 1.5 | Average players won every round on easy |
| **Evolved weapons** | Six did only 0.4 to 0.6 times the damage of level 5: beach ball, disco ball, sharks, harpoon, saws and boomerang | 22 of 23 do about 1.05 to 1.35 times. The saws are about even against weak surfers and stronger against tough ones | An evolved weapon should never be weaker. How to measure it is in [weapon-evolutions.md](weapon-evolutions.md) |
| **Merged towers** | Six added less than two more finished towers for the same XP | All add clearly more | See [balance.md](balance.md#merged-towers) |

**One won round says little.** The robot in the packed game won two of two on medium, without a scratch on the tank. In the harness the same robot wins 7 of 16 on the same two maps, and those look the same: up to 660 surfers at once, the tank sometimes never hit. Rounds are mostly won clearly or lost, so judge a number by at least ten of them. A car with 130 health instead of 91 made no difference for this robot (7 of 16 both times).

**Before you test other tower squares:** the game takes a square's place from its `TowerSquare` marker in the level, not from `map_sites.csv`. With only the table changed, towers stand in the old places and the round looks worse than it is.

## The five new bosses (24 December)

**They need no other numbers.** With the numbers of the afternoon the same 60 rounds were won 32 times with the old bosses and 32 times with the new ones from [new-bosses/game-code.md](new-bosses/game-code.md): medium, good setup, new car, the same seeds. Every round on the five new maps since then has the new bosses, also while `maps.csv` still names the old ones.

**The ship was never as hard as it looked.** The harness's ship was a day behind its map: the tank, the garage and the guide logs hung 12.6 m above the deck, so the robot never repaired. Every ship number from before the evening of 24 December is wrong for that reason, also the 3 of 12 above, the lost rounds that piled up in waves 24 and 25, and Lord Thermidor's fights of 16 minutes. With the tank on the deck the ship has won 13 to 15 of 24 on every version since, and his wave mostly takes 2 to 7 minutes. Its weaker big surfers and its fewer crowd carriers came out of the wrong numbers. They stay, because the ship is where it belongs with them. How to spot such a map is in [harness.md](harness.md).

**Where the five maps stand** on the numbers of the next section, as merged: medium, good setup, new car, 24 rounds a map.

| | Ship | Corn field | Airport | Ski valley | Moon |
|---|---:|---:|---:|---:|---:|
| Won of 24 | 15 | 14 | 15 | 12 | 11 |
| Tank lost in waves 1 to 10, of 1,000 | 43 | 11 | 27 | 3 | 1 |
| Lost rounds end in waves | 23 to 28 | 20 to 30 | 16 to 28 | 15 to 30 | 13 to 30 |
| Won of 72 over the last three versions | 41 | 43 | 39 | 31 | 38 |

- **The five are close together, and all a little easy.** Together they won 192 of 360 over the last three versions, the coast, Redwater and the dam 62 of 144. That's about 53 against 43 of 100. The next step would be about 15% more surfers from wave 11 on for the ship, the corn field, the airport and the moon. It isn't done, because it also makes the last waves on easy harder, where average players lose now.
- **What more surfers do:** 30% more on the corn field took it from 16 to 11 of 24, 25% more on the airport from 16 to 13, and 15% more on the moon from 15 to 13. So 10% more cost about 6 wins in 100.
- **One map moves by a third from one version to the next** with nothing of its own changed. The corn field won 11, 18 and 14 of 24 with the same rows, the ski valley 11, 8 and 12. So don't chase a single run of 24.
- **The ski valley depends on when surfers leave the roads.** While three of four left from the first wave on, it won 2 of 12, because whoever leaves the road sleds downhill at 1.5 times the pace and gets to the tank from every side before towers stand there. Slower sleds fixed it (10 of 24 at 5 m/s, 12 at 4.5), and so did sleds only on the six slopes (12) or a quarter fewer surfers (11). With the calm first waves it wins half without any of that, so it keeps its numbers. If people find it too hard, set "How fast surfers sled" in F1 to 5 first. That keeps the crowd and the sledding from every side.
- **A boss sometimes ends a round alone.** As the halfway boss on the moon the Surfer King took more than half a tank in 1 of 24 rounds on each of the last three versions, twice a full one, and the Board Giant did the same on the airport in 1 of 24. At the end Cuckoo Klaus took more than half a tank in 2 of 24, and two versions before Big Brenda took a full one in 2 of 24. Nothing is changed for it. Half the Surfer King's damage as a halfway boss is the first thing to try if that feels unfair.

**Hard and easy on the same numbers,** 8 rounds on each map, new car:

| | Goal | Ship | Corn field | Airport | Ski valley | Moon | All |
|---|---|---:|---:|---:|---:|---:|---:|
| **Hard,** good setup | 15 to 30 of 100 | 1 | 4 | 1 | 2 | 2 | **10 of 40** |
| **Easy,** average player | over 90 of 100 | 6 | 7 | 7 | 8 | 7 | **35 of 40** |

- **Hard fits its goal.** Most of its lost rounds end in waves 21 to 25.
- **Easy is close to its goal.** All five lost rounds ended in wave 29 or 30, and all five had towers that hardly do damage: lifeguard post, urchin nursery, giant fan and signpost, or lightning tower, shirt cannon, freezer and bank, or giant fan, freezer, decoy and ramp tower. In the two on the ship the car was wrecked in the last wave by ramming kitchen surfers, once with a full tank.
- **In the real Unreal** the game's own robot won 2 of 10 rounds on medium, two on each map, with a new car and the new bosses. That was on the numbers of the afternoon, and it builds fewer towers than the good setup.

## Crowds from all sides and a main road

**What the owner and the lead thread asked for:** bigger crowds to drive into late in a round, without making the game harder to win. This came after the numbers above and builds on the decision of 23 December that most surfers leave the roads ([enemies-off-road.md](enemies-off-road.md)).

| | Before | Now | Why |
|---|---|---|---|
| **Main road** | Every group takes the next open road in turn | From wave 11 on, 65% of a wave's groups take one road. It's another one every wave, and the lit trails before the wave show it (`MainRoadShare`, `MainRoadFromWave`) | One thick stream to drive into. The other roads still get the rest, so every side needs towers |
| **Leaving the roads** | Nobody | Nobody in waves 1 to 7, then more with every wave, and from wave 15 on three of four of everyone outside the main road (`LeaveRoadShare`, `LeaveRoadFromWave`, `LeaveRoadOverWaves`). Bosses, flyers and car hunters never do | The decision of 23 December. The slow start is new, see below |
| **Big surfers' health** from wave 11 on | Coast 1.85 times, Redwater 1.85, dam 2.2 | 1.65, 1.6 and 1.6 | Surfers from all sides are harder to stop, so they got a little weaker until a good setup wins as often as before |
| **Easy** | All surfers' health 0.24, bosses' 0.35, damage 0.3, crowd 0.6 | 0.12, 0.2, 0.15 and 0.5 | Average players only won 25 of 40 on the five new maps, and 18 of 24 on the old three with health 0.16. They lost with sets of towers that hardly do damage, like lifeguard post, urchin nursery, giant fan and signpost. Now it's 23 of 24 |
| **Ship,** crowd carriers in waves 23 and 24 | 15 and 17 | 8 and 9 | 6 of 8 lost rounds ended right there |

**Before and after, in numbers.** Medium, good setup, new car, coast, Redwater and the dam, 72 rounds each. "Before" has no main road and everybody on the roads. Every round now reports these for each wave (`around`, explained in [harness.md](harness.md)).

| Waves 21 to 30 | Before | Now |
|---|---:|---:|
| Biggest crowd in a 60 m square, on average | about 120 | about 160 |
| Most surfers within 40 m of the car in a wave, the best tenth of the waves | 78 | 128 |
| Waves with 100 or more of them within 40 m | 6 of 100 | 14 of 100 |
| Most ever within 40 m | 292 | 600 |
| Within 40 m on average over the whole wave | 5 | 4 |
| Rounds won | 27 of 72 | 32 of 72 |
| Tank lost in waves 1 to 10 | 1% | 1% |

"Now" also has the four evolved weapons of pull request 251, which "before" didn't. Without them it was 30 of 72 won and 10 of 100 waves with 100 or more.

- **The crowds got clearly bigger, but the robot rarely drives into them.** On average the biggest crowd is about 230 m from the car, before and after. The robot looks after the side of the tank that leaks most, and that is seldom where the main road comes in. So the average around the car didn't move, and only the best moments got bigger. A person who looks for the crowd finds one that's a third bigger, and twice as often a really big one.
- **Sending the robot into the biggest crowd loses the round:** 2 of 32 won, because nobody looks after the tank's weak side then. It's still there for films, as `-ToCrowd=1` in the real game and `to_crowd` in the harness.
- **More car hunters don't help.** With every fourth late surfer replaced by one, neither the crowd around the car nor the wins changed, so `HunterShare` is 0. F1, Crowd, has a line to try it.

**Why the first waves stay on the roads.** With three of four leaving from wave 5 on, the tank had already lost a quarter by wave 10 on the coast and a sixth on the dam, where it lost nothing before. The few early towers stand at the roads, and surfers who walk past them from the side reach the tank untouched. That one thing made the coast, the dam, the ship and the ski valley far too hard (2 to 5 of 12), and neither weaker surfers nor fewer of them fixed the dam. With the slow start the first ten waves cost a good setup nothing again. It first began in wave 6, but then average players still lost about a tenth of the tank in waves 6 to 10, so it begins in wave 8. It also fits what the owner asked for: the first waves are nearly free with a few basic towers, and it gets wild later.

**The win rates on these numbers,** new car. The coast, Redwater and the dam were played on top of pull request 251. The five new maps were played by the thread that looks after them, with the new bosses, on the merged numbers that also have the three weapons of pull request 254:

| | Goal | Coast | Redwater | Dam | Ship | Corn field | Airport | Ski valley | Moon | All |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Medium,** good setup, of 24 | about half, rather less | 8 | 14 | 10 | 15 | 14 | 15 | 12 | 11 | **99 of 192** |
| **Hard,** good setup, of 8 | 15 to 30 of 100 | 2 | 1 | 1 | 1 | 4 | 1 | 2 | 2 | **14 of 64** |
| **Easy,** average player, of 8 | over 90 of 100 | 8 | 7 | 8 | 6 | 7 | 7 | 8 | 7 | **58 of 64** |
| **Medium,** average player, of 8 | clearly under half | 0 | 0 | 1 | | | | | | **1 of 24** |

- **24 rounds on a map can be off by 20 of 100 either way.** Over two runs of 24 the coast has 18 of 48, Redwater 24 of 48 and the dam 20 of 48.
- **The corn field and the airport got more surfers** from wave 11 on, 30% and 25%, because both were too easy once the first waves stayed on the roads (16 of 24 each). Every wave still pays the same XP. On the merged numbers neither they nor the moon need more, see [the five new bosses](#the-five-new-bosses-24-december).
- **Easy and hard on the five new maps** are played on the merged numbers. Easy lost 5 of 40 there, all in the last two waves.
- **Average players on medium** win as rarely as before (4 of 40 then).

### The crowd comes to the car (24 December, evening)

**What was still wrong:** the PC filmed a late wave with the bigger crowds. The peaks were right, but for half of the wave almost nobody was near the car, because the big crowd formed 200 m away. More surfers would cost too many pictures a second, so the same number had to end up nearer to the car.

**What was tried,** and is now switched off:

| | Usual | Tried | Number |
|---|---|---|---|
| **Main road of a wave** | Another open road every wave, by chance | 8 of 10 times the open road nearest to where the car has been in the last half minute, never the same road twice in a row | `MainRoadNearCar` 0.8, now 0 |
| **Turning to the car** | Only surfers the car hit | From wave 11 on, half of the basic surfers turn to the car when it comes within 60 m and nothing is in the way. They run at it 1.4 times as fast for 8 seconds, then walk on to the tank and leave it alone for 12 seconds | `CarDrawShare` 0.5, now 0 |
| **Leaving the roads** | Every side of the tank about as likely | The car's side four times as likely as the far side | `GateNearCar` 3, now 0 |

**It brought nothing.** The game's own robot with `-ToCrowd=1`, coast, medium, new car, the same 48 rounds each, waves 21 to 30 with about 560 surfers on the map. "Near the car" is within 40 m.

| | Without | With all three |
|---|---:|---:|
| **`next` before the big merge of 24 December:** near the car on average | 16 | 17 |
| Share of the time with fewer than ten near the car | 71% | 66% |
| Most at once in a wave, the middle wave | 138 | 105 |
| **`next` after it (2a810e23):** near the car on average | 14 | 15 |
| Share of the time with fewer than ten near the car | 69% | 69% |
| Most at once in a wave, the middle wave | 120 | 116 |
| Biggest crowd on the map, on average | 237, 181 m from the car | 250, 169 m from the car |

- **The real game says the same.** Unreal in the cloud, `next` at 2a810e23, the same switches. With a new car, 16 rounds each: 15 near the car in waves 11 to 20 with and without. With a full car, 12 rounds each, waves 21 to 30: 31 near the car with the three and 37 without, and fewer than ten near the car 48% and 52% of the time.
- **Turning alone** gives 18 near the car and 168 at once in the middle wave, but the same 70% of the time with fewer than ten. It makes the peaks higher, not the gaps shorter.
- **The first count was wrong.** With 16 rounds each it said 7 near the car without and 23 with the changes. That was chance: the robot plays two or three late waves a round, so 16 rounds are about 40 waves. **Count the crowd near the car over 48 rounds or more.**
- **Why it doesn't help,** as far as the numbers say: surfers walk 4 m/s and the car drives 17. Of about 30,000 surfers in a round only about 1,000 ever come within 120 m of the car. And everybody starts at the four starting points 200 to 300 m out, so for the first part of every wave nobody can be near the car wherever the main road is.
- **The three numbers stay in the game, at 0.** The F1 page Crowd has a line for each, so they can be tried while playing.

**The camera** is the part that stays on: every camera lifts and pulls back in a thick crowd, see [driving-cameras.md](driving-cameras.md#in-a-thick-crowd). In the thickest moment it sat inside the crowd and one surfer's pole filled the picture. Nobody has seen it on a screen yet.

## One wave empties a full tank (25 December)

**What was wrong:** the bug hunt's robot lost 5 of 8 medium rounds between waves 13 and 17, each time with the tank going from full to empty inside one wave. Counted over 72 medium rounds of the good setup on the coast, Redwater and the dam, it's true: of 37 lost tanks, one wave took 70% or more of a full tank in 15 and half or more in 27. Kitchen armor did most of it in 18 of the 37, noodles in 7, carriers in 4, rubber surfers in 3 and a boss in 4.

**Why:** whoever reaches the tank stays there and hits it until somebody beats him. So the tank doesn't lose a little for every surfer who gets through. It loses nothing for a long time, and then everything as soon as more arrive than the towers near it can beat. Half a full tank went in 16 seconds in the middle round, and in under 15 seconds in 16 of the 37. Nobody can drive back in that time.

**The rule:** `TankLastsAtLeast` in `rules.csv`. However many surfers stand at the tank, together they need at least that many seconds for a full one. Bosses aren't held back, because a boss at the tank is meant to end the round. It's the tank's twin of `TowerHitMost` and `CarHitLimit`. Kitchen armor, carriers and the size of the tank are as they were.

**Measured,** 72 rounds each, same setup and maps, harness on `next` at 407a3355:

| | Without | 60 seconds | 100 seconds |
|---|---|---|---|
| Won | 28 | 29 | 31 |
| Lost the tank | 37 | 35 | 32 |
| Lost the car | 7 | 8 | 9 |
| Lost tanks where one wave took 70% or more | 15 | 5 | 4 |
| Lost tanks where one wave took half or more | 27 | 16 | 9 |
| Half a full tank went in, middle round | 16 s | 37 s | 63 s |
| Half a tank in under 15 seconds | 16 | 5 | 5 |
| Half a tank in under 30 seconds | 28 | 13 | 5 |

- **Medium stays as hard.** The robot wins as often with the rule as without, because it doesn't come back for the tank any sooner. The rule changes how a round is lost, not whether.
- **60 seconds is enough.** Half a tank then takes 37 seconds in the middle round and about 25 at least while no boss is at it (melons count on top of the crowd), which is time to see it and drive back. 100 seconds brings little more. The five rounds that still lose half a tank in under 15 seconds lose it to the boss of the last wave, with either number.
- **The real game:** it compiles in Unreal 5.9, and three whole rounds on the coast with 60 seconds ran without a crash. In the one that lost its tank, half of it took 56 seconds.
- **With the board riders** that are being tried for the crowd near the car, 12 rounds each won 5 without the rule, 6 with 60 seconds and 6 with 100.

**It's on at 60 seconds.** The owner said yes on 25 December. The merge that brought the rule had it at 0 first. The F1 page Balance changes it while playing, and 0 is no limit. Every round of the round test now says the shortest time in which half a tank went (`tank_half_seconds`), so this can be counted again after any change.

## Riders between the big crowds (25 December)

The four landings are a long way from the buggy. Most of the wave takes one road and everyone walks towards the tank. By the time a walker can turn towards the car, the car can already be passing it. From wave 14 small groups of plain and noodle surfers from those same landings take their boards and aim ahead of the car. Armor still heads straight for the tank. The groups spread over more of each boss fight. See [the numbers](../data/README.md#how-the-numbers-combine) and the Crowd page in F1.

**Medium, good setup, usual driving.** The C++ harness ran the same 16 seeds and setups per map each way, 48 rounds per version. Both used the game's 60-second tank rule. The comparison turns off rides and the longer boss arrivals together by setting the number per second to zero. Waves 1–10 averaged 7.9 nearby on both sides.

Numbers below count fighting time in waves 16–30, including the last boss and cleanup. Nearby means within 40 m. Quiet is the share of seconds with fewer than ten nearby. The two gaps are the median and the largest of each round's longest quiet stretch, joining consecutive combat samples across waves. Measurements are about half a second apart.

| Map | Rounds reaching 16 | Nearby | Quiet | Median gap | Worst gap | Peak |
|---|---:|---:|---:|---:|---:|---:|
| Coast | 14 → 14 | 7.1 → 25.7 | 84.8% → 21.7% | 171 → 7 s | 353 → 185 s | 388 → 350 |
| Redwater | 16 → 15 | 2.3 → 24.7 | 93.1% → 18.5% | 259 → 12 s | 628 → 308 s | 235 → 301 |
| Unsinkable 7 | 15 → 15 | 8.2 → 28.4 | 79.2% → 17.6% | 116 → 12 s | 731 → 760 s | 281 → 566 |
| All three | 45 → 44 | 5.8 → 26.7 | 85.8% → 18.9% | 188 → 11 s | 731 → 760 s | 388 → 566 |

During waves 16–29 the quiet share fell from 84.2% to 6.9%. The longest single stretch within one of those waves fell from 147 to 26 seconds. Counting the finale, 43 of 45 rounds before and 10 of 44 with riders still had a gap of at least 30 seconds. In the worst one on the ship, the queue had run out and fewer than ten surfers were alive **on the whole map** for 757 of those 760 seconds.

While driving at least 5 m/s, quiet time fell from 84.6% to 12.6%. Within 45 m of the tank there were 4.7 → 20.3 nearby (45 → 44 rounds). More than 160 m from it there were 8.1 → 31.4 (41 → 34 rounds).

| Map | Rounds each | Wins | Tank lost | Car lost | XP per round | Points per round | Pairs both reaching 20 | Finished towers at 20 in those pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Coast | 16 | 5 → 3 | 8 → 10 | 3 → 3 | 13,809 → 10,928 | 432 → 352 | 10 | 4.80 → 4.20 |
| Redwater | 16 | 7 → 5 | 8 → 8 | 1 → 3 | 15,896 → 14,307 | 512 → 435 | 14 | 3.71 → 4.14 |
| Unsinkable 7 | 16 | 6 → 7 | 7 → 6 | 3 → 3 | 13,275 → 15,264 | 468 → 486 | 14 | 2.57 → 3.21 |
| All three | 48 | 18 → 15 | 23 → 24 | 7 → 9 | 14,327 → 13,499 | 471 → 424 | 38 | 3.58 → 3.82 |

Points exclude first-win bonuses. A finished tower is at tier 6 or merged. In all, 43 → 38 rounds reached wave 20. Eight wins became losses and five losses became wins. These rounds leave room for a change in difficulty. They don't establish a 50% win rate.

**Other difficulties.** Three pairs per map on each difficulty, nine each way in all. These are small checks. The late numbers again count waves 16–30 only.

| Setup | Map | Wins | XP per round | Points per round | Reached 16 | Nearby | Quiet | Worst gap |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Easy, average | Coast | 3 → 3 | 10,740 → 11,972 | 460 → 460 | 3 → 3 | 4.4 → 29.6 | 86.6% → 13.2% | 311 → 75 s |
| | Redwater | 3 → 3 | 11,649 → 12,092 | 460 → 460 | 3 → 3 | 0.9 → 23.0 | 97.1% → 22.0% | 244 → 66 s |
| | Unsinkable 7 | 3 → 3 | 12,636 → 12,405 | 460 → 460 | 3 → 3 | 4.7 → 28.1 | 86.4% → 19.0% | 142 → 53 s |
| | All three | 9 → 9 | 11,675 → 12,156 | 460 → 460 | 9 → 9 | 3.5 → 26.8 | 89.7% → 18.2% | 311 → 75 s |
| Hard, good | Coast | 1 → 0 | 13,638 → 16,803 | 597 → 492 | 2 → 2 | 9.5 → 26.3 | 77.7% → 14.2% | 135 → 29 s |
| | Redwater | 1 → 0 | 16,997 → 18,329 | 693 → 558 | 3 → 3 | 2.8 → 21.4 | 90.9% → 20.6% | 424 → 43 s |
| | Unsinkable 7 | 0 → 0 | 13,990 → 14,352 | 540 → 528 | 3 → 3 | 6.5 → 27.1 | 79.5% → 10.6% | 157 → 10 s |
| | All three | 2 → 0 | 14,875 → 16,495 | 610 → 526 | 8 → 8 | 5.8 → 24.8 | 83.7% → 15.4% | 424 → 43 s |

**Driving straight towards crowds.** Four more medium pairs per map with a good setup, 12 each way. 11 → 10 reached wave 16. Across those rounds there were 5.7 → 34.5 nearby, 85.9% → 5.7% quiet and the worst gap was 348 → 25 seconds. Wins fell from 2 to 0, with 5 → 9 tanks lost and 5 → 3 cars wrecked. XP per round was 12,436 → 10,967 and points 386 → 306. The rounds with riders ended earlier, so this robot didn't test the long finale on the ship.

**All eight maps.** One medium round with riders per map built eight distinct tower kinds on each. Four won and four lost their tank. The ski round ended on wave 15, during the ramp up. A second ski round with all eight tower kinds reached wave 30 and averaged 21.7 nearby with 14.1% quiet from wave 16. These checks cover compatibility only.

## A finale that drags on (25 December)

**The question:** in one round on the ship the last fight took over 12 minutes, with fewer than ten surfers alive for most of it. Can that happen to a player?

**That round was the robot's fault.** It stood wedged against a wall of the garage for a sixth of every round. Since pull request 309 it leaves through a door, and the longest last wave went from 1,878 to 631 seconds and then to 460. Every count before 25 December, 03:05 UTC, had the wedged robot: the 15 and 18 of 48 on medium, 0 of 9 on hard and 0 of 12 for the robot that drives into the crowd.

**What a finale looks like now.** Good setup, medium, 48 rounds on coast, Redwater and ship, of which 22 reached wave 30. The last wave takes 80 to 460 seconds, 249 in the middle when it is won. Most of that is the boss: he is alive for 130 to 260 seconds on average, depending on the map. After he falls, the cleanup takes 20 to 40 seconds and 110 at most.

**The long ones are one upgrade.** In 5 of the 22 the boss stayed more than 150 m from the tank for 250 to 450 seconds. All five had a Whirlpool with Royal Flush, the last upgrade of its Plughole path. It sends a boss 90 m back every 14 seconds, and a boss walks about 30 m in that time. So he stands at the start of his road until the towers out there and the car have worn him down. For a player that is a boss who never comes: the wave counter stands still for seven minutes while a few towers plink at him.

**Two rules, both built and switched off:**

| Rule | What a player notices | Measured |
|---|---|---|
| `RoyalFlushRest` 120: a flushed boss is safe from every Royal Flush for two minutes | The whirlpool throws the boss back once, and then he comes. The upgrade buys time once instead of for good | The four longest finales: 406 to 450 seconds before, 228 to 317 with it. One of the four is lost, because the boss reaches a tank that had 42 of 100 left |
| `LastWaveGivesUp` 40: with no boss left, the last 40 of the last wave give up and leave | The round ends while the screen is still busy, not with a hunt for the last few. They give no XP | Last wave 210 seconds instead of 249 in the middle, the same 19 of 48 won |

A rest of 45 seconds changes nothing: the boss walks about 95 m in that time, is still in the whirlpool's reach when it ends, and goes back to the start again.

**Suggested:** `RoyalFlushRest` 120. It makes a finished whirlpool weaker, so it is the owner's call. `LastWaveGivesUp` is a matter of taste and can stay off.

## Still open

- **The whirlpool is still a little behind the freezer,** 51 against 58 of 100. That can be luck.
- **The boss at the end decides a lot.** In two rounds on the coast in the real Unreal, hardly anybody else reached the tank. One was won with 98%, in the other he emptied a tank that was 92% full.
- **The five new maps are a little easier than the first three** on medium, about 53 against 43 of 100. About 15% more surfers from wave 11 on would close that, see [the five new bosses](#the-five-new-bosses-24-december). It waits for one long run on all eight maps on the same version, because each new version moved single maps by more than that.
- **Whether the crowds feel right** is for a person to say, and so is the camera in a thick crowd, which nobody has seen yet. F1, Crowd, has the main road's share, who leaves the road, the car hunters and the three switched-off numbers above to play with.
- **Watch the riders in the game.** They follow ground and water height. Check the ship’s gangway walls and funnel as the deck tips, the airport’s glass terminal front between the hills, and the dam lip above the town as the water drops. Watch for clipping, sudden height changes and whether the dismount gives the driver time to react. The harness can’t judge the view or frame cost.
- **Car hunters wreck an average player's new car.** 7 of 24 average rounds on medium ended that way, most of them in waves 9 to 12. It was the same before the crowd changes (4 of 15).
- **Whether 60 seconds at the tank feels right** is for a person to say. It was only counted with the robot, on three maps and with the good setup. F1, Balance changes it while playing.
- **Rounds by the owner.** Real players decide whether medium is right. F1, Balance changes the number of surfers and how much they take while playing.
- **Average rounds are long,** up to 48 minutes instead of the 25 of a good setup.
- **Hard with a brand new car** is lost nearly every time: 0 of 6 in the real Unreal, in waves 9 to 23, and 21 of 24 with a good setup in the harness.
- **Towers with few rounds behind them:** the ramp tower, the lightning tower and Auntie Ouch never helped an average player win, but that's 6 to 9 rounds each.
