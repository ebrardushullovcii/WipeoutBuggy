# Arcade driving feel and short races

**Research, 23 December 2026.** Compared with the code on `main` at `0d153cc3` and on the `race` branch at `1303b310`. Everything marked as an idea is a suggestion. **[decisions.md](../decisions.md) wins** wherever this says something else.

**Since then:** `FastFrom` and flattening small surfers are in the game, so check what a fast ram costs today before you change it. Both items sit on LB and RB, so RB no longer drifts.

**The question:** the car's handling is nailed, so what should go around it? Nothing below changes the handling.

**How to read it**
- **Fact** has a link. **(2)** means two sources agree, **(1)** means I have only one.
- **In our game** comes from reading the code and data. I haven't played it, and nothing was built.
- **My idea** is judgment. Every number in it is a starting guess for a slider, not a proven value.
- Web pages were read through a tool that extracts text. Check a quote before publishing it.

## The ranked list

| | Add or test | First numbers | Where it applies | Effort |
|---|---|---|---|---|
| **1** | **Let garage upgrades count in races, and make the leaders wait less obviously** | F1 today: pack 50%, rival speed 105%. Then in code: rivals get 70% of your upgrades | Races | Two sliders, then small |
| **2** | **Make fast rams cheaper than slow ones** | Above 43 km/h: small surfer 3%, ordinary surfer 6% (today 6% and 12% at any speed) | Every wave | Small |
| **3** | **A short free boost after a good drift or a landed flip** | 0.4 s after a 0.9 s drift, 0.8 s after 1.8 s, 0.6 s after a flip | Everywhere | Small to medium |
| **4** | **Feedback that matches the size of the hit** | Small surfer 60 ms light rumble, big ram 220 ms strong. Table below | Everywhere | Small to medium |
| **5** | **Settle the gamepad: car trick on B, look back on the right stick click** | Layout below | Everywhere | Small |
| **6** | **Show how close the race was** | "0.8 seconds behind", restart in under 2 s | Races | Small |
| **7** | **Slipstream behind a rival** | Within 10 m for 2 s gives +5% speed for 1 to 2 s | Races | Medium |
| **8** | **More things beside the usual driving lines on the maps** | One every 4 to 7 m on fast stretches | Maps | Medium, mixed evidence |

Every line needs its own entry in the F1 menu, so you can compare it with today's version while driving.

---

## 1. Races: upgrades should count, and waiting shouldn't show

**In our game**
- Rivals copy the top speed, acceleration and boost speed of the car you bring, **with all its garage upgrades** (`RaceRival.cpp`, `TuneTo`). So a better engine makes all seven rivals faster by the same share. Your upgrades still help with boost length, soft ground and health.
- Rivals then drive at 86% of that speed, and the pack is pulled to a spot 34 m behind you. Rivals ahead lose up to 22%, and rivals behind gain up to 8%.

What that means for an average rival, as a share of your own top speed without boost (my calculation from `race_rules.csv`):

| Where the rival is | Today | Pack 50%, rival speed 105% |
|---|---:|---:|
| 46 m or more ahead | 67% | 82% |
| 20 m ahead | 73% | 87% |
| Beside you | 80% | 90% |
| 34 m behind | 86% | 91% |
| 114 m or more behind | 93% | 94% |

So a leader 46 m ahead drives at two thirds of your speed, which you can probably see. A rival beside you is a fifth slower than you, so the end may not be tense if you drive cleanly. Their boosts and your mistakes shift this.

**Facts**
- The makers of *Pure* rejected ordinary rubber-banding: "It's not fair, and that unfairness is easy to spot." Their rivals changed skill instead of raw speed, aimed for a moving point near the player, and stopped following it for the last 20% of the race. (1, read twice) [Article][pure]
- A reviewer of *Hot Wheels Unleashed* wrote that the rubber-banding "leaves car stats useless". (1) [Review][hwu]
- *SuperTuxKart* also slows rivals who are ahead: on hard, down to 80% of top speed at 50 m. (1, its settings file) [Settings][stk] Ours goes to 67% at 46 m, counting the general 86%.
- *Game AI Pro* advises that the player should take the lead "in the last few hundred meters". (1) [Chapter][gaipro]

