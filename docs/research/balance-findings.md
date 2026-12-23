# Balance test: what still holds when enemies leave the road

**A test from outside, 23 December 2026, at commit `51a7d15`.** The owner wants **no balancing for now**, so keep this for later. **[decisions.md](../decisions.md) wins** wherever this says something else.

**Checked again that evening at `e6bdd6e`:**

- **Fixed:** driver bonuses with `Add`, `RamSlowdown` and `RamDamageTaken` now count in the game, and Mega Battery fires at a boss.
- **Still true:** beach balls ignore Bounce, Magnet only helps with XP, and the Board giant has 3,200 health.
- **Not checked again:** everything else, above all the win rates. Weapons have changed since, and surfers walk everywhere now.

The rule that most enemies walk everywhere came in halfway through this test. So part 1 has what doesn't depend on roads, part 2 what has to be measured again, part 3 what the simulation gets wrong, and part 4 the first rounds of a save game. The new ranges and numbers are in [enemies-off-road.md](../enemies-off-road.md).

## How to read the numbers

Every win rate comes from **simulated players**. They say which of two things is stronger, not how often a person wins. Unless a line says otherwise: hard, coast, 15 weapons ready, average skill, all three ways of playing.

| Short name | What it is |
|---|---|
| **Repo sim** | `sim/` as it is in the repository |
| **Game-like** | The same with the rules of the game's C++ where the two differ (part 3) |
| **Spread** | Game-like, and surfers use 25 m on each side of the road. A rough stand-in: they still walk parallel to it |

"±" is one standard error. Two results differ for real when they are about three times that apart. Enemy health was raised by 30 to 50% in most game-like and spread runs, because otherwise nearly everyone wins and nothing can be compared. So compare within a table, never between tables.

---

## 1. Still holds, whichever way enemies walk

### 1.1 The final boss decides which tower paths work

**The biggest finding.** Pressure, Ice Beam, Hurricane and Overcharge hit the strongest enemy. Flood, Blizzard, Tailwind and Storm hit crowds. A tower-focused player who only builds the second kind loses to the Board giant on wave 15, however well the other 14 waves went.

Tower-focused, hard, 65% garage, only one kind of tower:

| Only this path | Repo sim (120 rounds) | Game-like (90 rounds) |
|---|---:|---:|
| Pressure | 92% | 100% |
| Ice Beam | 82% | 82% |
| Hurricane | 72% | 57% |
| Overcharge | 68% | 35% |
| Flood | 38% | 13% |
| Blizzard | 26% | 4% |
| Tailwind | 21% | 7% |
| Storm | 7% | 9% |

Mixing towers doesn't solve it, and spreading surfers out doesn't either (100 rounds each):

| Tower-focused, hard | Game-like | Spread |
|---|---:|---:|
| Only Storm | 18% | 23% |
| All four crowd paths | 52% | 63% |
| Crowd paths, but Pressure on the water cannon | 86% | 93% |
| All four strongest-enemy paths | 97% | 91% |
| Only Pressure | 100% | 98% |

- It isn't the simulated player ignoring the boss. When they drive to him and shoot, only Storm still wins just 31% (game-like) or 46% (spread).
- Always taking Pressure beats choosing freely, 99% to 80% over mixed and tower-focused players.
- The new rule sends big enemies to the tank first instead of to the towers. That will probably make this worse. I haven't tested it.
- `docs/balance.md` says the paths are close, with Pressure and Ice Beam "slightly ahead". That averages two kinds of players. In the game-like version, someone who mostly drives and only leans on one path wins 83 to 98%, whichever it is. A tower-focused player wins 39 to 94%.

**A change that works: Board giant `Health` from 3,200 to 2,600.** Spread, hard, 65% garage, normal enemy health, 150 rounds per number (±2 to 4):

| Tower-focused | 3,200 (today) | 2,600 | 2,100 |
|---|---:|---:|---:|
| All four crowd paths | 66% | **85%** | 86% |
| Free choice | 87% | 94% | 95% |
| Only Pressure | 99% | 99% | 97% |

- Players who also drive a lot barely notice (93 to 95% with crowd paths).
- Going below 2,600 adds nothing more.
- Medium and the other maps weren't tested with this change. It also makes hard a bit easier for everyone, so check it together with the new walking rules.

### 1.2 Lightning link is a wasted slot

Each weapon was given at level 3 on wave 6. "None" is the same round without a gift.

