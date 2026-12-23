# What players hate and love in games like ours

**Research, 23 December 2026.** The ideas in it are suggestions, not decisions. **[decisions.md](../decisions.md) wins** wherever this says something else.

**Since then:** saving between waves is being built in [pull request 107](https://github.com/ebrardushullovcii/wipeoutbuggy/pull/107). Reviewers' names are left out on purpose.

## The short version

- **Our mix looks promising.** People love running enemies over, and the few who played a car with towers liked it.
- **The most common complaint is sameness.** At least 120 of 1,892 reviews say every run feels alike or one build is always best.
- **Our two biggest risks come from our own plans.** Enemies from every side can make tower placement pointless, and huge weapon effects can hide the enemies.
- **Three things have no plan yet:** keeping your own effects from hiding enemies, stopping a round halfway without losing it, and keeping jokes from repeating.
- **Balancing is off for now.** So each fix below says whether it can be done today or belongs to later balancing.

| # | Risk | Where we stand | Small fix or test | When |
|---:|---|---|---|---|
| 1 | Enemies come from everywhere, so tower placement stops mattering | At risk | Ask one question while playing: where would you put the next tower, and why? | Now |
| 2 | Your own weapons hide the enemies, so losing feels unfair | Missing | Draw enemy attacks on top, and add a slider for your own effects | Now |
| 3 | Every round feels the same | At risk | Write down the final weapons of 20 rounds and compare | Later |
| 4 | The late game plays itself | Partly solved | Park the car for 30 seconds in wave 12 | Now |
| 5 | You can't stop a round and continue it tomorrow | Missing | Save between waves | Now |
| 6 | You're too busy driving to see the towers work | At risk | Show each wave's best tower at work for a moment | Now |
| 7 | The car or the towers feel useless | At risk | Three real rounds per play style, with the damage share at the end | Later |
| 8 | A race you must win, against rivals who cheat | At risk | No hidden boost for rivals. Count tries until the first win | Now |
| 9 | Bad luck decides the final boss | Mostly solved | Always offer one strong single-target weapon before the boss | Later |
| 10 | Jokes and voice lines repeat | Missing | No line twice within three waves, and a volume slider for talking | Now |

The order is my judgment. It weighs how often players complain, how close the game is to ours, and how open the point still is here. It is not a ranking by count.

## How I looked

- **1,892 full Steam reviews of 33 games,** 924 negative and 968 positive. Up to 30 top-rated of each kind per game.
- **Steam forum threads** on the same points, and user reviews on Metacritic, OpenCritic and GOG for a first overview.
- **Counts are minimums.** I searched for words and then read the matches by hand. Someone who says it in unusual words is missed.
- **Half the sample is negative on purpose.** So "24 of 60" does not mean 40% of all players.
- **Every quote was checked word for word** against the saved page. Only line breaks and double spaces were tidied.

In each risk, **What players say** is fact, **Our game** is what our docs, code and test rounds say, and **My idea** is only my suggestion.

## The ten biggest risks

### 1. Enemies come from everywhere, so tower placement stops mattering

**What players say.** At least 15 of 967 reviews of games with towers complain about too many directions or maps that are too open. 11 of them are about Orcs Must Die! Deathtrap, out of 60 for that game. It opened up its maps and limited barricades, and fans of the older games missed their choke points.

> "everything is so wide open, which combined with the changes to the barricade limits means you really can't even set up killboxes anymore"
> Review of [Orcs Must Die! Deathtrap](https://store.steampowered.com/app/2273980), September 6, 2025, 9.3 hours, does not recommend it

> "it is simply tedious to constantly run around the map trying to cover all directions"
> Review of [Orcs Must Die! 2](https://store.steampowered.com/app/201790), January 18, 2014, 7.7 hours, does not recommend it

> "you're guaranteed to take losses because you can't go and defend the other side in time"
> [Kingdom Two Crowns forum thread](https://steamcommunity.com/app/701160/discussions/0/4700161008285336291/), Oct 16, 2024

Not everyone agrees:

> "really do force you to be more creative and tactical with your setups instead of always having that 1 mega kill box"
> Review of [Orcs Must Die! Deathtrap](https://store.steampowered.com/app/2273980), February 10, 2025, 5.4 hours, recommends it

**Our game: at risk.** Enemies leaving the roads and coming from all sides is decided, and some basic ones stay on the road. The plan is that about 75% roam in the end. In the simulation, towers alone almost never win that way (3 to 6%). Two things help: the car can reach any side fast, and you can now build nearly anywhere. That second one also makes placement harder to judge, because the marked good places matter less.

**My idea.** Play one round with 75% roaming and one with 50%, set in F1. Before each wave, ask: "Where would you put the next tower, and why?" If the answer is "anywhere", keep one busy, visible stream per wave.

### 2. Your own weapons hide the enemies, so losing feels unfair

**What players say.** Only 10 of 1,892 reviews mention it, but there are whole forum threads about it for Vampire Survivors, Halls of Torment and Soulstone Survivors. Another 24 reviews complain about sudden deaths or sudden jumps in difficulty.

> "the effects from the weapons are so big and various that i literally can't see anything in the actual map lol"
> [Vampire Survivors forum thread](https://steamcommunity.com/app/1794680/discussions/0/505068966120577137/), Feb 14, 2025

> "runs ending not because I made a mistake, but because I literally could not see the incoming attacks through my own attack fx"
> [Soulstone Survivors forum thread](https://steamcommunity.com/app/2066020/discussions/0/3591086730691827584/), Nov 23, 2022

> "The enemies projectiles should be the most prominent thing on the screen, not your own."
> [Halls of Torment forum thread](https://steamcommunity.com/app/2218750/discussions/0/3943524980060853193/), Nov 5, 2023

> "You will routinely take damage from running into enemies that have never been visible on your screen."
> Review of [Deep Rock Galactic: Survivor](https://store.steampowered.com/app/2321470), October 30, 2025, 200.5 hours, does not recommend it

**Our game: missing.** Weapons should get "huge and dramatic near the end", with more than 200 enemies on screen. We also decided not to warn about anything near the car, because noticing it is part of the skill. That is only fair if you can see it. I found no rule and no setting for this. The new, farther camera may help a little.

**My idea.** Two parts. Enemy attacks and the surfers who hunt the car always show through your own effects. And one F1 line, "My effects", from 30% to 100%. Test it with a still picture of wave 14 with three merged weapons: can someone find everybody who's attacking the car within two seconds?

### 3. Every round feels the same

**What players say.** This is the most common complaint: at least 120 of 1,892. Mad Max has 21, FUMES 11, Deathtrap 10 and Dome Keeper 10.

> "8 runs in and they've all felt nearly the same."
> Review of [Rogue Shift](https://store.steampowered.com/app/1712100), February 24, 2026, 9.4 hours, does not recommend it

> "it's literally the exact same thing on every single island"
> Review of [Kingdom Two Crowns](https://store.steampowered.com/app/701160), October 31, 2025, 11.4 hours, does not recommend it

> "there are no weird build around rare drops that significantly change things"
> Review of [Rogue Tower](https://store.steampowered.com/app/1843760), February 3, 2022, 33.7 hours, does not recommend it

**Our game: at risk, with a strong base.** 27 weapons, merges, crazy mini evolutions, three maps and waves with a theme are what these players ask for. The danger is in the loot. Weapons you own come up four times as often, and parts of a merge three to six times as often. That makes merges reliable, but it can lead to the same merges every round.

**My idea.** Write down the final weapons of 20 rounds. If one merge shows up in more than a quarter of them, lower its chance a little. That's balancing, so it can wait. Logging the builds can start now.

### 4. The late game plays itself

**What players say.** At least 23 of 446 reviews of survivors-likes, 15 of them among the 60 for Vampire Survivors.

> "you spend nearly half the time literally just standing around waiting for the clock"
> Review of [Vampire Survivors](https://store.steampowered.com/app/1794680), May 24, 2022, 54.0 hours, does not recommend it

> "Just stand still for the last 5-6 minutes and collect everything around you quickly after the boss is defeated."
> Review of [Driveloop](https://store.steampowered.com/app/3183730), September 30, 2026, 7.3 hours, does not recommend it

> "the game borderline plays itself for 20-30 mins"
> Review of [Halls of Torment](https://store.steampowered.com/app/2218750), September 27, 2024, 17.0 hours, does not recommend it

**Our game: partly solved.** You start each wave yourself, so nobody waits for a clock. In the simulation a parked car never wins. But in our first three measured real rounds, the tank lost no health at all from wave 10 to 15.

**My idea.** In wave 12, let go of everything for 30 seconds. It should clearly hurt. If nothing happens, the end needs more surfers that go after the car.

### 5. You can't stop a round and continue it tomorrow

**What players say.** At least 21 reviews say a run is too long, 8 of them about Halls of Torment with its 30-minute runs. Another 10 miss saving in the middle of a run.

> "There is no mid-run save option. I have kids and sometimes you gotta stop playing but it hurts to end your successful run because of it."
> Review of [Monsters are Coming](https://store.steampowered.com/app/2934220), July 18, 2026, 9.9 hours, does not recommend it

> "For me 30 minutes was just too long of a play loop."
> Review of [Halls of Torment](https://store.steampowered.com/app/2218750), October 31, 2025, 8.0 hours, does not recommend it

> "needing to redo that first 50 minutes every time I lose the last wave is crazy"
> [Thronefall forum thread](https://steamcommunity.com/app/2239150/discussions/0/3810661765915703621/), Aug 23, 2023

**Our game: missing.** A round takes about 20 minutes, or up to 30 with building breaks. Leaving pays the points for the waves you finished, but the round is gone. I found no save in the middle of a round.

**My idea.** Save between waves, when no enemies are around. That's the easiest moment. Test: quit after wave 7, start the game again, and check that towers, weapons, coins and tank health are the same.

### 6. You're too busy driving to see the towers work

**What players say.** Only 2 of 967, so the evidence is thin. But one of them is about Monsters are Coming, where you fight next to a base full of towers. That's one of the closest games to ours.

> "you're simply too busy to ever pay attention to what it's actually doing for more than 0.1 seconds at a time"
> Review of [Monsters are Coming](https://store.steampowered.com/app/2934220), December 28, 2025, 7.5 hours, does not recommend it

> "You won't have time to watch the traps go off and laugh at the funny ways the orcs die either"
> Review of [Orcs Must Die! Deathtrap](https://store.steampowered.com/app/2273980), February 14, 2025, 5.5 hours, does not recommend it

**Our game: at risk.** We have a minimap, arrows at the screen edge, and a line after each wave that says what got through and what helped most. But the funny tower moments happen far from the car.

**My idea.** After each wave, show the best tower's funniest hit for three seconds, and let people skip it. Test: ask which tower helped most, then compare with the line the game shows.

### 7. The car or the towers feel useless

**What players say.** At least 18 of 967 say the player does all the killing or towers are too weak. Half of them are about Orcs Must Die! 3 (9 of 60), then Sanctum 2 (6 of 60).

> "You will do so much of the killing yourself it just ruins the fun for me. I used to love just watching my awesome trap designs slaughter the orks."
> Review of [Orcs Must Die! 3](https://store.steampowered.com/app/1522820), August 26, 2021, 23.7 hours, does not recommend it

> "the right combination of character and weapon can do more damage than all your towers combined"
> Review of [Sanctum 2](https://store.steampowered.com/app/210770), September 29, 2014, 101.9 hours, does not recommend it

In Thronefall, players argue about it. One says towers are "always being so weak and slow that they never help at all", another calls a tower build "extremely powerful" ([first thread](https://steamcommunity.com/app/2239150/discussions/0/600764291187061703/), [second thread](https://steamcommunity.com/app/2239150/discussions/0/4693405608844238142/)).

**Our game: the goal is decided, the proof is missing.** Playing mostly with the car, mostly with towers or with both should all work. In the simulation all three do. In our first three real rounds the car did only 24 to 35% of the damage, while the simulation says 31 to 64%. So at the moment it's more likely that the car feels weak than the towers.

**My idea.** Three real rounds in each style, with the car's and the towers' share on the end screen. This belongs to later balancing.

### 8. A race you must win, against rivals who cheat

**What players say.** At least 9 of 334 car game reviews complain about rivals who magically catch up: 6 for Gas Guzzlers, 3 for Rogue Shift. The complaint is mostly about unfair rivals, not about races as such.

> "This has got to be the worst case of rubber band AI ever"
> Review of [Gas Guzzlers](https://store.steampowered.com/app/243800), June 2, 2018, 4.3 hours, does not recommend it

> "This was what broke the game for me. Unfair AI."
> Review of [Gas Guzzlers](https://store.steampowered.com/app/243800), August 11, 2018, 6.4 hours, does not recommend it

> "Races that have no combat? I don't see any reason to not just play a better racing game."
> Review of [FUMES](https://store.steampowered.com/app/1920430), July 28, 2025, 3.5 hours, recommends it

**Our game: at risk.** Only a won race opens the next map, and there's no way around it. You can try as often as you like. Our guess is that a brand-new buggy wins about 35% of races. I found nothing in the docs or the code about rivals catching up.

**My idea.** Write down one rule: rivals never get a hidden boost for being behind. Then count how many tries a new player needs with a new buggy. More than three is too many.

### 9. Bad luck decides the final boss

**What players say.** At least 41 of 1,892 say luck decided their run, 14 of them about Brotato.

> "it gets so tedious having a run ruined because you can't get the items or weapons you need"
> Review of [Brotato](https://store.steampowered.com/app/1942280), October 28, 2022, 92.7 hours, does not recommend it

**Our game: mostly solved.** You get one reroll per wave and can ban something. The boss is shown from the start, so you can plan. But the final boss needs strong single-target weapons, and I found nothing that makes sure you're offered one.

**My idea.** If you have no single-target weapon by wave 10, the next offer always has one. Test: 200 simulated rounds, counting how many reach the boss without ever being offered one. That's for later balancing.

### 10. Jokes and voice lines repeat

**What players say.** 9 reviews complain about voices that repeat or talk too much, and 9 about forced or meme humour. In Goat Simulator, 7 of 60 say the joke wears off. On the other side, at least 28 reviews praise the humour of a game.

> "he's got like 10 lines which he says on loop forever"
> [Orcs Must Die! Deathtrap forum thread](https://steamcommunity.com/app/2273980/discussions/0/599643705297609719/), Feb 4, 2025

> "the characters kept saying the same lines over and over hundreds of times"
> Review of [Sanctum](https://store.steampowered.com/app/91600), October 8, 2023, 38.7 hours, does not recommend it

> "The same "jokes" are repeated and they get old fast."
> Review of [Goat Simulator](https://store.steampowered.com/app/265930), September 26, 2014, 15.8 hours, does not recommend it

> "Add an option to remove all the Reddit "humour" from the in game text and I'll change my review from negative to positive"
> Review of [Megabonk](https://store.steampowered.com/app/3405340), September 29, 2025, 50.9 hours, does not recommend it

**Our game: missing, but the start is good.** Max Volume only talks when something changes. I found no rule against repeated lines, and no volume slider for talking.

**My idea.** No line comes back within three waves, and talking gets its own slider next to "Effects". One player asked for exactly that:

> "Would be nice to have character talk as an audio setting. Off/Rare/Frequent/Always or something."
> [Orcs Must Die! Deathtrap forum thread](https://steamcommunity.com/app/2273980/discussions/0/595142878916802764/), Mar 7, 2025

Test: write down every line of one full round and mark the ones that came twice.

## Other points I checked

| What players complain about | How often | Our game |
|---|---|---|
| Upgrades so small you don't feel them, or long grinding | 46 of 446 survivors-likes | **Solved.** Every garage level changes something by at least 6% |
| The car handles badly | 27 of 334 car games, 17 of them Rogue Shift | **Solved.** The owner approved the driving. Check that the weaker new buggy still feels good |
| Waiting, with no speed-up button | 20 of 60 for Rogue Tower | **Mostly solved.** You start each wave yourself |
| Ramming that hurts you, or unclear whom you can ram | 5 of 334 car games | **Solved.** Touching enemies does no damage by itself. Show clearly who's too big to flatten |
| Too few towers or barricades allowed | 9 of 967, almost all Deathtrap and Sanctum 2 | **Solved.** You can build nearly anywhere, up to 35 towers for now |
| Bosses destroy an expensive tower | Single reviews, not counted | **Partly solved.** Towers can be repaired. Make sure you see it coming |

Two examples:

> "I never felt that I had just bought one (or several!) upgrades."
> Review of [Deep Rock Galactic: Survivor](https://store.steampowered.com/app/2321470), November 12, 2026, 141.8 hours, does not recommend it

> "when you ram enemies you also lose health. So what's the point?"
> Review of [Driveloop](https://store.steampowered.com/app/3183730), April 20, 2025, 5.3 hours, does not recommend it

## What players love

- **Running enemies over.** At least 14 of 334 car game reviews praise it.
- **A car with towers.** All 7 reviews of Gears of Glory, the closest game, are positive. That's a tiny sample.
- **Good driving.** 19 of 334 praise it, so it's worth protecting.
- **Humour.** At least 28 reviews like it. The complaint is repetition, not silliness.

> "There's no greater feeling than lining up a bunch of dudes and then turning around and running them all over!"
> Review of [Earl](https://store.steampowered.com/app/2292010), July 18, 2024, 2.7 hours, recommends it

> "speeding through hordes of robots in a van is an absolute blast"
> Review of [Gears of Glory](https://store.steampowered.com/app/3450120), April 9, 2026, 2.1 hours, recommends it

> "Imagine classic Tower Defense with a car, that can shoot enemies too."
> Review of [Gears of Glory](https://store.steampowered.com/app/3450120), April 13, 2026, 3.2 hours, recommends it

## What this can't tell

- **Hardly anyone has played a car with towers.** Only 7 full reviews come from the closest game.
- **Top-rated reviews are not average players.** They're often long-time fans or very disappointed people.
- **English only.** Reddit and Backloggd couldn't be read, so they're missing. Kingdom Rush Origins isn't covered.
- **Some reviews are about old versions** that may have been fixed since.
- **Our own real numbers come from three rounds.** They're a first hint, not proof.
