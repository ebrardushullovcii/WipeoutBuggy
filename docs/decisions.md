# Decisions

What's decided about the game, and what's still open. Read this before you change how the game plays, looks or sounds.

**The newest decision wins.** If another doc says something else, including the [game plan](game-plan.md), go by the newer date. The other docs hold the details and may need a while to catch up.

**When something new is decided,** add it here with its date, and replace the old line instead of keeping both. Keep the owner's decisions apart from the ones agents made.

*Last updated: 2 January 2027, with one passport for all modes, the plan to sell the game, races out of the main game, achievements and cloud saves. Before that, 31 December 2026, with the rule that what is in the game starts on and removing dead F1 switches. Before that, 30 December 2026, with other game modes, Road Trip, later maps getting harder, sliding round towers and faster, longer races. Before that, 29 December 2026, with breaking waves, smaller weapon effects and edge arrows. Before that, 28 December 2026, with the next wave, path symbols, side-by-side upgrades, tower positions, sales and two goals. Before that, 27 December 2026, with how hard the game is, the island build view, the tutorial, and fixed prices and goals for towers. Before that: 26 December, 13:42 UTC, with what the five newer maps get, and about 04:30 UTC, with the two trucks and F1 in the friends' copy, 25 December, about 17:00 UTC, with what we're working toward, and 01:11 UTC, with five small rules from the bug hunt, and 24 December, 19:30, with more kinds of towers per map, and 03:55, after the owner played the version from 02:52. What he said about it comes first and beats everything older. Lines marked **new** are from 23 December.*

## Decided by the owner

### The passport, and everything around it · 2 January 2027

- **"Build all of it":** one passport that all four modes fill, with 48 gifts to see and hear; cars, drivers and Gnorman that come along between modes; Barefoot; a page for today with a Round of the week; better pay for races; and 94 achievements. [four-modes.md](four-modes.md) has all of it.
- **Money and strength stay inside each mode.** Nothing from the passport makes anybody stronger.
- **Days are added up and never counted in a row,** in Tower Defense too.

### Four modes and their names · 2 January 2027

- **The player picks between four modes on the title:** **Wipeout** (the normal game), **Survival** (Road Trip until now), **Tower Defense** and **Races**. Decided after seeing the Race club's sign beside Play.
- The names stand in `data/modes.csv` and nowhere else. Code, files and saves keep their old words.

### Races leave the main game · 2 January 2027

- **Maps unlock without a race, and you only race in the Race club.** Everything players earned stays. This replaces "only winning the race opens the next map" of 23 December.
- **Races are a mode of their own,** with cups, time trials, duels and records, like the other game modes. The owner hasn't seen it finished yet. [race-club.md](race-club.md) has all of it.

### Releasing it · 2 January 2027

- **The game goes on sale,** on Steam and the App Store, to earn money. The owner asked for everything that gets it there.
- **Open, for the owner:** the name on the stores, the price, the date and which songs the sold version has.
- **The agents chose:** the title asks once about flashing lights, the copy from a store keeps its own saves and has F1 and F2 off, players see the weapon Sharknado as Shark-go-round because the other name is a film, and the credits say that AI tools helped. See [release.md](release.md).

### Everything in the game starts on · 31 December 2026

- **If something is in the game, it starts on; otherwise it is taken out.** F1 keeps test tools, cheats, debug views, comfort settings and live tuning for active features, but no longer keeps old behaviour from earlier versions, failed speed or look experiments that were measured and left off, or dead off-by-default features.
- **Removed right away:** old-way toggles and code (pre-version-13 chest spots, new car's old weak boost, borrowed music and old-song switches, old tower-square stones, Bumper car wall-bounce off rivals, missed-plane race payouts, gapped fire trail, old whale drop and old Tsunami Flos, old camera rise for bosses/crowds, pre-balancing numbers toggle, old edge arrows and big middle wave signs, old ground-cut jets and rear wheel dust, old hardcoded weapon cadences and overwritten octopus slaps, old downgrade-able tower stats and float round clock, old placeholder crown/ice pop/bare wave foot/coloured link wires, still-title switch), measured-unhelpful off experiments (`ShipThingsRest`, `TowerShadowRate`, `ViewTowerTwisters`, `SharedHeights`), and eleven decided-out off features (surfer walk trails while building, Norbert's arrow following the car, surfers turning towards the car with the zeroed rules in `data/rules.csv`, wall-free front wheels, Max Volume stacking boosts, Big Phony one-bag map cap, towers seeing hidden Cardboard Sneaks, Hitchhiker hiding the road, Tank Topps forever teammate, races counting against the first-hour reveal cap, and Ski valley sledding only on the six slopes). Saved `DrivingTune.json` entries for removed lines are ignored quietly.
- **Switched on:** the edge arrow pointing to the runaway chest while it runs (`RunawayArrow`, verified by `-MenuTest=runaway` and harness surprise tests).
- **Pending one PC measurement (`Game/Tools/measure_off_switches.py`):** the unmeasured speed/look experiments and the three shadow switches (`BoardingPlaneShadow`, `DropShadows`, `LightShadowContact` — kept on if they look better and cost under 0.3 ms, otherwise removed).

### Other game modes · 30 December 2026, 22:15

- **They are part of the same game,** like Arena or TFT in League of Legends: they play very differently and may look different, but with the same engine, assets and quality. No shortcuts and no simplified versions.
- **Tower defense is seen from above in the real 3D world,** with the game's own towers, surfers, plants, water and light. The flat board he saw first was ugly.
- **Both modes become full modes** (1 January 2027), with their own mechanics, maps and content like the main game, and no small versions in between. The new look of tower defense's first island is right, and he judges the whole mode once it is polished and balanced.
- **A version for the browser is fine for trying things quickly.** In the end everything belongs in the game.

### Later maps get a bit harder · 30 December 2026

- **Medium slopes down from about 70 % won on the first map to about 50 % on the Moon,** measured with the garage and towers a player owns by then, in map order: Coast, Redwater, Dam, Ship, Corn, Airport, Ski, Moon. Hard slopes the same way around today's share, and Easy stays easy including weak starts.
- **More enemies rather than thick ones.** The agents adjusted wave 6–30 enemy counts in `data/waves.csv` (keeping waves 1–5, bosses and leaders untouched, and scaling `XpMultiplier` in `data/wave_scaling.csv` to keep wave XP steady) plus small `Tougher` adjustments in `data/maps.csv` (and a slight wave 6–30 health/damage trim on Coast so `Tougher` stays 1.0): Coast 0.90× count / 0.85× health / 0.92× damage (Tougher 1.00), Redwater 1.18× (1.05), Dam 1.00× (2.00), Ship 1.45× (2.75), Corn 1.30× (1.64), Airport 1.30× (1.64), Ski 1.38× (1.42), Moon 1.32× (1.52).
- **Counted on fresh seeds with 15° sliding on and real `DefaultBuggy.ini` surfaces** (both robots, 96 Medium and 24 Hard rounds per map, 16 Easy per map plus 160 Easy weak starts): Medium Coast 69.8% (67/96), Redwater 63.5% (61/96), Dam 65.6% (63/96), Ship 57.3% (55/96), Corn 65.6% (63/96), Airport 55.2% (53/96), Ski 50.0% (48/96), Moon 57.3% (55/96) — 60.5% (465/768) overall. Hard 19.8% (38/192) overall (Coast 16.7% down to Moon 4.2%). Easy 99.2% (127/128) and weak starts 99.4% (159/160; Dam Easy/weak counted at 1.72 and earlier at 1.90, 100% in both).

### Tower choices by map · 30 December 2026

- Remember the towers for each map in number-key order. Start an unplayed map with the last pick and let the player change it before the round.
- The implementation keeps the shared pick for earlier versions and adds the map lists alongside it. **Remember towers for each map** on the Round page in F1 switches between them.

### Sliding round towers and walls · 30 December 2026

- **Use the 15° setting in rounds.** When the car hits a tower, tree or wall nearly head-on, the steering chooses which way to slide. At a wider angle the car keeps going along it. In races the steering still chooses at every angle.
- **The agents kept the existing F1 setting** on Driving. Saved angles still apply to rounds, and 90° restores the earlier handling.
- In ten Easy rounds each, the Shopping cart on Moon Beach went from two wins to ten and the Stretch limo in Redwater from six to nine. With the earlier setting the simulated driver sometimes circled its own tower for minutes.

### Road Trip, the survivor mode · 30 December 2026

- **It is a mode of the same 3D game, like Arena or URF in League of Legends:** the same engine, car, models and quality, only another way to play. Where it differs from the rounds for no reason, the rounds are right. The browser version is only for quick tries.
- **No base and no towers.** Only the car, on land that never ends and is different on every trip.
- **You win after about 20 minutes.** It was 12 minutes at first, which he found too short.
- **Endless after that, whenever the player wants it.** It keeps getting harder, so no car lasts forever.
- **Between trips you can buy better cars and small upgrades,** like in Vampire Survivors. Cards, weapons and levels from a trip don't carry over.
- **The agents chose** six bosses with the king last, one more lasting danger for every minute after the win, all prices, and the challenges that open cars, drivers and first weapons for free.
- **Full modes, not small versions** (1 January): with their own mechanics, maps and content, like the main game.
- **The agents chose** (1 January) the nine routes with their rules, two exits after every boss, the jobs, easy, medium, hard and wipeout, and that a trip you leave waits for you. On medium an average driver without anything from the shop should win about half of the trips.
- **Much more to do and earn outside the trips** (2 January). It comes before other work on the mode. What somebody has already opened or bought stays theirs.
- **The agents chose** (2 January) the small pool at the start, 157 more challenges, and a shop three times as big with things that change a trip and three things without an end.

### Faster and longer races · 30 December 2026

- **Races should feel much faster and really be faster,** with a bolder look: a closer camera, a wider view, more blur and more wind. Only in races. Rounds stay as they are.
- **Longer tracks, so that a race takes 4 to 5 minutes with a new buggy and about 3:30 to 4 minutes with better cars or upgrades.** How the tracks get there was left to the agents.

### Breaking waves · 29 December 2026

