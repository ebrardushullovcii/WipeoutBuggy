# Balance

**Status:** a new buggy is clearly weaker, today's buggy sits at 65% of the upgrades, and a full one is better than today's. The first map can be won with a new buggy, and the 5-wave version works with all three.

The numbers are in [data](../data/README.md) and the simulation is in `sim`. All results come from simulated players, not real ones.

## The buggy: new, today and full

| | New | Today (26 of 40 levels) | Full |
|---|---:|---:|---:|
| Top speed | 62 km/h | 76 km/h | 79 km/h |
| With boost | 75 km/h | 95 km/h | 99 km/h |
| Seconds to 50 km/h | 1.6 | 1.1 | 0.9 |
| Full boost lasts | 2 s | 3.2 s | 3.8 s |
| Flips to fill the boost | 11 | 8 | 7 |
| Seconds of drifting to fill it | 18 | 11 | 10 |
| Without grip after a landing | 0.6 s | 0.3 s | under 0.3 s |
| Jump off the same ramp at top speed | 19 m | 29 m | 36 m |
| Speed on the beach | 42 km/h | 66 km/h | 74 km/h |
| Stopping from 75 km/h | 9 m | 9 m | 8 m |
| Health | 100 | 130 | 160 |
| **Wins on easy** | **91%** | **99%** | **99%** |
| **Wins on medium** | **62%** | **88%** | **95%** |
| **Wins on hard** | **37%** | **67%** | **80%** |
| 5 waves, easy | 100% | 100% | 100% |
| 5 waves, medium | 97% | 96% | 95% |
| 5 waves, hard | 75% | 71% | 68% |

Average player, all three ways to play together. Each number is 120 to 240 rounds, so luck moves it by up to 3 or 4 points. A second set of 240 rounds gave the new buggy 69% on medium, so the truth is probably around 65%. A beginner in a new buggy wins 88% on easy and 51% on medium.

- **The 5-wave version is decided by the towers.** The car hardly matters there, and the small differences are luck.
- **A full buggy doesn't make medium a walkover.** It nearly always wins, but on average a quarter of the tank is gone by the end. Hard is the challenge at that point.

**What stays the same on every buggy:** how fast it answers the steering, flips and drift angles. Brakes and grip on dirt and grass are never worse than today. A new one has less power, but never steers badly.

**It can still make the jumps.** The map's jumps were built for 14 to 20 m/s. A new buggy drives 17 and reaches 20 with boost on grass, so it jumps about as far with boost as today's does without.

### By way of playing

| | Buggy-focused | Mixed | Tower-focused |
|---|---:|---:|---:|
| Medium, new | 68% | 71% | 48% |
| Medium, today | 83% | 96% | 85% |
| Medium, full | 93% | 98% | 94% |
| Hard, new | 50% | 39% | 23% |
| Hard, today | 68% | 76% | 57% |
| Hard, full | 73% | 89% | 78% |

Tower-focused players suffer most from a new car. It picks up less XP because it's slow, and car hunters, who drive 13 m/s from wave 6 on, catch it more often.

## The garage

Each part has 10 levels, like on the approved screen. **Every level changes one thing you can notice, by at least 6%.** Small steps on everything at once would be invisible. The one exception is the last engine level: only 5% more speed, but also 10% more pull and boost.

| Part | Up to today's buggy | The reward after that | Who takes it first |
|---|---|---|---|
| **Engine** | Top speed, stronger and longer boost | Much quicker pull, even longer boost, a little speed | Anyone who wants to be everywhere |
| **Suspension** | Fewer bounces, more boost from tricks | Jumps 15% higher and farther | Stunt drivers |
| **Tires** | Sand, mud and water, more boost from drifting | Better brakes, more grip in corners | Drifters, and players on sandy maps |
| **Armor** | Health, ramming damage, faster repairs | More health and ramming damage | Anyone who keeps getting wrecked |

**They aren't equally good at winning.** All ten levels of one part, on a new buggy on medium: engine adds 12 points, armor 14, tires 1 and suspension nothing. On a map with sand instead of grass, tires add 12. The coast is 61% grass, 26% dirt, 13% sand and almost no mud. So **tires and suspension cost 40% less**, and suspension is a choice for fun, not for winning. The simulation doesn't know about brakes and corner grip, so tires may be worth more than this.

### How long it takes

**About 9 rounds to reach today's buggy, and about 21 to finish it.** That's 7 to 8 hours without pauses.