**My idea**
1. **Try today, no code:** F1, Race page. Set **How much the pack waits and catches up** to 50% and **How fast the rivals are** to 105%.
2. **Then let upgrades count:** a rival's base speed is a new car's speed plus 70% of your upgrades. With today's buggy that's 19.9 m/s instead of 21, so upgrades give you about 6%.
3. **Fade the help for rivals behind you to zero** over the last fifth, about 385 m. Then nobody gets pushed past you at the line.
4. **Aim for:** 40 to 60% of first tries won, and 85% within three tries. Measure it with `Test-Race.ps1`, then with people. The balance notes guess 35% for a new buggy.

**Already good, leave it**
- 1.6 seconds plus the spin in which nothing else can hurt you, a flying start, and starting over with one key.
- A road at least 20 m wide, so there's room to pass.
- Two shortcuts that save 45 and 49 m. That's 2 to 3 seconds, which is worth it but doesn't decide the race.
- **The length.** 1.9 km takes about 90 to 110 seconds at full speed, plus falls. The record laps for *Mario Kart 8 Deluxe* tracks have a middle value of 1:46. (1) [Records][mk8] The 3 minutes in `docs/balance.md` look too long.

**Winning stays required.** That's the owner's decision. *Mafia*'s remake shows the risk: a reviewer called its forced race of about 8 minutes "too long and unvaried". (1) [Article][mafia] Ours costs under two minutes a try.

## 2. Crowds: fast should be cheap, slow should hurt

**In our game**
- One ram costs 6% of your speed for a small surfer and 12% for an ordinary one (`RamSpeedLoss`), **at any speed**. The owner's rule says that driving fast into small surfers costs only a little.
- Rams never push you below 18 km/h, and at walking pace the car shoves people aside. So the crowd can't trap the car for good, and no extra escape rule is needed.

Speed left when hitting surfers quickly one after another from 79 km/h. The engine wins some of it back between hits, so this is the worst case:

| Surfers hit | Small today (6%) | Ordinary today (12%) | At 3% |
|---:|---:|---:|---:|
| 1 | 74 | 70 | 77 |
| 5 | 58 | 42 | 68 |
| 10 | 43 | 22 | 58 |
| 20 | 23 | 18 (the floor) | 43 |

**Facts**
- *Zombie Driver* does the same thing: "Every zombie you run over with your car slows your car slightly, and the more you hit, the more you slow down." Nitro plows through without slowing. (1 for the quote, 2 for the slowdown) [Review][zd1] [Review][zd2]
- In *Total War: Warhammer II*, a collision depends on relative speed and mass, and a standing formation counts as up to four times heavier. (1, official notes) [Notes][tw]
- *Dying Light: The Following* sells a ramming bar that reduces the speed loss. (1) [Wiki][dl]
- I found no published number for speed lost per body in any game.

**My idea**
- **Above 43 km/h, halve the loss:** 3% for a small surfer and 6% for an ordinary one. That's the speed at which small ones already get flattened (`FastFrom`, 12 m/s). Below it, keep today's numbers.
- **While boosting, take a third off.** Not free, because then you could plow through everything.
- **Big ones stay as they are:** 35% for a tower breaker, 50% for a crowd carrier.
- **F1 slider:** "Speed lost per ram when fast", 0 to 150%.
- It fits the earlier idea of [a little boost for a clean run](driving-and-building.md). Test this one first, because both together may be too much.

## 3. Drifts and landings: a reward you feel right away

**In our game**
- One second of drifting earns 0.11 s of boost in a new buggy, 0.28 s in today's and 0.38 s in a full one.
- A drift also holds you to about three quarters of top speed. The reward goes quietly into the tank, and I found no sign in the code that tells you a drift has paid off. Landings do have a popup and a chime.

**Facts**
- *Mario Kart 8 Deluxe* pays in steps: about 0.9, 1.8 and 2.8 seconds of drifting give 0.5, 1.5 and 2.5 seconds of boost for an average kart. (Charge times 1, calculated. Boost lengths 2, and they differ by about 0.15 s) [Statistics][mkstats] [Mini-Turbo][mkmt]
- *Disney Speedstorm* gives an instant kick **and** fuel after about 1.5 seconds. Players of the beta couldn't tell when it was ready, so the wheels now glow more and more. (1, developers) [Dev diary][speed]
- *Crash Team Racing* gives up to three timed boosts per slide, and longer air time gives a stronger landing boost. (2) [Guide][ctr1] [Guide][ctr2]
- *Mario Kart Wii* accepts the trick button from about 0.2 seconds before the edge to 0.17 after it. (1) [Trick][mkwii]

