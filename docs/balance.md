# Balance

**Status:** the numbers for the full 15 waves are ready, with 11 or 15 weapons and all three cars. The simulation now drives like the third test version: boost only comes from jumps, flips and drifts, and drifting slows the car down.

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
| Health | 108 | 130 | 160 |
| Time spent boosting, normal driver | 3% | 8% | 12% |
| **Wins on easy** | **88%** | **97%** | **99%** |
| **Wins on medium** | **67%** | **89%** | **95%** |
| **Wins on hard** | **38%** | **71%** | **82%** |
| 5 waves, easy | 100% | 100% | 100% |
| 5 waves, medium | 96% | 97% | 98% |
| 5 waves, hard | 75% | 77% | 72% |

Average player with 11 weapons, all three ways to play together. Each number is 150 to 240 rounds, so luck moves it by up to 3 or 4 points. With 15 weapons, today's buggy wins 92% on medium and 75% on hard, so more weapons don't change the difficulty. A beginner in a new buggy wins 84% on easy and 54% on medium.

- **The 5-wave version is decided by the towers.** The car hardly matters there, and the small differences are luck.
- **A full buggy doesn't make medium a walkover.** It nearly always wins, but on average a quarter of the tank is gone by the end. Hard is the challenge at that point.

**What stays the same on every buggy:** how fast it answers the steering, flips and drift angles. Brakes and grip on dirt and grass are never worse than today. A new one has less power, but never steers badly.

**It can still make the jumps.** The map's jumps were built for 14 to 20 m/s. A new buggy drives 17 and reaches 20 with boost on grass, so it jumps about as far with boost as today's does without.

### By way of playing

| | Buggy-focused | Mixed | Tower-focused |
|---|---:|---:|---:|
| Medium, new | 60% | 83% | 57% |
| Medium, today | 80% | 95% | 93% |
| Medium, full | 90% | 97% | 98% |
| Hard, new | 37% | 48% | 30% |
| Hard, today | 63% | 83% | 67% |
| Hard, full | 73% | 88% | 83% |

Tower-focused players suffer most from a new car. It picks up less XP because it's slow, and car hunters, who drive 13 m/s from wave 6 on, catch it more often.

## The garage

Each part has 10 levels, like on the approved screen. **Every level changes one thing you can notice, by at least 6%.** Small steps on everything at once would be invisible. The one exception is the last engine level: only 5% more speed, but also 10% more pull and boost.

| Part | Up to today's buggy | The reward after that | Who takes it first |
|---|---|---|---|
| **Engine** | Top speed, stronger and longer boost | Much quicker pull, even longer boost, a little speed | Anyone who wants to be everywhere |
| **Suspension** | Fewer bounces, more boost from tricks | Jumps 15% higher and farther | Stunt drivers |
| **Tires** | Sand, mud and water, more boost from drifting | Better brakes, more grip in corners | Drifters, and players on sandy maps |
| **Armor** | Health, ramming damage, faster repairs | More health and ramming damage | Anyone who keeps getting wrecked |

**They aren't equally good at winning.** All ten levels of one part, on a new buggy on medium: engine adds 25 points, armor 20, tires 5 and suspension 1. On a map with sand instead of grass, tires added 12 in an earlier test. The coast is 61% grass, 26% dirt, 13% sand and almost no mud. So **tires and suspension cost 40% less**, and suspension is a choice for fun, not for winning. The simulation doesn't know about brakes and corner grip, so tires may be worth more than this.

### How long it takes

**About 7 rounds and 7 races to reach today's buggy, and 18 rounds and 12 races to finish it.** That's about 7 hours without pauses. Without races it's 8 and 20 rounds.

| How you spend points | First level | Levels in the first five rounds | Today's buggy | Full |
|---|---:|---:|---:|---:|
| Evenly, like today's buggy | round 1 | 23 | **round 7** | **round 18** |
| Always the cheapest level | round 1 | 24 | round 10 | round 18 |

Each row is only 5 careers, and single ones took 17 to 21 rounds. The simulation wins a map, races for the next one, and does a race for fun after every third round. Later maps are played as if they were the coast, and the chance to win a race is a guess: 35% in a new buggy, 65% in today's, 80% in a full one.

### Points for a race

| | Points |
|---|---:|
| First win of a race | 250 |
| Every win | 20 |
| Finishing at all | 10 |
| Each stylish hit, up to 10 per race | 4 |