| How you spend points | First level | Levels in the first five rounds | Today's buggy | Full |
|---|---:|---:|---:|---:|
| Evenly, like today's buggy | round 1 | 20 | **round 9** | **round 21** |
| Always the cheapest level | round 1 | 21 | round 13 | round 21 |
| One part first | round 1 | 7 to 14 | round 15 to 17 | round 21 to 23 |

Later on, about 1 round in 10 doesn't buy anything. Each row is only 6 careers per way of spending, and single ones took 19 to 26 rounds. This counts rounds on the first map: medium until the first win, then hard. **Points from races aren't in it.** The race screen shows 2,550 points for a win, which is worth about four rounds. If races really pay that much, everything goes faster.

**Points:** a round that clears wave 1 now always pays 60 extra points times the difficulty. That guarantees the first level after the first round, even after a quick loss.

## Motorcycle and monster truck, first version

| | Full buggy | Full motorcycle | Full monster truck |
|---|---:|---:|---:|
| Top speed | 79 km/h | **90 km/h** | 68 km/h |
| With boost | 99 km/h | **104 km/h** | 85 km/h |
| Boost lasts | 3.8 s | **4.7 s** | 3.5 s |
| Jump off the same ramp at top speed | 36 m | **51 m** | 25 m |
| Slowed down by sand | 7% | 21% | **not at all** |
| Health | 160 | 95 | **230** |
| Ramming damage | 18 | 7 | **40** |
| Wins on medium, new | 62% | 38% | 66% |
| Wins on medium, 65% | 88% | 73% | 92% |
| Wins on medium, full | 95% | 80% | 93% |

- **Motorcycle:** the fastest, with the longest boost and by far the biggest jumps. It pays with health, ramming and sand. Its fire trail only burns while boosting, so the long boost is also its weapon.
- **Monster truck:** the toughest, it rams for more than twice the damage, and sand and mud don't slow it. It pays with speed, pull and short jumps.
- **Buggy:** the best at nothing, but good at everything.

Neither of the new two has been driven yet, and their weapons have no models. Expect these numbers to change.

## How a normal round goes

Medium, average player, mixing buggy and towers, with a buggy close to today's. Pausing to build isn't counted.

| Starts at | Wave | What happens | Most on screen | Towers | Best tier |
|---:|---:|---|---:|---:|---:|
| 0:00 | 1 | One road, 18 surfers | 18 | 2 | 0 |
| 2:20 | 3 | First tower breakers | 33 | 3 | 1 |
| 3:30 | 4 | Second road | 46 | 4 | 2 |
| 4:50 | 5 | First kite surfers. The tank takes its first hits | 50 | 4 | 2 |
| 6:10 | 6 | First car hunters | 64 | 6 | 3 |
| 7:30 | 7 | Third road, first crowd carriers | 86 | 6 | 3 |
| 9:15 | 8 | **Surf van**, the halfway boss | 73 | 7 | 4 |
| 10:50 | 9 | Lots of kite surfers | 105 | 7 | 4 |
| 13:55 | 11 | Fourth road and a pack of hunters | 155 | 9 | 5 |
| 17:10 | 13 | Air raid | 201 | 9 | 6 |
| 18:35 | 14 | Everything at once | 213 | 9 | 6 |
| 20:20 | 15 | **Board giant**, the final boss | 211 | 9 | 6 |
| 22:10 | | Win | | | |

## The 5-wave version

The details below were measured before the garage change. The win rates in the first table are current.

It only uses basic surfers, the water cannon and the freezer. It takes about 8 minutes without pauses.

| Wave | Roads | Surfers | Lasts |
|---:|---:|---:|---:|
| 1 | 1 | 18 | 1:15 |
| 2 | 1 | 38 | 1:20 |
| 3 | 2 | 88 | 1:30 |
| 4 | 3 | 150 | 1:45 |
| 5 | 4 | 230, then a last rush of 60 | 2:05 |

- **Before:** the tank was never hit. Tougher surfers didn't help, because it went from too easy to unfair within a small change.
- **Now:** new roads open in the last two waves, so you can't cover everything. On medium the tank is hit in the last wave in 52 to 85% of rounds. It usually ends at 81 to 97% health, and at 49 to 88% in a bad round.
- **Start on medium.** Even simulated beginners win 95 to 99% there. Easy is safe but calmer: the tank is only hit in the last wave in 27 to 60% of rounds.

## Super weapons

All 27 weapons and 14 super weapons have numbers now. Six weapons have models and can be offered: personal wave, shark pack, beach ball, coconut mortar, rubber duck army and boomerang surfboard.

