# The balancing of 23 December

What changed in the numbers, how it was checked and what's still open. The numbers are in pull request 182. Every single one with its old value and the reason is in [balance_before.csv](../data/balance_before.csv), and F1, Balance, switches between old and new while you play.

## In plain words

**It was too easy.** The robot in the real game won 22 of its 24 newest rounds on medium. One tower often held a whole side.

**Now there are three times as many towers.** By the end of a map about 30 stand, almost half of them fully upgraded and the rest at least half. On the car are two to four fully evolved weapons and mostly a merged one. Towers cost less, and every wave pays far more.

**And far more surfers.** A round on the coast has about 18,000 instead of 2,500, with up to 700 on the island at once. **On easy and medium none of them has more health than before.** Instead a single tower does much less, and plain surfers run one and a half times as fast.

**Finishing things pays off.** Kitchen armor now stops 80% of the damage from towers and weapons without upgrades, and nothing from finished ones. So spreading XP over many half towers doesn't work in the later waves, where most surfers wear it.

**You can lose now.** An average player wins about half of the rounds on medium. On hard only a really good plan wins about half.

**Driving and ramming are the same.** Only the crowds changed.

## How it plays now

The game's own code played these rounds, without pictures (the harness in pull request 189). All with a new car, 15 waves that come one after the other. With so few rounds, luck moves a result a lot, so read them as roughly.

| | Player | Won |
|---|---|---:|
| **Easy**, coast | Builds and picks badly | 8 of 8 |
| **Medium**, coast | Average | 7 of 12 |
| Medium, dam | Average | 4 of 8 |
| Medium, Redwater | Average | 3 of 8 |
| Medium, coast | Only builds towers | 1 of 6 |
| Medium, coast | Only drives, no towers | 0 of 6 |
| **Hard**, coast | Very good | 4 of 8 |
| Medium, coast, **the old numbers** | Average | 12 of 12 |

On medium, losses are spread over waves 9 to 15, some by the tank and some by the car. An average player ends the coast with 30 towers, 13 of them finished, and 2 to 3 evolved weapons plus one merged one. The car does 48% of the damage.

**Who holds a side** in waves 8 to 15 on the coast, medium. "Holds" means at least 70% of everybody beaten on one road in one wave:

| | Before | Now |
|---|---:|---:|
| One tower alone | 48% of the sides | 10% |
| The car alone | 10% | 15% |

Before means the old numbers with the same player. Ramming beat less than 1 of 100 surfers in both, so what looks like ramming are the weapons around the car.

## What changed

| | Before | Now | Why |
|---|---|---|---|
| **Surfers in a round:** coast, Redwater, dam | 2,478, 2,555, 2,557 | 17,800, 14,500, 16,700 | The owner's wish: more of them, not tougher ones |
| **Most at once** | 450 | 700 | What the thread for bigger crowds plans with. 1,000 only after a speed test on the PC |
| **Special surfers** (car hunters, tower breakers, melon dads) | | 1.2 to 1.6 times as many, car hunters about as many as before | Three times as many car hunters wrecked the car in wave 4 |
| **Speed** of everybody except bosses and car hunters | | 1.5 times. Car hunters 1.1 times | Crowds hardly ever reached the tank |
| **Roads** all open | In wave 11 | In wave 9, three from wave 6 | Several sides at once |
| **Damage of towers** | | New ones do 5% of before, the upgrades add 1 to 3% of before | Three times as many stand, and one alone shouldn't hold a side |
| **Damage of weapons** | | 1.2 times when new. Full ones hit about as hard as before, but fire a third faster and reach 1.3 times as far | About half of the work belongs to the car |
| **Hit on the car** by a plain surfer | 1.5 | 1.5 | So many come that more would wreck it at once |
| **Bosses** | | Half the health | Goes with the weaker towers |
| **Slowing, pushing, stunning** | Up to 70% slower, 2.5 s rest | Up to 55% slower, 5 s rest | 30 towers froze everybody forever |
| **Chests:** common, rare, epic | 80, 17, 3% | 50, 37, 13% | Four finished weapons by the end |
| **Weapons you already have** come up in chests | 4 times as often as new ones | 8 times | Finished ones instead of six half ones |
| **Easy:** health, bosses, damage, number | 0.75, 0.7, 0.7, 0.9 | 0.3, 0.35, 0.35, 0.6 | Easy stays easy, also for somebody who picks badly |
| **Hard:** health, bosses, damage, number | 1.4, 1.4, 1.15, 1.1 | 1.6, 1.6, 1.7, 1.3 | Only a really good plan should win about half. **Hard is the one place where surfers got tougher,** because no more than 700 fit |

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

**For 30 towers:** building costs 45 to 55 XP, the six upgrades 30, 50, 90, 200, 350 and 600. A finished tower comes to 1,400 instead of 2,510. Wave 1 pays about 210 XP and every wave after it 170 more.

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

## Before it becomes the normal setting

1. **A speed test on the PC** with 700 at once: F1, Balance, "Try the end of a map" starts the last wave with 30 towers. The biggest crowd that was really measured so far is 403, with 96 pictures per second.
2. **A few rounds by the owner.** If medium feels too hard or too easy, F1, Balance has "How many surfers come" and "How hard towers hit".

## Still open

- **Rounds got longer:** about 29 minutes when you win on the coast, because so many surfers have to come through at most 700 at once. The plan says 20. A shorter round needs more at once or fewer in all.
- **The tank is rarely half empty.** It mostly stays nearly full or bursts in one bad wave.
- **Random choices** should win clearly less often than a plan. The simulator is being made fast enough for thousands of rounds, and that decides which towers, paths and weapons get stronger or weaker next.
- **Only four kinds of towers** were played in these rounds, the ones a new player starts with. The other eleven got the same change but no test yet.
- **Nobody has played these numbers in the real game yet.** The robot drives worse than a person in some places and never misclicks in others.
