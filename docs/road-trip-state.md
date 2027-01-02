# Road Trip: where it stands

Being worked on since the evening of 31 December, on `claude/project-thread-9mcjwf`. It isn't merged into `next`. Everything of 13.9 is in it.

On this branch the mode is in the menu for everybody (`Ready` in `data/modes.csv`). F1 has five pages for it.

## New since the pause

- **Lands that no map has** ([the models and how to make more](../art/road-trip/new-lands/README.md)). Each has its own ground, light, sights, toys along the road, two events, a boss, a route, minute themes, jobs, a secret and two challenges.
  - **Lunatic Park**, an amusement park at night: bumpers, trampolines and a loose Ferris wheel. Every clean landing sets off fireworks. Boss: Rigged Rita, a claw machine whose claw follows the car. Route: **Night shift**.
  - **Rush Hour**, a city that has been stuck in traffic since 1987. Every parked car, hydrant or parking meter you knock over makes all weapons fire at once. Boss: Red Light Fred, a traffic light with a whistle. Brake while he's red. Route: **Rush hour**.
  - **The Big Nap**, a bed in the afternoon as large as a country, with a tape measure for a road. Every nine seconds or so somebody yawns, and everybody near the car falls asleep for a moment. Boss: Lefty, a sock who has lost the other one. Route: **Do not disturb**.
- **Twelve routes** (`data/trip_routes.csv`), each with six stretches, its own rule and a last land where the king waits. Each opens by surviving in its land, and **Around the world** by surviving in every one of them. Easy, medium, hard and wipeout are in `data/trip_levels.csv`. Wipeout is for cars with much of the shop in them.
- **Two exits after every boss.** Each leads to another land and brings something: a repair, gas money, a chest, more XP with more surfers. Driving through the gate shows the whole road so far. Whoever drives past both stays in the land until the next boss.
- **Ten weapons and twelve merges of its own**, like an angry goose, a loan shark and a night bus. They are in [road-trip-weapons.md](road-trip-weapons.md), with what opens them.
- **Weighing weapons was wrong** until 2 January: free cards did much of the damage, and it was the crowd of the first minute. Weights from before that need another look.
- **Jobs on the road** (`data/trip_jobs.csv`): 20 of 8 kinds, from deliveries and ring races to a driving test. They wait at the roadside with a marker, and driving there starts them.
- **A trip that is left waits.** `TripSave` keeps the car, cards, land, bosses and clock in a file of its own when a trip is left or the game closes. The start page offers to go on or begin again, and a trip that is given up is paid out. The surfers and loot on the road aren't kept.
- **Driving is as quick as in a round.** The whole land counted as deep sand or mud, so the car did 37 km/h on the beach instead of 48. It loses only 30% of what that used to cost now. `play feel` compares the two.
- **A light under the car** that gets brighter in a crowd, and **a crowd that turns its own noise down** when it stands around the car, so that hits, damage and stars stand out.
- **The freeze at the first chest is gone.** The web page asked for the unlocks before the game knew where its tables are. The list of cards then stayed empty for good: a chest without a card held the trip still, and stunts, souvenirs and rules were missing the whole time. Empty tables are read again now, and a chest with nothing in it gives a level's cards.
- **Sound like a round.** Every land has a song of its own, which takes turns with two road songs and the map's piece, and the king on the last exit brings another one, weapons go quiet while cards or the pause are up, the garage has its own lazy funk, and the driver has the first and the last word. Every moment has a sound of its own in `TripCues.inl`: a boss comes with his own, each of his moves warns with its own, and one bell means ram him now. `TripSound.cpp` keeps crowd and weapons below that, at about 20 sounds a second.
- **Hits.** Driving into a crowd shakes the car, more for a whole row. A streak of hits is called out at 10, 25, 50, 100, 200, 400 and 800 and pays XP and some boost. Stars that come right after each other climb a scale. After the cards nothing hurts for 0.8 seconds, and whoever stood at the car stumbles back.
- **The crowd no longer trembles** at 60 pictures a second.
- **Bosses.** The surfer king is about half his old size (`Size` in `data/trip_bosses.csv`). Without rams even the strongest car needs about 75 seconds for a boss and almost four minutes for the king, and every ram shortens that (`BossLasts`). The camera looks up by up to 14 degrees at tall ones. His health follows what the car can do, so weak weapons don't mean a fight of five minutes. He no longer gets tired by himself. A boss who simply stands on the car counts like his big moves now: together they take about a third of the car within 14 seconds at most. Extra tornadoes draw at most three thin jets, so Sharknado doesn't wash out the picture.
- **Trees and houses** that hide the car turn see-through.
- **Keys.** All trip pages follow the player's own keys and buttons. On a gamepad the cards use the buttons that chests in a round use.

