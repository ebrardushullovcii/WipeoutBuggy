# One proposal for the balancing

Two teams worked on the balance on 23 December without seeing each other's results. This page puts both together: what each side found, which number is in the game's tables now, and why. The numbers are in pull request 182. Every single one with its old value is in [balance_before.csv](../data/balance_before.csv).

- **Side A** played thousands of whole rounds with simulated players.
- **Side B** measured every weapon and tower on its own, went through 100 real robot rounds and compared with other games. Its report is `docs/second-opinion.md` on the branch `second-opinion`.
- **The owner decides over both.** His newest wish: a round gets harder through many more enemies, not through stronger ones, and waves come one after the other.

## In plain words

**It was too easy.** On medium the real robot won 22 of its 24 newest rounds, and the water tank hardly ever got hurt. Normal crowds simply never arrived there.

**Now many more come.** A round on the coast has about 6,500 enemies instead of 2,500, and from wave 10 on around 400 are on the island at once. None of them is tougher than before. Big enemies and bosses stay rare.

**You can lose now.** In simulated rounds an average player with a new car wins about 7 of 10 on medium, 3 of 10 on hard and nearly always on easy. Before, it was 97, 83 and 100 of 100.

**Driving and ramming are the same.** A new car still flattens plain surfers. Standing in a crowd hurts more.

**What was unfair is weaker:** the whale (in pull request 184), the storm lightning tower, Cactus hug, melons thrown from out of reach and bosses that knocked out a full tower in one hit. What nobody wanted to pick is stronger: the ramp tower, the other lightning path and the fan's Tailwind.

**Not proven yet:** nobody has played these numbers in the real game, and it has to stay smooth with 400 at once. So the Mac plays them first. If you don't like them, F1, Balance, brings the old ones back while you play.

## Point by point

| Point | Side A | Side B | Taken | Why |
|---|---|---|---|---|
| **How to make it harder** | More surfers, twice as many of them in kitchen armor with twice the health | A smoother rise in health, and on hard more health | 2.6 times as many enemies on the coast, 2.3 times on Redwater and the dam. No surfer has more health than before | The owner's wish. It reaches the same difficulty |
| **Late waves** | Too harmless | Too harmless, waves 14 and 15 took 0 to 0.3% of the tank | About two and a half to three times as many in waves 9 to 15, health as before | Both agree. A smaller jump in health at wave 14 changed nothing in whole rounds |
| **Hard** | Tougher waves are enough | Health 1.55, damage 1.35, 20% more surfers, less starting XP | Health 1.4 and 10% more as before, boss health 1.5, damage 1.25 | With the bigger crowds hard is already at 32 of 100. Side B's step on top would be far too much |
| **Who should win on medium** | Average 50 to 70 of 100, beginners 10 to 35 | Average 65 to 78, beginners 25 to 40 | Average 55 to 75, beginners 10 to 35. Now 73 and 13 | Between both. Beginners are at the low end and have easy, where they win 68 |
| **First waves** | More surfers, some with pool noodles in wave 2 | Ramming costs more speed and health, second road from wave 3 | Side A | Driving stays as it is. The second road early cost another 7 of 100 rounds, mostly from beginners |
| **Whale drop** | Too strong | 26 to 115 damage, 5.5 to 8.5 m | 28 to 250 damage, 5 to 7.5 m, full damage only under her belly | From the thread for the whale, in its own pull request 184 |
| **Meteor landing, UFO, seagulls** | Not looked at | Meteor landing by far the strongest at the end | Smaller blasts and a bit less often | From the same thread, in this pull request |
| **Shark pack** | Not looked at | Falls behind after wave 7. Up to 30 damage | 16, 19 and 22 from level 3 on instead of 13 | Same thread, a smaller step in the same direction |
| **Cactus hug** | Not too strong in whole rounds: 73 of 100 with it, 67 without | 8, 16 and 25% of the enemy's full health instead of 30, 60 and 100% | 12, 22 and 35% | One touch should never take all of a big enemy's health, but it isn't the strongest effect either |
| **Storm lightning tower** | Won 18 points more than the average | 45 to 61% of all tower damage in real rounds | About 30% weaker, its other path stronger | Both agree |
| **Ramp tower** | Won 19 points less with both paths | Balanced | Stronger | Whole rounds count more than damage alone. It throws people around who then come back |
| **Ice beam, water cannon's Pressure** | Average | A third too hot | Unchanged | They only win as often as the others |
| **Lifeguard post, Rescue** | Won 24 points more | Second strongest path of all | Smaller rings, two instead of three | Both agree. It's **still too strong** and not in the game yet |
| **Max Volume, Clamantha, Auntie Ouch, Sublet, Norbert** | The simulation doesn't know them | A few last upgrades far too strong | Side B's caps, a bit softer for some | The only numbers there are. Tank Topps needs a cap in his code, which is still missing |
| **Melon dad** | Four of them could empty the tank | Throws from 80 m, further than any tower reaches | 52 m and 9 instead of 14 damage | One half from each side |
| **Kites** | Four took a fifth of the tank in wave 5 | Three instead of four in wave 5 | Three, and 2 instead of 5 damage | Real rounds showed later that side A saw them as 2.7 times too dangerous. If the Mac finds them harmless, 3 is the next try |
| **Super weapons** | Not looked at | Storm Grid and Ghost army too strong, four others too weak | Nothing yet | Belongs to the thread for weapons. One thing at a time |