- **Start with breaking waves on** once the difficulty checks pass. Surfers ride in from the usual landings and cross the driver's path in rows. The driver can steer clear or boost through. Riders who miss get up again and continue towards the tank.
- **Start with smaller flamingos and thinner Storm Grid lightning** so the driver can see the surfers. Both weapons keep their reach and damage. The two switches are independent on F1's Crowd page.
- **Breaking waves grow in equal steps from wave 6 to 9** (31 December, switched on by default after paired counts on top of the 13.7 map slope). Packs grow towards full groups and shorter gaps so whole packs ride in by wave 9, before wave 10 adds extra riders and kitchen surfers. F1 → Crowd → **Breaking waves grow from wave 6 to 9** at `0%` restores the old step at wave 10.
- **The agents chose** the wave sizes, timing, recovery and effect sizes. See [Breaking waves on the Crowd page](how-to-run.md#breaking-waves-on-the-crowd-page).

### Special tower squares · 29 December 2026

- **Few, but special.** About 6 to 8 squares stay on each map, and each gives a tower something extra. The map shows which one does what, so where you build is a real decision.
- **The agents chose** six kinds, seven or eight squares on each map and all numbers. The Ship’s Flyers square moved to a neighbouring site after an in-game check found the starting car on it. The old squares are only ground, and towers from older rounds stay on them. See [special-squares.md](special-squares.md).

### Wave signs · 28 December 2026

- **Nothing about waves lies over the road while driving.** The signs at a wave's start and end were far too big.
- **How is the agents' choice:** one small plate under the wave's counter, one message at a time, and the full preview behind Tab, in the building view and on the pause page. He hasn't seen it yet. See [calm-screen.md](calm-screen.md#what-a-wave-says).

### Jumps on the spot · 28 December 2026

- **Keep the spring in jumps that carry the car forward.** A mostly vertical landing should settle quickly.
- **The agents chose the numbers.** Extra damping lasts 0.45 seconds and depends on the angle of the landing. See [bouncing.md](bouncing.md).

### Tower positions, goals and selling · 28 December 2026

- Keep every tower on its actual site as the build camera moves. A tower can have a goal on each path. Players can choose whether goals may spend their XP. Normal rounds allow selling for much less than the purchase price.
- **Implementation choices.** Towers in close groups get smaller at island zoom. Hover brings the figure forward without shifting its feet. Pointing at either buy button compares its next step. A numbered tier only previews or sets a goal. The cheaper next step goes first. New main goals cap the opposite goal at the side limit. All goals share one saved spending switch, initially tower savings only. Normal sales require confirmation and return 30% of actual player spending, adjustable in F1. A merged pair sells together. Endless keeps full refunds. See [tower goals](tower-goals.md).

### The driving camera · 28 December 2026

- **A button to look behind,** above all in races.
- **Free look is how a new game comes,** as he played it: 40% for the mouse, back after 1.5 seconds, 90 degrees wide. It also works in races.
- **Every driving camera sits a bit farther back,** so more of the road, the surfers and the rivals is in the picture.
- **The agents chose the rest:** X, the mouse wheel, and X on the gamepad to look behind, and 10.4 m back and 5.8 m up instead of 8.4 and 4.7. He hasn't tried either yet. See [driving-cameras.md](driving-cameras.md).

### How hard the game is · 27 December 2026

This replaces everything below about how hard Medium and Hard should be.

- **Medium is winnable with an empty garage on the first map,** for somebody who drives decently and builds many towers. What Medium was until now is roughly what Hard should feel like, and on the first map Hard may be a bit harder than that.
- **More surfers and more towers.** The limit is 950 instead of 600, and 600 stays for the picture quality Fast. The driver should meet groups wherever they drive. Nobody may follow the car around without attacking.
- **Each map is a bit harder than the one before,** because players own more by then: garage levels, cars, towers.
- **About ten more chests in a round,** so that a merged weapon and a last level work out within it.
- **The numbers are the agents' choice,** counted with simulated players, and he hasn't played them yet. What changed, what players are assumed to own on each map, and how it was counted: [numbers-13.md](numbers-13.md).
- **Redwater and the ski valley get easier** (29 December, agents' choice), now that breaking waves are on. Everybody's health there is 1 instead of 1.3 times the first map's in Redwater, and 1.4 instead of 1.8 in the ski valley. Corn stays at 1.6, because higher numbers made it too hard. The goal is that the robots win 60 to 67 % on Medium, see [the counts](numbers-13.md#redwater-corn-and-the-ski-valley-with-breaking-waves).
- **The Airport's surfers get off the luggage belts, and have less health for it** (29 December, agents' choice): 1.5 instead of 1.7 times the first map's. Those who used to get stuck there reach the tank now, and with the old number the robots won only 53 % on Medium. With 1.5 it's 64 %, see [the counts](numbers-13.md#redwater-corn-and-the-ski-valley-with-breaking-waves).
- **Moon Beach uses 1.3 times the usual enemy health** (29 December, agents' choice). The first cut from 2.1 to 1.15 made sense [after 13.1](numbers-13.md#the-moon-after-131). With breaking waves and special tower squares, the robots then won 38 of 48 on Medium. At 1.3 they won [31 of 48](numbers-13.md#moon-beach-with-breaking-waves), close to two thirds.

### Building · 27 December 2026

- Frame the playable land closely, leaving distant islands and spare shoreline out. Show whole, recognizable towers at every zoom, with the level at the base. Click the tower itself. Keep the colors of the map, including when selecting a group. Mark the direction on open roads. Slow the moving camera down, mark the car, show the extra ground an upgrade covers and make merges easier to find.
- Keep the map visible beside a slim upgrade sign. Drag from the tray, place several towers in a row, switch directly between them and give matching towers a goal together after checking the price. Building still pauses play.
- **Implementation choices.** Use the game's full tier illustrations for the build camera with each figure anchored to its site. Keep the 3D view on All tiers. Each path gets a key and a bumper. Show the maximum cost before any group confirmation, with each tower's own savings deducted. The same rules as a single goal apply once play resumes.

### Maps and the tutorial · 27 December 2026

- **Starting a map always starts the whole map.** The five short waves that used to come first are a tutorial of their own, with that name, in the main menu. New players are asked once whether to play it, and it can always be skipped and played again.
- **Whoever skips it misses nothing.** Its garage points and its tower come either way.
- **After a win the page says that Endless keeps the car and all towers.**
- **How it works** (the agents' choice, he hasn't played it yet): 200 garage points and the next tower, once in a save, for playing the tutorial to any end or for skipping it. It's always on Easy with the buggy, and changes none of the player's picks. One tip at a time at the bottom of the screen. See [first-hour.md](first-hour.md#the-tutorial).

### The five newer maps · 26 December 2026, 13:42 UTC

The owner picked all three on a card. It's an exception to "No new content" further down.

- **The ship, the corn field, the airport, the ski valley and the moon get animals,** just to look at, like the vultures and beavers on the first maps.
- **Three hats for the water tank to win on each of them,** like the nine on the first three maps.
- **Their own battle music** instead of borrowed pieces. Written on 26 December, two pieces for each map. Their 50 WAVs aren't in Git, to keep the repo small, see [art/sound](../art/sound/README.md#the-five-newer-maps). The styles are the agents' choice, and nobody has listened to them in the game yet. F1 → Sound brings the borrowed pieces back, for all five maps or for one.
- **New songs come from Google's Flow Music** (26 December, evening). Each new song has to beat the map's piece in a blind test, or the piece stays. They won on every map and in the menus, except for the moon's first piece, which stays, see [art/sound](../art/sound/README.md#new-songs). F1 → Sound brings the pieces before them back.
- **What's planned and still missing goes in as well, as soon as possible** (the owner, 13:24 UTC, before playing the next version). On these maps that's real models for the big events that are still plain shapes, new clothes for the bosses who come back halfway, the surfers' own clothes for each map, and what [map-tricks.md](map-tricks.md#not-built-yet) lists as not built yet.

### Ramming in races · 26 December 2026

- **The garage's ramming upgrades count in races too.** The car's ram damage and its share of incoming ram damage both apply. The Race page in F1 can restore the old 10 and 100%.

### The friends' version · 26 December 2026, before 04:16 UTC

The owner answered both on the lead agent's cards on the PC.

- **Friends can buy both trucks.** The tow truck and the ice cream truck are for sale like every other car: `Ready` is True for both in `data/car_extras.csv`. They cost 2,400 and 3,000 garage points, as `data/cars.csv` had it. See [trucks.md](trucks.md).
- **F1 and F2 stay off in the friends' copy.** The start option `-F1` brings both back, F3 always works, and the owner's own version keeps all three. See [for-friends.md](for-friends.md#f1-and-f2-are-off).

### Medium · 25 December 2026, 20:10 UTC

**How hard Medium and Hard are was decided again on 27 December, see the top. The numbers for them here are history.**

- **For average players: clearer upgrade paths and a better Searchlight,** and no difficulty between Easy and Medium. Every path says in one true line what it's for before you buy it. The Lighthouse's Searchlight path does about three times its own damage, so the Lighthouse can fight by itself. With a new car that lifts an average player on Medium from 10 to about 14 of 100 wins, and up to 20 if they take Lookout. A good setup never takes Searchlight, so its wins don't move. The numbers are agents' choices, in `data/tower_stats.csv`.
- **For good players: Medium gets harder.** With an upgraded car a good setup wins 7 to 8 of 10 rounds on Medium, and the goal stays about half, rather a bit less. How much harder is still being counted, and nothing changes before the owner has seen those numbers.
- **How Medium and Hard got harder** (26 December. The owner that night: rather too hard than too easy, he can have it made easier afterwards, and the test player who squeezes everything out should lose about two of three rounds on Medium. The numbers are the agents' choice, and he hasn't played them yet): from wave 22 on everyone has four times the health, bosses too. It grows from wave 19 on, by the same share with each wave, so nobody runs into a wall. Waves 1 to 18 stay as they were. Counted with all of it at once from wave 22: the test player with a full garage wins 12 of 24 rounds on Medium (22 before) and 14 of 32 on Hard, an average one 6 of 48 on Medium (15 before). Neither reached his third yet, and the two were too close together. The final numbers below settle both. `LateHealth` and `LateFromWave` in `difficulties.csv`, and the F1 page Balance.
- **Medium gets tougher from wave 6 on** (26 December, **its numbers are replaced by the final ones right below**. The goal is the owner's: the test player who squeezes everything out should lose about two of three rounds on Medium. The numbers are the agents' choice, and he hasn't played them yet): from wave 10 on everyone has 1.3 times the health and what their hits cost is 1.45 times as much. It grows in from wave 6 by equal steps, 0.2, 0.4, 0.6, 0.8 of the way and then all of it. Waves 1 to 5 stay exactly as they are. Counted: that test player wins 33 of 112 rounds (29 %, plus or minus 9 points, 53 % before), and 108 of them reach wave 22. For average players waves 6 to 10 cost about as much of the tank as before, 48 rounds each. They still win 4 of 48 with a car upgraded for two hours and almost nothing with a new one, so Easy is the place to start. On the Airport that test player won only 3 of 58, because the belts carry the halfway boss and every other surfer towards the tank at more than twice their speed, so more health costs more there than on any other map. The Airport's own waves in `wave_scaling.csv` therefore have less health from wave 6 on (divided by 1.15 from wave 10, growing in from wave 6, and wave 16 with the halfway boss at 3.2 as before the rise): 25 of 88 (28 %) with that. The list counts for Easy and Hard on the Airport too. Redwater is fine, 13 of 58. The columns `GrowHealth`, `GrowDamage`, `GrowFromWave` and `GrowFullWave` in `difficulties.csv`, and four lines on the F1 page Balance. It multiplies with the harder end, so wave 22 has 5.2 times the health. Bosses get it through their wave's number, on top of `BossHealth`, and the final boss lives a median of 131 seconds. Endless waves start from the last wave's numbers and carry it along. The numbers from before the balancing switch it off. Easy has 1, 1, 0, 0, which changes nothing.
- **The final numbers for Medium and Hard** (27 December. The goal is the owner's: the test player who squeezes everything out should lose about two of three rounds on Medium, and rather too hard than too easy. The numbers are the agents' choice, and he hasn't played them yet). Counted on all eight maps with a full garage: that test player wins 61 of 224 rounds on Medium (27 %, 41 of 112 before) and 27 of 224 on Hard (12 %, 30 of 112 before). Every map can be won on Medium, from 3 of 28 in the ski valley to 11 of 28 on the coast and at the airport. On Hard it's from 1 of 28 in the ski valley to 8 of 28 at the Dam. What changed:
  - **The rise from wave 6** is 1.2 times the health and 1.3 times the damage on Medium instead of 1.3 and 1.45, because the next points make it harder. Hard has its own now, 1.1 and 1.15. Both are all there from wave 10, on top of what Hard already had.
  - **Freezers hold less.** Whoever one freezer's snowmen or Ice Age held is safe from those of all other freezers for 20 seconds (`IceHoldRestSeconds` in `rules.csv`). An Ice Age lasts 3 seconds instead of 4, and snowmen stop 12 surfers instead of 20 (`tower_stats.csv`). The freezer setup wins 26 of 64 on Medium and the two others 35 of 160. Before it was 19 of 32 and 22 of 80. Part of what's left comes from how the test player drives with it, not from the freezer: its car does about half of the damage, with the other setups a quarter. All three are on the F1 page Round.
  - **The ship's last boss reaches the tank.** The leaning deck rolls Lord Thermidor back less (`RollLean` 14 to 6, `RollWater` 6 to 3 in `boss_moves.csv`). He now comes within about 8 m and costs the tank a median of 274 of its 1,000 health instead of 100.
  - **The Ship is harder and Redwater easier from wave 12 on,** with half of it in wave 11: 1.2 times the health and 1.1 times the damage on the Ship, 0.88 times both in Redwater (`wave_scaling.csv`). With everything else in place, the Ship was won 9 of 14 times and Redwater once. These lists count on Easy and Hard too. On Easy nothing changes that you'd notice: the same test player wins 28 of 28 rounds on these two maps before and after, with a full tank. An average player wasn't counted there.

### New players · 25 December 2026, 18:42 UTC

- **New players get the gentler start.** It only affects saves that start empty. `FirstHour` in `rules.csv` is 1. The five short waves are a tutorial since 27 December, see above and [first-hour.md](first-hour.md).

### What we're working toward · 25 December 2026, about 17:00 UTC

- **Finish it, then friends play.** "No new content. Only fixes, balance and the first hour, until a version is good enough to hand to friends." The owner picked this on a card, and it beats every older plan for more maps, towers, enemies or weapons.

### The finale, the look and small things · 25 December 2026, about 14:00 UTC

- **Three small rules are on:** a boss rests 120 seconds after a Royal Flush sent him back (`RoyalFlushRest`), the last 40 surfers of the last wave give up once no boss is left (`LastWaveGivesUp`), and whoever stands 8 seconds where no way leads to the tank comes back (`OutOfReachSeconds`). Each has its F1 line.
- **Small things go in without asking,** as long as they don't change how the game is played. They get an F1 switch, and the owner judges them while playing. Bigger ones, like how hard Medium is, still need a yes first.
- **"Look 1" is the look of every quality except Fast.** The owner chose it for Ultra. Since 26 December the lower ones have it too, because High without it was slower than Ultra. It means shadows that keep what stands still, a simpler test for what is hidden, and one step less in the soft shading of corners. About a quarter more frames, with slightly softer shadow edges.
- **Merged tornadoes without a model stay thin jets,** not the big clouds from before.

### The tank · 25 December 2026, 01:12 UTC

- **A full tank lasts at least 60 seconds against a crowd.** However many surfers stand at it, together they need that long. Bosses aren't held back. Before, a crowd took half a tank in 16 seconds in the middle lost round, too quick to drive back. The robot wins as often with the rule (29 against 28 of 72 medium rounds), so it changes how a round is lost, not how hard it is. `TankLastsAtLeast` in `rules.csv`, and the F1 page Balance. Since 28 December it is 90 seconds, an agent's choice: surfers hit the tank harder now, and the big crowd stands there more often.

### Five small rules from the bug hunt · 25 December 2026, 01:11 UTC

The bug hunt proposed these and the owner said yes to all five: "sounds good". Each one still has a line in the F1 menu that turns it around.

- **The moon's round is won when Planet Gouda falls,** even with surfers left, as `EndBossEndsRound` in `maps.csv` says. Until now no code read that column for the moon, and the round went on until everybody was gone. Whoever is left goes home for nobody's XP, and nobody else comes. F1, page Round: "The final boss ends the round, where the maps table says so".
- **Missing the plane in Final Boarding Call pays nothing,** like running out of time in any race. Until now it still paid the 10 points for "Finishing at all" and the style hits, right under "You weren't on it". F1, page Race: "A missed plane still pays for finishing".
- **Out of time with nobody at the finish gets its own words:** "Nobody got there in time, not even the Tank Chasers. Try again." Until now the sign said that the Tank Chasers got there first, also when no rival had finished. A race is over after 400 seconds, and the new F1 line "A race is over after" on the page Race shortens that, to see the sign without waiting.
- **"Keep both" holds for two minutes.** A merge you turned down isn't offered again at the very next chest, but only after `MergeAskAgainSeconds` in `rules.csv`, 120 seconds. Until now every chest asked again. It still comes back, so a no is never for good. F1, page Loot: "After \"keep both\", a chest asks again after", and 0 is how it was.
- **Undo in endless gives a merged weapon back as big as it was.** A merged weapon grows a little on the car with every wave. Swapping it out and taking that back made it small again. Only its size, nothing about what it does. What the replacement gained in the meantime is still gone, because Undo means as it was before. F1, page Endless: "Undo gives a merged weapon back at the size it had grown to".

### After the first full round · 24 December 2026, 03:40

The owner played the dam on hard to the end. "You guys cooked", "this game is already fun". What he wants now:

- **Start small, so the end can be huge.** Like Vampire Survivors: at first one knife, and every throw counts. At the end knives everywhere, so many that you can't even tell who the enemies are. That late chaos is good, and it's worth playing 25 minutes for.
  - Today six weapons at level 1 or 2 look almost as big as finished ones. So every weapon starts with few, small and clear shots, and only grows with its levels. The small and clear looks are built and wait for a try, see [calm-view.md](calm-view.md). The numbers there are agents' choices.
  - The [clear view](calm-view.md) is strictest at the start and loosens over the round. Bosses can always be seen, also the last one.
  - A weapon's reach has to feel earned. Nothing shoots across the whole map at full strength.
- **A calm screen.** The small map, the race's progress and all the other signs together are too much, even at 80% size. Built, and waits for a try in the game: signs only come when they matter. Which one when is agents' choice, all in [calm-screen.md](calm-screen.md).
- **Far more waves than 15, about ten times the surfers,** and they come spread out instead of all at once.
- **Much harder.** Hard was far too easy. A good setup should win about half of its rounds on medium, or a bit less. The first five waves get easier, the later ones harder.
- **Waves come by themselves.** Starting them yourself stays a setting.

### Races · 28 December 2026

This replaces what was decided on 24 December about how fast rivals may be.

- **Rivals ahead race properly.** They no longer wait for you, so passing them takes good driving, boost or an item. About as fast as a good driver is fine.
- **Rivals behind are a real threat.** They come back after you pass them, show up beside you and go past when you make a mistake. They do it by driving, with real speed up to 150% of yours, better lines and items, and never by being put somewhere.
- **After a mistake you can still catch up.**
- **A good driver in the car they have by then wins about half to 60%,** the lead changes several times until the last third, and no race is decided in the middle.

### Favorite ground · 26 December 2026

- **The five original cars earn extra boost on their favorite ground by default.** In defense rounds the buggy likes grass, the motorcycle likes dirt roads and the ice cream truck likes sand. Drifts and clean landings earn 40% more there. The monster truck earns 60% more only for clean landings on sand, and the tow truck only for drifts on dirt roads. The existing switch on the Lawnmower page in F1 keeps its saved value.

### Races · 24 December 2026, about 4:00

- **The other racers should be more aggressive towards you.** "Not that they're trying to beat me, they're trying to take me out."
- How fast rivals may be ahead of you and behind you was decided again on 28 December, see above.
- **One exception, in Final Boarding Call** (24 December, 20:26 UTC, chosen on a card): rivals may outrun you in the last seconds to catch the plane. Without it the plane left without anybody in one race of five, because the rivals in front waited for a late player until their own flight was gone. A rival waits as long as it can afford to, then goes for the door and gets on in the last two seconds, so whoever is on board before that still wins. `PlaneHurry` and `PlaneSpare` in `race_rules.csv`, both in the F1 menu, and `PlaneSpare` below 0 switches it off. See [balance.md](balance.md#the-plane-that-left-without-anybody).
- **If you crash or stop, they keep going,** maybe a little slower.

### What comes first · 23 December 2026, 18:15

1. **First finish what exists:** a finished race track, Salt Rush, before everything else. Then all three maps, both race tracks, all 27 weapons, all weapon merges and all tower merges, **working in the game** and not only as models.
2. **Then grow to these numbers:**

   | | Now | Goal |
   |---|---:|---:|
   | Enemies | 10 | 20 |
   | Effects | 15 | 20 |
   | Cars | 5 | 10 |
   | Towers | 10, with Max Volume | More. No number from the owner, agents aim for 15 |
   | Drivers | 10 | 10 |
   | Bosses | 5 | 10. New, because of the many maps. [Which five](new-bosses.md) is the agents' suggestion |

3. **Only after that, more maps:** 7 to 10 in total, about 8. Each new one brings a course for the Race club. Until then the next five are only designed.

**New: how a round should be balanced** (23 and 24 December). What the owner wants, newest first:

- **New, 24 December: on medium a good setup wins about half of the simulated rounds, rather a bit less.** Real players will squeeze everything out of it and get close to 100 of 100. This replaces the goal that an average player wins half.
- **A good setup on a normal map:** slowers, freezers and lasting damage near the start, area damage and towers for big targets behind them. Some maps need something else.
- **The first few waves are nearly free** with a few basic towers, like in Bloons, and a tightly planned start pays off later. Agents chose which: 1 to 3 are safe, 4 and 5 gentle, from 6 on choices count.
- **Towers can be good at different times.** Some are early ones that carry you until you can afford the expensive ones.
- **Hard should really be hard,** with the right towers in the right places and the right upgrades and weapons. Easy stays easy.
- **A round gets harder through many more enemies, not through stronger ones,** because the game is a roguelike survival game first. Big enemies and bosses stay rare.
- **About 30 towers by the end of a map,** half of them fully upgraded, the rest about half. On the car about four fully evolved weapons, or one or two merged ones.
- **Towers and car both do the work.** One or two towers shouldn't hold a whole side most of the time, and neither should the car by driving into the crowd. On easy that's fine now and then.
- **Driving stays as it is.**

What came out of it and how it was checked: [balance-proposal.md](balance-proposal.md). The goals as numbers: [balance-goals.md](balance-goals.md). The numbers from before stay in the game, and F1 switches between the two on its page Balance.

**New: the whale drop is far too strong.** It's insanely big and beats everything in one hit, so its size and damage come down. She should jump from one whirlpool to the other, hit where she lands and be gone at once, and never get in the way of the car. That's built and waits for a try in the game. Her numbers are agents' choices, all in [weapon-strength.md](weapon-strength.md).

**New: brand new cars are much weaker** (24 December). They drove too well, so there was too much control and nothing left to buy. A car without upgrades should be clearly worse, not just a bit, and from 50 to 60% of its upgrades on it already feels nice and stays as it is. Most garage points go into the cars, so every upgrade has to be felt. The numbers are agents' choices, all in [car-upgrades.md](car-upgrades.md), and can be changed in F1.

**New: less clutter around the car.** While driving, weapons like the ducks were too much to look at. They should be much smaller, and circle higher above the car instead of standing on the ground. Big shows belong to very late in a round. That's built and waits for a try in the game. The numbers are agents' choices, all in [calm-view.md](calm-view.md).

**Mini evolutions** can go in as soon as agents like them. The owner gives feedback once they're in the game. The same goes for small upgrades: build them, don't wait.

### The basics · 22 and 23 December 2026

- **New: the name stays Wipeout Buggy.** This is settled, so don't bring it up again.
- Surfers attack a giant water tank. You drive a car with weapons and build towers. Silly wipeouts, no blood.
- PC first and solo first. Phones and co-op are maybes for later. So are separate versions with only the towers or only the car, see [ideas](ideas.md#for-later-two-games-out-of-one).
- 30 waves and about 25 minutes per map, on easy, medium or hard.
- **New: waves come by themselves,** one after the other. You don't decide when, because this should be more active than a normal tower defense. Starting each wave yourself stays as a setting. How it works: [nonstop-waves.md](nonstop-waves.md).
- **New: once in a while, something lies on the map that collects all the XP,** at a random place and not too often.
- You lose when the tank or your car is destroyed. The only exception is the lifeguard tower's rescue, see [towers](#towers-and-items--23-december-2026).
- **New: you can lose, and that's fine.** Preparing well is part of the skill.
- The car matters, but playing mostly with the car, mostly with towers or with both should all work.
- There's no money. XP builds and upgrades towers, never the car.

### Enemies · 23 December 2026

- **New: enemies leave the roads.** They still start at the four starting points, but most then walk everywhere and come from all sides. The car helps where the towers are weak.
- **New:** some basic ones still follow the road.
- **New: their main goal is always the water tank.** Only the ones made to chase the car go for the car.
- **New: car hunters are slow.** They're always slower than the car, so one alone never catches you. The danger is how many there are. They get no special warning. Spotting them and picking the right weapons is part of the skill.
- **New:** big enemies that smash towers, like tower breakers, head for the tank too. They only turn on a tower when they come close to it, at a distance clearly shorter than that tower's own range.
- **New:** a tower or item that attracts enemies only distracts those within its reach. The decoy, Big Phony, needs a longer reach than today.
- **New:** weapons and towers, ranges included, get rebalanced around all this.
- **New: you have to prepare for the final boss.** That takes a few strong weapons against a single target. A build made only for crowds may lose to it. The game shows which boss is coming from the start of the round, so you have time to get ready.
- **New: every enemy attacks the car when it's in range,** not only car hunters. Each one uses its own attack, with its own range and damage, just like against the tank or a tower. So some hurt a lot and some only a little. Touching them does no extra damage by itself. *Exception by an agent:* kite surfers in the air don't hit the car, because they hang high above it and the car can't reach them either. On the ground they do.
- If you attack surfers, they can turn on you, so you can pull them away.
- Rubber surfers shrug off small hits, leaders carry a chest, chains of surfers form a ring around the car, and some waves have one theme. Tough ones wear gear you can recognize from far away.

### The buggy, boost and chests · 27 December 2026

- The buggy starts new rounds with the squirt gun. A saved round keeps the weapons it had.
- **A new car's boost has to be clearly felt** (28 December). The agents chose 74 km/h instead of 62 and 3 seconds instead of 1.8 for the new buggy, with about three times the first push. From engine level 6 on nothing changes. See [car-upgrades.md](car-upgrades.md).
- **Boost also comes without tricks in rounds** (28 December). The agents chose driving at good speed and clean jumps with some distance, and drifts stay the faster way. See [car-upgrades.md](car-upgrades.md).
- More boost fits in the car and it is easier to earn. Most chests should fall where strong enemies go down, with a few still scattered around the map.
- **A chest is never empty** (28 December). When nothing on the car can get better, it has three cards: XP for towers, a few garage points, or repairs for the tank, the car and the towers. One of them can be taken without asking for the rest of the round, and the pause menu changes that. The amounts are the agents' choice: 150 XP and 10 more for each wave after 20, 8 garage points times the difficulty, which is as much as one cleared wave, and 10% of the tank with half of the car and the towers. The points count even in a lost round.
- **A chest may be a small challenge, never a trap** (28 December). A new buggy gets there without boost, and has room to land and drive on inside the map.

### Car weapons · 23 December 2026

- 27 weapons and 15 effects, and three steady ones on the way, see the next line. You carry 6 of each. They fire by themselves and only come from loot, where you pick 1 of 3.
- **New: three consistent weapons that shoot the closest target** (23 December, 21:19). One with bullets that spread over an area, one that goes through, and one that bounces from target to target. Which ones exactly was left to us, see [below](#decided-by-agents-not-confirmed-by-the-owner).
- **New: every weapon gets a mini evolution.** It happens at the last level, and only with the right effect, the same one the weapon needs for merging. It adds something new to see and a new ability, not just more of the same.
- **New: the mini evolutions are a go, as crazy as these two:** the beach ball becomes a giant sticky ball that rolls up surfers and then bursts, and the disco ball makes surfers follow the car in a conga line, so you can lead them past your towers. All 27 get made in that style. The owner hasn't seen the other 25 one by one and can still veto any of them. The full list is coming as `docs/weapon-evolutions.md`.
- **New: merging two weapons is something crazy.** It's a huge jump, clearly above a mini evolution, and it changes the whole round, because it takes a lot to get there. It has special effects of its own. Every weapon keeps a way to merge.
- **New: no extra limit on merged weapons.** The six places are the limit. A merge needs two weapons, so you can carry at most five merged ones plus one with a mini evolution. In a normal round there won't be time for that many, and endless only comes after you win.
- **New: the black hole drain and the UFO** appear in random places, not only on roads, and stay there. Evolved, they roam around.
- **New: sizes.** Small but clear at level 1, bigger with every level, huge and dramatic near the end.
- Strong from the start: the first surfers fall in one hit, and about three times as many come. Weapons that work up close hit less often, but much harder.
- Every weapon picks its targets in its own way. The flamingo circles you, the ducks hit back and the beach ball grows.
- Upgrades found in a round do big things, not small ones.

### Loot and information · 23 December 2026

- **New: warn only about what the driver can't see,** like somebody attacking the tank, or a tower taking damage on the other side of the map. Never warn about what's near the car. Noticing that is part of the skill.
- **New: chests pause the game** as soon as the car touches one. You pick something, and the game goes on exactly where it stopped. No button, and no waiting until after the wave.
- One loot reroll per wave, and small signs on the cards.
- You see what the next wave brings, which ground a tower would reach before you build it, and what got through after each wave.

### Towers and items · 23 December 2026

- **New: you can build towers nearly anywhere,** not only on the marked squares. Which limits that needs is up to us, see [below](#decided-by-agents-not-confirmed-by-the-owner).
- You can pause at any time to build, and building is instant.
- **New, 24 December, 19:24: more kinds of towers per map, "maybe up to 8".** Until then it was 4. How you get from 4 to 8 is agents' choice, see [below](#decided-by-agents-not-confirmed-by-the-owner).
- Each tower has two paths with 6 tiers: one all the way, plus up to 2 tiers of the other.
- **New, 27 December: every tower upgrade has a fixed XP price, and higher tiers cost more.** This replaces the bar that gave one free upgrade of any size and that paying emptied.
- **New, 27 December: towers can upgrade themselves.** Choose an upgrade as a tower's goal, and it works its way there while you drive, so a round has fewer stops. How it works in detail is agents' choice, see [below](#decided-by-agents-not-confirmed-by-the-owner).
- Nine towers: water cannon, freezer, fan, lightning, and five more that get better when you do something fun with the car: Big Phony, Kicker, Glare, Gurgle and Whistler.
- **New: one support tower joins them, and it's Max Volume, a motivational speaker** who really is a loudspeaker. He makes the towers near him stronger but doesn't shoot, so you choose between more firepower and a boost. The plan is in [max-volume.md](max-volume.md). What he boosts, all numbers, his upgrades, the car's part and his merges are agents' suggestions.
- Four paths that used to be alike now do different things. Blizzard slows for a long time, Superstar turns some around, Spin cycle stops them briefly so everything hurts more, and Beach patrol carries them off.
- **New: Whistler, the lifeguard tower, can bring your wrecked car back.** That's a passive on top of his normal work and upgrades. It has a long cooldown, so it stays fair. Because of it, the tower itself is only about middle strength.
- **New, for now:** you can build at most as many lifeguard towers as the map has entrances for enemies, so four on a map with four. More playing will show whether that's balanced.
- The fan's lift: surfers get a short break before they're thrown up again.
- Two finished towers side by side can merge. There are 12 merged towers, mostly for endless.
- **New: you throw items from the car,** like with a catapult. You see where they'll land, and each item has its own reach. You bring two kinds to each map, next to your towers, and each has its own button. The plan is in [road-items.md](road-items.md).
- **New: the items explain themselves and matter late** (28 December). You look around freely while aiming, see without reading what each one does, and a good throw in wave 25 clears a visible hole. They stay an extra and don't change how hard Medium and Hard are. That they grow with the waves, and all their numbers, are agents' choices, in [road-items.md](road-items.md#how-they-work-since-version-131).
- **New: Big Phony is the taunt tower. He throws Nana's Handbag** into the thickest crowd near him, and surfers stop to fight over it. The bag is no longer an item of its own. The plan is in [big-phony.md](big-phony.md). Its numbers, the bag that grows with him, the car's part, the new last upgrades and the twists of his merged towers are agents' suggestions.

### Driving and cars · 23 December 2026

- **New: boost pushes where the car's nose points,** also in the air. Nose up makes you fly up, nose down makes you dive. It doesn't just throw you straight ahead.
- **New, for now: his own camera is the standard.** It was farther back (8.4 m, since 28 December 10.4), higher (4.7 m, now 5.8) and wider (90 degrees), follows a little slower (80%) and widens less at speed (60%). The old one stays as a choice in F1.
- **On the motorcycle the camera is farther away** (24 December, as he left it in F1): 10 m back, 5.4 m up and 100 degrees wide. The other cars keep the one above.
- **The sea has higher waves and clearer water** (24 December, as he left it in F1): 250% and 200% of how it was built.
- **The driving is approved** as it was in the third test version. That's a buggy with 60 to 70% of its upgrades, so a new one is clearly weaker.
- Ramming slows you down. **New:** driving fast into small surfers flattens them and costs you only a little. Getting stuck in a crowd hurts a lot.
- Five cars. Each has one trick, and all tricks share one button.
- Ten drivers. Any driver can use any car. Funny challenges unlock them.

### Maps · 23 December 2026

- **New, for now: livelier nature.** The waves are twice as high as before and the wind in the plants is three times as strong, the way he set them in F1.
- Three maps to start with: the coast, Redwater and the giant dam. **New:** more maps and races keep coming after the dam.
- Maps are playgrounds for jumping: rolling hills, flat roofs, wide ramps that work from every side, few things in the way, and nothing to get trapped in.
- **New: everything the car can reach is drivable, on every map.** Only houses and real walls are steep. All other ground gets a slope the car drives up without bouncing off or flipping, also right beside a house, and you can still jump from the hills onto the roofs. A check measures the slope of all the ground, so no steep spot slips through.
- **New: the coast looks and feels great the way it is now.** Only its steep spots change.
- All of Redwater gets the look of its first finished corner.
- Four risky shrines and two secrets to find.
- **New: cars can surf on all water, on every map.** That's settled now.
- **New:** the dam's autumn look stays.
- The dam's last wave has everything: the four old bosses come back weakened, the lake floods back twice, you collect things on a last ride you can't fail, and the dam bursts.

### Progress and endless mode · 23 December 2026

- **The first win on a map opens the next one,** on any difficulty and with no stars on top. Until 2 January 2027 a race stood in between.
- **New: the same rule opens every map.** The dam is a map like any other, with no rule of its own. It's only the last one for now, because more will follow.
- Every map has four stars: for winning on easy, medium and hard, and for five waves of endless. Stars open the extra towers. Cars cost garage points.
- **New: somebody who only plays on easy can reach the dam.**
- **New: every map has endless mode.** After that comes the next map.
- In endless you can replace weapons, but never carry more than usual. A replaced weapon starts at level 1.
- In endless both paths of a tower can be finished, and mixing weapons and towers sets off silly reactions.

### Look and sound · 22 and 23 December 2026

- Like Beach Buggy Racing, but more modern and with more detail. The first prototypes are not a reference.
- Approved: the main buggy, the basic surfer and the tower breaker, the mixed crowd, the water cannon as the style for all towers, the list of drivers, the four newer enemies, the screens, the title and logo, and the first set of sounds.

### Menus · 23 December 2026

- **New: a mouse pointer you can see, everywhere the mouse can do something:** in every menu, while building, at chests and on the end screen. Everything there can be clicked.
- **New: first the map, then the difficulty, then driver and car.** Picking a map leads straight to the difficulty, and the arrow keys and the gamepad only walk through the three choices there.
- **New: settings don't ask after every step.** You pick what you want from a list and press one button. Only then the game asks once whether you want to keep it.

### F1 test menu · 23 December 2026

- It keeps growing with everything that's added, see [AGENTS.md](../AGENTS.md).
- **New:** opening it shows the mouse cursor, everything in it can be clicked, and the game keeps running.

## Decided by agents, not confirmed by the owner

### The menus of Tower Defense and Road Trip · 2 January 2027

- **All four modes have a sign on the title itself,** with Wipeout on the big one. Nobody has to open a page first, and all are offered to everybody from the start.
- **The hardest level of Survival is called Storm,** like the one of Tower Defense, because "Wipeout" is the name of a mode now.
- **Both modes use the main game's signs, colors and plan for a page,** so all three feel like one game. See [mode-menus.md](mode-menus.md).
- **Free play in Tower Defense has its own sign** beside the start button, once somebody has played a first game.

### The Race club · 2 January 2027

- **The Race club's content and numbers** (2 January 2027): five cups, seven duels, the race of the day, seven sets of rules for your own race, three classes, medals, stamps and ranks. Opening a map pays 250 points (`NewMap`), which is what the race on the way there used to bring. Courses open with their map. The gate on a map still offers the course behind it. See [race-club.md](race-club.md).
- **Racing with friends** (2 January 2027): the owner asked for multiplayer to be taken as far as it goes. Every player's own computer drives their car, the host's drives the Tank Chasers, and nobody rents a server. Up to eight people, with a code of four letters. By default everybody gets a fully upgraded car, so the garage doesn't decide. Such a race pays like others but sets no records. Over the internet it goes through Epic Online Services, because that is free and lets a PC and an iPhone race each other. That needs the game's product at Epic. See [online-races.md](online-races.md) and [what else there is](research/multiplayer.md).
- **Tower Defense for two** (2 January 2027, agents' choice): of the three modes against the surfers, this is the one where two computers can play the same game, because its rules come out the same for the same orders. Two players, one purse, one tank, a car each. The surfers get half again as much health, which makes it about as hard as alone. Nothing counts in such a game, neither stars nor shells nor jobs. Whether it should is still the owner's choice. See [tower-defense-together.md](tower-defense-together.md).

### How Tower Defense plays · 2 January 2027

- **How hard it is:** counted with a robot that plays like an average player, over all islands, it wins about 80 of 100 games on Medium, 54 on Hard and 10 on Storm. Real players will differ, so these numbers only keep the levels apart.
- **After every third wave a race is offered, never forced.** Nothing in the fight waits for it, and a win on any level is possible without one.
- **Islands that players draw themselves are played and shared as a code.** They have their own list and give no stars, so nobody can collect stars on an island made to be easy.
- **Bosses get furious at half their health,** and each of the 14 merged towers has one big attack of its own.
- **The first wipeout comes quickly.** In the first three waves surfers hurry until they reach a tower, twice as fast as usual. After that nothing is faster, so the levels stay as hard as they are.
- **New things open one at a time.** The first game opens the workshop and the book, the first win opens the journey and the puzzles, the second opens the events and your own islands. Whoever used one of them before keeps it.
- **You can see a defeat coming.** Once a wave has taken a fifth of your lives, the curbs on the way out turn red and the water in the goal sloshes.
- **A trick that needs somebody to hit waits** until somebody is there, and isn't used up for nothing.

### Achievements and cloud saves · 2 January 2027

The owner wants both for Steam and the App Store. How they work is the agents' choice, see [store-features.md](store-features.md).

- **94 achievements in all modes,** worth 960 points. 6 places and 40 points stay free, because Apple allows 100 and 1,000. [four-modes.md](four-modes.md) says how they are spread. Eight or so can be had in the first hour and a few take months.
- **Rounds with changed rules in F1 don't count,** and neither does what F1 gives away.
- **What somebody did before counts right away.**
- **The title has a teal "Achievements" button beside Credits,** and a small sign comes up when one is earned. On the iPhone only the game's own sign shows. Steam adds its own in the corner, and a game can't switch that off.
- **Saves of several computers are added together,** never picked. Settings stay on each computer.
- **Starting fresh** counts for every computer, but another one with an old save asks first.

### Edge arrows · 29 December 2026

- An arrow helps you turn the camera. Once any part of the target's body is in the frame, the arrow goes away, even at long range or behind a hill. Turning away would make it harder to find. A chest keeps its tag where there's room. A distant boss without a carrier badge gets a small face above his head. See [the driving signs](calm-screen.md#edge-arrows).

### Building · 27 December 2026

- B frames the roads, tank, tower squares and nearby dry building ground at a 43 degree angle. Leave 21% of the width for a menu on the right and look up to 15 m beyond the routes and squares for building sites. Panning reaches the rest and a tower built there joins the overview. Zooming all the way out brings that framing back. Keys and the stick pan at 25% of the camera distance per second, down from 62%. Dragging still follows the pointer.
- The number counts upgrades on both paths. Level and goal markers stay at the base. Point at the model or tag to see the tower’s name, paths and savings in place of the key guide. Flags mark the goals on both paths and reopening a tower previews its cheaper next goal path. A mint arrow shows the car's heading and a separate pointer leads to it off screen.
- Selecting a tower leaves room for its largest reachable ring beside the two upgrades (30 December). The camera stays still whenever that ring fits and while switching paths. When both sides fit, the card prefers the less crowded side. Pointing shows the name and range. The five symbols for Crowds, Strong, Slow, Flyers and Far connect the next wave, the two paths in the tray and the main path at the tower’s feet. The board counts towers reaching the main road and towers on the island. It includes the off-road walking trails for that landing. A solid gold ring shows current reach and a dashed mint one shows a larger reach. The solid ring takes 0.55 seconds to grow after a purchase, instantly with calm motion. The merge note checks nearby pairs against the same space, round and tier rules as the offer. In an eligible round a gold line connects compatible neighbours from tier 4. A finished pair shows its result and price on the map. Tab cycles through towers with a repair, a merge, an upgrade ready or no earnings in the last full wave. New towers and helpers skip the idle mark. The build view hides horizon clouds and the dam’s distant wave, with a soft edge where the land runs out. See F1 → Build view.

### Other changes on 27 December 2026

- **The game's own songs play instead of the ones from Flow Music** (2 January 2027), because nobody knows for sure whether those may be sold. Two for each map, the moon's second, and the menus. The owner hasn't heard them. F1 → Sound, "Songs of the maps and menus", brings the old ones back, and both stay until the owner has compared them. All of it is in [music-rights.md](music-rights.md).
- **Chest hunts and boost** (27 December). One third of the map chests stay. On the other waves the surfer with the most starting health carries the prize. In waves 4 to 18 every wave has two prizes, on the map or on marked surfers from different parts of the wave (`PrizesPerWave`, `PrizesFromWave` and `PrizesToWave` in `rules.csv`). Bosses always get the mark and keep their usual payout. Marked drops wait 105 seconds for the car. Leaders keep their own chest and other unmarked surfers have about an eighth of their former chance of a bonus one. A full boost lasts about 40% longer at each garage level. Drifts and clean landings fill twice as much of the bar in defense. In races only the tank grows. The shopping cart inherits the buggy's squirt gun.

**How agents read some of the new answers.** These aren't the owner's own words, so they may still change.

- **Chests pause the game in endless too,** instead of leveling your weakest item without a stop.
- **The limit on lifeguard towers also counts in endless,** and replaces the idea that they all share one rescue. Each one keeps its own cooldown.
- **Enemies who attack a car in range don't chase it.** They still head for the tank. Only car hunters go after the car, and surfers you attacked can still turn on you.
- **Enemies may still show and sound like what they're doing.** A goose honks and a boss winds up before a hit. That's their behavior, not a warning sign or an alarm.

**Choices agents made themselves.** They're in the plan or the data, but the owner didn't pick them. They're fine to build on and easy to change.

- **Merged towers in normal rounds: in 20 of 100, for 1,500 XP** (26 December). The owner's plan says "rare in a normal round, so mostly for endless", and until now it was endless only. `MergeChance` in `rules.csv` says in how many of 100 normal rounds one pair of finished neighbors can merge, only once, for `MergeRoundXp` instead of the 3,500 XP in endless mode, because at 3,500 it cost the simulated player more than it gave back. Counted with a merge on offer in every round: Medium 34 of 112 won with it and 39 without, Hard 38 and 30. A fifth of the rounds should move either by 1 to 2 points. The full count is in [merged-towers.md](merged-towers.md#counted-in-normal-rounds). F1 changes it live on the page Merged towers.
- **Up to 8 kinds of towers, earned with stars** (24 December). The owner wants more kinds per map, maybe up to 8. Agents chose that you start with 4 spots and that stars open the others: the fifth with 3 stars, then 6, 10 and 14. That way the pick stays a real choice while you still own few towers, a new player's build menu stays small, and stars keep opening something after the last tower at 9. You may bring fewer, but at least one. The most is one number, `TowerKinds` in `data/rules.csv`, and F1 changes it and opens every spot. All of it, with what the simulator says about balance, is in [tower-spots.md](tower-spots.md).
- **A car that gets stuck at the same place again is put back farther away** (26 December). The first time it lands on the good spot from a moment ago, as before. The next time within 10 m of that place it lands 25 m away, then 50 m, then 75 m and no farther, on an older good spot or on the closest marked one that is far enough. Only being stuck or lying on the roof counts, not water and not the R key, and a place is forgotten 10 minutes after the last time. The lead agent asked for it after a robot's car stood still 48 times in one gap of the Dam during a single wave. Both numbers are lines on F1's page about driving.
- **A light press on the gas counts when a car is stuck, and so does a car that rocks against a wall** (26 December). The game called a car stuck when the gas was pressed more than half and the car was slower than 0.9 m/s for 0.9 seconds. Then it hops twice and is put back. Two kinds of cars never counted. In version 9's pictures a test's driver with a quarter of the gas leaned on the rock in the Coast's creek for three minutes, and a player with a gamepad's trigger pressed lightly would have stood there as long. And a car that rocks against a house wall with full gas is faster than 0.9 m/s every moment or two, so its count started over each time. Now the gas counts from a fifth on, and a car with the gas pressed that stays within 1.5 m of one place for 2.5 seconds, never faster than 4 m/s, counts as stuck too. Both are lines on F1's page about driving, and 50 % and 0 seconds are the game as it was. In the cloud's Unreal the trap test left every car to the game for 20 seconds. On the Coast with a quarter of the gas, 502 of 11,495 cars were never put back before and 2 are now. With full gas it was 9 in two runs before and 1 in three runs now. On Redwater and the Dam with full gas nothing changed, 1 and 0 cars, and the game put no car back more often. Not checked: a person with a gamepad. A light press on a slope too steep for it now ends in a hop after a second, where the car just stood before, and the first F1 line is the one to turn up if that annoys.
- **A car that got stuck at a rail or a rock is put back where it has open ground ahead** (26 December). The first put-back set the car on the good spot from a moment ago, 2 to 6 m back and facing the same way at 5 m/s, so it drove into the same rail again and only the second put-back took it away. Now the game looks 7 m ahead of that spot. If something stands there, the car lands at the nearest place on the way it came that has 7 m of open ground ahead, up to 24 m back, or else on an older good spot that has. Where nothing stands in the way the car lands where it did before, and where no such place is found too. The R key, water and a car on its roof are as before. The 7 m are a line on F1's page about driving, and 0 is the put-back as it was. The lead agent asked for it after the PC's trap test. In the cloud's Unreal, old against new: on Redwater 16 drives needed the second put-back before and 3 after, in four runs of the trap test each, on the Coast 6 and 3, and on the Dam 2 and 3 in three runs each. Three in four first put-backs on Redwater still move the car less than 8 m, 74 % against 78 %. Those left over are cars the test started on a ferry's deck or on top of a rock, where the way back ends at an edge. Not checked: the Ship's rail, which the cloud doesn't have, and a person driving.
- **The game keeps no good spot where no car can drive out** (26 December). The PC's trap test found cars between the tank and its invisible walls on the Dam, the Ship and the Corn field, and inside houses of the coast's town, that needed two put-backs. Both places are closed all round, and a car in there was put back into it the first time. Now the first put-back lands outside. One F1 switch on the Driving page turns it off, and the tank's half also follows the switch for the tank's walls. Not checked: a real car in Unreal. The reading that the cars in the town were inside the houses comes from the six places the test reported, which all lie between a house's walls and under its roof.
- **Upright invisible walls along the Jet Bridge and the open pipe's quay, and a post round the Ski's snowman** (26 December). 25 lines in `data/map_guards.csv`, nothing else. The trap test, run in the cloud's Unreal: Jet Bridge 1 or 2 stuck drives against 59 or 60, the quay 2 against 67, the snowman none against 3. In 316 races on Final Boarding Call and 16 on Pipe Dream, each with and without the walls, the rivals take the shortcuts as often and the player needs the same time. On Final Boarding Call no car got stuck on the bridge with the walls and 9 did without, and the race test noted 95 troubles of any kind on the whole course against 110. After the first 64 races it looked as if more cars left the course behind the bridge with the walls. The 316 say it was chance: between the bridge's end and 150 m past the jump that follows, 7 of 2,528 cars left the course with the walls and 4 without, and the cars take that jump at the same speed and from the same place, 18.3 m/s and 2 m from the middle. The walls end 94 m of driving before the jump. The walls stand 0.3 m inside the visible ones, and at both ends of each stretch a short slanted piece leads cars in. On the side of the main road these end pieces are 3.4 m long, not 5.5 m like the others: at full length their corners stood 0.6 to 1.1 m from the main road's edge, and a buggy is 0.8 m wide to each side. Now they keep 2.7 m at the quay and 3.1 m at the bridge, and the trap test finds no more stuck cars there than before. The snowman's post is as wide as its lowest part all the way up, so from the first ledge on, 8 to 14 m above the ground, it stands 2.6 m and then 5.6 m outside the solid shape, where only a flying car meets it.
- **Damage:** the car should do about half of it late in a round. Towers earn XP for damage, not for last hits.
- **All 14 weapon merges stay,** the ones from before the steady weapons. The owner has heard this suggestion and hasn't objected. Dropping one would mean finding its weapons a new partner, because every weapon keeps a way to merge.
- **Two more cameras to try** (24 December): free look, and one that keeps the biggest group nearby in the picture. The owner asked to explore other cameras, but how they work was left to us. Today's camera stays the standard until one of them feels better. See [driving-cameras.md](driving-cameras.md).
- **Kicker:** flips make her shoot faster from the start, not only after her second upgrade.
- **Turned-around surfers** run back about 80 m, twice at most. Bosses never turn around.
- **The lifeguard tower's rescue** comes with the last upgrade of his Rescue path and works once every four waves. The number is today's and can be tuned.
- **Merging two towers** costs 3,500 XP in endless mode.
- **Building anywhere:** not in water, on steep ground, inside houses or right beside another tower, and never so that the car or the surfers can't get past. You see the tower in green or red before you build it, and a short reason when it's red. At most 35 towers, as many as there are squares today. The squares stay as good places. Two towers that could merge snap to the right distance from each other, about 18 m, because the merged models are made for that.
- **Flips end on the wheels** (23 December): a flip only starts if there is time to finish it, and held boost waits while the nose points down if a flip is short on time. On 30 December the agents added a deliberate dive. Press boost afresh with the nose down to override that wait until the nose comes up or boost is released. Otherwise boost still pushes where the nose points. Letting it always wait would make flips with boost fly about 20 m farther. Both are in the F1 menu under Driving.
- **Max Volume** raises damage and nothing else, because no other tower does that for its neighbours. The best boost counts and boosts never add up. Two merged towers join the twelve for him, one with Gurgle and one with Kicker, so every team of four still has a pair that can merge. All of it is in [max-volume.md](max-volume.md).
- **Endless:** you can sell towers for all their XP and build every kind you've unlocked. Replaced effects also restart at level 1. Super weapons can't be picked directly. Empty slots stay for chests, only swapping can be undone, and a tower with two long paths shows the one that finished first, with a crown. The rest is in [endless-code.md](endless-code.md).
- **Items:** a tap drops one behind the car, holding shows an arc and a ring, and letting go throws it. The ring finds the thickest crowd by itself. Items are on the mouse buttons, on Q and E, and on LB and RB, so RB no longer drifts, only B and X. The catapult is a springboard. All of this and every number is in [road-items.md](road-items.md) and can change after playing.
- **The dam:** you win the moment the king falls, even with surfers left. Only 15 solid trees stand inside the map. The timing of the finale is in [finale.md](../art/map-dam/finale.md).
- **The six finds:** shrines start only during a wave and pay once per round, but you can retry the sandcastle and the leap. Which blessings and curses the wheel has besides double jump and square wheels, where everything stands, that Gnorman is an extra tower card, and that the shopping cart drives like a light buggy. All in [finds.md](finds.md).
- **Stars and prices:** how many stars each tower needs, and cars for 2,000 to 5,000 garage points.
- **Race ram scale** (26 December, implementation choice). A normal ram deals 10 × (garage ram damage / 11) raised to the power 0.6. Damage taken from a ram uses the square root of the garage multiplier. The buggy deals 8.3 new and 13.4 fully upgraded. It takes 112% and 100% respectively. Impact speed and mass still count. The race picker shows the scaled car values before driver bonuses. The Race page in F1 blends both values from the old equal cars at 0% to the full race differences at 100%.
- **Race driver bonuses** (26 December, implementation choices). Nana and Bella keep their boost bonuses. Tina takes 10% less damage, Crumbs reaches 30% farther for item boxes, Sir Floats ignores one hit per race and Kevin borrows one of those five bonuses once per race. The other drivers can race without a bonus. The picker shows the car's race numbers before the driver's bonus. Challenges still belong to defense rounds.
- **Races in the menu** (24 December): the owner wanted to click a race and just drive it. Since 2 January 2027 that happens in the Race club, and a race asks only for driver and car.
- **The maps propose Medium, and only the tutorial is on Easy** (28 December, replaces "somebody new starts on easy" of 24 December): people went from the tutorial into a whole round on Easy without noticing. A choice you made before still counts, and Easy is one key away. The start button, Continue, the pause page and the result all name the difficulty. Building opens on the closest empty square beside a road where surfers already walk.
- **Five cars at home on one map** (24 December): the owner asked for five more cars and drivers that suit certain places. Which places, who they are and what they do is ours, see [home-cars.md](home-cars.md). A home car feels less of its map's trouble, or gets more out of its help. It isn't faster there on a plain road, and everywhere else it drives like any other car. Each new driver opens with something you do on that map.
- **The trucks' chain and music** (25 December): the tow truck's growing chain and the ice cream truck's music were in the simulation and in the garage upgrades, but not in the game. They're in now, with the numbers from the tables, see [trucks.md](trucks.md). One thing is ours: whoever grabs hold of the chain takes the weapon's hit once, when they let go, like the ones the dogs hold. The simulation counts it per second. Towing a tower to another square isn't built, so the tow truck still promises a bonus it doesn't have.
- **How the tow truck tows a tower** (25 December): the plan only says "tows a tower to another square, upgrades and all". The rest is ours: the trick button does it next to a tower, the tower is switched off on the hook, it costs nothing, only the map's squares count, and merged towers are too heavy. See [trucks.md](trucks.md#towing-a-tower).
- **The F1 menu in groups** (25 December): the owner was told that it gets groups and a search, that every page and value stays, and that the old list can be switched back on. Which groups there are, which page is in which and how the search works is ours. How it works: [how-to-run.md](how-to-run.md#the-f1-menu).
- **A car's page says what you buy it for** (25 December): the page that picks a car names its trick first, with the trick's button and sentence, then its weapon, the ground it likes and what it does for towers, all from `data/car_extras.csv`. Under that it always says one of five things in the same place: you drive it, it's yours, buy it, how many points are missing, or coming soon. Every tile shows a price or "Yours", and they stand in the order of their prices. Whoever looks at one car and drives another reads "Next with the Buggy" on the button. The garage has the car's name and trick as its headline.
- **The motorcycle's camera** (25 December): a fifth closer than on the cars, because the bike is so much smaller. It multiplies the player's own distance and height, so nobody's settings change. F1, page Camera, has its line.
- **A splash uses a ray where the height map can't know the exact spot** (25 December, the lead agent's choice): where the four corners of its square metre are more than 10 cm apart, where the map found something more than 1 m above it, and on ground deeper than the map looks. Everywhere else it costs no ray. Before that a splash stood up to 87 cm off the ground at steps and edges.
- **The swan stays low downhill too** (25 December): its trick says it glides low over the crowd, and it aims 3 m above the road under it. Its flight holds that height softly, so down a hill it stayed behind the road and was 6 m up. It now aims lower by what the road drops, and F1, page Swan boat, has a line for how much.
- **The six older cars' tricks have a test** (25 December): `-MenuTest=cartricks`, see [how-to-run.md](how-to-run.md). A car only becomes `Ready` once its trick has been seen there.
- **Losing:** after a lost race you just try again. A lost map still gives some garage points.
- **Bosses:** which one comes on which map.
- **The bosses' moves** (23 December 2026): the captain flies to one of the two closest roads at 12 m/s, a fall always takes the same 7 s and can't happen again for 8 s, the shark only dives where the ground is wide enough, the king sends no wave once he's at the tank, and all their numbers. They're in [boss-moves.md](boss-moves.md) and can be tried in F1. Nobody has played with them yet.
- **Bosses:** which one comes on which map, and the five new ones that make it ten: Lord Thermidor (ship), Big Brenda (corn field), Excess Baggage (airport), Cuckoo Klaus (ski valley) and Planet Gouda (moon). Each is the last boss of its map, and each of the five old ones comes back once, halfway, in new clothes. Their names, looks, moves and every number are in [new-bosses.md](new-bosses.md). Nobody has played with them yet.
- **The ten new enemies** that make it 20: which ones, their numbers, their waves and the order to build them, all in [new-enemies.md](new-enemies.md). Nobody has played with them yet.
- **Five new towers** that make it 15: Auntie Ouch (traps that wait), Sublet (walks to the enemies), Tank Topps (makes surfers fight for you), Norbert (sends them the long way) and Clamantha (saves your XP). Which five, their numbers, looks, upgrades and merges are in [new-towers.md](new-towers.md). Nobody has played with them yet. With 15 towers not every team of four can merge any more, so eight more merged towers are suggested there.
- **The five new effects** that make it 20: which ones, their numbers, and a second effect that opens nine of the merges, all in [more-effects.md](more-effects.md). Nobody has played with them yet.
- **Small surprises:** a chest that runs away, six jokes in the middle of a wave, hats for the water tank and places for the coast are only ideas so far, in [more-surprises.md](more-surprises.md).
- **Small surprises on the new maps** (25 December): the owner picked all ten sketches. Agents chose how the first three play: the mice duck in turns, the cow sinks once into her circle, the dog skis at 11 m/s, 10 XP per mouse, 40 XP for the cow and a quarter of the car's health for the soup, and that no small surprise or runaway chest starts in a wave with a map's big event. Goose Control and Reserved pay nothing and hurt nobody: the goose's flight follows the car, and a towel only sits surfers down. Of the last five, the lost duckling pays 30 XP, each rider's pockets 10 XP, and the floss only flings surfers 10 m back. A popped cob and a flying board cost a surfer half a basic surfer's health, counted as the player's hit like the Plughole's things, and still need balance runs. The lift's chair fetches its riders from the piste and puts them back, because the lift is 30 to 110 m off the roads. All of it is in [small-surprises-new-maps.md](small-surprises-new-maps.md) and can be changed in F1.
- **The page "All upgrades"** (24 December): the owner asked for one place that shows them. Agents chose that it shows everything from the start instead of question marks, that it marks what you have in a round, its six tabs, and that Credits is a small button at the bottom now. All of it is in [upgrade-book.md](upgrade-book.md).
- **The next five maps:** which ones, their order, tricks, events and races are only suggestions so far, in [next-maps.md](next-maps.md): a cruise ship, a corn field, an airport, a ski valley and the moon. Building waits until the first three maps and both races are finished.
- **The new maps' tricks:** every number and wave in [map-tricks.md](map-tricks.md), that belts carry bosses too but never make them sit, and that bosses neither sled nor follow lanes, and that flips on the moon wait for jumps of 4 seconds. All of it can be changed in F1.
- **What opens when:** a plan for the first 10 hours and a ranked list of ideas, such as new cars that arrive half upgraded and weapons that come in three groups, are only suggestions so far, in [progression.md](progression.md).
- **Animals on the maps:** only a few at a time, always near the car. They startle and get away but never get hurt, slow anybody down or give XP. All in [animals.md](animals.md).
- **The dam's finale:** every number and second of it, five garage points for each ring and passenger, that the rounds with fewer waves drain the lake at the same share of the round, that cars surf from 9 m/s on, and that the ending always wins on the king's last hit. All of it is in [finale-code.md](finale-code.md) and can be tried in F1.
- **Nonstop waves** (updated 27 December 2026, agent choice). The automatic countdown leaves at least three seconds when you finish building. Enter still starts a ready wave immediately. The existing settings give 20 seconds before the first wave and three between waves. Up to 30% can carry over once all groups have arrived and the boss is gone. See [nonstop-waves.md](nonstop-waves.md) and F1 → Round.
- **Three Road Trip lands that no map has** (2 January 2027, agent choices; the owner asked for new maps and left the themes open): Lunatic Park, Rush Hour and The Big Nap, because they're the farthest from the eight we had, in color, shape and jokes. Ours too: their bosses Rigged Rita, Red Light Fred and Lefty with one move each that nobody else has, what each land does for the car, their two events each and all numbers. They only exist on a Road Trip, so rounds and races stay as they are. F1 → Road Trip land tries all of it.
- **Little Dustins** (28 December): the owner wants an XP magnet far more often, spread over the map. Ours: about twelve in a round from wave 2 on, 110 m of reach, 90 seconds, two at once from wave 14 on, and nothing faded comes back. The big one stays as he is. See [surprises-code.md](surprises-code.md#the-little-ones).
- **Dustin, the vacuum cleaner that brings in all the XP:** who he is, that he comes from wave 3 on and two or three times a round, waits 60 seconds beside a road, and also brings back a tenth of the XP that had already faded. All of it is in [surprises-code.md](surprises-code.md#dustin) and can be changed in F1.
- **The storm tide and Redwater's flood:** when they come and go to the second, that surfers wade up to 0.9 m and swim in deeper water, that new surfers wait until the water is up, that chests and XP float, and that both come back every fifth wave in endless. All of it is in [moving-water.md](moving-water.md) and can be tried in F1.
- **The shows in that water** (26 December): that the car takes surfers off waves with one touch, that the moon's popcorn is worth 27 to 90 XP, that boats take half a surfer's health, that surfers stop for 3 seconds to splash, that the wave's chests ride on boats with one more on top, and every number. Each has its own F1 switch, and what it changes is in one table in [water-shows.md](water-shows.md#what-changes-how-a-round-is-played).
- **The last four mini evolutions are on** (24 December): Joyride, Wobbly Tower, Gulp and Frying Pan. Agents chose that there are up to six saucers and six crab towers, that the flamingo's bite pecks whoever stands beside it, and all the numbers, see [weapon-evolutions.md](weapon-evolutions.md#the-last-ones). The owner hasn't seen them.
- **One fall of the Wobbly Tower takes at most 15 % of a boss's full health** (26 December). A single shot of the evolved crab crew is worth 38,880 on level 5, a halfway boss has 2,600 to 13,000 health on Medium, and a fall gave everything in its store to whoever lay below, so a boss alone under it was gone with one fall. The limit holds after the car's speed, effects and a critical hit, which had made one fall 22 times bigger. What a boss doesn't take stays in the store for the next tower, so it is as strong against crowds as before: the test player won 14 of 32 rounds with and without the limit. `BossFall` in `weapon_evolution_stats.csv` and a line on the F1 page Mini evolutions, where 0 switches it off. The sharks' evolution shares a store the same way and can put up to 15,400 on one boss. That one is open.
- **Ghost cars** (30 December, implementation choice) replay weapon models and impacts with the drive. A volley can show one of each piece, with at most two per weapon and six on screen. Each ghost spends one normal reload on either a close impact or one distant hit. The latter is capped at the smaller of the original shot and a quarter of a ghost hit and gives no spare sheet. With no other weapon the starting Dragster keeps its boo. Spare Sheets still works. Replay controls are under Mini evolutions.
- **The three steady weapons:** that they are a popcorn cannon, a squirt gun and a flip-flop launcher, all their numbers and jokes, and their mini evolutions Movie Night, Fire Drill and Sole Mates. Also their two merges, **Drive-in** (popcorn cannon and flip-flop launcher) and **Fire Brigade** (squirt gun and fire trail), with their round effects. The owner hasn't seen any of it. One part breaks a rule that held for everybody until now: the Fire Brigade's buckets refill the water tank, up to 20 health per wave. All five are in the game since 24 December. That was an agent's choice too, and `Ready` switches each of them off again. Each merge can be taken out by itself. All of it is in [the weapons' README](../art/steady-weapons/README.md) and can be tried in F1.
- **At most 700 surfers at once** (23 December) instead of 450. The owner wants more enemies, but not how many. 700 is careful until the PC has measured 1,000, see [speed-test.md](speed-test.md).
- **How rivals hunt you in races** (28 December, agent choices, the older numbers are replaced): at most two at a time, each attack can be seen for about half a second, you get 6 seconds of peace after a hit, and nobody starts anything in the last 12 seconds. A car slower than 75 km/h gets attacked less often.
- **How fast rivals are** (30 December, agent choices, the numbers of 28 December are replaced where they differ). Ahead of you they go at your usual speed, and at 90% of it once they're 60 m ahead. After a crash, a spin or a stop they give back 90% of the way it cost you, at most what you drive in 4.5 seconds, by going at 80% until then. So standing around is worth no more than one bad crash. The two nearest behind you go up to 130%, all of it from 45 m on. They get there by driving: their engines pull a third harder, they dare 30% more in bends and make fewer than half of their mistakes. The others behind them do a third of that. From two fifths of the race on the chase gets weaker, down to three quarters after four fifths, so a lead counts. A rival you hit doesn't chase you for 8 seconds and drives at 80% of its speed, and a ram gives you half a boost bar extra. Over the last 35 seconds all the catching up fades out, however long the track is, and in the last 12 nobody attacks you or throws anything. All of it is on the F1 page Race rivals. Why: [balance.md](balance.md#what-counts-in-a-race).
- **How races got faster and longer** (30 December, agent choices). Every car is 20% faster than in the garage, and a new buggy also gets 60% of the way to a fully upgraded one. Upgrades still help. Tracks aren't scaled up: they get longer along the road only, with more hops, bumps and things that drop in the new parts, and bends get wider. All seven tracks have a longer version now, 4.1 to 4.4 km instead of 1.9 to 2.5. Everything the longer part got beside the road is set onto the ground, water or deck there, and `Game/Tools/settle_race.py --check` counts what isn't. A longer track keeps a best time of its own, and the old one stays. F1 → Race feel → FASTER RACES switches it off. Winning got easier on the longer Salt Rush, 65% instead of 44% for the test driver in a new buggy, and is being worked on.
- **How strong the rivals are in each race** (28 December, agent choices): a good player in the car they have by then wins about half to 60%. Each race has three numbers of its own for that in `race_tracks.csv`: `RivalPace`, how fast its rivals are on the last part, `RivalPaceLong`, the same on its longer version, and `RivalWait`, how much of the waiting far ahead it wants. Races know no difficulty. In Down the Drain the rivals also ease off for the flood, which carried them away so that nobody could win. Measured with robot drivers, see [balance.md](balance.md#how-hard-the-races-are).
- **What upgrades bring in races** (30 December, agent choices). A fully upgraded car should win about 10 to 15 points more often than a new one on every track, and never less. Before, it often won less, because the rivals copied everything you bought. Now they drive up to 3% slower than you against a full garage, times a number of each race, and every upgrade gives a fortieth of it. See [balance.md](balance.md#what-counts-in-a-race).
- **A 225 m sprint after the first win on each course** (31 December, agents’ choice). The chase eases before the sprint. Rivals ahead then use their own speed and boost. The 450 m trial left too few close finishes. In F1, Always enables it before a win and a distance of 0 switches it off. See [the results](balance.md#the-final-sprint).
- **Every car can win races** (30 December, agent choices, within what the main agent set: each car about 15 points around the buggy, new and upgraded). First the car itself is repaired, and only what's still missing goes to the rivals. **The bumper car** bounces off a rival by the difference in speed and keeps 30% of it. Before, it was thrown back as if the rival were a wall. The bumper car and dragster each get half the extra advantage the rivals give upgrades. On the long Salt Rush that changes their pace against the fully upgraded bumper car from 96.7% to 98.35% and leaves a new one alone. **The dragster** turns in faster and has 10% more grip, and for 1.5 seconds after a landing up to twice as much, all of it only in races. It was off its line before every crest. **The rivals** go slower against the stretch limo (5%), the dragster (3%), the ice cream truck (2%) and the swan boat (1.5%), and faster against the popcorn harvester (2.5%) and the snow cat (1.5%): `RacePace` in `cars.csv`. All of it is on the F1 page Race rivals.
- **Chests from enemies lie where a new car gets to** (2 January 2027. The owner asked for it after half of them were out of reach on the ship, how is the agents' choice): only where a brand new car gets without a boost or a jump, never on a gangway where surfers land or outside of a railing, with 5 m of room around them. From anywhere else the chest jumps to the closest such place, in up to 1.9 seconds and with a trail. Stars only move when no car gets near them at all. F1 → Loot lets somebody lose one at each landing.
- **Where chests stand** (28 December 2026, agent choices). At least 60 m from the border and 25 m apart. A new buggy drives at each spot from up to 32 places around it: at least a quarter of the tries have to touch it, and nine of ten of those have to stop on the map with a way back to the tank. With a full boost it's eight of ten. 14 of the 96 spots failed and moved, most of them down from the air. A chest that an enemy loses lands where a way leads to the tank, at least 25 m from the border, up to 120 m from where he was beaten. F1 → Loot.
- **Riders** (27 December 2026, agent choices). From wave 14 a group of eight ordinary or noodle surfers sets out with a short warning. Their boards carry them at up to 9 m/s or three quarters of the car's top speed, whichever is slower. A moving car only gets a warning when eight walkers can cross its path from ahead or a front quarter in 4.5 to 8 seconds. They wait out hard turns and drifts. Once they launch, they commit to that line so a turn can shake them off. A stopped car can be approached from any side. They dismount at 5 m. Weapons do full damage throughout. Each rider gets two full-strength swings at the car including misses, then heads for the tank. One ram still beats a rider. Towers still concentrate on the tank while riders are on their boards. Groups wait at least 12 seconds and for room under the cap of eight, including foot chases. No new group starts for five seconds of play after building, cards or pause. The new switch on F1 → Crowd starts on even for players who disabled the former attack. Switching it off again sticks.
- **The lightning link says whose it is** (28 December 2026, agent choices). All its wires are the same crooked yellow lightning now instead of one color per tower. They start with sparks at the cat on the car, every shock sends a flash from the car to the tower, and a bolt jumps to whoever is hit. At the first wire a sign names the weapon, once in a save. A merged tower counts as one tower and is held at the half that's nearer to the car. Before, it took up to three of the four wires, and one of them ended in the empty gate in its middle. Damage and reach are as before. F1 → Weapon habits and First hour.
- **Driving signs** (27 December 2026, agent choices). Both HUD settings allow two directions and a separate one for the boss. Show the tank attackers together, a tower recently struck or put to sleep, or where the last five distant stragglers are after the last landing. Other crowds stay on the small map. Chest light, tag, map and arrow use gold. A larger map diamond and the word “Rare” distinguish special chests. F1 → Signs.
- **Where the crowds come from** (24 December): three of four basic surfers leave the roads, as the owner decided, but from wave 11 on every wave has one main road where 65% of it lands and stays together. It's another road every wave. That way there's always one big crowd for the car and still somebody coming from every side. Nobody leaves in waves 1 to 7 and the full share only does from wave 15, because the few early towers stand at the roads and the tank lost a quarter in the first ten waves without that. Towers kept their ranges. The numbers are in `rules.csv` and on the F1 page Crowd.
- **The camera pulls back in a thick crowd** (24 December, evening): every camera lifts and pulls back with the number of surfers right around the car, so no surfer stands in front of the lens. **Sending the crowd to the car was tried and is switched off:** a main road nearest to the car, surfers who turn to the car within 60 m and coming in on the car's side brought no more surfers near the car over 48 rounds each, in the simulation and in the real game. The three numbers are in `rules.csv` at 0 and on the F1 page Crowd.
- **Shade on the Moon can be read** (31 December, asked for by the lead agent after pictures of wave 27): the light from its black sky is 6.5 times as strong and less violet, so surfers and towers in shade show their faces and colours. The sun, the hard shadows and the sky you see are unchanged, and no other map or race is touched. F1 → Moon: what you see, where 100 and 100 are as it was.
- **Big things in front of the camera** (31 December for the towers, asked for by the lead agent after pictures of wave 27, before that 25 December): a tower between the camera and the car, or one that fills the picture from close by, turns see-through like trees and houses and comes back when the camera is past. 20% of it stays visible, half while the player aims, and all of it while they build. Until then it shrank to 35%, which still hid the car. Towers still have no wall for the camera. Big map pieces without a wall, like a plane's tail or a line of pennants, turn see-through the way houses do and don't push the camera. Both have a switch on F1's **Camera** page.
- **A long octopus arm is as thick as one of 9 m** (25 December, agent's choice): at 18 m it was twice as thick and lay across the picture like a pink road. F1, **Driver's view**, has the number.
- **Balance numbers:** the lists called "My choices, not yours" in [balance.md](balance.md).
- **The game shows which towers hit flyers** (25 December, asked for by the lead agent after the balance tests, the owner hasn't seen it): a small kite on those towers in the menu and the building view, on the tier that brings it for the Whirlpool and Sublet, and a tip before a round's first flyers when no tower that stands reaches them. The facts are `data/tower_flyers.csv`, checked against the game for every tower and tier. No number of a tower or surfer changed. See [flyers.md](flyers.md).
- **Tower savings and goals, updated 28 December.** Automatic buys use savings alone unless the player enables wallet top-ups. Each tower can plan both paths. See [tower goals](tower-goals.md).
- **Each upgrade path says what it is for, before you buy it** (25 December, asked for by the lead agent after the balance tests, the owner hasn't seen it): one line beside the path's name on the upgrade screen, for all fifteen towers. The Lighthouse's Lookout said "Help other towers", which sounds like the weaker choice, and it is the path that doubled the average player's wins. The lines say what a path does and never which one is better. They are `data/path_lines.csv`, and `harness/path_lines_check.py` fails when a line names an amount or a tier that `data/tower_stats.csv` no longer has. The short names stay. No number of a tower changed.
- **Own volume sliders for the engine, for weapons and fights and for the driver, and a quieter start** (27 December. The owner asked for easier control and sensible defaults, because the engine was too much at first. The numbers are the agents', after two listening rounds): a new game starts about 8 dB below full, with the engine lowest. Whoever has settings keeps every volume. The engine steps back at steady speed. See [art/sound](../art/sound/README.md#after-listening-to-real-play).
- **Your driver talks, in rounds and races** (26 December. The owner said yes to it on a card, the numbers are the agents'): a line at the start, at about every second boost, on jumps of 1.2 seconds or more, at a hit, and at the end, with at least 4 seconds between two. A third of the hits get an "ouch", every hit counts at 30 health or less, but never two within 12 seconds. The settings have a switch and a loudness, and F1's page about sound has every number.
- **How the new roll, throwing out and the small signs work** (26 December, agents' choice. The owner decided that they come, but hasn't seen them): the new roll never brings one of the three cards that just hung there, unless so little is left that the old ones have to fill up the three. Only one thing goes per round, and another card takes its place at once. Something the car already has can go too, and then stays at its level. A golden chest still has its rare card after both. A roll that isn't used is gone with the wave. "Strong now" means the weapon alone, at level 1, holds at least as long as Personal wave does. Effects are strong when their first level gives a third or more of the last one. How many new rolls a wave and throw-outs a round has is in `rules.csv` and in F1, page Loot. The test robots only use it when asked, see [harness.md](harness.md).
- **The lullaby singer doesn't sing for a tower the car stands beside** (25 December, found in the harness check of all special enemies, agreed by the lead agent): that tower woke in the same moment, so the song was for nothing and two sounds played at once. A song that ends with the car there puts nobody to sleep. The distance is the one that wakes a tower, `WakeWithin`, now also on the F1 page of the special enemies. No number changed.
- **How the gentler first hour works** (25 December, agent's choice. The owner switched it on, but hasn't seen the details): a brand new save is offered [the tutorial](first-hour.md#the-tutorial), gets something new after each of its first two rounds also when they're lost, at most two new towers or tower spots after one round with the rest after the next ones. Cars keep their prices: the motorcycle at 1,200 will be the first car within 90 minutes. Somebody who loses two whole rounds in a row on Medium or Hard without ever having won gets a tip on the results page that Easy is one click away, at most twice. Only a save that is empty while the switch is on ever changes. Every other save plays exactly as before, and nobody loses anything they have. `FirstHour` in `rules.csv` is 1, and the F1 page **First hour** has the switch and every number. See [first-hour.md](first-hour.md).
- **Friends get one zip, and F3 makes them one to send back** (25 December, asked for by the lead agent, the owner hasn't seen it): no user name, computer name or folder path is in it, and the game sends nothing by itself. In the owner's own version the zip is off, with a switch in F1, **Problems**. See [for-friends.md](for-friends.md).
- **The basic enemies dress for the map** (26 December, agent's choice which map gets what, the owner hasn't seen it): desert clothes only in Redwater, dam clothes only at the Dam, the coast's on all other maps, the same split as for the ten newer enemies. The rubber surfer wears the art's desert colors in Redwater. The leader has no desert clothes in the art, so there he wears the coast's. F1, **Newer enemies**, brings the coast's clothes back everywhere.
- **The shopping cart shows up only once you own it** (26 December, agent's choice, the owner hasn't seen it): then its tile stands beside the buggy, with a picture and a garage of its own. Its fourth wheel lies on a shortcut of the Salt Rush, and only you can pick it up. It has no price, and it keeps the buggy's weapon and trick, without the surfboard.
- **The Tsunami's whales are whole whales that leap** (28 December. The owner asked for a better looking merged weapon. How it looks is an agent's choice, he hasn't seen it): five leap out of each of the car's rings and dive back in, in the whale drop's own model and proportions, and the ring is one closed, lower wave. In the Big One they burst out of its face, and the last one belly flops beside the heap. Damage, reach and timing are as before.

## Still open

Don't treat a suggestion in another doc as the answer to any of these.

**Progress across the modes**
- **How upgrades work between the four modes** (2 January 2027): agents suggest that money and strength stay in each mode, and that one passport with gifts to see and hear spans all of them. [four-modes.md](four-modes.md) has the design and what waits for the owner.

**Enemies away from the roads**
- The numbers, of which an agent picked the first for now: how many stay on the road (see above), new ranges for towers and weapons, how far the decoy reaches, how close a tower breaker has to come, and how slow and how many the car hunters are.
- How far each enemy's attack on the car reaches and how much damage it does, and how much a fast ram costs you.
- Whether a few strong enemies are tied to a fixed path as their weakness, and which ones. That's only a maybe so far.

**Towers, weapons and items**
- Whether more towers should heal or strengthen others, besides the support tower.
- How much stronger each merged weapon gets, in numbers.
- Which two items come first, and what they cost. Suggested, and the [plan](road-items.md) is written that way: Grandpa's Nap and an angry goat, each free once per wave. Both can change after playing.

**Surfers out of reach**

**A finale that ends**

**Driving**

**Races**
- Whether the rule for warnings also counts in races, where a sign says that a rival is about to ram you.

**Music**
- Which of the game's own songs are good enough, map by map. Before the game is sold, the songs from Flow Music go out or their rights get cleared, see [music-rights.md](music-rights.md#before-the-game-is-sold).

**Maps**
- Whether the dam has the right number of jokes.