**With those six, only Pinball can be reached.** It needs the beach ball, the boomerang surfboard and Bounce. No other recipe in the plan uses two of the six.

| Medium | Buggy-focused | Mixed | Tower-focused |
|---|---:|---:|---:|
| Gets Pinball when following the loot screen's hints | 93% | 88% | 57% |
| Gets Pinball when picking freely | 45% | 48% | 18% |

It usually comes in wave 11 when aiming for it. Before, it came one or two waves later.

**Best next model: the whale.** Everyone starts with the personal wave, so Tsunami would be half done from the first second. In the test, players aiming for it got it in 74 to 98% of rounds, around wave 9 to 11.

## What changed and why

- **Towers reach 20% farther.** Extra damage barely helped tower-focused players, but reach did.
- **Towers cost about a third less, and their own XP bars are about 30% shorter.** Tower players spread the same XP over three times as many towers, so this helps them most.
- **The top weapon levels are weaker and the early ones stronger.** Maxed weapons were what made buggy-focused play run away with it.
- **Surfers hit the tank harder and the buggy softer.** Most losses were wrecked buggies. Now it's a mix, and the tank matters.
- **The missing part of a super weapon is offered 3 times as often** once you own one of its weapons.
- **Every tower path was brought closer together.** On hard, leaning on one wins 43 to 67% of rounds. Pressure and Ice Beam are still slightly ahead, Flood and Blizzard slightly behind.

## Answers to the open questions

Measured with a buggy close to today's.

**Is the water cannon a must-have?** No. Without it, tower-focused players win 58% on hard. Leaving out another tower gives 53 to 62%.

**Should you pay or wait?** Results on hard:

| | Mixed | Tower-focused |
|---|---:|---:|
| Decides per tower | 73% | 59% |
| Always pays | 73% | 47% |
| Always waits | 59% | 35% |

- **Pay early** for quiet towers. This is most payments, about 18 per round.
- **Wait** for busy towers. With many towers it beats always paying. With fewer it makes no difference.
- **Pay late** only when the bar no longer matters, like before the last wave. That tested about the same as not doing it, so it's a fair choice but not a trick.
- **Never paying** is the only clearly bad habit.

**Do high tiers pay off?** Yes. On hard, stopping every tower at tier 3 wins 40% for mixed and 10% for tower-focused play. Going to tier 6 wins 73% and 60%. That's only 30 rounds each, but the gap is large.

**Can you ignore half the game?** No. On medium, no towers wins 10%, no loot wins 40%, and parking the buggy never wins.

**Flying enemies:** kite surfers do most of the tank damage. The worst moments are wave 5 for everyone and wave 13 for buggy-focused players. The fan helps but isn't required.

**Bosses, medium, mixed play:**

| | Halfway | Last wave |
|---|---:|---:|
| Surf van | 92% | not tested |
| Board giant | 85% | 92% |
| Shark rider | 87% | 93% |
| Kite captain | 82% | 95% |
| Surfer king | not tested | 73% |

The first playtest has the surf van halfway and the board giant at the end. Together they gave 92%.

**Drivers:** 63 to 90% on hard, against 73% without one. That's mostly luck of 60 rounds each. Tina Torque at 90% is the only one that might be too strong.

**Endless:** after a win, players last about 6 to 9 more waves.

## My choices, not yours

Change any of these if they feel wrong:

- A new buggy does 62 km/h instead of 60, because 60 lost too many rounds on medium.
- Today's buggy gets 130 health instead of the 100 in the data so far, and a full one 160. A new one keeps 100, because with 90 it only won about half its rounds on medium.
- Tires and suspension cost 40% less than engine and armor.
- Tires also give more boost from drifting, better brakes and corner grip, because sand and mud alone are too rare on the coast.
- Today's buggy has engine and armor at level 7, and suspension and tires at level 6.
- Every car is upgraded separately. The motorcycle costs 2,000 points and the monster truck 3,000. The screens show 4,000 and 6,500 as placeholders.
- No kind of ground ever slows a car below half its speed.
- Paying to fix a knocked-out tower costs a quarter of its build price. Parking next to it takes 3 seconds.
- The drive-thru fully repairs the car in 4 seconds, then needs 40 seconds before it works again.
- The tank looks damaged below 70% health and critical below 35%. It never heals during a round.
- The surf van and board giant are the bosses on the coast.
- The 5-wave version has no loot, so the personal wave levels up by itself.
- What each new weapon does at every level, and that a storm grid also runs lightning between towers.