| New buggy, hard | Repo sim (390 rounds, ±2.4) | Spread (about 215 rounds, ±3) |
|---|---:|---:|
| None | 53% | 60% |
| **Lightning link** | **51%** | **63%** |
| Next weakest | Meteor landing 56%, Fire trail 56% | Meteor landing 67%, Sunscreen 68% |
| Strongest | Flamingo 74%, Saw wheels 73%, Seagulls 72%, Beach ball 72% | Seagulls 85%, Beach ball 78%, Tornado 77%, Bubble blower 77% |

- **Lightning link** is the only weapon that adds nothing in both. It needs a tower nearby and only hits people standing on the line. It should get worse still when surfers don't share a road.
- **Storm grid**, its super weapon, isn't clearly better than its two parts either (1.4).
- **Seagull swarm and beach ball** are near the top in both. They find their own targets, so they'll stay strong when enemies roam.
- **Saw wheels and Flamingo** are at the top in the repo sim, but only average when surfers spread (70% and 72%). They need a crowd beside the car.

### 1.3 Two effects hardly help, and some do nothing for their own weapon

Each effect at level 3 from the start:

| Effect | Repo sim (390 rounds, ±2.4) | Spread (about 215 rounds, ±3) |
|---|---:|---:|
| *None* | *53%* | *60%* |
| More at once | 71% | 84% |
| Bigger area | 63% | 83% |
| Faster firing | 65% | 82% |
| Bounce | 61% | 78% |
| Lucky | 75% | 77% |
| Speed is power | 64% | 77% |
| Air time | 61% | 73% |
| Magnet | 58% | 72% |
| Critical hits | 67% | 71% |
| Giant mode | 64% | 70% |
| Armor | 72% | 69% |
| Longer lasting | 60% | 66% |
| Last stand | 60% | 65% |
| **Big tank** | **53%** | **65%** |
| **Chain reaction** | **57%** | **64%** |

- **Big tank and Chain reaction** are at the bottom in both, within the noise of nothing at all. For Big tank that may be unfair: more boost is fun, and the simulated car doesn't really drive.
- **More at once** is at or near the top in both, but not a must-have: banning it costs 5 points.
- **Armor** is only strong where the sim wrecks too many cars. **Bigger area** gains most from spreading.

This matters more now that every maxed weapon evolves with the effect it needs for its merge. These effects add **no damage** to the weapon they belong to (bench: one weapon at level 5 against a steady crowd, 10 runs):

| Weapon | Effect it needs | Level 1 | Level 3 | Why |
|---|---|---:|---:|---|
| Beach ball, Pinball | Bounce | 0% | 0% | The game's code skips Bounce for every ball hit (`bAlone` in `ArsenalWeapons.cpp:224`, checked in `Arsenal.cpp:351`). The sim does the same |
| UFO, Black hole drain, Alien abduction | Magnet | 0% | 0% | Magnet only picks up XP |
| Roof tower, Ghost army | Longer lasting | 0 to 1% | 0% | Nothing in them lasts |
| Storm grid | Bounce | 0% | 0% | No gain, a small loss within the noise |
| Giant octopus, Kraken | Giant mode | 0% or less | 0 to 6% | |
| Loud speakers | Bigger area | 2% | 11% | Weak rather than useless |

The plan in [weapon-evolutions.md](../weapon-evolutions.md) gives each of these a new ability instead of more damage, which fixes the feeling at the moment of evolving. It doesn't fix the levels before that: a player who carries Bounce for a beach ball gets nothing from it until the ball is at level 5. **Simple fix:** let Bounce give balls one more jump per level, and let Magnet widen the pull of the drain and the UFO.

At the other end, Tornado drift with More at once gains 271% at level 3, Meteor landing with Air time 206%, and the shark pack with More at once 189%.

### 1.4 Merging adds less than it should

Same player from wave 9, once with both parts at level 5 and once with the super weapon in their place. A super weapon also frees a slot, so it should clearly win.

| Super weapon | Both runs together | Repo sim (±3.8) | Spread (±4.8) |
|---|---:|---:|---:|
| Pinball | **+11 ±3** | +16 | +3 |
| Fire tornado | **+10 ±3** | +15 | +1 |
| Tsunami | **+8 ±3** | +9 | +7 |
| Ghost army | **+8 ±3** | +8 | +7 |
| Meteor shower | +6 ±3 | +4 | +9 |
| Kraken | +5 ±3 | +3 | +8 |
| Sharknado | +5 ±3 | +3 | +7 |
| Nuclear ducks | +4 ±3 | +1 | +10 |
| Slip and slide | +2 ±3 | +4 | 0 |
| Crab bombers | +2 ±3 | +5 | -3 |
| Dance floor | +1 ±3 | +5 | -5 |
| **Storm grid** | 0 ±3 | -4 | +6 |
| **Alien abduction** | 0 ±3 | -1 | +1 |
| **Flamingo blender** | -1 ±3 | 0 | -3 |