- **The first win pays about as much as half a round.** With all hits it's 320 points.
- **Doing it again pays 30 to 70.** A race takes about 3 minutes, so that's roughly what a round on medium pays per minute. Races are worth doing, but not worth farming.
- **320 points is the most a race can pay.** The race screen is being changed to match.

**Points:** a round that clears wave 1 now always pays 60 extra points times the difficulty. That guarantees the first level after the first round, even after a quick loss.

## Motorcycle and monster truck, first version

| | Full buggy | Full motorcycle | Full monster truck |
|---|---:|---:|---:|
| Top speed | 79 km/h | **90 km/h** | 68 km/h |
| With boost | 99 km/h | **104 km/h** | 85 km/h |
| Boost lasts | 3.8 s | **4.7 s** | 3.5 s |
| Flips to fill the boost | 7 | **3 to 4** | 7 |
| Jump off the same ramp at top speed | 36 m | **51 m** | 25 m |
| Slowed down by sand | 7% | 21% | **not at all** |
| Health | 160 | 110 | **225** |
| Ramming damage | 18 | 7 | **200** |
| Wins on medium, new | 67% | 53% | 71% |
| Wins on medium, 65% | 89% | 87% | 90% |
| Wins on medium, full | 95% | 90% | 93% |

Each has its own starting weapon. How they do on hard at 65%, by way of driving:

| | Normal | Lots of jumps | Lots of drifts | Ramming |
|---|---:|---:|---:|---:|
| Buggy | 74% | 82% | 67% | 57% |
| Motorcycle | 67% | 67% | 63% | 47% |
| Monster truck | 73% | 78% | 72% | **69%** |

These are 90 to 240 rounds each, so 5 points either way mean nothing.

- **Motorcycle: jump, boost and touch nobody.** It's the fastest, has the longest boost and by far the biggest jumps, and earns boost about twice as fast. With stunts or drifts, its fire trail does up to half as much damage again. Ramming wrecks it in 4 of 10 rounds.
- **Monster truck: jump into crowds, or drive right through them.** Its meteor landing does about half as much damage again when it jumps a lot. It's the only car that can live off ramming: it loses half the speed per hit and takes a quarter of the damage.
- **Buggy:** the best at nothing, but good at everything.

Neither of the new two has been driven yet. Expect these numbers to change.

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

## Weapons

### Is each one worth picking?

Every player got one weapon at wave 6 on level 3, on hard with today's buggy. Without a gift they won 68%.

| Weapon | Wins more often by | Weapon | Wins more often by |
|---|---:|---|---:|
| Bubble blower | 17 points | Boomerang surfboard | 7 |
| Meteor landing | 10 | Disco ball | 7 |
| Whale drop | 9 | Fire trail | 7 |
| Shark pack | 8 | Beach ball | 6 |
| Tornado drift | 8 | Coconut mortar | 5 |
| Harpoon chain | 8 | Rubber duck army | 5 |
| Giant octopus | 8 | Loud speakers | 11 |

Each number is about 100 to 200 rounds, so 5 points either way are luck.

- **No must-have.** The bubble blower is the strongest, but players without it do fine.
- **Nothing useless.** The loud speakers used to add only 2 points. Now every beat makes the surfers around you stumble, which interrupts their attack, and slows them for 2 seconds. They protect you more than they hurt: your car takes almost a fifth less damage than without them.
- **The mortar does the most damage by far,** about 20% of the car's total, but mostly to crowds the towers would beat anyway.

### Who gets which super weapon?

With today's buggy and 11 weapons:

| | Buggy-focused | Mixed | Tower-focused |
|---|---:|---:|---:|
| **Medium, following the loot screen's hints** | | | |
| Any super weapon | 93% | 92% | 82% |
| **One besides Tsunami** | **85%** | **75%** | **33%** |
| Two or more | 80% | 58% | 13% |
| **Medium, picking freely** | | | |
| Any super weapon | 95% | 80% | 32% |
| **One besides Tsunami** | **72%** | **62%** | **22%** |
| **Hard, picking freely** | | | |
| Any super weapon | 72% | 77% | 28% |
| **One besides Tsunami** | **62%** | **63%** | **20%** |

How often each one appears on medium when following the hints:

| | Buggy-focused | Mixed | Tower-focused |
|---|---:|---:|---:|
| Tsunami | 83% | 73% | 62% |
| Meteor shower | 28% | 27% | 5% |
| Nuclear ducks | 27% | 17% | 10% |
| Pinball | 23% | 18% | 7% |
| Sharknado | 22% | 12% | 5% |
| Fire tornado | 17% | 18% | 7% |

Each number is 60 rounds, so 6 points either way are luck.

- **Most rounds now show one besides Tsunami,** except for tower-focused players, who pick up few chests. Before, it was 47%, 43% and 13% when picking freely on medium.
- **How:** missing parts of super weapons that don't need your starting weapon are offered 6 times as often instead of 3 times. Once you own both weapons, their next levels come 1.5 times as often. Tsunami's own weight hasn't changed.
- **The first one comes around wave 9** with the hints and wave 11 to 12 without. That's one or two waves earlier than before.
- **It still has to be earned on hard:** about a quarter of the buggy-focused and mixed rounds end without one, but before it was about half. The win rate didn't move. If it feels too easy, lower `OtherRecipeOfferWeight` from 6 towards 3.
- With 15 weapons it's a bit rarer: 53%, 48% and 20% get one besides Tsunami when picking freely on medium.
- **Each of these six beats the two weapons it replaces,** and frees a slot. Meteor shower and Nuclear ducks only by 10 to 30%, the others do about 2 to 8 times the damage.
- Kraken and Dance floor have numbers too, but aren't counted here because they have no model yet.

### What the new driving changed

Boost used to fill in about 14 seconds in the simulation. In the game a normal driver only boosts 8% of the time.

- **Fire trail** did a quarter to a third of the damage of other weapons. It now burns hotter, wider and longer: 8 seconds at level 1 and 15 at level 5.
- **Meteor landing** hits about twice as hard at first. Small hops do little and big jumps a lot.
- **Tornado drift** starts after 2 seconds in one drift, a bit over half a circle. Players who have it drift more, so it comes often enough.
- **Loud speakers** beat every 2 seconds instead of every second, but harder and farther, and make surfers stumble.
- **Coconut mortar** is a bit weaker. Ducks, octopus, bubbles, tornado and disco ball are a bit stronger. Nuclear ducks is stronger.
- **Air time, Speed is power and Big tank** needed no change. Each adds 4 to 5 points on hard at level 2. Big tank takes the time spent boosting from 6 to 16%.

## The five new towers

They're suggestions and not in the game yet, see [proposals.md](proposals.md). Everything here is on hard with today's buggy and 11 weapons, a third of the rounds for each way of playing.

### Which four do you bring?

All 126 ways to bring 4 of the 9 towers, 24 rounds each. On average they win 69%.

| Tower | Sets with it | Sets without it | Path A | Path B |
|---|---:|---:|---|---|
| **Decoy** | 74% | 65% | Superstar 74% | Stuntman 74% |
| Water cannon | 73% | 65% | Flood 67% | Pressure 82% |
| Freezer | 69% | 68% | Blizzard 65% | Ice beam 74% |
| Lightning tower | 68% | 69% | Storm 70% | Overcharge 67% |
| Giant fan | 68% | 70% | Hurricane 68% | Tailwind 68% |
| **Lifeguard post** | 67% | 70% | Beach patrol 61% | Rescue 74% |
| **Ramp tower** | 67% | 70% | Stunt show 70% | Kickboxer 64% |
| **Lighthouse** | 67% | 70% | Searchlight 65% | Lookout 70% |
| **Whirlpool** | 66% | 70% | Spin cycle 68% | Plughole 68% |

- **No must-have.** The decoy and the water cannon help most, by 8 to 9 points.
- **No dud.** 24 rounds are mostly luck, so the four best and the four worst sets were played again, 120 rounds each. The best win 68 to 75%, the worst 54 to 73%.
- **Weakest set found:** freezer, giant fan, lighthouse and lifeguard post, with 54%. It has little plain damage.
- **On medium** the sets win 86% on average, and no tower moves that by more than 3 points.

### One tower in the lead, and one tower alone

The leading tower is built three times as often as three others. 60 rounds each, so 6 points either way are luck.

| Tower | Path A leads | Path B leads | Only this tower |
|---|---:|---:|---:|
| Decoy | 68% | 65% | 55% |
| Whirlpool | 68% | 75% | 55% |
| Ramp tower | 75% | 62% | 40% |
| Lighthouse | 58% | 73% | 37% |
| Lifeguard post | 53% | 75% | 58% |
| Water cannon | 65% | 72% | 80% |
| Freezer | 72% | 73% | 57% |
| Giant fan | 50% | 63% | 35% |
| Lightning tower | 68% | 68% | 67% |

