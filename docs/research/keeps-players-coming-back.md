# What keeps players coming back

**Research, 23 December 2026,** checked against `main` that evening. It's the background to [progression.md](../progression.md), which has the plan to build from: the first 10 hours, the ranked ideas and the numbers. **[decisions.md](../decisions.md) wins** wherever this says something else.

**Settled since:** only the won race opens the next map, with no stars on top.

**How to read it**
- **Fact** has a link. **✔✔** means two independent places say it. The others have one.
- **My idea** is judgment, not something a source says.
- **Simulated** means the project's own simulated players, not people. How often they win a race (35% in a new car) is a guess inside that simulation.
- I read web pages through a tool that summarizes them. Check a quote on its page before using it in public.
- **The owner wants no balancing for now.** So everything below that's only a number (prices, percentages) is marked *later*. The rules don't have to wait.

## The short answer

**The first five hours are already in good shape. Hours 5 to 10 get thin, and new cars feel like a step back.** In simulation, 9 of 10 evenings bring something new up to hour 5, then only 6 of 10.

**The five things to do first**

1. **Open maps with the won race only. No stars on top.** A star rule barely touches average players and stops the weaker ones for hours.
2. **Give every new car a head start:** it arrives with half the garage levels of your best car.
3. **Help quietly after a lost race:** the rivals get a little slower each time. You still have to win.
4. **Fill hours 5 to 10** with a sticker album in small pages, a prize for each full page, and the tank hats that are already planned.
5. **Bring in the 27 weapons in three groups** during the first rounds, win or lose, so a new player isn't hit with all of them at once.

## Stars and maps

**Keep the four stars per map. Don't ask for stars to open a map.**

**Simulated,** 12 save games per line, first 10 hours:

| To open the next map | Average player reaches the dam | Easy player reaches the dam |
|---|---:|---:|
| **Won race only** | 2.2 h | **1.9 h** |
| Plus 2 stars on this map | 2.2 h | 3.9 h |
| Plus 3 stars on this map | 3.4 h | **9.4 h**, and 1 in 12 not within 10 hours |

To repeat it, change `Amount` in the two `Race` rows of `data/unlocks.csv` and run `node sim/evenings.mjs 12 average,easy`. I did that in a copy, so nothing in the project changed.

The "easy player" plays easy and only tries medium after 20 garage levels. The owner decided that somebody who only plays easy can reach the dam. **With 3 stars that's impossible for someone who never leaves easy,** because easy and endless give only 2 stars per map.