- The numbers are points of winning gained by merging. 300 rounds per side in the repo sim, 180 in the spread one. Nobody carried the effect the pair needs, so both sides are equal.
- **On average a merge adds only 3 to 5 points,** although it's meant to be the biggest moment of a round. Only the top four are clearly better than their two parts.
- The bottom six show no clear gain. For one single super weapon that isn't proof, but together they're worth making stronger.
- Now that weapons will also evolve *before* they merge, the parts get stronger and this gap gets smaller still. So the super weapons need more than they have today.

### 1.5 Suspension and tires first gives nothing

Hard, coast, repo sim, points spent on one thing (a new buggy wins 54%):

| Points | Engine | Armor | Tires | Suspension | Cheapest first |
|---:|---:|---:|---:|---:|---:|
| 800 | 68% | 57% | 50% | 52% | 68% |
| 2,500 | 70% | 62% | 53% | 52% | 77% |

- Engine levels 5 to 7 cost 1,700 points and add about 2 points of winning.
- Everything evens out at 5,000 points (76 to 80%).
- The docs already call tires and suspension a choice for fun. But the game doesn't say so, and a beginner who buys them first has spent several rounds' pay on nothing they can win with. One honest line in the garage would do.
- The simulated car doesn't really drive, so better handling may be worth more to a person.

### 1.6 Tier 6 is what towers are about

- Stopping all towers at tier 5 instead of 6 costs 13 to 40 points. Stopping at tier 3 wins 9 to 18%.
- Never paying for upgrades costs 10 (repo sim) to 23 points (game-like). Always paying is as good as deciding each time, so "pay or wait" isn't a real choice yet.
- Up to about 9 towers, each one helps (repo sim, mixed: 1 tower 37%, 3 towers 62%, 5 towers 85%, 9 towers 91%). After that, nothing.

### 1.7 XP has no use late in a round

Players who don't build finish with 2,000 to 5,000 XP they can't spend. Even normal players end with about 300. A small thing to buy at the end would help car-focused players most, for example a tank repair.

### 1.8 No way to win without playing

- **Towers only, car parked:** 0 to 2% everywhere. Good.
- **No towers at all:** easy 29 to 59%, medium 6 to 27%, hard 1 to 7%. The docs say 10% for medium. With a full garage it's 24 to 27%, which is still fine.
- **The five cars** are close with a 65% or full garage. The motorcycle is the weakest, 74% against 86 to 92% on hard with a 65% garage. The tow truck is the best car to start with (64% against 46 to 53%).
- **Single effects:** banning any one of them moves wins by 5 points at most, so none is a must-have.

### 1.9 Things in the tables that the game ignores

Found by reading the C++. Someone who tunes these numbers sees no change in the game:

- **Everything starting with `Drag` and everything starting with `Lure`** in `cars.csv`.
- **Jumping near a kite doesn't bring it down,** although `data/README.md` says so.

---

## 2. Depends on roads, so measure it again

| What | Today | Why it will change |
|---|---|---|
| **Everything about reach:** fire trail, sunscreen, frost, saw wheels, flamingo, Storm, Flood | See 1.2 | They live from crowds in a line. Fire trail and sunscreen were already weak |
| **Health per wave** | Coast waves 10, 12 and 14 have 2.3 to 2.4 times the health of the wave before, and waves 11 and 13 only 1.05 to 1.1 times. In the 5-wave version, wave 3 has 8 times the health of wave 2 | Not a matter of roads, but how hard it feels is |
| **Geese** | In the repo sim, nearly all wrecks of a new buggy come on goose waves (coast 6, 11, 13, Redwater 9 and 13 with 16 to 17%). In the game-like one they hardly ever hit a moving car | Goose damage was tuned with the sim's rule. If the game gets fixed so they do hit a moving car, these spikes can come back |
| **Kites** | Most of the tank damage from wave 5 on | They follow the line of a road too, but aren't held to its width. If they may fly straight to the tank, they get there sooner, and they're already the biggest danger to it |
| **The easy start** | Coast waves 1 to 4 never touch the tank, about 4.5 minutes | Roaming surfers may change that |
| **Maps** | Dam is the hardest: hard with a new buggy wins 16% (repo sim) or 49% (game-like) | Each map's number of roads means less |
| **Where to build** | Towers near a road | `site()` in the sim only knows distance to roads |

