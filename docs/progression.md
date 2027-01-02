# What opens when, and why to come back

**Decided by the owner:** the first win on a map opens the next one, with no stars on top (2 January 2027, before that it took a won race). Stars open extra towers, cars cost garage points, and every map has four stars (23 December 2026).

The garage costs below use the current game tables. The [original proposal](#original-proposal-for-the-first-10-hours) uses older simulations and includes ideas that have yet to be built.

## Garage costs in the game

The 14 cars for sale cost **36,600 points** in total. Four parts with ten levels each cost 10,440 per car. Across all 16 cars that makes 640 upgrades for 167,040 points, or **203,640 including purchases**. The other two cars have no price. Buying a car does not buy its upgrades.

These are estimates from the game tables, with the Medium example checked by the [shop test](harness.md#earning-and-keeping-rewards). Each row includes the tutorial's 200 points, eight first wins and 14 races. For each race, finish second once and then win, landing three style hits both times. That earns 22 + 292 points per track, or 2,198 points for seven tracks. After the route, replay maps at the same difficulty. Exclude optional chests, stickers, endless and other bonuses. Count full map attempts, including losses, separately from races and the tutorial.

| Map results | Attempts to afford every car | Attempts to afford the entire garage |
|---|---:|---:|
| Medium, alternating a loss after wave 20 and a win | 66 | 404 |
| Easy, every attempt won | 72 | 435 |
| Medium, every attempt won | 47 | 290 |
| Hard, every attempt won | 31 | 192 |

A Medium loss after wave 20 pays 300. A first win pays 915, plus 250 when it opens a map, and a repeat pays 690. After eight pairs of attempts and the races, the player has 13,868 points and 16 stars. Each later pair adds 990. Earning all 30 stickers through merges adds up to 3,000 points, about six attempts at that pace.

**The gap comes after the route.** The last star unlock is at 14 of 32 stars. New saves get at most two towers or slots per round, so delivery can lag behind. With the alternating Medium results and the cheapest cars first, the last four purchases are 7, 7, 7 and 8 attempts apart. A player saving for the last car can go seven attempts without a purchase. At the same pace a single upgrade takes at most two attempts, but after the last car there are still 338 attempts' worth of upgrades. Challenges, records and collecting are optional goals during that stretch.

### One playthrough with the longer races

The harness's good player earned **15,508 points in 5.89 hours of game time**. It bought all 40 levels of the starting car and had 5,068 left. It played the tutorial, won all eight maps on Easy, repeated the first map for five endless waves, then won six of eight first attempts on Medium. It finished the seven races in ten starts. It earned 12 more drivers, 14 stickers, six hats, all 15 regular towers and all eight slots. The longest stretch with no new collection item, route or first win was 17 minutes. This measures the early game only.

The last eight attempts are also a second way to estimate the later pace. Replay those results in the same order, allowing 690 for each repeat win and 408 and 120 for the two losses. That adds 4,668 points per eight attempts, about 584 each. Assume no more optional bonuses or races. At that rate the same player would afford the remaining cars at **73 rounds including the tutorial** after paying for the starting car, and the entire garage at **342 rounds**. The calculation keeps the same 10 races. It extrapolates from a single run and does not predict how often a person will win.

To repeat it, supply all eight levels and the seven longer tracks to `python3 harness/journey.py --player good --shop upgrades --tries 6`. The player keeps its profile between steps, including a mid-round restart. The separate shop test above uses a lower win rate and the same payout rules.

## Original proposal for the first 10 hours

The first five hours are in good shape. In simulation, 90% of the evenings up to hour 5 bring a new map, tower, car, driver, secret or sticker. From hour 5 to 10 it's 63%, and after that about 35%. The rest only bring garage levels.

So the ideas do three things: fill hours 5 to 10, make a new car feel like a reward, and keep people from getting stuck at a race.

**The rule behind the plan:** something new every round up to hour 5, then at least every second round.

## The first 10 hours

For an average player, with about one round every 40 minutes. **Bold** is new. Everything else is already decided or suggested in another doc.

| Hour | About round | What opens |
|---|---:|---|
| 0:10 | First | First garage level, after the [short first round](first-round.md). **15 weapons can come out of chests** |
| 0:45 | 1 | First win: Big Phony (1 star), and the next map |
| 1 | 2 | Redwater, the hermit crab tower (2 stars), the first driver. **6 more weapons** |
| 1:30 | 3 | Kicker (3 stars), second driver |
| 2 | 4 | The dam. **The last 6 weapons, so all 27** |
| 3 | 5 | The motorcycle, **already half upgraded**. 6 stars by now, so 6 extra towers |
| 4 | 7 | Whistler (8 stars), about 6 drivers, **the first tank hat** |
| 5 | 8 | 10 stars, about 7 drivers, **the first step above hard** |
| 6 | 10 | **The first full sticker page and its prize** |
| 7 | 11 | The last tower (11 stars). **The monster truck, if cars get cheaper** *(later, today it's about hour 9)* |
| 8 | 13 | **The second step above hard** |
| 9 | 14 | Eighth driver, eighth sticker |
| 10 | 16 | All 12 stars, **the golden tank hat**. The shopping cart for one in three |

The stars for towers include the five from [new-towers.md](new-towers.md), which are suggestions too.

## The ideas, best first

Ranked by how much they help for how little work.

| | Idea | What to build |
|---:|---|---|
| 1 | No star rule for maps. **Decided** | Nothing, it works that way today |
| 2 | [New cars arrive half upgraded](#2-new-cars-arrive-half-upgraded) | One rule when you buy a car |
| 3 | [Rivals slow down after a lost race](#3-rivals-slow-down-after-a-lost-race) | One number per race in the save |
| 4 | [Sticker pages with prizes, and tank hats](#4-sticker-pages-and-tank-hats) | One screen, nine goals |
| 5 | [Weapons in three groups](#5-weapons-in-three-groups) | One column in `data/weapons.csv` |
| 6 | [Almost there](#6-almost-there) | A small box on the end screen |
| 7 | [Three steps above hard](#7-three-steps-above-hard) | Three rules and a choice before the round |
| 8 | Leave weapons at home: once all 27 are open, switch off up to four merge pairs | A list before the round |
| 9 | Silly secrets with a silly prize, one more per new map | Small each |
| 10 | Cheaper cars and garages for later cars *(later)* | Numbers only |
| 11 | Wave of the week: the same start for everyone, compared with friends only | Needs a shared list |

**Don't build now:** a daily run, a second currency, or more permanent power.

### 2. New cars arrive half upgraded

**Why:** a new car starts at zero today. On the dam on medium, a new buggy wins 43% and one with 26 levels wins 79% ([balance.md](balance.md)). You save for hours, buy a funny car and lose more.

- When you buy a car, it gets **half the garage levels of your best car**, rounded down.
- They're spread over the parts from the cheapest level up, so it can't come with one maxed part.
- It happens once, at the purchase, and gives no points back.

**F1, page Progress:** the share, 0 to 100%, and "Buy this car again".

### 3. Rivals slow down after a lost race

**Why:** when this was written, the race was the only way to the next map. If 35% win a race at first, which is a guess, about 1 in 4 lose three times in a row.

- Each lost race makes the rivals **3% slower, 15% at most**. A win resets it, and every race counts for itself.
- The game never mentions it. You still have to win.

**F1, page Progress:** lost races in a row, and the percentage per loss.

### 4. Sticker pages and tank hats

The [sticker album](proposals.md#f4--a-sticker-album) itself is decided: a sticker and 100 garage points the first time you get a super weapon or merge a pair of towers. **New here are the pages, their prizes and the shadows.**

**Why:** it fills hours 5 to 15. Small sets get finished and long ones don't: on Steam, [61% of Balatro's players](https://steamcommunity.com/stats/2379780/achievements) have seen every Tarot card, but only 6% every voucher.

- **Pages of 6 to 9 stickers:** super weapons, merged towers, and the mini evolutions as extra stickers.
- **A full page gives something to look at,** like a paint job. Never strength.
- **A missing sticker is a shadow.** Once you've used one of its two weapons, it shows both.
- **The hats** and their goals are in [more-surprises.md](more-surprises.md#hats-for-the-water-tank). Four of the nine need nothing else to be built first: the sun hat, the shark fin, the shower cap and the king's crown.
- **The twelfth star** opens nothing today. It could give a golden hat.

**F1, page Progress:** give or take any sticker, full page, any hat.

### 5. Weapons in three groups

**Why:** nobody has to learn 27 weapons at once. The groups are whole merge pairs, so no weapon ever lacks its partner.

| When | Weapons | Merges they allow |
|---|---:|---|
| From the start | 15 | Tsunami, Pinball, Sharknado, Fire tornado, Nuclear ducks, Meteor shower, Ghost army, Flamingo blender |
| After round 2 | 6 more | Storm grid, Slip and slide, Dance floor |
| After round 4 | 6 more | Kraken, Alien abduction, Crab bombers |

- **It counts rounds, not wins,** so losing never holds weapons back.
- A car always brings its own first weapon, whatever the group.
- The end screen shows the six new ones.
- Until all of the first 15 are in the game, open everything that's ready.

**F1, page Loot:** which groups are open.

### 6. Almost there

The end screen shows the three goals you're closest to, each with a bar: the next star reward, a driver's challenge, a car, a sticker page. `UProfile::NextForStars()` already knows the first one.

**F1, page Progress:** "Show the end screen" with the goals of today's save.

### 7. Three steps above hard

For the few who want more. Each one adds something you can see, instead of only bigger numbers:

1. A second halfway boss.
2. Enemies from another map join in.
3. Your car drives without garage upgrades.

- You unlock a step by winning the one before it, starting with hard. Each map has its own.
- **They count for all cars at once,** so nobody repeats the ladder for every car.
- The prize is a new color for a tank hat, never a star.

**F1, page Round:** any step, on any map.

## Why no stars for maps

The owner decided it. The simulation agrees, with 12 save games per line:

| To open the next map | Average player reaches the dam | Easy player reaches the dam |
|---|---:|---:|
| **Won race only** | 2.2 h | 1.9 h |
| Plus 2 stars on this map | 2.2 h | 3.9 h |
| Plus 3 stars on this map | 3.4 h | 9.4 h, and 1 in 12 not within 10 hours |

The easy player here tries medium after 20 garage levels. Someone who never leaves easy gets only two stars per map, so three would lock them out. Plants vs. Zombies 2 had such a rule and [took it out](https://plantsvszombies.wiki.gg/wiki/Plants_vs._Zombies_2/Version_1.7).

**When new maps come, don't raise the stars that towers need.** Someone who only plays easy gets 6 of today's 12 stars, and every new map gives them two more.

## Repeat the numbers

- **Evenings:** `node sim/evenings.mjs 12 average,easy`. For the star rows, change `StarsForMap` in `data/rules.csv` in a copy.
- The simulated player saves for cars in a fixed order and never gets bored. A few friends playing three evenings will tell more.