## How the car grows

- **Sets** (`data/trip_sets.csv`). Two, four and six cards that belong together wake up something more. Tabs under the cards say what a card would make of them. Every car counts as one of its own set.
- **The driver's special** (`data/trip_specials.csv`) has its own key, the one for the first thing from the trunk in a round. Time and ramming charge it.
- **Gold.** A weapon at its last level goes on for five more, each with a choice: harder, quicker, wider or one more at a time. All twelve test drives still had something to choose at the end. Without it everything was full after 11 to 16 minutes.
- **Weapons against bosses** (`data/trip_weapons.csv`). Weapons that roll up, wrap or lead people around did almost nothing to a boss once they had learned that trick: sharks fell from 12,242 to 36 damage a second. With a boss near, those fight the way they did before it. Whatever picks a target gives him half its shots and finds him up to 48 metres ahead.
- **Chests gave the same few things.** Luck had no end and every Lucky penny brought more of it, so of 147 souvenirs in a first trip 44 were the Garden gnome and 34 the penny. Luck stops counting at 1.5 in chests, and what the car has several of comes up less often. **The Nuclear ducks** did 27 to 80% of all damage in 6 of 8 trips and hit the crowd for 40% now: another weapon leads in half the trips, and they end as before.
- **The Dance floor** did 43 to 63% of all damage in 8 of 12 cars. It hits the crowd for 45% of that now, and the strongest weapon is a different one in most cars.
- **First weapons.** In six-minute drives with each one on the same Buggy, those that hit one at a time or rarely fell behind: Seagull swarm beat 309 surfers in the first minute, the Squirt gun 510. Slow first weapons fire faster until level 5 now, a gull's bite also hits those beside it (482), and Ghost cars hit the crowd 2.5 times as hard. Over 8 trips each on medium without the shop, the Popcorn harvester won 6, the Dragster 6, the Flying saucer 7 and the Lost luggage 3. `TRIP_WEAPON=Name TRIP_RANK=1` in front of `play builds` picks the first weapon and its level.
- **What there is to do between trips** is in [road-trip-garage.md](road-trip-garage.md). A new player starts with 33 of the cards and earns the rest with over 230 challenges. The garage has four parts: Drive, Specials, Grow and Collect. There is a shop with 48 things, a ladder for every car and driver, 40 dares with a trophy each, extra luggage for more pay and an album. A board at the end of each trip shows everything it opened. Of the 40 dares an average robot wins 31 at least half of the time in four tries. Two more are won every time by one who turns circles or drifts. The rest are meant to be hard or need somebody who goes looking (`harness/dare_count.py`).
- **A new trip every day.** A trip of the day and one of the week with medals, endless surprise trips, ten harder detours on every route, ten endless laps with twists and trophies, and deals at the roadside. How they work is in [road-trip-garage.md](road-trip-garage.md).
- **The scrapbook**, for what takes many trips. 45 license plates: one for every car on medium, hard and wipeout, and the best one hangs at the back of the car. 60 letters: every driver writes four, one at a time, and wants something done while driving with them. After the fourth the driver sends parcels on later trips. 36 recipes (`data/trip_recipes.csv`): a weapon or stunt and a souvenir that do something new together. Carrying both finds one. The scrapbook has a hint for each, and a card that would complete one smells like a recipe.
- **Your own route**, after three finished trips. On the page of routes: pick the land of all six stretches, the last one with the king, one good house rule and one bad one, and the level. Five can be kept, each with a name. Every one has a code such as `K7Q-F2M-9XR` that goes into any message to a friend, and "Paste a code" finds it in there again. A strong good rule makes everybody tougher, and a bad one and many different lands pay more. The code is all there is: it is the name of the route in the book and in a saved trip (`TripOwnRoute.cpp`).
- **Car stuff**, after five beaten bosses. 74 things, most of them for gas money, that make nothing stronger: on an antenna that swings with the car, somebody who flies along, something on a string behind it, what flies about when a boss falls, and a horn for the key of the driver's special while that isn't ready. They cost 196,300 together, and ten are won by challenges. The page shows the real car with the thing on it: one picture for each thing that is looked at, so it costs nothing while driving. Every car's antenna stands where `data/trip_masts.csv` says.
- **The garage starts small.** The first visit has Route, Car and the sign to drive off. Every trip of at least a minute brings one or two more pages, each with the thing that fills it, and all of them are there by about the eighth trip. The end of a trip says what came, and the button to the garage leads straight to it. Nothing that is there goes away again, and whoever has played before keeps everything. `data/trip_tabs.csv` has the order.
- **Freight**, after three jobs on the road. Before a trip the board in the garage offers three things to deliver, and one of them can come along on a string behind the car. Each of the 18 has a good side and something it can't stand: a snowman melts when you're slow, eggs get cold without boost, a birthday surprise blows up. It arrives after two to five bosses and pays by how much of it is left, a quarter more above 80%. After a wreck the same one can be tried again, otherwise there are three new offers. Six customers send them. After four deliveries the car may wear a customer's sign, with one thing better and one worse, and after ten it's a golden one. Only one sign fits. Counted on 32 trips with the test people, who don't look after it: about half of most things arrives. Nothing of it counts on dares, trips of the day, vacations or barefoot.
- **Boss photos** in the scrapbook, three for each boss: a fight without being hit by one of the boss's moves, a quick one, and one where the boss was beaten with the own trick. Easy trips don't count. The times are what the test driver managed in one of five fights, from 238 fights.
- **Between trips, before that.** `data/trip_awards.csv` adds a goal for every route on every level, every car, every set and every super weapon, 130 with the others. Carrying six of a set wins its badge, and every trip can start with one card of that set. The garage shows the next three goals. `play builds .. career 4 10` drives four players who start from nothing and take every new route. The newest count is under "How hard it is".
- **Effects near the car** are calmer within 6 metres of it. In Unreal pictures from minute 13 the car stays easy to see.