- **The lighthouse is a team player** and weak alone, like the giant fan.
- **Beach patrol is the weakest new path.** If it feels weak in the game too, raise `GuardDamage` first.
- **Tower-focused players get little out of the Kickboxer** (30%), buggy-focused ones a lot (85%).

### What testing changed

- **Whirlpool, decoy and lifeguards couldn't touch kite surfers** at first, and lost nearly every round alone by wave 7. Now whirlpools and life rings pull kites down, and the decoy fools them.
- **The decoy never had a crowd.** Surfers gave up or were beaten on the way over. Now he attracts them from farther away, they sprint, and their time only starts when they arrive. He also topples toward the biggest bunch instead of always toward the road.
- **The Big Hunk did nothing,** because his own lifeguards stood in front of him. Now he steps right into the crowd.

### Merged towers

Two tier 6 towers side by side against a very tough crowd. How much more damage a second the team does when they merge:

| Merged tower | More damage | Merged tower | More damage |
|---|---:|---|---:|
| Car Wash | 33% | Frankenfridge | 8% |
| Eel of Fortune | 25% | Dunk Tank | 5% |
| Bug Zapper | 21% | Snow Globe | 4% |
| Bad Hair Day | 21% | Wacky Walter | 4% |
| Slushie Machine | 17% | Free Samples | 3% |

The ones on the right mostly stop surfers or throw them back, which this test doesn't count. None of them was tested in whole endless rounds.

### Car tricks, tower bonuses and favorite ground

| 90 rounds each | Without | With | Tricks a round |
|---|---:|---:|---:|
| Buggy | 81% | 73% | 26 |
| Motorcycle | 70% | 63% | 32 |
| Monster truck | 76% | 80% | 10 |

Differences this small can be luck, so all we know is that they don't make a car too strong. Falling over during a wheelie isn't in the simulation.

### My choices, not yours

- Prices, tiers and tower XP work exactly like on the first four towers.
- After being fooled, a surfer can't fall for any decoy for 12 seconds.
- Merging is free.
- The helicopter brings a wrecked car back once every four waves.

## On screen at once

The most at one moment on hard, with a full buggy and 15 weapons. In 95 of 100 rounds it stays below the first number. The second is the highest of 75 rounds.

| Wave | Surfers on the map | Within 120 m in front of the car | Within 40 m | XP drops on the map | Towers | Towers in view |
|---:|---:|---:|---:|---:|---:|---:|
| 11 | 211 / 221 | 56 / 72 | 25 / 27 | 64 / 86 | 13 | 8 |
| 12 | 235 / 245 | 69 / 86 | 29 / 35 | 77 / 86 | 14 | 8 |
| 13 | 283 / 286 | 77 / 83 | 34 / 42 | 114 / 133 | 15 | 9 |
| 14 | 321 / 365 | 93 / 105 | 39 / 52 | 121 / 131 | 15 | 9 |
| 15 | 346 / 355 | 97 / 103 | 41 / 45 | 126 / 139 | 15 | 9 |