## From the research about bosses

| Idea | Taken | Why |
|---|---|---|
| Tiny, the board giant, with 2,600 instead of 3,200 health | No | It helped builds made for crowds by 4 of 100 rounds and nobody else, which can be luck |
| No tower goes from full to broken in one hit | Yes, for every enemy | `TowerHitMost` in `rules.csv`, 60% |
| Three kites in wave 5 | Yes | See above |
| Bosses pause at two thirds and one third of their health, and fall onto the crowd | Fine from here | It hardly changes who wins and makes the fight easier to read. The thread for the bosses' moves decides |
| One last stand for the tank | Not now | Rounds should be possible to lose |
| New: shark rider 1,100 instead of 1,400 health, kite captain 650 instead of 800 | Yes | On Redwater they took more from the tank than everybody else together |

## Before it becomes the normal setting

**Thirty real rounds on the Mac, then one speed test.** Always 15 waves, new car, nothing else switched on, waves nonstop if that's in by then.

| Rounds | Map | Difficulty | Styles |
|---:|---|---|---|
| 12 | Coast | Medium | 4 each of car, mixed and tower with seeds 11 to 14, so they compare with the 12 from before |
| 6 | Redwater | Medium | 2 each |
| 6 | Dam | Medium | 2 each |
| 6 | Coast | Hard | 2 each |

- **11 to 19 of the 24 medium rounds won:** it can become normal.
- **20 or more:** F1, Balance, "How many surfers come" to 120%, and play the 12 on the coast again.
- **10 or fewer:** the same line to 85%.
- **Never more than half of the losses in the same wave.** Otherwise that wave needs a look first.
- **Speed:** the most that was really measured is 403 enemies on Redwater, with 96 pictures per second and 48 in the slowest moments. Measure waves 13 to 15 again there. Only then raise "Most on the map at once" above 400, in steps of 100, as long as the slowest moments stay above 60.

## Still open

- **The tank is still rarely in danger.** Half of the winners end with over 90%. Most losses are a wrecked car.
- **Someone who parks and only builds** wins 18 of 100 on medium. The goal is 5.
- **XP and prices** come from their own thread and are in the same pull request: every wave pays its planned share, so a single surfer pays less than half as much as before.
- **The simulation isn't the game.** It matched the real rounds with the old numbers, but it guesses how people drive.