`play builds .. weigh 2` weighs every weapon alone, against a boss and in the crowd. `play builds .. all 2 1320` drives whole trips with different plans.

## How hard it is

**Newest count, 2 January,** of 11 players from nothing, 268 trips in total: beginners, average drivers and good ones. They took every new route first, drove a dare about every fourth trip and went to easy after three wrecks in a row.

| Trips | Won on medium |
|---|---|
| 1 to 5 | 22 of 43 |
| 6 to 12 | 18 of 41 |
| 13 and later | 39 of 64 |

- **Other levels in the same count,** with the numbers of that time: easy 13 of 13, hard 13 of 24, wipeout 9 of 18, dares 45 of 62. So easy was too soft, and wipeout was no harder than hard.
- **New things per trip:** 28 on the first one, about 14 on the next, 7 to 9 up to trip 20 and 5 after that. Only 11 of 268 trips brought nothing new. A trip takes 14 minutes and brings about 1,250 gas money, later 1,700. Everything in the shop costs about 86,000, and 12,000 more for each car.

**The levels after that count.** With the whole shop bought, 37 of 37 trips on hard and wipeout were won. So easy, hard and wipeout got new numbers (`data/trip_levels.csv`), tried with 6 to 10 trips each, which is few:

| Level | Tried | Won |
|---|---|---|
| Easy, without the shop | a bit softer than now | 11 of 11 |
| Easy, without the shop | a bit harder than now | 8 of 12 |
| Hard, whole shop | harder than now | 12 of 12 |
| Wipeout, whole shop | as now | 2 of 6 by an average driver, all by a good one |