**My idea**
- **Drift:** 0.4 s of free boost after 0.9 s of drifting, 0.8 s after 1.8 s. It starts when you let go and doesn't use the tank.
- **Landing:** 0.6 s after a clean flip. A bad landing just gets nothing.
- **Show it coming:** wheels start to glow after 0.45 s and pop with a sound at each step.
- **Leave the tank alone,** because boost is meant to fill slowly.
- **If you're boosting all the time,** halve the lengths first.

## 4. Impacts: small hits stay light, big ones land

**In our game**
- The gamepad rumbles for hard landings, and at one fixed strength (55%, 0.12 s) when a hit costs more than 1 health. An ordinary surfer costs 0.4 and a small one 0.15, so **running over surfers doesn't rumble at all**, and I found no camera shake for it either.
- On the race branch, I found no rumble in races.
- Camera shake already grows with the square of the hit, and there are settings for shake and vibration.

**Facts**
- Squaring is the standard trick, so small hits hardly shake and big ones clearly do. (2, both credit the same talk, which I didn't watch) [Example][bevy] [Example][kids]
- *Dynasty Warriors* hardly freezes the picture on a hit, because stopping for each one in a big group would slow the game down. (1, a column by the director of *Smash Bros.*) [Column][sakurai]
- Microsoft's guidelines want shake and vibration to be adjustable, and rumble never to be the only signal. (1 each) [Guideline 117][xag117] [Guideline 110][xag110]

**My idea**

| Event | Low motor | High motor | Length | Camera |
|---|---:|---:|---:|---|
| Small surfer | 0.15 | 0.35 | 60 ms | none |
| Ordinary surfer | 0.25 | 0.35 | 80 ms | tiny |
| Tower breaker, hunter | 0.45 | 0.30 | 120 ms | small |
| Boss, wall, rival | 0.80 | 0.40 | 220 ms | strong |
| Boost starts | 0.30 | 0.50 | 150 ms | as today |

- **Crowds must not buzz:** at most one pulse every 120 ms. After one second of constant hits, fade to 40%.
- **A short freeze of 50 to 80 ms** only for bosses and a rival's wipeout, at most twice a second. Ten freezes of 50 ms a second would stop the game half the time. Check that it doesn't upset the physics.
- **Slow motion** at 30% for about half a second, only when a rival wipes out, and at most every 8 seconds.
- Some gamepads may not notice 60 ms. Try it on a real one.

## 5. Gamepad

**In our game:** B, X and RB all drift in the code. RB goes to items. The car trick and looking back have no button yet, as far as I can see.

**Facts**
- *Burnout Paradise* uses almost our layout: gas RT, brake LT, boost A, handbrake X, look back LB. (1) [Controls][bp]
- *Rocket League* boosts with B and slides with X. (1) [Guide][rl]
- Microsoft asks for full remapping, and for a way to avoid holding a button for long. (1) [Guideline 107][xag107]

**My idea**

| Button | Does |
|---|---|
| RT, LT | Gas, reverse, flips in the air |
| A | Boost |
| X | Brake and drift |
| **B** | **Car trick** |
| LB, RB | Two items, or the race item on LB |
| **Right stick click** | **Look back** |
| Y | Build |
| D-pad up, View, Menu | Back to the road, start the wave, pause |

One thumb can lie across X and A, so you can go straight from a drift into a boost. Try that with real hands. An option to switch boost on instead of holding it would help tired thumbs.

## 6 to 8. Smaller things

- **How close it was:** I didn't find a time gap on the race's lost screen. "0.8 seconds behind" makes people press Again.
- **Slipstream:** I found none in the race code. *SuperTuxKart* asks for 2 seconds within 10 m. (1) [Settings][stk] It helps you pass without items, but it adds speed to your car, so it needs the owner's yes. Do it after number 1.
- **Speed feeling:** the *Burnout 3* team used dense roadside objects. Boost added "only 10% or something" but felt like much more. (1, developers) [Interview][burnout] A review of 9,776 speed estimates is less clear: near trees people judged speed more accurately, and in flat, empty areas they thought they were **faster**. (1) [Study][road] The race track already has posts every 9 m. So this is worth a try on open parts of the maps, but it isn't a sure win.

## Leave these alone

- **The camera.** The view widens from 78 to 94 degrees at speed and 104 with boost. Most *Rocket League* professionals use 110. (2) [Settings][rlcam1] [Settings][rlcam2] It also looks ahead and eases in. Only make sure the calm options stay easy to find.
- **Motion blur for speed.** In five experiments with 68 players of *Split/Second*, blur didn't make the game feel faster. (1) [Paper][blur]
- **How different the cars are.** In a simulator, people noticed speed differences of 2 to 3.5% with engine sound. (1) [Study][jnd] Our new cars differ by up to 29%.

## What I couldn't find

- Real catch-up numbers from Mario Kart, Burnout or Need for Speed.
- Exact camera numbers from any big racing game except *Rocket League*.
- Rumble lengths and strengths from a maker. My table is a guess.
- An ideal length for a race you have to win.
- Anything useful on *Wreckfest* and *Smash Bandits*, which were on the list. They weren't researched properly.

[pure]: https://gamedeveloper.com/design/the-pure-advantage-advanced-racing-game-ai
[hwu]: https://www.newgamenetwork.com/article/2482/hot-wheels-unleashed-review
[stk]: https://git.sdf.org/ilikecats/stk-code_catmod/src/branch/fix_2169/data/stk_config.xml
[gaipro]: https://www.gameaipro.com/GameAIPro/GameAIPro_Chapter38_An_Architecture_Overview_for_AI_in_Racing_Games.pdf
[mk8]: https://mkleaderboards.com/mk8dx/world_records/standard
[mafia]: https://gamesradar.com/mafia-definitive-edition-might-have-fixed-the-infamous-racing-mission-but-its-still-a-massive-pain-in-the-ass
[zd1]: https://worthplaying.com/article/2009/12/8/reviews/70778-pc-review-zombie-driver/
[zd2]: https://www.gamewatcher.com/zombie-driver-hd/review
[tw]: https://totalwar.com/?p=15220
[dl]: https://dyinglight.wiki.gg/wiki/Ramming_Bar
[mkstats]: https://mariowiki.com/Mario_Kart_8_Deluxe_in-game_statistics
[mkmt]: https://www.mariowiki.com/Mini-Turbo
[speed]: https://disneyspeedstorm.com/news/disney-speedstorm-dev-diary-drift-mechanics
[ctr1]: https://www.powerpyx.com/crash-team-racing-nitro-fueled-boost-mechanics-explained/
[ctr2]: https://gamesatlas.com/crash-team-racing/features/advanced-turbo-and-boosting-guide-for-crash-team-racing-nitro-fueled
[mkwii]: https://wiki.mkwtas.com/wiki/Trick
[bevy]: https://bevy.org/examples/camera/2d-screen-shake/
[kids]: https://kidscancode.org/godot_recipes/3.x/2d/screen_shake/
[sakurai]: https://sourcegaming.info/2015/11/11/thoughts-on-hitstop-sakurais-famitsu-column-vol-490-1/
[xag117]: https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/117
[xag110]: https://devdocs.xbox.com/build/game-principles/accessibility/xag-deep-dives/xag-110-haptic-feedback
[xag107]: https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/107
[bp]: https://strategywiki.org/wiki/Burnout_Paradise/Controls
[rl]: https://www.scufgaming.com/ww/sv/gaming/games/rocket-league/getting-started-rocket-league-game-guide/
[burnout]: https://blog.playstation.com/archive/2017/08/31/classic-levels-deconstructed-burnout-3-takedowns-blistering-alpine-track
[road]: https://ojs.cvut.cz/ojs/index.php/APP/article/view/10633
[rlcam1]: https://dotesports.com/rocket-league/news/best-rocket-league-camera-settings
[rlcam2]: https://www.esports.net/wiki/guides/best-camera-setting-rocket-league/
[blur]: https://people.csail.mit.edu/lavanya/PDF/sharanetal13_MIG.pdf
[jnd]: https://arxiv.org/pdf/2607.19023