---

## 3. Fix the simulation before trusting new numbers

**The simulation is probably too hard.** The first line below matters more than any number in the tables.

| Hard, new buggy | Repo sim | Game-like |
|---|---:|---:|
| Coast | 51% | 85% |
| Redwater | 40% | 72% |
| Dam | 16% | 49% |

360 rounds per number in the repo sim, 180 in the game-like one, up to ±4. The game-like version comes from reading the C++ and wasn't compared with many real rounds. The few that exist had 133 to 195 car damage on medium, against 119 in the game-like version and 275 in the repo sim.

1. **Hits on the car.** In the game a swing lands up to 0.6 s after it starts, and misses if the car has left or is in the air. In the sim it always hits.
2. **Pushes and rams** knock surfers down for a moment in the game, not in the sim.
3. **Kites** are brought down by a jump in the sim, not in the game. That makes the sim too easy on the tank.
4. **Fire rates are rounded up to 0.25 s.** So Faster firing level 1 is worth exactly nothing for sharks, fire trail, Tsunami, Kraken and seagulls in the sim.
5. **No break between waves.** Real players heal, collect and repair. Adding it takes a new buggy from 50 to 62%.
6. **How players drive decides more than most weapons.** When mixed players stay near their towers, a new buggy on hard wins 91%. When they always chase, 32% (150 rounds each).
7. **Too few rounds.** Tables made from 24 to 40 rounds can be off by 10 points between two rows. Use at least 300. Using the same seeds for both sides doesn't help.
8. **`gift.mjs` stops the gifted weapon from levelling,** so the weapon table in `docs/balance.md` can undervalue weapons that grow late.

Not checked: real driving, animation lengths, the five new towers in the C++, and why real rounds take longer and the buggy does a smaller share of the damage (24 to 35%) than in any version of the sim.

---

## 4. Pacing of the first rounds

96 save games in the game-like version, 24 for each kind of player, 9 hours each. That's 11 to 16 rounds, because a round with some endless waves takes about 33 minutes. So this covers the first 13 rounds or so, not 20. All of it is played with today's rules on roads.

| | Beginner | Average | Good | Only plays easy at first |
|---|---:|---:|---:|---:|
| Garage levels bought after round 1 | 11 | 12 | 11 | 10 |
| Garage levels before round 6 | 21 | 22 | 22 | 14 |
| Garage levels before round 12 | 26 | 26 | 26 | 22 |
| First win on hard | round 3 | round 3 | round 3 | none |
| Dam, the last map, opens by | round 4 | round 4 | round 4 | round 12 |
| Dam won on hard | round 8 | round 7 to 8 | round 7 | none |
| First new car after | 2.4 h | 2.5 h | 2.4 h | 4.4 h |

Rounds are medians, levels are averages.

1. **One evening buys 11 garage levels at once.** The first win pays about 900 points, and the first levels cost 40 to 200. After that it's 1 to 5 per evening. Eleven small choices in a row are hard to feel one by one. Smaller early pay or fewer, bigger first levels would spread that out.
2. **The hardest thing in the game is beaten in round 7 or 8,** after 4 to 5 hours. From then on there's about one new thing per evening, down from 3 to 5 in the first four evenings.
3. **Skill hardly matters.** The beginner wins 92% of first rounds on medium and gets everything at the same speed as the good player. The good one wins more, but not by much (81% against 65% in rounds 6 and 7). The skill setting mostly changes how well they drive and choose, so real people will differ more.
4. **Someone who stays on easy hits a gap.** In evenings 4 to 6 they buy almost nothing, because they save for the first car. Five of 24 never saw Dam.

---

## What to do, in order

1. **Copy the game's hit rule into the sim** before tuning anything for roaming enemies.
2. **Lower the Board giant's health to about 2,600,** or give crowd paths a way to hurt a boss. Test with "all four crowd paths", tower-focused.
3. **Rework Lightning link.** It needs a new job more than a bigger number.
4. **Make Bounce and Magnet do something** for the weapons that need them.
5. **Make super weapons clearly stronger than two evolved weapons,** starting with the bottom six in 1.4.