Hard is meant for a car with some of the shop in it and wipeout for one with all of it. `harness/trip_count.py` counts one level alone, and `play builds .. career 3 60` drives whole careers. Three of those, 125 trips with everything the players won and bought on the way:

| Level | Trips 1 to 5 | 6 to 12 | 13 to 25 | After 25 |
|---|---|---|---|---|
| Medium | 4 of 11 | 9 of 14 | 13 of 20 | 6 of 7 |
| Hard | | | 3 of 5 | 13 of 16 |
| Wipeout | | | 0 of 3 | 3 of 15 |

Only 12 of the 125 trips opened nothing new, six of them on wipeout. Own routes on medium, six trips each: without rules 5 won, no speed limit 5, wide load 6, low gravity with enemies in pairs 3, rush hour with vitamins 3, and no parking without repairs none. Pairs, vitamins and no repairs pay more since then, and wide load makes everybody tougher. What follows was counted before.

Test drives without anything from the shop. The coast road on all three levels is in [road-trip-enemies.md](road-trip-enemies.md): an average driver wins about half of the trips on medium, all on easy and two of 16 on hard. The other routes on medium, 16 trips each:

| Route | Won |
|---|---|
| Red dust | 10 |
| Snow chains | 10 |
| Around the world | 9 |
| Over the moon | 7 |
| Down the drain | 7 |
| All at sea | 6, eased a little after this |
| Last call | 4, eased a little after this |

With so few trips a win rate can still be off by about 12 points.

The big count, the Buggy on the coast road, nothing from the shop:

| Driver | Level | Won |
|---|---|---|
| Beginner | Easy | 78 of 100 |
| Average | Medium | 126 of 200 |
| Good | Hard | 22 of 100 |

It's the easiest route, so the others are harder than this.

All 15 cars on the coast road on medium, an average driver, 12 trips each:

| Won | Cars |
|---|---|
| 10 | Motorcycle |
| 9 | Bumper car, Ice cream truck, Runaway piano |
| 8 | Snow cat, Lost luggage, Monster truck |
| 7 | Tow truck, Swan pedal boat |
| 6 | Popcorn harvester, Dragster, Stretch limo |
| 5 | Flying saucer |
| 3 | Buggy, Lawnmower |

After that the Buggy and the Lawnmower got a little more health, the Motorcycle and the Bumper car a little less (`Health` in `data/trip_cars.csv`).

**Wipeout** is for cars with the whole shop in them: a good driver then won 4 of 12, and none of 4 without the shop.

The computer needs about 42 seconds for a whole trip of 20 minutes with up to a thousand people, drawing not included. So the crowd's own code isn't what makes a late trip slow.

With all of that the average driver won 10 of 12 on the coast road on medium, against 5 of 12 before. That was before bosses got the health that fits the car. With today's crowd, levels and bosses the average driver, always in the Buggy on the coast road, won 5 of 12 on medium without the shop and 8 of 8 with all of it, and 7 of 8 on hard with all of it. The king lasts about 40 to 100 seconds.

A boss's health follows what the car does to him. Hits for a share of his health chased it up, in one trip from 200 million to 4 trillion. So his health now stays within three times the first fit, and a stunt takes at most 2.5% of it in one hit.

## Open

- What a late trip costs on a real graphics card.
- Phones get slow in the browser with a thousand people.
- Nobody has checked the balance against a real player.

## How to check it

`harness/build/play tripkeys ..` tests keys, cards, screens and hits. `play trips .. <random|player|good> <how many> <seconds>` plays whole trips, the last word is seconds of a trip. Rounds and races have to give exactly the same numbers as without the mode. `harness/trip_count.py` counts wins for any driver, level, route and car.