- **Plan for 450 surfers.** No new ones land above that (`MostEnemiesAlive`), but bursting carriers can push it a little higher. Endless mode will get there.
- **From the car,** about 110 are in view. Only about 50 are close enough to need full detail.
- **In the building view** all of them can be visible at once, but the game is paused then.
- **Towers:** simulated players stop at 15. The map has 35 squares, so somebody will fill them all.
- **Weapon pieces:** the limits for each weapon are in [data/README.md](../data/README.md#how-much-is-on-screen). Pinball needs one most: with every effect, 176 balls would be in the air.
- **Also there:** up to 5 chests and 4 fan tornadoes.

## What changed and why

- **Towers reach 20% farther.** Extra damage barely helped tower-focused players, but reach did.
- **Towers cost about a third less, and their own XP bars are about 30% shorter.** Tower players spread the same XP over three times as many towers, so this helps them most.
- **The top weapon levels are weaker and the early ones stronger.** Maxed weapons were what made buggy-focused play run away with it.
- **Surfers hit the tank harder and the buggy softer.** Most losses were wrecked buggies. Now it's a mix, and the tank matters.
- **The missing part of a super weapon is offered more often** once you own one of its weapons: 3 times as often if it needs your starting weapon, 6 times if not.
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

- What the races pay, and that a race pays the same on every difficulty.
- The motorcycle earns boost faster than the others, and only the truck is made for ramming.
- A new buggy does 62 km/h instead of 60, because 60 lost too many rounds on medium.
- Today's buggy gets 130 health instead of the 100 in the data so far, and a full one 160. A new one gets 108, because with 100 it only won 57% on medium.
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
5. **How often people jump, flip and drift.** The rewards are the game's, but how often a normal player earns them is a guess. Fire trail, tornado drift and the motorcycle depend on it most.
6. **The 12 weapons without models.** Their damage was only matched on a test crowd.
7. **Storm grid and ghost army.** They do 0.8 and 1.2 times the damage of the two weapons they replace. The others do 1.2 to 3.7 times. Both depend on where you drive, so I'd judge them in the game.
8. **Merged towers.** Only measured on a test crowd, because simulated players almost never get two linked tier 6 towers.
9. **The new towers' car tricks.** How often you really ram the decoy, drift around a whirlpool or take the ramp is a guess. The simulation has no real ramp, it just sends the car into the air when it drives past.

A simulation also can't tell whether driving is fun, whether a crowd is readable, or whether pausing to build breaks the flow. It knows the kind of ground everywhere, but ignores hills and obstacles.

## What only a test drive can answer

- **Is a new buggy fun in the first minute?** If it feels lame, raise its `EngineAccel` first, not its speed.
- **Does a new buggy flip often enough?** Flips need a jump of 1.5 seconds. In the simulation a normal driver lands about 9 a round with a new buggy and 23 with today's.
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

The PC needs Node 22 or newer and nothing else. Run these from the repo folder. They use two cores at low priority. `WORKERS=3` uses three, `READY=11` or `READY=15` plays with that many weapons whatever the `Ready` column says, `ALL=1` offers all 27, and `CAR=new`, `today`, `full` or levels like `10-0-0-5` pick the car (engine, suspension, tires, armor).

1. `node sim/load.mjs` checks the files. Run it after every edit.
2. `node sim/cars.mjs 40` gives the win rates of a new, today's and full buggy. Add `Motorcycle` or `MonsterTruck` for the others.
3. `node sim/feel.mjs` shows what you notice at each garage level.
4. `node sim/progress.mjs 5` plays whole careers and counts the rounds until a car is full.
5. `node sim/rounds.mjs 100` gives more details per way of playing. Add `Hard Normal table` for a wave-by-wave table.
6. `node sim/playtest.mjs` checks the 5-wave version.
7. `node sim/check.mjs paths 60` compares the paths of the towers that are `Ready`. Use `wait`, `bosses`, `drivers`, `garage`, `tiers`, `super`, `effects`, `weapons`, `skill`, `extremes` or `endless` in place of `paths`.
8. `node sim/supers.mjs` compares each super weapon with the two weapons it replaces.
9. `READY=15 node sim/picks.mjs 60` shows who gets which weapon and super weapon, and `node sim/gift.mjs 40` what each weapon is worth.
10. `READY=11 node sim/habits.mjs 14 Motorcycle` compares ways of driving, and `node sim/screen.mjs` counts what is on screen.
11. `node sim/sets.mjs alone 20` plays with one kind of tower only, `paths 20 Hard 1/4` lets one tower and path lead, `merge 6` measures merged towers and `extras 30` the cars' tricks and bonuses. These use towers that aren't `Ready` too.
12. `node sim/sets.mjs sets 8 Hard 1/12` to `12/12` plays all 126 ways to bring 4 of the 9 towers, in parts of about a minute. `node sim/sets.mjs sum` adds them up. Empty `sim/out` first if the numbers changed.
13. `TOWERS=all TOUGH=14 node sim/lab.mjs towers 6` shows what each tier adds.
14. If the map changes, run `sim/read-map.py` and `sim/read-ground.py` in Blender, then `node sim/import-map.mjs`. Each file starts with the exact command.

## Next

1. Compare the first real playtest with these numbers, starting with how often surfers hit the buggy.
2. When a new weapon works in the game, set it to `Ready`. To test one before that, use `READY` as above.
3. After the first playtest, compare how often you really flip, drift and boost, and rerun the weapons.