## Least sure about

1. **What suspension is worth.** The simulation can't judge how annoying a bouncing car is, or how good a planted landing feels.
2. **How often surfers hit you.** The simulation guesses how well people dodge. If real players get hit twice as often, every win rate here is too high.
3. **Whether the last wave of the 5-wave version is right.** It's sensitive: a draft with about 30% more surfer health and a few more surfers took beginners from at least 95% wins down to 78 to 90%.
4. **Tower-focused play on hard.** These rounds vary the most.
5. **The 21 weapons without models.** Their damage was matched to the six real ones on a test crowd. How they feel is unknown.
6. **Storm grid and ghost army.** They do 0.8 and 1.2 times the damage of the two weapons they replace. The others do 1.2 to 3.7 times. Both depend on where you drive, so I'd judge them in the game.
7. **Merged towers** aren't in the simulation, because the plan doesn't say yet what each pair becomes.

A simulation also can't tell whether driving is fun, whether a crowd is readable, or whether pausing to build breaks the flow. It knows the kind of ground everywhere, but ignores hills and obstacles.

## What only a test drive can answer

- **Is a new buggy fun in the first minute?** If it feels lame, raise its `EngineAccel` first, not its speed.
- **Do flips still fit?** Flips need a long enough jump, and a full turn is getting slower, a bit under 2 seconds. A new car flies about a fifth shorter, so it will need boost or a big hill for most flips.
- **Is one flip worth it?** On a new car it fills 9% of a 2 second boost. A double fills about 31%.
- **Is the extra bounce funny or annoying?** If it's annoying, raise the new car's `Damping` from 0.7 to 0.8.
- **Is a full buggy still easy to control?** Jumps go 15% farther, so it may fly over roofs and small islands. If so, set the last `JumpPower` from 1.15 to 1.07.
- **Does more corner grip feel better, or does it tip the car?** Only the game knows.
- **Do you feel one level at a time?** The hardest to notice are probably top speed and the beach.

The values to paste in are in [data/README.md](../data/README.md#what-each-level-changes-on-the-buggy).

## What to watch when you play the 5 waves

- **Wave 1:** does the first tower help, or do you clear everything yourself?
- **At the ships:** can you beat a whole crowd as it lands? If so, the start is too easy.
- **Waves 4 and 5:** did you notice the new road opening, and did you get there in time?
- **Last rush:** tense or unfair? If it's unfair, lower `HealthMultiplier` of `P05` in `data/wave_scaling.csv` from 8.4 to about 7.5. If it's boring, raise it to about 9.
- **Drive-thru:** the simulation says about 3 visits in the whole round. Many more means surfers hit too hard.
- **Upgrades:** do you look at a tower's own bar before you pay?

## Running the checks

The PC needs Node 22 or newer and nothing else. Run these from the repo folder. They use two cores at low priority. `WORKERS=3` uses three, `ALL=1` also offers the weapons that have no model yet, and `CAR=new`, `today`, `full` or levels like `10-0-0-5` pick the car (engine, suspension, tires, armor).

1. `node sim/load.mjs` checks the files. Run it after every edit.
2. `node sim/cars.mjs 40` gives the win rates of a new, today's and full buggy. Add `Motorcycle` or `MonsterTruck` for the others.
3. `node sim/feel.mjs` shows what you notice at each garage level.
4. `node sim/progress.mjs 5` plays whole careers and counts the rounds until a car is full.
5. `node sim/rounds.mjs 100` gives more details per way of playing. Add `Hard Normal table` for a wave-by-wave table.
6. `node sim/playtest.mjs` checks the 5-wave version.
7. `node sim/check.mjs paths 60` compares the tower paths. Use `wait`, `bosses`, `drivers`, `garage`, `tiers`, `super`, `effects`, `weapons`, `skill`, `extremes` or `endless` in place of `paths`.
8. `node sim/supers.mjs` compares each super weapon with the two weapons it replaces.
9. If the map changes, run `sim/read-map.py` and `sim/read-ground.py` in Blender, then `node sim/import-map.mjs`. Each file starts with the exact command.

## Next

1. Compare the first real playtest with these numbers, starting with how often surfers hit the buggy.
2. When a new weapon gets its model, set it to `Ready` and run `node sim/check.mjs super`.
3. Rerun the win rates once there are more than six weapons. With all 27, buggy-focused play got weaker in a quick test (70 to 86% on medium) because matching weapons are harder to find.