**What other games show**
- **Plants vs. Zombies 2 tried exactly this and took it out.** Worlds needed a number of stars, and [an update removed keys and stars entirely](https://plantsvszombies.wiki.gg/wiki/Plants_vs._Zombies_2/Version_1.7). PopCap: players said it was "[simply too difficult to get from one world to the next](https://www.techradar.com/news/gaming/can-free-to-play-games-get-the-balance-right-a-plants-vs-zombies-2-investigation-1207546/2)". ✔✔ for the removal.
- **Stars make people replay, but don't bring them back.** In a [study with 626 players](https://www.khoury.northeastern.edu/home/scooper/index_files/pub/gaston2017three.pdf) of a puzzle game, 35% replayed a level with stars and 16% without. How many came back later didn't differ clearly.
- **Kingdom Rush** uses a similar mix to ours: [stars for the normal win, one each for two special modes, and they buy upgrades](https://wikily.gg/kingdom-rush/stars-and-gems).

**So stars should be a reason to replay, and what they open should be extras.** That's what ours do.

**Two things to watch**
- **Someone who never leaves easy gets 6 of 12 stars.** With the five new towers, every star from 1 to 11 opens one, so they'd miss five towers. A fourth, fifth and sixth map fix that by themselves (12 stars on easy), **as long as nobody raises the star numbers when new maps come.**
- **The twelfth star opens nothing.** My idea: a golden hat for the tank.

## What the research says

### How long people play, and where they stop

**Median hours in successful games,** so a typical game gets less:

| Game | Median | |
|---|---:|---|
| Vampire Survivors | 18 to 19 h | ✔✔ [1](https://steamspy.com/app/1794680), [2](https://playtracker.net/insight/game/72856) |
| Megabonk | 17 to 19 h | ✔✔ [1](https://steamspy.com/app/3405340), [2](https://playtracker.net/insight/game/117405) |
| Balatro | 23 h | [1](https://steamspy.com/app/2379780) |
| Halls of Torment | 13 h | [1](https://steamspy.com/app/2218750) |

**Share of players who get there.** First number Steam, second Exophase, which only counts people who track their achievements there:

| Game | Early | First win | Hardest step |
|---|---:|---:|---:|
| Vampire Survivors | [Second map 88%](https://steamcommunity.com/stats/1794680/achievements), [93%](https://www.exophase.com/game/vampire-survivors-steam/achievements/) | | |
| Megabonk | | [92%](https://steamcommunity.com/stats/3405340/achievements) (first map, first tier) | |
| Bloons TD 6 | | [86%](https://steamcommunity.com/stats/960090/achievements) (beginner map) | |
| Brotato | | [73%](https://steamcommunity.com/stats/1942280/achievements), [78%](https://www.exophase.com/game/brotato-steam/achievements/) | [37%](https://www.exophase.com/game/brotato-steam/achievements/), Exophase only |
| Balatro | | [71%](https://steamcommunity.com/stats/2379780/achievements), [84%](https://www.exophase.com/game/balatro-steam/achievements/) | 12%, 18% |
| Slay the Spire | | [56%](https://steamcommunity.com/stats/646570/achievements), [61%](https://www.exophase.com/game/slay-the-spire-steam/achievements/) (first character) | 7%, 7% |

- **Vampire Survivors opens its second map at level 20, not with a win.** Ours needs a win and a race, so expect fewer players on Redwater. That's why helping after a lost race matters.
- **Bloons loses a third between easy and middle maps:** 86% win a beginner map, 59% an intermediate one. Put the best jokes early.

### Permanent power

**When it goes wrong**
- **You can't tell whether you got better or the game got easier.** That's the main point of a [Game Maker's Toolkit video](https://amara.org/subtitles/7doGHxwrhRpX/en/1/download/Roguelikes%20Persistency%20and%20Progression%20%20Game%20Makers%20Toolkit.en.txt), together with games that are hardest at the very start.
- **Tiny steps feel bad.** Deep Rock Galactic: Survivor players: "[a measly +1% mining speed](https://steamcommunity.com/app/2321470/discussions/0/4342103279861767893/)", and nothing is "[more unsatisfying than 1% upgrades](https://steamcommunity.com/app/2321470/discussions/0/591782690120876045/)". ✔✔ as two separate threads.

**What helps:** a way to switch it off. Bloons has permanent perks, but its hardest mode, CHIMPS, [doesn't allow them](https://primagames.com/tips/what-does-chimps-stand-for-in-btd6-answered).

**Ours is mostly fine.** Garage levels do things you can feel, and a new buggy already wins about 6 in 10 rounds on Redwater on medium. The steps above hard could use a car without upgrades as one of their rules.

### Cars and the garage

**Every new car starts at zero.** On the dam on medium, a new buggy wins 43% and one with today's 26 levels wins 79% (simulated, in [balance.md](../balance.md)). So you save for hours, buy a funny car, and lose more. Many will go back to the old one.

**The sums,** at the points an average simulated player earns in the first 10 hours (about 1,540 an hour):

| | Points | Hours |
|---|---:|---:|
| Buy all five cars and finish them | 88,100 | 57 |
| Buy all ten, with the suggested prices | 37,500 | 24 |
| Buy all ten and finish them | 185,700 | 121 |

Nobody has to finish ten cars. But it's the longest grind in the game, and players notice: a Hill Climb Racing 2 review calls upgrading "[costly and very time consuming](https://apps.apple.com/us/app/hill-climb-racing-2/id1146465836?see-all=reviews)".

*Later,* when it's time to balance: 40% cheaper cars bring the monster truck from hour 8.8 to 7.1 for the average simulated player. That alone changes little else.

### What players call grindy

- **Paying again for something you've already earned.** Megabonk: "[Having to pay for the things I unlocked adds nothing. It's just padding.](https://steamcommunity.com/app/3405340/discussions/0/600790307912700897/)" [A second thread](https://steamcommunity.com/app/3405340/discussions/0/600790307912568897/) says the same, though some players there like it. **Ours is clean:** challenges give drivers directly.
- **Money that only buys more money.** Same first thread.
- **Repeating the ladder for every character.** Slay the Spire: "[too much of a grind](https://steamcommunity.com/app/646570/discussions/0/6722218992173007839/?l=english&ctp=2)". The sequel cut it [from 20 steps to 10](https://slaythespire.wiki.gg/wiki/Slay_the_Spire_2:Ascension), and [players still ask](https://steamcommunity.com/app/2868840/discussions/0/798964766336079874/) for one ladder for all.
- **In the research on [what players hate and love](players-hate-and-love.md),** small upgrades or long grinding came up in 46 of 446 survivors-like opinions.

### Weapons

**More unlocks can make a game worse.** A Megabonk player was "[constantly flooded with items that don't help my build](https://steamcommunity.com/app/3405340/discussions/0/600791574125784765/)" after unlocking a lot. Others there want the switch to turn items off much earlier than after 40 unlocks. [A Brotato player](https://steamcommunity.com/app/1942280/discussions/0/3493130356494276052) mentions the same problem.

**So bring them in as whole merge families,** and no weapon ever lacks its partner:

| When | Weapons | Merges they allow |
|---|---:|---|
| From the start | 15 | Tsunami, Pinball, Sharknado, Fire tornado, Nuclear ducks, Meteor shower, Ghost army, Flamingo blender |
| After round 2 | 6 more | Storm grid, Slip and slide, Dance floor |
| After round 4 | 6 more | Kraken, Alien abduction, Crab bombers |

It counts rounds, not wins. A car still brings its own starting weapon. The groups themselves are a first guess.

### Difficulty steps

- **Short ladders get finished more often.** 37% of tracked Brotato players beat the top of 6 steps, 7% of Slay the Spire players the top of 20. The games differ a lot, so it's a hint and not proof.
- **Good steps add something you can see.** Brotato's first ones [add new enemies](https://brotato.wiki.spellsandguns.com/Dangers) before they raise numbers.

**My idea:** three steps after hard, so six in all, like Brotato. One: a second halfway boss. Two: enemies from another map join in. Three: a car without upgrades. They count for all cars at once, and each gives a hat color, not a star.

### Collection books

**Small sets get finished, long ones don't.** In Balatro [61% have seen every Tarot card, but only 6% every voucher](https://steamcommunity.com/stats/2379780/achievements). So pages of 6 to 9 stickers with a prize each beat one album of 60.

**Show the recipe.** Vampire Survivors later added [a list of known evolutions to the pause menu](https://www.destructoid.com/vampire-survivors-patch-0-7-3-quality-of-life-feature-grim-grimoire-secret-novelty-character-peppino/). Our loot cards already say "Leads to", which is even better. The album should show a missing sticker as a shadow, with its two weapons once you've used one of them.

### Challenges and characters

- **Most players who win with one character try another.** In Slay the Spire 56% won with the first and 50% with the second (✔✔, Exophase has 61% and 54%). By the fourth it's 26%.
- **Separate challenge modes reach few:** 14% ever finished one in Balatro (22% on Exophase). Our driver challenges happen inside normal rounds, which is the better way.
- **New goals bring people back after a break:** "[a good little nudge to get me to play again](https://steamcommunity.com/app/1794680/discussions/0/3765608282431614884/)", says a Vampire Survivors player. Another one there calls it a carrot on a stick.

### Secrets

Vampire Survivors hides a [slow-moving tree as a playable character](https://www.destructoid.com/vampire-survivors-patch-0-7-3-quality-of-life-feature-grim-grimoire-secret-novelty-character-peppino/), which fits our humor exactly. I found **no numbers** that secrets bring players back. So keep them cheap: Gnorman and the shopping cart are the right size, and one more per new map is enough.

### Daily runs

**Not now.**
- **Few use them:** 24% of Slay the Spire players ever won a daily (31% on Exophase).
- **Balatro does well without one.** Its maker [promised a daily in 2024](https://www.siliconera.com/balatro-daily-challenge-mode-will-appear-in-future-update/), and [this September's update news](https://godisageek.com/2026/09/balatro-1-1-update-new-jokers-lunker/) doesn't mention one.
- **Public score lists attract cheaters.** Megabonk's maker had to [wipe the lists](https://www.pcgamer.com/games/roguelike/after-cheaters-broke-steams-most-popular-roguelikes-leaderboards-its-dev-issued-a-fix-and-a-warning-cheaters-you-better-watch-your-ass-or-im-clapping-your-cheeks-back-to-the-shadow-realm-where-you-belong) within weeks.
- **It can be cheap later.** For one small team it took [a weekend](https://gamedeveloper.com/design/the-24-hour-ticket-examining-daily-runs-), and our rounds already have a seed.

### After launch

**Big, funny updates with a name bring people back, small ones hardly show.** Highest number of Steam players at once: Brotato went [from 8,252 to 38,761](https://steamcharts.com/app/1942280) around its DLC and co-op. Vampire Survivors went [from 4,170 to 15,371](https://steamcharts.com/app/1794680) around online co-op and the Balatro crossover, while two smaller free updates brought no jump. The dates match, which doesn't prove the cause. For us: one new map with its race, boss and jokes at once, not in pieces.

## What I couldn't find

- **Hours to finish these games** from a reliable source, and how long their first win takes.
- **Any maker explaining the timing of their unlocks** with numbers.
- **Proof that secrets or albums bring players back.** The ideas about them are judgment.
- **How real people play ours.** The simulated player saves for cars in a fixed order and never gets bored. The best check is a few friends playing three evenings, and writing down when they stop and why.
