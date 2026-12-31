# Balance

**Status:** the numbers for the full 15 waves are ready on both maps, the coast and Redwater, with all five cars. The simulation now drives like the third test version: boost only comes from jumps, flips and drifts, and drifting slows the car down.

The numbers are in [data](../data/README.md) and the simulation is in `sim`. All results come from simulated players, not real ones.

## Newest: the balancing of 23 December

**[balance-proposal.md](balance-proposal.md) has all of it:** about 30 towers by the end of a map, half of the work for the car, up to 700 surfers at once and rounds you can lose. The goals are in [balance-goals.md](balance-goals.md), every changed number with its old value and reason in [balance_before.csv](../data/balance_before.csv), and F1 switches between both on its page Balance.

**The tables further down are from before this.** They come from the older simulation in `sim`, which is still good for quick comparisons. For whether a round can be won, the harness (`harness` folder, pull request 189) counts, because it runs the game's own code. With numbers in between it won 33 of 100 rounds on medium where `sim` said 73.

## Ski and how to count round difficulty · 31 December

Counted in the harness on `next` (`20726d8df`, after PRs #843 and #873, with 15° sliding and real `DefaultBuggy.ini` surfaces).

- **Ski is right on its Medium goal, so `data/waves.csv` stays untouched.** On 200 fresh seeds per robot (400 Medium rounds: expert + goal builder), current `next` won **52.2 ± 4.9%** (209/400: expert 128/200 = 64.0%, goal builder 81/200 = 40.5%), right beside the 53% target (and **49.1 ± 3.7%** across all 688 Ski Medium rounds pooled). Earlier smaller samples (40/96 = 41.7% and 89/192 = 46.4%) were dragged down by seed and tower-pick luck.
- **Paired W21–30 RubberSurfer swap (not shipped):** replacing a third of Ski's wave 21–30 `RubberSurfer`s (-162) with XP-matched `Surfer` (+244) and `SurferNoodles` (+169, net +251 bodies) cut `RubberSurfer` tank damage by 20% (193 → 154/round) and gave **54.0 ± 4.9%** (216/400, paired diff **+1.8 ± 2.7 pp**). Not needed while `next` is already at 52.2%.
- **Hard on Ski is very tight:** only **3 of 48 (6.2 ± 6.8%)** won on `next` (expert 3/24, goal builder 0/24; 1 of 48 with the swap, -4.2 ± 5.7 pp). Worth a closer look the next time Hard is tuned.
- **PR #843 paired check across all eight maps (1,248 rounds on the 13.7 seeds):** difficulty held steady — Medium **59.0% vs 60.5%** (453 vs 465 of 768, paired diff **-1.6 ± 3.5 pp**; Coast 67.7% vs 69.8%, -2.1 ± 10.0 pp), Hard **16.1% vs 19.8%** (-3.6 ± 6.0 pp), and Easy plus all 16 weak starts won **100%** (288/288). (PR #876's 1,216-round wave 6–9 breaking-waves count is in [numbers-13.md](numbers-13.md#growing-breaking-waves-from-wave-6-to-9).)
- **Lesson for future round counts:**
  - **Measuring an absolute win rate needs at least 200 seeds per robot** (400 rounds across both robots). Blocks of 48 seeds can swing 10–18 points on the exact same binary purely from which three random towers are drawn (for example, on Ski `1.42`, seeds `930000..47` won 55.2% while `930048..95` won 37.5%, and an unlucky 48-seed draw made lower `Tougher` values look harder than `1.42`).
  - **Comparing two versions or balance tweaks must be done in pairs on the exact same seeds**, so tower picks match 1:1 and paired margins stay tight.

## Dustin, the XP vacuum

[Dustin](surprises-code.md#dustin) collects all the XP on the map and a tenth of what had already faded. Average player on medium on the coast, new car, waves that [come by themselves](nonstop-waves.md), 100 simulated rounds each:

| For each round | Without him | With him |
|---|---:|---:|
| XP from kills | 3,219 | 3,271 |
| XP from stars the player picks up | 1,807 | 1,792 |
| XP from Dustin | | **286** |
| He comes, and gets reached | | 2.5 and 2.3 times |
| **Rounds won** | 33 of 100 | 32 of 100 |

**One visit brings about 120 XP, and he makes up about 5% of a round's XP.** He doesn't change how many rounds are won. The balance with many more surfers (pull request 182) pays about three times as much XP. There he brought about 7%, so his numbers fit both.

He brought back half of the faded XP at first. With the many more surfers that would be over 20% of a round's XP, and picking up stars yourself would hardly matter.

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
| **Wins on medium** | **71%** | **89%** | **90%** |
| **Wins on hard** | **50%** | **75%** | **83%** |
| 5 waves, easy | 100% | 100% | 100% |
| 5 waves, medium | 96% | 97% | 98% |
| 5 waves, hard | 75% | 77% | 72% |

On the coast, average player, all three ways to play together. Medium and hard are with 15 weapons, 120 rounds each, so luck moves them by up to 5 points. Easy and the 5 waves are from before. A beginner in a new buggy wins 84% on easy and 54% on medium.

- **The 5-wave version is decided by the towers.** The car hardly matters there, and the small differences are luck.
- **A full buggy doesn't make medium a walkover.** It nearly always wins, but on average a quarter of the tank is gone by the end. Hard is the challenge at that point.

**What stays the same on every buggy:** how fast it answers the steering, flips and drift angles. Brakes and grip on dirt and grass are never worse than today. A new one has less power, but never steers badly.

**It can still make the jumps.** The map's jumps were built for 14 to 20 m/s. A new buggy drives 17 and reaches 20 with boost on grass, so it jumps about as far with boost as today's does without.

### By way of playing

| | Buggy-focused | Mixed | Tower-focused |
|---|---:|---:|---:|
| Medium, new | 75% | 73% | 65% |
| Medium, today | 80% | 95% | 93% |
| Medium, full | 78% | 93% | 100% |
| Hard, new | 53% | 63% | 35% |
| Hard, today | 57% | 85% | 83% |
| Hard, full | 70% | 95% | 83% |

Tower-focused players suffer most from a new car. It picks up less XP because it's slow, and it takes longer to get away from a pack of car hunters.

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

### What counts in a race

*Counted on 30 December with the game's own robots. It replaces [the older numbers](#how-hard-the-races-are) wherever they differ.*

**What was wrong.** Whatever happened before the finish hardly counted, for better or worse: one crash at 70% of the way cost nothing, a lead was worth nothing, and ramming cost more than it brought. A fully upgraded buggy often won less than a new one, because the rivals copied everything you bought. Waiting for somebody who stands still was not the problem: 25 seconds of standing wins about one race in fifty.

**An average player now wins about as often as before in a new buggy, and more often in an upgraded one.** 640 fresh races for each number, none of them used for choosing the settings. "Before" is today's length with the old rivals, 160 races, and 640 for Salt Rush.

| Won, new / upgraded buggy | Before | Today's length | Longer, faster cars |
|---|---:|---:|---:|
| Salt Rush | 49 / 39% | 46 / 67% | 49 / 62% |
| Pipe Dream | 27 / 33% | 26 / 42% | 28 / 44% |
| Down the Drain | 26 / 31% | 21 / 36% | 28 / 48% |
| Abandon Ship | 22 / 40% | 21 / 36% | 27 / 45% |
| Short Cut | 21 / 25% | 25 / 38% | 25 / 35% |
| Final Boarding Call | 46 / 39% | 55 / 68% | 45 / 66% |
| Black Run | 51 / 45% | 55 / 64% | 50 / 61% |

Each number can be 4 points off by chance, and the difference between new and upgraded about 5. The upgraded buggy wins 9 to 21 points more on every track, in both lengths.

- **Upgrades help step by step.** With 2,600 garage points, about a quarter of what all upgrades cost, an average player won 47% on the longer tracks, between 39% new and 52% full. 160 races for each track, before the last change to Salt Rush and Down the Drain.
- **How a longer race goes** in a new buggy (this and the lead below were also counted before that change): in the first third the player drives in place 4 to 5, 38 m behind the first rival. In the middle third it's place 4, in the last third 3 to 4, 24 m behind. The lead changes four to six times in every third.
- **A clear lead holds, a small one doesn't.** On the longer tracks, more than 20 m ahead at 90% of the way wins 71% in a new buggy and 82% in an upgraded one. A smaller lead there wins 57 and 62%. Leading at half distance is worth nothing yet. `ChaseLate` in F1 makes leads safer.
- **A crash costs something but not everything.** On Salt Rush, Pipe Dream and Black Run at today's length, an average player in a new buggy wins 42% without one, 42% with one at 50% of the way, 38% at 70% and 28% at 85%.
- **A ram pays off.** A hit of the player's gains about 5 to 6 m on the rivals around in the next 10 seconds. A robot that rams all the time wins as often as one that never does, 73 and 75%. Before it was 13 points behind.
- **Final Boarding Call:** in a new buggy the plane leaves without the player in 13% of the longer races, in an upgraded one almost never.
- That count used the Buggy in the simulation. The later car comparison below used Unreal too. Neither measured human players.

To measure again: `python3 harness/harness.py run harness/scenarios/races-who-wins.txt` and `races-what-if.txt`, or on GitHub, see [harness.md](harness.md).

### The cars on the longer tracks

On 30 December the average robot finished 560 of 560 races in Unreal with seven rivals. The first 360 checked the repairs and the next 200 tried smaller upgrade advantages and a smaller pace change for the Snow cat. The table uses the runs matching the chosen settings. The Buggy comes from earlier reference runs. Each cell gives wins / starts for a new car, then a fully upgraded one.

| Track | Buggy | Dragster | Bumper car |
|---|---:|---:|---:|
| Salt Rush | 21/40 · 23/40 | 8/20 · 9/20 | 8/20 · 20/40 |
| Pipe Dream | 15/40 · 22/40 | 7/20 · 33/40 | 14/20 · 29/40 |
| Final Boarding Call | 6/10 · 7/10 | 8/20 · see below | 17/20 · 17/20 |

- **Before the repairs** the new Dragster and Bumper car each won 0/5 on Salt Rush and 0/10 at the airport with the same plane timing. The upgraded Dragster won 2/15 and the upgraded Bumper car 0/5 on Salt Rush.
- **The Dragster** turns in sooner and gets extra grip on landing. With the smaller upgrade advantage it needed 1.2 resets per race on Salt Rush and 0.93 on Pipe Dream. Its 33/40 on Pipe Dream still stands out. At the airport the upgraded car won 13/20 before the upgrade advantage was halved. That combination was not run again.
- **The Bumper car** bounces off moving rivals at 30% of the difference in speed. It still wins unusually often on Pipe Dream and at the airport. On Salt Rush the upgraded car won 15/20 with the original upgrade advantage and 20/40 with half of it.
- **On Salt Rush** the Stretch limo won 11/20 · 14/20, the Snow cat 9/20 · 14/20 and the Popcorn harvester 11/20 · 15/20. Before the change they won 4/20 · 6/20, 15/20 · 18/20 and 18/20 · 13/20 respectively.

The target of about 15 percentage points either side of the Buggy is not met on every track. A single result from 20 starts can vary by about 20 points through chance. The tests used different seeds for the comparisons and selected the final settings through race rule overrides. The **Race rivals** page in F1 lets you change them while driving.

### The final sprint

On 31 December the average robot drove long Salt Rush and Pipe Dream in Unreal with seven rivals. Each column below comes from 320 starts, 20 on each course in each of four cars, new and fully upgraded. The 450 m and 225 m versions both move the usual easing earlier. Simply letting leaders loose for 450 m without doing that had cut the Buggy from 41 wins in 80 to 8.

| Result | Sprint off | 450 m | 225 m |
|---|---:|---:|---:|
| Buggy wins out of 80 | 41 | 41 | 40 |
| Dragster wins out of 80 | 41 | 39 | 31 |
| Bumper car wins out of 80 | 48 | 41 | 44 |
| Lawnmower wins out of 80 | 41 | 39 | 39 |
| Median gap when losing | 1.89 s | 7.19 s | 4.11 s |
| Lost by at most two seconds | 84/149 | 10/160 | 27/166 |
| Won from behind with 450 m left | 105/233 | 10/136 | 62/188 |
| Won from 0.5–1.5 s behind with 450 m left | 37/63 | 4/33 | 25/51 |

The shorter sprint keeps a pass possible later. At the 225 m line itself, 146 of 180 leads held and just 2 of 33 drivers about a second behind won. The Dragster won less often with the shorter sprint. Each car and track sample is small, and Unreal can give different results even with the same starting seed. The gaps at the sprint line are estimates between 100 m timing points. Losing margins use the actual finishing times.

Only a win on this course enables the sprint for later races. In 80 simulated first visits to long Salt Rush with the careful driver, Nana Nitro and a new Buggy, 32 of 46 losses were within two seconds without the sprint, against 4 of 43 with it. In F1, switch on **Final sprint: always** to try it on an unwon course. Set **Race rivals → Final sprint** to 0 to compare the earlier finish, or to 450 for the longer sprint. A leader has to spend its own boost and still slows for jumps, bends and hits.

### How hard the races are

*Counted again on 28 December, with the new rule for rivals, see [decisions.md](decisions.md).*

**A good player in the car they have by then wins 53% of the races, 295 of 560.** The target is half to 60%, with tension until the finish. The car is a buggy with the garage points from [numbers-13.md](numbers-13.md).

| Race | Points in the buggy | Good before | Good now | Careful before | Careful now | Lead changes now, last third | Gap at the finish |
|---|---:|---:|---:|---:|---:|---:|---:|
| Salt Rush | 0 | 68% | **51%** | 25% | 19% | 4.5, 1.4 | 1.8 s |
| Pipe Dream | 1,400 | 55% | **45%** | 12% | 8% | 5.1, 1.5 | 2.1 s |
| Down the Drain | 2,600 | 80% | **59%** | 28% | 34% | 6.7, 2.3 | 1.2 s |
| Abandon Ship | 3,800 | 72% | **50%** | 15% | 19% | 7.8, 2.2 | 0.8 s |
| Short Cut | 5,000 | 78% | **68%** | 32% | 16% | 6.4, 1.7 | 1.3 s |
| Final Boarding Call | 6,200 | 50% | **46%** | 15% | 19% | 7.0, 2.4 | 0.5 s |
| Black Run | 7,400 | 70% | **50%** | 40% | 36% | 7.7, 3.2 | 0.6 s |

"Before" is 40 races per driver, "now" is 80 on seeds that weren't used for choosing the numbers. "Careful now" was counted just before the last stretch of five races got a little gentler. The drivers are the game's own robots.

- **Rivals ahead race now.** While the player drives cleanly they go at 95 to 97% of the player's speed, with the old speed settings at 82 to 93%. Short Cut stays at 83%: the player leads most of that race.
- **The nearest one behind is a threat.** It goes at 107 to 119% of the player's speed, before at 101 to 111%. In 80 to 100% of the races somebody passes the player in the second half.
- **No race is decided in the middle.** Whoever leads at half of it wins 12 to 40% of the time. In Short Cut it was 65% before.
- **Seven rivals chasing at full strength can't be beaten.** A good driver won 2 to 28% then. So only the two nearest do.
- **Why it was too easy before:** the help for rivals behind only grew far back, their engines couldn't use it, and everybody slowed down when the player crashed, also those who were about to pass.
- **`RivalPace` is how fast a race's rivals are on its last part,** where the catching up fades out. **`RivalWait`** is how much of the waiting far ahead one race wants. A 0 there counts as 1.
- **80 races can be off by 11 points.** Short Cut was won 49% of the time with nearly the same number.
- **Not checked:** human players and other cars than the buggy.

To measure again: `python3 harness/harness.py run harness/scenarios/races-by-then.txt -n 80`, or in Unreal `.\Test-Race.ps1 -Track BlackRun -Races 10 -Player good -Garage Buggy:7400 -Seed 1100`.

### The plane that left without anybody

**In Final Boarding Call the plane left empty in one race of five, and now it does in about one of 80.** The player wins as often as before.

| 80 races each, new buggy | Plane left empty | Good driver wins | Careful driver wins |
|---|---|---|---|
| Before | 16 (2 good, 14 careful) | 14 of 40 | 4 of 40 |
| Now | 1 (careful) | 16 of 40 | 3 of 40 |

- **Why it happened.** The first car on the runway calls the plane, and from then on it takes 9.4 m/s to reach the door before it closes after 37 seconds. But rivals ahead of the player wait for the player, at 86 to 95% of the player's speed and less while the player is in trouble. That's 8.4 to 9 m/s after a crash, too slow for the plane. So whenever the player was late or crashed near the runway, the rivals in front missed their own flight.
- **It was one in five and not one in ten.** After the door closes, the rivals drive on to the last line, and the first count took those for passengers. The game's own record of who was on board says 16 of 80.
- **What the rivals do now.** They wait as before, as long as they can afford to. Once reaching the door takes 90% of what a rival's car can do (`PlaneHurry`), it stops waiting and drives just fast enough to be there one second before the door closes (`PlaneSpare`). In the races such a rival got on 0.6 to 2.2 seconds before the door closed, and once 5.5.
- **Why the player doesn't lose races to it.** Whoever is on board before the last two seconds is ahead of every rival that stopped waiting. And a rival only stops waiting when it needs nearly all its car has, so a player behind it would need even more. The player was first on board in the last three seconds in 1 of the 80 races before, and such a race can now go to a rival.
- **The one empty plane that's left:** the player crashed right at the door with all seven rivals behind, and none of them got from a crawl to full speed in time.
- **Not checked:** other cars than the new buggy, and human players.

### Does the short cut in Short Cut pay?

**Yes, also on the first pass through standing corn. Nothing was changed.** A robot run had gone into the corn first and come out fourth, so the question was whether the first pass loses.

Seconds from where a short cut leaves the road to where it comes back, for the player with a new buggy:

| | Straight Through | Over the Barn |
|---|---|---|
| Around on the road | 21 to 23 | 21 to 24 |
| Through standing corn, as the first car | 20 to 21 | 16 to 17 |
| Along a lane that lies flat | 14 to 15 | 13 to 15 |

- **The first pass doesn't lose.** At Straight Through it's as fast as the road, and at Over the Barn about 4 seconds faster. The player came out of standing corn about half a place better than they went in.
- **The second lap rewards it.** A flat lane saves 6 to 10 seconds against the road, and one car's pass is enough to open it. That's the gain the sign promises.
- **Going for the short cuts wins more races.** The player won 11 of 20 races when heading for every short cut, and 7 of 20 when staying on the road.
- **What cost places was the robot, not the corn.** The robot that drives the test races often misses the way in. Asked to take Straight Through, it got into standing corn in 4 of 20 tries, and into a lane that lay flat in 11 of 20. A miss at Over the Barn cost about 5 seconds, because it had already left the road. A rival that follows down a lane somebody else opened gains 2 to 3 places, so the car that opens a lane can see others come past behind it. **The robot is repaired since** (24 December): it gave up for good after any spin near the fork, and in a pack hits that spin a car are frequent. Now it picks the short cut up again, gets in 76 times in 80 tries, and heads for standing corn by itself. Robot races on Short Cut from before that had the robot on the road all race, so they say nothing about the short cuts.
- **How it was measured:** 60 races, 7 rivals, a good and a careful driver. In 20 the robot stayed on the road, in 20 it headed for every short cut, and in 20 all lanes lay flat from the start. Few of the tries through standing corn at Straight Through got in, so that number rests on 11 passes.
- **Not checked:** other cars than the new buggy, and human players. A person steers into the corn where the robot gives up, so this needs a test drive before anybody changes the corn.

### Should rivals open lanes, too?

**No. The player would win about 20 points fewer races.** So rivals only take lanes that somebody opened, and the F1 switch for it is gone (31 December).

| Races won by the player | Rivals wait for a lane | Rivals open lanes |
|---|---:|---:|
| Longer track, new Buggy | 53% | 37% |
| Longer track, full Buggy | 68% | 49% |
| Longer track, new Dragster | 52% | 33% |
| Longer track, full Dragster | 67% | 42% |
| Longer track, new Bumper car | 79% | 52% |
| Longer track, full Bumper car | 76% | 49% |
| Usual track, new Buggy | 24% | 14% |

- **Why:** a rival then takes two to four times as many short cuts, while the player's own time hardly changes.
- **Nobody got stuck more often**, and falls stayed about the same.
- **How it was measured:** simulated races with an average driver, 320 per number, with the same seeds for both columns. The other cars on the usual track weren't counted to the end, because the answer was clear by then.

## The five cars

All fully upgraded:

| | Buggy | Motorcycle | Monster truck | Tow truck | Ice cream truck |
|---|---:|---:|---:|---:|---:|
| Top speed | 79 km/h | **90 km/h** | 68 km/h | 71 km/h | 75 km/h |
| With boost | 99 km/h | **104 km/h** | 85 km/h | 91 km/h | 95 km/h |
| Boost lasts | 3.8 s | **4.7 s** | 3.5 s | 3.6 s | 4.3 s |
| Health | 160 | 110 | **225** | 164 | 167 |
| Ramming damage | 18 | 7 | **200** | 90 | 8 |
| Slowed down by sand | 7% | 21% | **not at all** | 5% | 5% |
| Surfers on the harpoon chain | 4 | 4 | 4 | **16** | 4 |
| Music reaches | | | | | **26 m** |
| Picks up XP within | 5 m | 5 m | 6 m | 5 m | **8 m** |
| Price in points | | 2,000 | 3,000 | 4,000 | 5,000 |

**None is a must-have or a dud.** Wins with 15 weapons, normal driving, all three ways to play:

| | Buggy | Motorcycle | Monster truck | Tow truck | Ice cream truck |
|---|---:|---:|---:|---:|---:|
| Medium, new | 70% | 55% | 66% | 68% | 73% |
| Medium, 65% | 92% | 81% | 93% | 92% | 85% |
| Medium, full | 92% | 92% | 93% | 90% | 87% |
| Hard, new | 43% | 39% | 46% | 49% | 48% |
| Hard, 65% | 67% | 76% | 73% | 79% | 77% |
| Hard, full | 81% | 82% | 75% | 81% | 78% |

Each number is 120 rounds, so luck moves it by 3 to 5 points. On easy, the new tow truck wins 93% and the new ice cream truck 94%.

### Why pick which one

- **Buggy:** the best at nothing, but good at everything.
- **Motorcycle: jump, boost and touch nobody.** The fastest, with by far the biggest jumps, and it fills its boost about twice as fast. Ramming ruins it.
- **Monster truck: jump into crowds, or drive right through them.** The toughest, and its meteor landing likes big jumps.
- **Tow truck: carry the crowd away.** Its chain grabs kite surfers and tower breakers first, picks up everyone it touches until it's full, and drops them far from their road. Kite surfers do about a fifth less damage to the tank than with the buggy.
- **Ice cream truck: keep the crowd busy.** Everyone on foot leaves the road and queues behind it without attacking. It drifts well, but it's the worst rammer after the motorcycle.

How they do on hard at 65%, by way of driving:

| | Normal | Lots of jumps | Lots of drifts | Ramming |
|---|---:|---:|---:|---:|
| Buggy | 74% | 82% | 67% | 57% |
| Motorcycle | 67% | 67% | 63% | 47% |
| Monster truck | 73% | 78% | 72% | **69%** |
| Tow truck | 79% | 78% | **83%** | 67% |
| Ice cream truck | 77% | **83%** | 78% | 58% |

The first three rows are from an earlier test with 11 weapons, so compare within a row.

### What dragging and music are worth

Hard, at 65%, with everything else the same:

| | Wins | Damage the car takes each minute |
|---|---:|---:|
| Tow truck | 78% | 10.5 |
| Tow truck with a normal chain | 78% | 17 |
| Ice cream truck | 81% | 12.3 |
| Ice cream truck without music | 74% | 19.4 |

- **You feel it more than you see it in the win rate.** Both take over a third off the damage to the car. The music won 7 points more here, and 5 to 17 in an earlier test. The chain made no difference here and won 4 to 5 points in the test before, which is within luck.
- **The harpoon chain works differently now.** Before, the hook killed most surfers right away, so there was nobody left to drag. Now the hook hurts little and the dragging hurts a lot. On the buggy it adds about 3 points, a bit less than before.

### Which weapons and towers suit the two trucks

- **Towers:** all four work. The water cannon and the freezer are slightly better than the fan and the lightning tower for both, by 2 to 7 points, which is about as much as luck.
- **Tow truck:** weapons that hit everyone close by, because its crowd hangs right behind it. The giant octopus also leads to Kraken, since the truck starts with the harpoon.
- **Ice cream truck:** weapons that need a tight crowd, like whale, meteor or mortar. The disco ball leads to Dance floor, since it starts with the loud speakers.

The advice about weapons comes from how they work. In an earlier test, the coconut mortar helped both trucks most, but the differences were mostly luck.

### A mistake that's fixed

Between the first car upgrades and this version, fans and jumps couldn't bring down flyers in the simulation. For today's and the full buggy on the coast, the win rates changed by no more than luck. For a new one on hard they went up, from 38 to 50%. The tables above for all five cars, the weapons and the super weapons are from before the fix. The fan was probably rated a bit too low.

### Not in these numbers

- **Tricks, tower bonuses and favorite grounds** from the proposals. The cars are balanced without them.
- **How it feels.** None of the four other cars has been driven yet. Whether a truck with 16 surfers behind it is still fun to steer is the first thing to try.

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

## Redwater, the second map

The dunes are windy, so kites come early. The hard rims are made for geese, so there are two stampedes. All numbers are with 15 weapons.

| Wave | Roads | What happens | Most on screen |
|---:|---:|---|---:|
| 1 | 1 | Warm-up on the salt flats | 20 |
| 2 | 1 | More of the same | 27 |
| 3 | 1 | A windy day. The first kites already | 35 |
| 4 | 2 | Second road, first tower breakers | 51 |
| 5 | 2 | The first geese | 51 |
| 6 | 2 | Kites and breakers together | 67 |
| 7 | 3 | Third road, crowd carriers | 83 |
| 8 | 3 | **Kite captain**, the halfway boss | 75 |
| 9 | 3 | Goose stampede | 91 |
| 10 | 3 | Carriers and breakers | 111 |
| 11 | 4 | Fourth road and a kite festival | 143 |
| 12 | 4 | Heavy wave | 174 |
| 13 | 4 | Stampede with air cover | 177 |
| 14 | 4 | Everything at once | 226 |
| 15 | 4 | **Shark rider**, the final boss | 223 |

A round takes about 23 minutes without pauses, like on the coast.

**A bit harder than the coast, especially on hard:**

| Buggy | New | About 14 levels | Today (26 levels) | Full |
|---|---:|---:|---:|---:|
| Easy | 92% | | 99% | |
| Medium | 62% | 82% | 87% | 93% |
| Hard | 38% | 64% | 67% | 68% |

14 levels is about what you have when you first get there.

| At 65% | Buggy | Motorcycle | Monster truck | Tow truck | Ice cream truck |
|---|---:|---:|---:|---:|---:|
| Medium | 87% | 86% | 87% | 93% | 89% |
| Hard | 67% | 69% | 77% | 87% | 67% |

Each number is 90 to 120 rounds, so luck moves it by up to 5 points.

- **The tow truck is the strongest here,** because it pulls kites out of the sky and keeps breakers off the towers. On medium that hardly shows.
- **Tower-focused players have a harder time than on the coast:** 65% on medium and 40% on hard with today's buggy, against 93 and 83%. Tower squares are typically 25 m from the road here and 17 m on the coast, but moving them closer hardly helped. Towers get knocked out more than twice as often, and there's less XP to pick up.
- **The kite captain** changes roads every 14 seconds and is on the ground about a quarter of the time. That needs a fan, the tow truck's chain or a jump right next to him.
- **The shark rider** has 1,400 health as before. He now dives for 3 seconds instead of 4, does 38 instead of 40 damage to the tank, and 40 instead of 50 to a tower when he pops up.
- **The sand hardly matters in a fight.** It covers 40% of the map, but the roads run on hard ground, so cars spend only 4 to 5% of a round on it. Better tires pay off when you explore, not in the waves.

**Not in the simulation:** the cannon, the arches, the mine and the height of the mesas. The extra time in the air is only an estimate from the map's own test drives.

## The giant dam

The last map for now, with the shark rider halfway and the surfer king at the end. It's meant to be the hardest one. Wins of an average player:

| | Medium | Hard |
|---|---:|---:|
| New buggy | 43% | 12% |
| Every part at level 5 | 69% | 40% |
| **Today's buggy** | **79%** | **49%** |
| Full buggy | 87% | 63% |
| *Redwater, today's buggy* | *90%* | *71%* |

Today's buggy has 120 rounds behind each number, the others 75, so differences under about 10 points can be luck.

- **Every car can win it.** Upgraded as far as today's buggy, on medium: monster truck 88%, ice cream truck 85%, tow truck 78%, motorcycle 70%. Those are 60 rounds each.
- **The king ends more rounds than any other wave,** as he should. Only a new buggy on hard mostly loses earlier, often in waves 6 and 11.
- **Close tower squares matter most.** On the first layout, players won 27% on medium. With the same waves and closer squares it was 53%. Shorter roads and the flooded squares made no measurable difference.
- **The round is won when the king falls,** even with surfers left. He reaches his road at second 15 and then needs about 142 seconds to the tank. The whole finale is in [its own plan](../art/map-dam/finale.md).
- **The lake drains** in stages, and each stage opens a road: waves 1, 4, 7 and 11. It falls right after the wave before, so you can already build there while the next wave counts down. 28 of the 35 squares are dry from the start. `FromWave` in `map_sites` says when the others are.
- **King Kelvin** was agreed with whoever is modelling him. He warns with three plunges, then a wave rolls 35 m down his road, and you can jump over it. Hits from behind him, on the pink plug, do double damage. Below a third of his health he gets angry: a wave every 10 seconds instead of 16, and 8 surfers per drop instead of 5.
- **His normal hits are weak on purpose.** He reaches 13 m, so he hits often. With his first numbers, those hits alone decided most lost finales.

## A change to the simulated player

**The simulated player now drives back when the tank is being hit.** Before, they ignored a few kites at the tank if a bigger crowd was somewhere else. How quickly people really react decides a lot, so here are both. Today's buggy, average player:

| Wins | Medium, drives back | Medium, doesn't | Hard, drives back | Hard, doesn't |
|---|---:|---:|---:|---:|
| Coast | 97% | 89% | 86% | 70% |
| Redwater | 90% | 87% | 71% | 64% |
| Giant dam | 79% | 56% | 49% | 27% |

The tables further up are from before this change, so they belong to "doesn't". The giant dam's own table belongs to "drives back".

## The first rounds from the real game

Three rounds on the coast on medium, one for each way of playing, all won by the game's test driver. Three rounds are far too few to change numbers, but they show where the simulation is right and where it isn't.

- **Nearly the same:** XP, number of towers and crowd sizes in each wave, speed, boosting and drifting.
- **Kites hurt the tank more in the game:** 473 and 587 health in two of the three rounds. The simulated player who drives back loses over 400 in at most 5% of rounds, the one who doesn't in up to 43%. The test driver has no rule for driving back, so that fits.
- **The buggy does less of the damage in the game:** 24 to 35%, against 31 to 64% in the simulation. The reason isn't found yet.
- **The buggy gets hit less in the game:** 133 to 195 damage, against 200 to 330. One reason is a bug that keeps car hunters from hitting a moving car. But hunters do only about 12 of that in the simulation, so there must be more.
- **Rounds take longer in the game,** by up to a quarter.

**Are waves 10 to 15 too easy?** The three rounds lost no tank health there. That's normal: in 48 to 83% of simulated rounds it's the same, depending on how you play. Still, nearly all lost rounds are lost in these waves.

## The 5-wave version

It now has loot: 2, 2, 3, 4 and 4 chests in its waves, all four towers, and only basic surfers. It takes about 8 minutes without pauses.

| Wave | Roads | Surfers | Chests | Lasts |
|---:|---:|---:|---:|---:|
| 1 | 1 | 18 | 2 | 1:05 |
| 2 | 1 | 38 | 2 | 1:05 |
| 3 | 2 | 88 | 3 | 1:20 |
| 4 | 3 | 150 | 4 | 1:40 |
| 5 | 4 | 230, then a last rush of 60 | 4 | 2:00 |

- **Why the surfers are tougher now:** with chests and the old health, everyone won every round, even on hard. In waves 2 to 5 they have 13, 33, 54 and 79% more health than before.
- **On medium** players win 93 to 100%, and the tank gets hit in the last wave in 40 to 67% of rounds.
- **On hard** an average player wins 60 to 87%, most often when they focus on the buggy.
- **About 12 chests are opened per round,** 9 when focusing on towers. The buggy does 50 to 60% of the damage. A super weapon is a rare treat in five waves, so try them in the F1 menu.

Each number is 30 to 60 simulated rounds with today's buggy and 11 weapons.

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
| Harpoon chain | 3 | Rubber duck army | 5 |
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

All 126 ways to bring 4 of the 9 towers, 24 rounds each. On average they win 70%.

| Tower | Sets with it | Sets without it | Path A | Path B |
|---|---:|---:|---|---|
| Water cannon | 75% | 67% | Flood 69% | Pressure 84% |
| **Decoy** | 74% | 68% | Superstar 74% | Stuntman 74% |
| Lightning tower | 72% | 69% | Storm 73% | Overcharge 72% |
| Giant fan | 71% | 70% | Hurricane 72% | Tailwind 70% |
| Freezer | 70% | 70% | Blizzard 68% | Ice beam 73% |
| **Lighthouse** | 69% | 71% | Searchlight 66% | Lookout 76% |
| **Whirlpool** | 68% | 72% | Spin cycle 67% | Plughole 70% |
| **Lifeguard post** | 68% | 73% | Beach patrol 60% | Rescue 76% |
| **Ramp tower** | 67% | 73% | Stunt show 72% | Kickboxer 64% |

- **No must-have.** The water cannon and the decoy help most, by 8 and 6 points.
- **No dud.** 24 rounds are mostly luck, so the four best and the four worst sets were played again, 120 rounds each. The best win 70 to 78%, the worst 54 to 67%.
- **Weakest set found:** freezer, giant fan, ramp tower and lifeguard post, with 54%. It has little plain damage.
- **On medium** the sets win 87% on average. Only the water cannon moves that by more than 3 points, by 6.

### One tower in the lead, and one tower alone

The leading tower is built three times as often as three others. 60 rounds each, so 6 points either way are luck.

| Tower | Path A leads | Path B leads | Only this tower |
|---|---:|---:|---:|
| Decoy | 68% | 75% | 58% |
| Whirlpool | 72% | 80% | 57% |
| Ramp tower | 75% | 65% | 42% |
| Lighthouse | 67% | 82% | 30% |
| Lifeguard post | 52% | 83% | 50% |
| Water cannon | 63% | 85% | 70% |
| Freezer | 63% | 75% | 53% |
| Giant fan | 68% | 75% | 38% |
| Lightning tower | 70% | 72% | 65% |

- **The lighthouse is a team player** and weak alone, like the giant fan.
- **Beach patrol is the weakest new path.** If it feels weak in the game too, raise `GuardDamage` first.

### What testing changed

- **Whirlpool, decoy and lifeguards couldn't touch kite surfers** at first, and lost nearly every round alone by wave 7. Now whirlpools and life rings pull kites down, and the decoy fools them.
- **The decoy never had a crowd.** Surfers gave up or were beaten on the way over. Now he attracts them from farther away, they sprint, and their time only starts when they arrive. He also topples toward the biggest bunch instead of always toward the road.
- **The Big Hunk did nothing,** because his own lifeguards stood in front of him. Now he steps right into the crowd.

### Merged towers

Merging costs as much XP (`MergeXp`) as more than two finished towers. So each merged tower was compared with the same two towers plus two more finished ones, in the real game code, against surfers with four times their health. **Every merge now adds clearly more damage than the two extra towers would.** Some examples, 24 December:

| Merged tower | Merging adds | Two more towers add |
|---|---:|---:|
| Frankenfridge | 470% | 130% |
| Snow Globe | 347% | 8% |
| Wacky Walter | 173% | 84% |
| Speed Trap | 136% | 120% |
| Eel of Fortune | 128% | 116% |
| Flume of Doom | 128% | 85% |
| Go With the Flow | 81% | 8% |

Six were too weak for their price before and got stronger: Eel of Fortune, Flume of Doom, Go With the Flow, Speed Trap, Wacky Walter and Snow Globe. Frankenfridge got weaker. None of them was tested in whole endless rounds.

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
- Merging two towers costs 3,500 XP (`MergeXp`) in endless mode.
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

- **Plan for 700 surfers.** No new ones land above that (`MostEnemiesAlive`), but bursting carriers can push it a little higher. Endless mode will get there.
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
| Kite captain (before his flight was fixed) | 82% | 95% |
| Surfer king | not tested | 73% |

The first playtest has the surf van halfway and the board giant at the end. Together they gave 92%.

**Drivers:** 63 to 90% on hard, against 73% without one. That's mostly luck of 60 rounds each. Tina Torque at 90% is the only one that might be too strong.

**Endless:** after a win, players last about 11 to 14 more waves. More in the [proposals](proposals.md#g--endless-mode).

## My choices, not yours

Change any of these if they feel wrong:

- Redwater's waves, and that the waves know their map through `WaveMode`.
- What the races pay, and that a race pays the same on every difficulty.
- The motorcycle earns boost faster than the others, and only the truck is made for ramming.
- A new buggy does 62 km/h instead of 60, because 60 lost too many rounds on medium.
- Today's buggy gets 130 health instead of the 100 in the data so far, and a full one 160. A new one gets 108, because with 100 it only won 57% on medium.
- Tires and suspension cost 40% less than engine and armor.
- Tires also give more boost from drifting, better brakes and corner grip, because sand and mud alone are too rare on the coast.
- Today's buggy has engine and armor at level 7, and suspension and tires at level 6.
- Every car is upgraded separately. The prices are 2,000, 3,000, 4,000 and 5,000 points. The screens show other numbers as placeholders.
- Being dragged hurts, the hook itself hardly does. The tow truck's chain picks up others on the way.
- Surfers who follow the ice cream truck don't attack. They follow for 6 to 11 seconds and then ignore the music for 5.
- The chain is upgraded with the suspension, and the music with the armor.
- No kind of ground ever slows a car below half its speed.
- Paying to fix a knocked-out tower costs a quarter of its build price. Parking next to it takes 3 seconds.
- The drive-thru fully repairs the car in 4 seconds, then needs 40 seconds before it works again.
- The tank looks damaged below 70% health and critical below 35%. It never heals during a round.
- The surf van and board giant are the bosses on the coast.
- How many chests the 5-wave version has, and how much tougher its surfers got for it.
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

The PC needs Node 22 or newer and nothing else. Run these from the repo folder. They use two cores at low priority. `WORKERS=3` uses three, `MAP=Redwater` plays on the second map, `READY=11` or `READY=15` plays with that many weapons whatever the `Ready` column says, `ALL=1` offers all 27, and `CAR=new`, `today`, `full` or levels like `10-0-0-5` pick the car (engine, suspension, tires, armor).

1. `node sim/check-data.mjs` checks that all tables, pictures and sounds fit together, and says how to fix what doesn't. Run it after every edit. With `todo` behind it, it also lists what a row still needs before it can be `Ready`. It includes the rules of `sim/load.mjs`, which every simulation checks when it starts.
2. `node sim/cars.mjs 40` gives the win rates of a new, today's and full buggy. Add `Motorcycle`, `MonsterTruck`, `TowTruck` or `IceCreamTruck` for the others.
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
14. `node sim/evenings.mjs 8 average` plays whole save games evening by evening and shows when what gets unlocked.
15. If the map changes, run `sim/read-map.py` and `sim/read-ground.py` in Blender, then `node sim/import-map.mjs`. Each file starts with the exact command. A new map also needs a row in `maps` and its own waves.
16. `node sim/mixes.mjs` ranks all weapons and effects at once with random mixes. How to read it is in [random-mixes.md](random-mixes.md).

## Next

1. Compare the first real playtest with these numbers, starting with how often surfers hit the buggy.
2. When a new weapon works in the game, set it to `Ready`. To test one before that, use `READY` as above.
3. After the first playtest, compare how often you really flip, drift and boost, and rerun the weapons.
