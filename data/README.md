# Game data

Every gameplay number lives here as a CSV. [docs/balance.md](../docs/balance.md) explains the choices in plain words.

## Loading in Unreal

1. Make a row struct (`FTableRowBase`) per file with fields named like the columns. The first column, `Name`, is the row name and needs no field.
2. Import the CSV as a Data Table and pick that struct.
3. After changing a CSV, reimport it.

Whole numbers and decimals can all be `float`. `True`/`False` columns are `bool`, names are `FName`, and `DisplayName`, `What`, `Theme` and `NewAtThisLevel` are text for people. Lengths are meters and times are seconds, so multiply lengths and speeds by 100 for Unreal units. `None` means empty.

Run `node sim/check-data.mjs` after an edit. It checks all tables against each other, the code, the pictures and the sounds, and says how to fix what doesn't fit. Add `todo` to see what is still unfinished.

## Files

| File | One row is |
|---|---|
| `rules` | A single number, like tank health or how long XP lies on the ground |
| `difficulties` | Easy, Medium or Hard. Multiplies enemy health, damage and count. The menu shows Easy and Hard next to Medium, so Medium can have any numbers. `LateHealth` from wave `LateFromWave` on is the harder end. `GrowHealth` and `GrowDamage` are an early rise that grows in from wave `GrowFromWave` and is all there from wave `GrowFullWave`: 1, 1, 0, 0 is off |
| `balance_before` | One number that the balancing changed: what it was, what it is and why. `node sim/balance-before.mjs` writes it, so run that after changing a number |
| `waves` | One type of enemy in one wave |
| `endless_waves` | One step of endless mode, and which wave it copies |
| `endless` | One number of what's special in endless, like how much XP selling a tower gives back |
| `reactions` | One of the 15 reactions: its two states, the damage as a share of full health, how far it reaches |
| `leaves` | What a hit from one weapon or tower leaves on a surfer: wet, cold, hot, zappy, floaty or bonked |
| `unlocks` | One thing you unlock, and what it takes |
| `wave_scaling` | One wave: open roads, enemy health and damage, `XpMultiplier`, chests on the map |
| `enemies`, `boss_moves`, `enemy_moves` | One enemy, one number of a boss's special move, and one number of what an enemy does besides walking and hitting. Without `enemy_moves` they all just walk and hit |
| `boss_tips` | One boss and the line about what helps, for the screens |
| `enemy_tips` | One enemy who is no boss, and the line for the first time he comes and for the page "Enemies". At most 80 letters, so it fits in two lines |
| `water_tank` | One look of the tank, used from that share of health down |
| `cars` | One car as you get it, before any upgrades |
| `car_extras` | One car's favorite ground, tower bonus and unique trick |
| `items` | One item the car can throw, see [docs/road-items.md](../docs/road-items.md) |
| `item_steps` | One of the three steps in which a thrown item grows with the waves: from which wave, how many come, how far, how wide, how hard |
| `towers`, `tower_upgrades` | One tower, and one of its 12 upgrades with price and text |
| `tower_stats` | One number of a tower or upgrade |
| `handbags` | One size of Nana's Handbag that Big Phony throws (`FromTier`, `Holds`, `Health`, `HealthPerWave`, `Shares`), see [docs/big-phony.md](../docs/big-phony.md) |
| `merged_towers` | What two tier 6 towers become, the one extra power they get, and the handbag twists (`BagReach`, `BagPush`, `BagSlowSeconds`, `BagShock`) |
| `merged_looks` | How each merged tower plays in the game: its model, sounds, where the two towers stand in it, how fast it moves, what caught surfers do, and how big Kicker's ramp is next to her own |
| `tower_flyers` | Whether a kind of tower hits surfers that fly: `Always`, `Never`, or `Path` with the path and the tier it starts at. It decides where the kite symbol shows and what the tip before the first flyers names, and changes nothing a tower does. `python3 harness/flyer_check.py` fails when a row isn't true, see [docs/flyers.md](../docs/flyers.md) |
| `path_lines` | The one line beside each upgrade path's name on the upgrade screen, which says what the path is for. A line that names an amount or a tier has the stat behind it in `Stat`, `FromTier`, `Least` and `Most`, and `python3 harness/path_lines_check.py` fails when `tower_stats` no longer fits. It changes nothing a tower does |
| `merge_effect_stats` | One number of a merged weapon's round effect. The `On` row turns the effect off, and the weapon still works. The rules are in [docs/merge-effects.md](../docs/merge-effects.md) |
| `weapons`, `weapon_levels`, `super_weapons` | One weapon or super weapon, one of its levels, and one merge |
| `weapon_evolutions`, `weapon_evolution_stats` | The mini evolution of one weapon, and one number of it. See [weapon-evolutions.md](../docs/weapon-evolutions.md) |
| `effects`, `loot` | One effect with its 3 levels, and one rarity |
| `drivers` | One driver |
| `strips`, `strip_paints` | One picture strip of `art/effects`: its grid, speed, size and where it stands; and one set of colors for them. See [docs/strips.md](../docs/strips.md) |
| `garage_upgrades`, `garage_stats` | One garage level with price and text, and one number it changes |
| `garage_points` | One way to earn points |
| `passport_gifts` | One gift from the passport: where it goes (`Roof`, `Horn`, `Show`, `Title`), its picture, its model or sound, and how tall or loud it is |
| `race_tracks`, `race_places` | One race course with its track file, texts, rivals' pace and how much they wait, and one spot on it to start from. A new race needs a row here, its level in `MapsToCook` and `Import-Race.ps1 -Track <Name>`. Its card in the menu then comes by itself: its course in the Race club opens with the map in `OpensMap`. `Import-Art.ps1 -Only screens` makes the card's picture from `1-start.jpg` in the `renders` folder next to its `Art` file |
| `race_cups`, `race_duels` | The Race club: one cup with its races (`Course` or `Course:Rules`, in order), the cup whose trophy opens it, and points for gold, silver, bronze and gold again. One rival to beat alone, with the course, the class and the points |
| `race_modes`, `race_classes` | One set of race rules: what the boxes hold (`All`, `None` or an item), shares of health, of how much rivals go after you (`Fight`) and of their speed (`Pace`), how much boost comes back every second (`Tank`), and when the last one has to go (`OutFirst`, then every `OutSeconds`). One class of rivals with their speed, fight and the share of a cup's prize |
| `race_medals`, `race_ranks` | The gold time in seconds on the longer version of a course; silver is 7% and bronze 16% slower. One rank on the card with the stamps it takes and its points |
| `race_belts` | One belt on a race road: where along it in metres, how far to the right of its middle, how wide, and its speed in metres per second. Below zero it runs against you. One with `Carpet` in its name looks like a woven carpet |
| `race_types`, `race_rivals` | One kind of rival vehicle, and one of the seven rivals with their character |
| `race_items`, `race_points`, `race_rules` | One race item, one way to earn style points, and every other race number |
| `finds` | One number of the hidden things on the maps, see [finds.md](../docs/finds.md) |
| `find_spots` | Where one of them is, for maps whose level has no marker for it. Metres of the map project, `Heading` is the way you drive there |
| `race_moved` | Where things stand on the longer version of a race's track. `X` and `Y` are their place on the track as it was built, from `find_spots`, `map_guards` or the code, `ToX`, `ToY` and `Up` say where that is now, in metres. Written by `Game/Tools/stretch_race.py`, never by hand |
| `wheel_fields` | One of the twelve fields of the Wheel of Misfortune. Even fields bless, odd ones curse |
| `duck_places` | Where the Golden Duck's pole stands on one car, in metres from its middle, and how long it is |
| `secret_towers`, `secret_cars` | What you have to find first: Gnorman, and the shopping cart, which copies the numbers of the car in `Like`. `TrickWhat` is what its trick says instead of that car's |
| `card_signs` | The small signs on a chest's card. `Does`: what a player has to do for it, `None` is nothing. `AtFirst`: `Strong` or `Grows`, for effects the game works it out. `Flyers`: only for effects that hurt somebody themselves, a weapon's sign comes from what its shots hit. Things without a row work by themselves. `python3 harness/card_signs_check.py` fails when a row isn't true, and `--strength` measures `AtFirst` |
| `surprises` | One number of the chest that runs away, of the tank's hats or of Dustin the vacuum cleaner, see [surprises-code.md](../docs/surprises-code.md) |
| `tank_hats` | One hat for the water tank: its map, what you have to do for it and how often, its icon. `Ready` is False while something it needs isn't in the game |
| `trophies` | One achievement: what it counts (`Stat`) and how many (`Amount`, `All` for every one there is), its name, text and picture. `Points` are for Game Center. Names never change once the game is out. See [store-features.md](../docs/store-features.md) |
| `boards` | One leaderboard: `Time` for a race, `ExtraWaves` for extra waves in Endless |
| `maps`, `map_roads`, `map_road_points`, `map_sites` | The coast and Redwater, copied from the map project |
| `square_kinds` | What a special tower square gives. `Sign` is its symbol in the build view, `None` for the one with its own. `Amount` 0.25 is a quarter, `Seconds` how long the slow lasts, `Line` is the build view text with `{amount}` for the percentage and `{seconds}` for the duration. Which squares they are is the column `Kind` of `map_sites`, see [special squares](../docs/special-squares.md) |
| `map_loot_spots` | Where chests stand, in meters. `Z` is the height of the ground there, or of the chest where it hangs in the air. The game goes by this table and no longer by the markers in the maps. Every spot has to be driven at before it counts, see [the harness](../docs/harness.md) |
| `wildlife` | One animal that lives on a map: how many, how shy and how fast. See [the animals](../docs/animals.md) |
| `finale` | One number of the giant dam's finale, see [finale-code.md](../docs/finale-code.md) |
| `map_events` | One big event of a map. `Kind` is `Water` for a flood with its height, seconds and sounds, see [moving-water.md](../docs/moving-water.md), or `Show` for the newer maps, see [map-tricks.md](../docs/map-tricks.md) |
| `storm_lanes` | One way a wave takes in the storm tide, from out at sea to the shore, in metres as in Blender. `Road` is the road its surfers belong to. See [water-shows.md](../docs/water-shows.md) |
| `regatta_river` | One point of the lap the boats row in Redwater, in metres as in Blender. The last one leads back to the first |
| `map_guards` | Invisible walls that only cars feel, at places where they got caught or got out. `Map` is a map's name, or a race's from `race_tracks`. A wall runs from `X`, `Y` to `ToX`, `ToY` in metres as in Blender, and is solid to the right of that way, `Depth` thick, from 1 m under `Ground` up to `Top`. With both points the same it's a round post, `Depth` wide from its middle. Test drives with the same table: [sim/drive](../sim/drive/README.md) |
| `map_tricks` | One number of a map's trick, with its line in the F1 menu: unit, step, least and most. `Digits` is how many decimals it shows, and the unit `switch` makes it an on and off. See [map-tricks.md](../docs/map-tricks.md) |
| `trip_zones` | Road Trip: the shape of each land in metres (hills, dunes, craters, flat tops, channels, launch humps, pools), its paint in sRGB and how it drives. `Fits` names the lands that may lie in between when this one is the main land of a leg. The first two rows make the short test route |
| `trip_light` | The light of one land in Road Trip: clouds, night, sun, sky, haze, exposure, and the colors (`X`, `Y`, `Z` are red, green, blue, linear) of the sun, the sky and what bounces off the ground |
| `trip_routes` | One route of Road Trip: where it starts, which lands its exits lead to (`\|` between them), where the king waits, its rule from `trip_cards` (or `None`), how much crowd, toughness and gas money against the usual, and the land whose exit opens it |
| `trip_own_rules` | What can be picked for an own route of Road Trip: the house rules from `trip_cards` (Good) with how much tougher everybody gets to make up for it, and the luggage from `trip_luggage` (Bad) with how much more it pays. **The codes that friends send each other count on the order of this table, of `trip_zones` and of `trip_levels`, so new lines go at the end of each half.** At most 31 good and 15 bad ones, and 16 lands |
| `trip_trims` | Things for the car on a trip that only look good. Kind is where: Top (on the antenna), Air (beside the car), Tow (on a string), Fall (flies about when a boss falls) or Horn. Piece and Clip are a model and its move from `props.json`, Scale and Up (cm) fit it there, Many and Gap (cm) are for several in a row, and Move is how it follows, or the sound of a horn. Price is in gas money, and 0 means that a challenge with OpensKind Trim gives it, or that everybody has it |
| `trip_masts` | Where the antenna of each car stands, in metres from the middle of the ground under the car: behind, left and up, then how high the whole car is, where it ends at the back and how wide it is to one side. Measured on the models, so a new car needs a line |
| `trip_boss_photos` | Three photos of each boss for the scrapbook: how many seconds the quick one has, what the third one wants (Way Trick is the boss's own trick in the second half of the fight, Ram is ramming while the boss is open) and how often, and the names. A new boss needs a line, and the challenge PhotoAll has to ask for three more |
| `trip_freight` | What can be delivered on a trip: who sends it, its model with size and height, after how many bosses it arrives (Stops), what all of it pays on medium, what it can't stand (Rules, explained in `TripFreight.h`) and what it is good for (Stats). Of a customer's three things the second comes after one delivery and the third after three. |
| `trip_customers` | Who sends the freight, and the sign for the car door after four deliveries: one thing better and one worse. |
| `trip_levels` | Easy, Medium, Hard and Wipeout in Road Trip: crowd, toughness, what hits take, boss health and gas money against the usual |
| `trip_jobs` | One job on the road in Road Trip. `Kind` is what there is to do, `Lands` where it's offered (`All` or names with `\|` between), `Need` how many or how many seconds of it, `Seconds` the time (0 works it out from the distance), `Prize` a `Chest`, `Stars`, `Money` or a `Repair` |
| `trip_minutes` | One theme of a Road Trip minute: the land it belongs to (or `Any`), from and to which minute it fits, who comes with which weight, how many against the usual, and events with the second they start in |
| `trip_squads` | One mixed enemy squad in Road Trip: three cooperating enemy kinds, their counts, formation reach, cooldown, bonus XP, icon, colour, and driving answer |
| `trip_bosses` | One Road Trip boss: the land they live in (`Last` waits at the end), after how many bosses they can come, health and pace against the usual, moves (`/` between his three acts, `\|` between moves), and the tip on screen |
| `trip_second_half` | Road Trip bosses' second halves: trigger health share (`Trigger`), banner title and driving hint (`Title`, `Hint`), verified sound cues (`Sound`, `EffectSound`), ground warning seconds (`Warn`), cadence (`Cooldown`), base damage (`Damage`), dimensions (`Radius`, `Length`), and boss-specific tuning (`Extra`). The code is in `TripSecondHalf.cpp` |
| `trip_cards` | One card of Road Trip that isn't a weapon or an effect. `Kind`: a `Stunt` does something while driving, a `Souvenir` comes from a chest and can be had many times, a `Rule` comes from a boss, a `TuneUp` when everything is full. `Stat` and `Stat2` are the numbers it adds, `None` when the code does it. `Rarity` 0 to 2 |
| `trip_dares` | One trip of Survival with its own car, driver, route and rules, what to do on it, and what its trophy gives on every later trip |
| `trip_features` | One thing in Survival's garage that opens later, such as leaving a card at home |
| `trip_luggage` | One thing that makes a trip harder and pays more |
| `trip_secrets` | One secret of a land: where it is, what to do there, its hints and what it gives |
| `trip_cars`, `trip_drivers` | What a car and a driver bring to a Road Trip: the first weapon (`None` is the car's own) and its `Rank` at the start, a stunt, a souvenir, and the number that grows with every level up to `Most`. `trip_challenges` says what opens it, `Price` buys a car without that. `Health` is how many times its health from a round a car has in a trip, and the car counts as one of its `Set` |
| `trip_shop` | One thing in Road Trip's own shop between trips. `Group` is its part of the page. `For` is `All`, or `Car` for a part that is bought for each car alone. `Stat` and `PerLevel` are what it adds, `Price` is the first level in gas money, and `Growth` how many times dearer each next level is. `Levels` 0 has no end. `Icon` is a picture from the game. A challenge that opens a `Ware` locks it until then. The prices of cars are in `trip_cars` |
| `trip_goals` | One challenge in Road Trip: what it counts, how much it asks for and what it opens. The columns are explained in [docs/road-trip-garage.md](../docs/road-trip-garage.md) |
| `trip_challenges` | One challenge of Road Trip. `Count` is what the trip counts, with `@Moon` only in that land. `Scope` `Trip` has to happen in one trip, `Total` over all of them. `Opens` is the car, driver or card it unlocks |
| `trip_awards` | The same challenge for every route, car, set or super weapon (`For`). `{N}` is its name and `{T}` its title. `OpensKind` `Money` pays `Opens` in gas money, `Badge` lets a trip start with one card of that set |
| `trip_sets` | One set of Road Trip: weapons, effects, stunts, souvenirs and rules that belong together (`Members`, with spaces), and in words what two, four and six of them do. The code for it is in `TripSets.cpp` |
| `trip_specials` | The special move of one driver in Road Trip: seconds until it's charged, seconds it lasts, and what it says on the screen. The code for it is in `TripSpecial.cpp` |
| `trip_ranks` | One step of a car's ladder (1 to 10) or a driver's (1 to 7) in Road Trip, with the words for it. Kind is `Number` (a stat and how much), `Gun` (one more first weapon to choose), `Stunt` and `Souvenir` (there from the start), `Start` (Stars, Money, Charge or Gun), `Rule` (the code is in `TripCarRules.cpp`), `Better` and `Second` (in `TripDriverRanks.cpp`, the value is how long the second special lasts). How many miles a step takes is in `TripLadders.cpp` |
| `trip_dares.csv`, `trip_luggage.csv` | Road Trip's odd trips with a trophy each, and what makes an ordinary trip harder for more pay. The rules they are made of are explained at the top of `TripDares.cpp`. `python3 harness/dare_count.py` drives them |
| `passport` | The numbers of the passport for all modes: what brings a stamp, how many fill a page, and how many pages bring a gift. [docs/four-modes.md](../docs/four-modes.md) explains it |
| `trip_days` | One headline of Road Trip's trips of the day, the week and surprises. `Rules` are those of the dares, `Stats` are numbers against the usual (with `\|` between), `Cars` the ones it works with (`None` for all), and `Long` whether it can be half of a week's trip |
| `trip_detours` | One of the ten steps that make a won Road Trip route harder. Each keeps all steps before it. `Pay` is the gas money for the first win |
| `trip_vacations`, `trip_stops`, `trip_keepsakes`, `trip_meetings` | Vacations in Road Trip: the journeys, the kinds of stops, what one brings home and who stands at the roadside. [road-trip-garage.md](../docs/road-trip-garage.md) explains them |
| `trip_deals` | One deal at the roadside in Road Trip: what you get, what it costs in words, and its numbers, which `TripDeals.cpp` explains |
| `trip_plates` | The license plates of one car in Road Trip: what is stamped on them for a win on medium, hard and wipeout, and where they sit, in cm behind, left of and above the middle of the ground under the car. Measured from the models in `art` |
| `trip_letters` | One letter from a driver in Road Trip: its text, what the driver asks for, what counts for it (over all trips with this driver, or in one alone) and the money it brings |
| `trip_parcels` | What a driver whose four letters are answered sends along on a trip: Snack heals, Fuel fills the boost, Money, Box, Gold, and Bang sweeps the road |
| `trip_recipes` | Two things on the car that do something together in Road Trip: what starts it (When, Amount), how many seconds lie between two times (Rest), what happens (Do, Times, Metres, Power) and the hint in the scrapbook. `TripRecipes.cpp` knows every When and Do |
| `trip_laps` | Road Trip's endless laps after the win (`Kind` is `Lap` or `Prize`): ten named laps with a lasting twist and an album trophy each, plus twelve lap-only great prizes |
| `trip_weapons` | How many times an ordinary weapon's damage it does in a Road Trip, to the crowd and to a boss. `Plain` ones go for a boss the way they did before their trick, because the trick does nothing to him. `Start` is how much faster a car's first weapon fires at level 1 (1 is twice as fast), gone at level 5. `Beside` is how many metres around its target the others take 60% of a hit. Weapons that aren't here hit as in a round |
| `trip_arms`, `trip_arm_levels`, `trip_arm_evolutions`, `trip_arm_evolution_stats`, `trip_arm_merges`, `trip_arm_effects`, `trip_arm_signs`, `trip_arm_leaves` | The weapons and merges only Road Trip has, with the columns of `weapons`, `weapon_levels`, `weapon_evolutions`, `weapon_evolution_stats`, `super_weapons`, `merge_effect_stats`, `card_signs` and `leaves`. They are added to those only while a trip is on. See [docs/road-trip-weapons.md](../docs/road-trip-weapons.md) |
| `trip_scenery` | Road Trip: what stands on each land. The big sights with their name and prize, the giants (`Giant`) you see from a kilometre away, and the houses, trees and small things with how many there are on a tile and where they may stand. From the share `Crown` of its height on a tree is wide enough to hide the car, and 0 is a fir with branches down to the ground |
| `trip_yards` | Road Trip: the ground around a big sight. `Form` is `Flat`, `Hill`, `Crater`, `Ring`, `Jump`, `Canyon`, `Island` or `Dam`, and `High` how high or deep it goes in metres. A road leads round every sight and to the nearest big road |
| `trip_sights` | Road Trip: what stands around a big sight and belongs to it, one part a line, like in `trip_places`. `X` and `Y` are metres from the sight |
| `trip_roads` | Road Trip: the roads of each land. `Pale` is the colour of their earth (0 red, 0.5 dark brown, 1 pale sand). `OffRoad` and `OnRoad` are shares of the tires' grip beside and on them, and `Boost` is how much of a full boost a second on them gives. `Banks` is how high the ground rises here and there beside them, in metres |
| `trip_horizon` | Road Trip: what you see behind the end of the land and never reach. `Models` stand in a ring of `Many` at `Far` metres, or once around the car if `Many` is 0. With `Sea` there is water `Z` metres high |
| `trip_shows` | One event of a land in Road Trip. `Kind`: `Roll` is a wall that a jump clears, `Solid` a thing that rolls through, `Fall` comes down in `Count` places, `Burst` throws up whoever stands there. `Half` is half its width and `Long` how far it goes or around the car it reaches, in metres, `Tall` how high a car has to fly over it, `Hurts` percent of a surfer's health, `HurtsCar` what the car loses, `Throw` and `Up` m/s. An event needs its drawing in `TripShows.cpp` |
| `trip_toys` | What a thing along the road does in Road Trip. `Name` is a line of `trip_scenery`, or the file name of a part of a place in `trip_places`; a thing may have several lines. All the time: `Turn` (`Power` degrees a second), `Sway` (degrees), `Bob` (metres), `Drop` (pulled up that many metres, then it falls). When the car comes closer than `Near` metres: `Bounce` throws it up at `Power` m/s, `Spin` turns `Power` times, `Pop` bursts and grows back, `Shoot` goes `Power` metres up, `Jump` springs out of its box, `Spout` is a fountain for `Power` seconds, `Wobble` shakes, `Tip` falls over by `Power` degrees and gets up. `Part` is the piece that moves (-1 for all), `Axis` what it turns about, `Again` seconds until it works again. Everybody within `Crowd` metres loses `Hurts` percent and flies `Throw` and `Up` m/s. `Stars` and `Boost` (percent) go to the driver. With `People`, surfers bounce too. A thing that reacts no longer falls over |
| `trip_exits` | Road Trip: one part of the gate that leads to a land, in metres from the middle of the gate. The car comes from -X. `Opening` is half the width you can drive through, and `Board` the sign: half its width in Y and its height above the ground in Z |
| `trip_places` | Road Trip: one part of a small place, like the umbrellas of a surf camp. Lines with the same `Place` belong together. `X` and `Y` are metres from its middle, with `X` along the road and `Y` towards it for a place that stands at one (`Where` is `Road`, `Beside` how far from the middle of the road, 0 across it). `Share` is how often it comes against its land's other places. `Big` parts are solid, the others can be driven over. `PostY` makes a gate: two pillars that far to both sides |
| `modes` | One way to play besides rounds and races: what the menu says, and the level in `/Game/Maps` it plays in, or `None`. The menu leaves it out until `Ready` is True. F1 → Game modes shows unfinished ones |
| `map_zones` | One place that a map's trick needs, in metres of the map project: a belt, a gap in the rail, a slope full of snow. See [map-tricks.md](../docs/map-tricks.md#places) |
| `floating_things` | One kind of piece that floats when the water rises, and how deep it lies in it |
| `finale_stages`, `finale_bosses` | How high the lake and the king's wave stand from that wave on, and one old boss who comes back |
| `finale_tracks`, `finale_ride`, `finale_king_path` | One moment of the wave's and the lake's way in the endings, of the last ride, and of the king's way down |
| `finale_things`, `finale_seats`, `finale_cars` | One ring or passenger of the last ride, one seat on the golden board, and how high one car stands on it |
| `ground-*.bin.gz` | Where surfers can walk on each map, and how far it is to the tank. Made by `art/map-coast/source/grid.py`, see [Walking grids](#walking-grids) |
| `reach-*.bin.gz` | Where a brand new car gets to on each map, and where a chest is easy to fetch. Measured by the real game, see [Car ground](#car-ground) |
| `corn-cells.bin.gz` | Where corn grows, in squares of 3 m. Made by `art/map-corn`, see [map-tricks.md](../docs/map-tricks.md#corn) |

## How the numbers combine

**Enemy health** = `Health` × the wave's `HealthMultiplier` × the difficulty. Bosses use `BossHealth` instead of `EnemyHealth`. Damage works the same way.

**Weapon size.** `Size` in `weapon_levels` is how big a weapon looks: 1 is the full size from the pictures. Every weapon starts small and grows with each level. It says nothing about how far it hits, that is `Radius` and `Reach`. Whales, tornadoes, drains and a few more are drawn as big as they hit, times `Size`. With Bigger area these pictures only grow by the square root of what the hit grows, so they don't cover the road. Super weapons start at their `Size` and grow with every wave after the merge.

**Seeing the road.** `ViewSizeLevel1` to `5` in `rules` make ducks, sharks and other big weapons look smaller than their `Size`. `ViewShowLevel1` to `5` and `ViewShowLast` are how much show there is around shots and hits. `ViewSmallest` is how big crabs, bubbles and other small weapons are at level 1 at least, next to level 5, and `ViewTrickLights` how strong the lights around the mini evolutions are. `ViewBigEnd` is how much more ghost cars, meteors and the roof tower's shots grow until level 5, and `ViewHitBeams` how strong the beams and tails are that show whom small and far things hit. `ViewPictureEarly`, `ViewPictureMiddle` and `ViewPictureLate` are how much of the whole picture all weapons together may take before the biggest ones fade, `ViewMostEarly`, `ViewMostMiddle` and `ViewMostLate` the same for the road ahead, and `ViewLeast` is what always stays there. Only looks: damage and reach don't change. More in [calm-view.md](../docs/calm-view.md). In a big fight `ViewFlashAgain`, `ViewFlashRest` and `ViewFlashMost` keep hits from turning everybody white, `ViewIce` and `ViewCold` are how much ice blue somebody frozen or slow gets, and `ViewSplashes` is how many splashes in a second stay as big as they are.

**The whale has two circles.** Whoever is within `WhaleBelly` of her `Radius` lies under her and takes all the `Damage`. Around it, out to `Radius`, the splash throws people and does `WhaleEdgeDamage` of it. Only the first whale of a shot is big. Every other one, from level 5 or More at once, is a calf with `WhaleCalfSize` and `WhaleCalfDamage`. Whoever still stands within one and a half times her `Radius` gets pushed up to `WhalePushMetres`. These five are in `rules.csv`. Why: [weapon-strength.md](../docs/weapon-strength.md)

**Tougher surfers you can recognize.** Enemies with `HealthGrows` `False` ignore the wave's `HealthMultiplier`. Only the difficulty, the map (`Tougher`) and endless mode make them tougher. That's how basic surfers come in three steps, and a wave gets harder by mixing in more of the tough ones:

| | Health | What you see |
|---|---:|---|
| `Surfer` | 6 | Nothing special. Falls in one hit, also in the last wave |
| `SurferNoodles` | 80 | Water wings and pool noodles |
| `SurferKitchen` | 1,620 | A cooking pot on the head and a barbecue grate in front |

**Rubber surfers.** Each hit from a tower loses `ShrugsOff` × the surfer's full health, but at least `LeastDamage` of it always gets through. Damage per second counts as many small hits. Burning and everything from the car ignore this. They wear all their swim rings at once and simply float, so water cannons and whirlpools only do `WaterTaken` of their damage, before the rule above. Lightning, fire, strong hits and the car are the answer. A Spin cycle at tier 5 washes the rubber off, and then none of this counts.

**Tougher maps.** `Tougher` in `maps` multiplies everybody's health on that map, bosses too, on every difficulty and in endless mode. What they do to the tank, the car and towers is multiplied by its square root. The first map is 1. It isn't a list of how hard the maps are: some maps are easier to defend, so they need more of it for the same round. See [numbers-13.md](../docs/numbers-13.md).

**The flood.** From wave `CrowdTimesFull` on, `CrowdTimes` as many plain surfers (`Kind` `Basic`) come as `waves` says, and they land in `CrowdArrival` of the time. From wave `CrowdTimesFallFrom` to `CrowdTimesFallTo` that falls to `CrowdTimesLate`, because late waves have thousands of their own and more would only wait on the ship. Each has that much less health, hits that much softer and brings that much less XP and fewer chests. `CrowdTougher` then gives each of them more health again up to wave `CrowdTimesFallFrom`, so the car doesn't clear them faster than they come, and they hit the tank that much softer, and `CrowdTankHits` is how much harder surfers hit the tank than the car and towers. It grows in from `CrowdTimesFrom`. Riders get their usual strength back when they set off. Special surfers and bosses aren't multiplied. The older simulation in `sim` doesn't know the flood.

**Where the flood stands.** A group lands only where at most `LandingRoom` stand in the fullest square of 10 metres near the landing. Otherwise it takes another open landing or waits, and the next group has a look. Everybody within 25 m of the landing counts too, with room for two full squares. **Everything that sends people back keeps to the same number** (`ACrowd::TakeRoom`): pushes, the giant fan's hurricane, the Car Wash and the merged towers that throw back put nobody into a square that is full. They come down less far back or farther apart. Only the Tsunami makes one heap, on purpose, and it comes apart once everybody has got up. `LandNearCar` of the plain groups look for the landing on the side where the car has been lately. `MainRoadLeaves` is how much of the usual share leaves the wave's main road.

**Riding in.** `RideInEarly` of the plain groups take their boards over the first part of the way, at `SurfSpeed`, and `RideInShare` at the end of a round. Groups with a boss's escort don't. Each group has one goal, chosen when it sets off, and about `RideInTogether` who land one after the other share it: a place on or beside a road, on the way to the tank, near where the car has been in the last half minute (`RideInMetres`), at least 28 m from the car. They never follow the car, nobody sets off in the first `SurfQuiet` seconds after a pause, and nobody gets off within 25 m of the car. On foot they are surfers like all others. The eight announced riders who attack are something else, see above.

**What stars are worth.** `StarXp` in `difficulties` is the share of `DropXp` a surfer's star brings. It's a little lower on Medium and Hard, because the little Dustins bring in more of them.

**The car's limit.** `CarLasts` in `difficulties` is how many seconds a full car lasts at least, however many surround or ram it. Bosses aren't held back. The plane at the airport and the combine in the corn count like surfers.

**The last boss.** `LastBossTankHits` is what a boss in the last wave does to the tank. Nobody holds bosses back at the tank, so one who got there used to empty it alone.

**Prizes.** `PrizesPerWave` in `rules` is how many chests each wave from `PrizesFromWave` to `PrizesToWave` plans. A weapon place opens early for a car that has everything else at the top. If really everything is full, a chest has three other cards: XP for towers (`FullChestXp`, and `FullChestXpMore` for each wave after `FullChestXpFrom`), garage points (`FullChest` in `garage_points`) or repairs (`FullChestTank`, `FullChestCar`, `FullChestTowers`). Those that aren't on the map are on marked enemies, one in each part of the wave. All other waves plan one, and a boss carries his alone.

**Surfer leaders** always drop a chest (`ChestChance` 1), where they fall. If one gets through to the tank, the chest is lost. `MapChests` is lower in waves with leaders, so the total stays about the same.

**Surfer chains.** Each group of `ChainSurfer` is one chain. They walk like normal surfers until the car is within `ChainRange` of at least `ChainLeast` of them. Then they run around it and close the ring within `ChainCloseSeconds`.

1. If the car is in the air when the ring closes, it's out.
2. If it drives through the weak one, who can be told apart (he needs the toilet), the ring breaks, the car loses 40% of its speed and all of them stumble for 1 second.
3. Otherwise the ring holds the car for `ChainHoldSeconds`. Every surfer in it hits for `ChainHoldHits` of its `CarDamage`.

After that the chain leaves the car alone for `ChainRestSeconds`. With fewer than `ChainLeast` left it falls apart for good, and they are normal surfers.

**Leaving the roads.** `LeaveRoadShare` of the basic surfers leave their road somewhere in its first half, in groups, and walk to the tank from any side. Small surfers do it more often, by a third. Nobody on the wave's main road does, so that crowd stays together. Bosses, flyers, car hunters and the big ones never leave. Nobody does before wave `LeaveRoadFromWave`, and then it takes `LeaveRoadOverWaves` waves until the whole share leaves. So a new player learns the roads first, and a few towers beside them are enough for the first waves.

**Riding towards the car.** `SurfOn` enables rides by default. Switch it off in F1 to send riders on towards the tank from where they are and release any late groups. From `SurfFromWave`, up to `SurfPerSecond` plain and noodle surfers who already landed can set off each second, with at most `SurfLimit` on boards. They reach that rate over `SurfRamp` waves. Zero per second switches off new rides. They fan out towards where the car is going, looking ahead by up to `SurfLead` seconds. They ride at up to `SurfSpeed` metres per second, slow down as they approach `SurfBrake` metres and get off at `SurfLand` metres or after `SurfSeconds`. After a ride they go down to one ram and their attacks and collisions do `SurfHitShare` of the usual damage. When the car hits a rider, `SurfTowerShare` of the tower XP for that damage goes into a pool for the wave. Each tower hit takes up to its own XP again from the pool until it runs out. Kill XP is unchanged. If the car beats a rider within `SurfStars` metres, any star they would drop flies straight to the car. Towers leave the moving boards to the car, but blasts still hit them. Within `CarDrawMeters` of the car or the tank, nobody sets off on a board. Riders get off before reaching the tank if the car is defending it. Tsunami hits a rider instead of carrying them off on a second wave. In boss waves, the plain and noodle groups split into packs of at most `SurfPerSecond` and spread over `SurfEscort` times the usual span, or `SurfFinale` times in the last wave. When the boss falls, the rest come at the old times.

**Coming in on the car's side.** From wave `CarDrawFromWave` on, whoever leaves the road picks a way in on the car's side of the tank more often: `GateNearCar` 3 makes that side four times as likely as the far side, and 0 switches it off. Riders chasing on foot stay with the car for `CarDrawSeconds` at `CarDrawPace` times their speed before walking on and leaving it alone for `CarDrawRestSeconds`.

**How fast a crowd empties the tank.** With `TankLastsAtLeast` above 0, the surfers who stand at the tank and hit it take no more in a second than a full tank divided by that many seconds, however many they are. What they didn't take is kept for two seconds, so the first hits after a quiet while count whole. Bosses aren't held back, and neither are melons and whatever else isn't a surfer's own hit. It is 60, as the owner decided on 25 December: a crowd used to take half a tank in 16 seconds, too quick to drive back ([balance-proposal.md](../docs/balance-proposal.md#one-wave-empties-a-full-tank-25-december)). 0 is no limit. The F1 page Balance sets it while playing.

**A finale that ends.** Two rules for the last wave, both on since the owner said yes on 25 December. 0 switches each off, in F1 too.
`RoyalFlushRest`: the Whirlpool's Royal Flush sends a boss 90 m back every 14 seconds, and a boss walks about 30 m in that time. So one such whirlpool keeps a boss at the start of his road for good, and the finale lasts until he is beaten out there. With the good setup on medium (48 rounds on coast, Redwater and ship, 25 December) that happened in 5 of the 22 rounds that reached the last wave, and those bosses were more than 150 m from the tank for 250 to 450 seconds. With a rest, a flushed boss is safe from every Royal Flush for that many seconds. 45 isn't enough, because he is back in reach when it ends. At 120 the four longest finales went from 406 to 450 seconds down to 228 to 317, and one of those four rounds was lost, because the boss now reaches the tank.
`LastWaveGivesUp`: once everybody of the last wave has landed and no boss is left, the last ones give up and leave when at most this many are left. They give no XP. At 40 the last wave took 210 seconds instead of 249 in the middle, and the same 19 of 48 rounds were won.

**Out of reach.** With `OutOfReachSeconds` above 0, whoever stands that many seconds in a row at a place from which the walking grid knows no way to the tank is brought back. Such places are the water behind a landing, the far side of a fence and everything beyond the edge of the map. Neither the car nor a tower gets there, so a single surfer there could hold a wave open. If a place with a way is within `OutOfReachClimbs` metres they climb out there and walk on. Otherwise they are gone, which counts as beaten and gives their XP. Bosses always come back, from any distance. Flyers in the air, riders on their boards and whoever is flying, sliding or held don't count. Neither does whoever is hitting the tank or a tower, or stands within 25 m of the car, because those can be reached. So a car parked off the paths can't make its hunters disappear for their XP. It is 8 since the owner said yes on 25 December. 0 switches it off, in F1 too. Measured on 25 December with the good setup on medium, four rounds on each of the eight maps. Switched off, surfers stood 12 seconds or more in a row at such a place 83 times on the coast (the longest for 241 seconds), 84 times on the moon (80), 13 on the corn field (169), 7 on the ski slope (68), 4 at the airport (23), twice at the dam (93), twice in Redwater (37) and never on the ship. On the coast all of them stood 37 to 95 m behind their landing in the water, mostly kitchen armor and car hunters in waves 25 to 30. At 8 seconds nobody stood there for longer than 7, in 32 rounds 48 climbed out and 165 were gone, of 760,818 beaten, and 18 of the 32 rounds were won either way. Most are gone and few climb out because the water behind the coast's landings and the edge of the moon are farther than 40 m from land.

**Running back.** A fan goes back `TurnBackMeters` along his road at `TurnSpeed` times his speed, but not past the start, and then comes again. He doesn't attack anyone meanwhile. Each surfer turns around at most `TurnMost` times, whichever tower does it. Nobody turns around when the wave has fewer than `TurnNotBelow` surfers left, counting those still to come. Bosses never do. Kites fly the same distance straight away from the tank. The World Premiere uses the same rules for everyone on the busiest road at once.

**Waves.** `Count` arrives in groups of `GroupSize`, spread over `OverSeconds` from `StartSecond`. `Road` 0 shares the groups between all open roads. From wave `MainRoadFromWave` on, one open road is the wave's main road: `MainRoadShare` of those groups land there, and the rest is shared between the other roads. It's another road every wave. It's fixed as soon as the wave is the next one, so the lit road can show it before the wave starts. Bosses and groups with a road of their own ignore it. `Mode` is `Playtest` for the 5-wave version, and `First` for the tutorial, see [first-hour.md](../docs/first-hour.md). For the full game, take the map's `WaveMode` from `maps`: `Normal` is the coast and `Redwater` is Redwater. `wave_scaling` works the same way. `MidBoss` and `EndBoss` are looked up in `maps`. `MapChests` counts possible drops. The round takes `MapChestShare` of their running total, rounded, and marks a carrier on waves without a map drop. Bosses always get the mark. `LooseChestShare` scales other chance drops except for leaders. `CarrierSeconds` is the marked prize lifetime. `StartingWeaponLevel` can level the starting weapon up by itself, for a version without loot. 0 means leave it alone. A wave can have two rows of the same enemy, like the last rush in the 5-wave version.

**Endless.** After the last wave, go through `endless_waves` again and again. Each step copies one of the map's waves. Multiply by the three `Endless…Growth` rules once per extra wave, starting from the last wave's numbers. From extra wave `EndlessBothBossesFrom` on, boss waves also bring the halfway boss. Two finished towers may only merge in endless mode, for `MergeXp`.

**Kite captain.** Every `SwitchRoadSeconds` he picks an open road at random. If it's another one, he flies there on a slant at his normal speed and arrives `SwitchForward` meters closer to the tank. The wait starts again when he gets there. Within 20 m of the tank he stays.

**Bringing flyers down.** A fan brings a flyer down for its `GroundSeconds`. So does your car when it takes off within 7 m of it, for 4 seconds. On the ground every weapon hits it fully.

**Tower numbers.** Start with the tower's `Tier` 0 rows in `tower_stats`. Then apply the rows of every owned upgrade, path A first and then path B, each from tier 1 up. `Set` replaces the number, `Add` adds and `Multiply` multiplies. A number that isn't there is off.

**Towers that work in the game.** `Ready` in `towers`, `merged_towers` and `car_extras` means the same as for [weapons](#weapons). Only offer rows that are `True`. The first four towers got a `True` because they were there before the column. A merged tower can only be `Ready` when both its towers are.

**Tower XP.** When a tower damages an enemy it gets `TowerXp` × (damage ÷ the enemy's full health). If it slowed, pushed or froze that enemy in the last 3 seconds, it also gets `TowerAssistShare` of what others earn.

**Tower XP and prices.** Each tier has one fixed price, `XpCost` in `tower_upgrades`, whoever pays it. A tower saves what it earns by fighting. Buying an upgrade takes its savings first and the player's XP for the rest, and what's left over stays with the tower. A free upgrade only comes from the crown or from Clamantha's Dividend Day, and it can be any tier you're allowed to take next.

**`XpMultiplier`** in `wave_scaling` multiplies `KillXp`, `DropChance` and `TowerXp` in that wave. Waves 1 to 4 have many weak surfers, so each one gives less. An empty or missing value counts as 1.

**Player XP.** `KillXp` is added for every beaten enemy, whoever beat it. `DropXp` lies on the ground with chance `DropChance`.

**Weapon damage** = level damage × (1 + the sum of the damage effects). A critical hit then multiplies by `CritDamage`. `FireRate` divides the interval by (1 + bonus), and `Area` multiplies radius and reach by (1 + bonus). `FlyerDamage` is the share that hits flyers in the air. More on weapons [below](#weapons).

**Loot.** Roll a rarity for each of the 3 choices: `BaseChance` + `ChancePerLuck` × luck. `LevelsGiven` is how many levels it adds, up to the maximum. Things you already own are offered `OwnedOfferWeight` times as often as new ones. Once you own one weapon of a super weapon, the parts you don't have yet are offered more often: `RecipeOfferWeight` times if it needs the car's starting weapon, and `OtherRecipeOfferWeight` times if not. If a part belongs to both kinds, `OtherRecipeOfferWeight` counts. Once you own both weapons, their next levels count `OwnedOfferWeight` × `PairOfferWeight`. Only offer weapons with `Kind` `Weapon` and `Ready` `True`, and only count super weapons that are `Ready`.

**Race rivals.** `TopSpeed`, `Accel` and `BoostSpeed` in `race_types` are shares of the player's car, and `Pace` in `race_rivals` multiplies them. So rivals get faster when the player upgrades, but not by all of it, see `UpgradeEdge` below. `Fight`, `Brave` and `Tricks` are chances from 0 to 1. `LevelPace` in `race_rules` is how fast they are on their own, on the last stretch and without a player. `RivalPace` in `race_tracks` multiplies it for one race.

How fast they may be next to the player's usual speed is in `race_rules`: `SpeedAhead` and `SpeedFarAhead` for the ones ahead, `SpeedBehind` for the ones behind. The first `ChaseAtOnce` behind the player get all of that and of the numbers that start with `Chase`, the others `ChaseRest` of it. After a mistake of the player the ones ahead give back the share `MistakeBack` of the lost way, at most what the player drives in `MistakeMost` seconds. The chase is down to `ChaseLate` after four fifths of the race, and the chase fades over `LastSeconds` before the sprint line. Over that approach the pace settles towards the slower of the course finish pace and its pace for a leader far ahead. A rival ahead in the last `SprintMetres` can use its own top speed and boost. A hit still slows it and the usual jump run-up still applies. The first win on this course enables the sprint on later attempts. `SprintAlways` enables it before that win too. A zero `SprintMetres` always restores the previous finish. A rival the player hits doesn't chase for `HitLasts` seconds and drives at the share `HitPace` for as long, and a ram gives the player `RamBoost` on top of `HitBoost`. `UpgradeEdge` is how much slower than the player the rivals drive when the car has every garage upgrade, and half of the upgrades give half of it. `RacePace` in `cars` is how fast the rivals go against a car next to the buggy, because cars make very different use of their top speed on a track: 1 is as against the buggy, and below 1 they drive slower. `RaceGrip` multiplies the car's grip and `RaceLandingGrip` adds so much more of it right after a landing, provided it was in the air for more than `LandingMinAir` seconds. It fades out over `LandingSeconds`. `RaceSteering` multiplies the rate at which the nose turns in. `SteeringResponse` and `SteeringFast` in `race_rules` give the shares of that change applied to the wheel response and the steering angle at speed. All four car settings count in races only. `UpgradeHelp` in `race_tracks` says how much of that one race wants, and `UpgradeHelpLong` its longer version. `BumperUpgradeHelp` and `DragsterUpgradeHelp` multiply that extra advantage for the bumper car and dragster respectively. Neither changes anything before the first upgrade. `RivalPace` in `race_tracks` is how fast the rivals are there, and `RivalPaceLong` the same on the longer version. `RivalWait` in `race_tracks` says how much of the slowing down far ahead one race wants: 1 is all of it, 0.5 half, so they only drop halfway from `SpeedAhead` to `SpeedFarAhead`. Without the column it's 1. These numbers per race are how the races are made about equally hard. In Down the Drain the flood carries rivals faster than they want to drive, so they ease off for it, by up to `CarriedMost`. In Final Boarding Call the rivals wait for the player like everywhere, but only as long as they can afford to: once reaching the plane takes the share `PlaneHurry` of what a rival's car can do, it goes for the door and gets there `PlaneSpare` seconds before it closes. `Aggression` and everything that starts with `Hunt` decide how often and how hard they go after the player. `Ram`, `Squeeze`, `Block` and `Brake` in `race_rivals` say what each of them likes to do, from 0 for never to 1.

**Knocked-out towers.** Park next to one for `DriveRepairSeconds` to fix it for free, or pay `RepairCostShare` of its build price from the pause view.

**Tower squares.** Only those with a `Kind` are marked in the game, 6 to 8 on each map. The others are quiet ground: robots build there, and towers from older saved rounds stand there. Squares in `map_sites` with the same `Group` are neighbors that can merge. Group 0 is a single square. A square can be used from the break before wave `FromWave` on. On the giant dam some are under water before that.

**Merged towers.** Two linked squares with a tier 6 tower each. Both keep all their numbers, and every `Every` seconds they do one more thing together. It hits the busiest road from end to end if `WholeRoad` is `True`, every wet surfer on the map if `OnlyWet` is `True`, and otherwise everyone within `Radius`. `HoldSeconds` stops them, `PushBack` throws them that many meters back, `Wet` makes them wet, `Lures` pulls them up to 12 m closer first, and `BoostFill` fills that share of your boost when you drive past within 25 m.

**The last wave** is over when nobody is left. Where `EndBossEndsRound` in `maps` is `True`, it's won as soon as the final boss is beaten, even with surfers still alive: they go home for nobody's XP. The dam does that in its own ending. Endless waves always need everyone gone.

**The giant dam** has only a layout in plain shapes so far, and nobody has test-driven it. The game also has to respect `FromWave` before the map can go into a menu, or players build under water.

**Lengths.** `LengthM` in `map_roads` is the length used everywhere. Change it to try a longer or shorter road. `StartZ` is the height of the ground in metres where the road begins, so the game knows where to look for it. On the coast it is 15 for every road.

## Cars and the garage

`cars` holds the **new** car. Every car has 4 parts with 10 levels, and each car is upgraded separately. For every level you own, `garage_stats` replaces the car's number with `Value`. Load the result over `BuggyTuning` when a round starts.

**The buggy in `BuggyTuning.h` is the one with about 65% of its upgrades:** engine and armor at level 7, suspension and tires at level 6, so 26 of 40 levels. Only boost from tricks and drifts, steering in the air and soft ground are still a step or two short of it there. `node sim/check-data.mjs` complains if the two ever disagree. If the driving changes again, change both.

| Column | What to do in `BuggyTuning` |
|---|---|
| `TopSpeed`, `Acceleration` | Set `TopSpeed` and `EngineAccel` |
| `BoostSpeed`, `BoostAcceleration`, `BoostSeconds` | Set `BoostTopSpeed`, `BoostAccel` and `BoostSeconds` |
| `Damping` | Multiply `DampingIn`, `DampingOut` and `LandingAbsorb` |
| `TrickBoost` | Multiply `FlipReward`, `SpinReward` and `AirReward` |
| `JumpPower` | Divide `Gravity`. Jumps then go this many times as high and as far |
| `DriftBoost` | Multiply `DriftBoostPerSecond` |
| `SoftGroundSlowdown` | For `Sand`, `Mud` and `Water`: `TopSpeed` and `Accel` become 1 − (1 − value) × this, but never less than 0.5 |
| `SoftGroundGrip` | For `Sand`, `Mud` and `Water`: multiply `Grip` |
| `BrakePower` | Multiply `BrakeAccel` and `HandbrakeAccel` |
| `CornerGrip` | Multiply `SideGrip` |
| `Steering` | Multiply `SteerResponse`, `TurnIn` and `DriftTurn`: how quickly the car answers |
| `AirControl` | Multiply `AirSteer` |

**Two numbers must follow the car's top speed,** or a slower car steers and drifts differently:

- `SteerAngleFast` = 38 − 23 × `TopSpeed` ÷ 21. Then every car turns the wheels equally far at the same speed.
- `DriftHoldSpeed` = 16 × `TopSpeed` ÷ 21. Left at 16, a new buggy would be faster on sand by drifting than by driving.

The camera already follows, because it compares the speed with `BoostTopSpeed`. That helps a slow car feel fast.

Everything else is the same at every level: how far the wheels turn, drift angle, flip speed and springs.

**A new car is weak on purpose,** see [car-upgrades.md](../docs/car-upgrades.md). The F1 page **Brand new cars** changes how weak while you drive. If you like what you set there, put it into `cars` and the first levels in `garage_stats`.

The rest belongs to the round, not the driving:

| Column | What it does |
|---|---|
| `Health`, `PickupRadius` | The car's health, and how close XP must be |
| `RamDamage` | Damage of a ram at top speed. At half speed it's half |
| `RamSlowdown` | Multiplies the enemy's `RamSpeedLoss`. The car never drops below `RamMinSpeed` from ramming |
| `RamDamageTaken` | Multiplies the enemy's `RamHurtsCar` |
| `CrowdCrusher` | From 12 m/s on, hits from the crowd do only half their damage to this car |
| `RepairTime` | Multiplies `RepairSeconds` |
| `DragMost`, `DragTime`, `DragGrab` | For the harpoon chain: how many surfers hang on it at once, how many times longer they do, and how close others must be to get caught. See [below](#dragging-and-music) |
| `LureRadius`, `LureSeconds` | For the ice cream truck's music: how far it reaches, and how long a surfer follows. 0 means no music |
| `UnlockCost` | The price of the car in garage points |

`BoostRefillSeconds` is gone. Boost only fills through tricks and drifts, as in the driving.

### Dragging and music

**Harpoon chain, on any car.** It aims for kite surfers and tower breakers first, then for anyone.

1. Everyone it hits hangs behind the car for the level's `StopSeconds` × the car's `DragTime`, until `DragMost` surfers are on the chain. The rest only take the damage. Bosses can't be dragged.
2. **The dragging hurts, not the hook.** While the car drives faster than 5 m/s, everyone on the chain takes the level's `Damage` × `DragDamageShare` each second.
3. **On the tow truck the chain grows.** Everyone within `DragGrab` meters of it gets caught too, until it's full, and hangs on about as long as the others. On other cars `DragGrab` is 0. Flyers in the air are only caught by the hook.
4. On the chain they can't attack, and they forget the tower they were busy with. A kite surfer is down on the ground.
5. When it lets go, they walk back to where they left their road and go on from there. A kite surfer flies on from where it lands. So the farther you pull them, the more time you win.

**Music, only on the ice cream truck.** It always plays and doesn't take a weapon slot.

1. Everyone on foot within `LureRadius` who's on the way to the tank leaves the road and follows the truck for `LureSeconds`. They walk at their normal speed, stop 3 m away and don't attack anyone. Tower breakers, car hunters, kite surfers and bosses don't care.
2. It ends early when the truck is more than 1.6 × `LureRadius` away. Then they walk back to their road.
3. After that they ignore the music for `LureRestSeconds`.

Surfers who were made angry by a hit attack as usual once they stop following.

**Points for a round.** Each cleared wave pays `WaveCleared`. After the first one, add `RoundPlayed` once (currently zero). Add each cleared boss wave's bonus, `Win` for winning, and `FirstWinOnMap` for the first victory on that particular map and difficulty. A Hard win also gives the Easy and Medium stars but leaves both first-win bonuses available. Multiply the total by the difficulty's `GaragePoints` and round once. Endless pays separately for each completed extra wave and each complete group of five. The same multiplier applies. Full chests and stickers pay immediately and stay out of both totals.

**Stars and unlocks.** Each map has four stars: a win on easy, medium and hard, and five waves of endless mode after a win. A harder win also counts for the easier ones. `unlocks` lists what needs how many stars (`Stars`) and the driver challenges, which only show once the map in `OpensWith` is open. `Amount` is the target:

| `Needs` | Counts |
|---|---|
| `Stars` | All stars together |
| `Stars`, with the kind `TowerSpot` | One more kind of tower to bring. `Unlocks` is the number of the spot, counted from 1. A spot without a row is open from the start, and the rule `TowerKinds` in `rules` is the most there can be |
| `Stars`, for a new start | With the rule `FirstHour` on, a save that began empty gets its towers and spots handed over after a round, in the order of their stars and `FirstHourMostPerRound` at a time. See [first-hour.md](../docs/first-hour.md) |
| `StarsForMap` | Only for maps, and the same for all of them: the rule `StarsForMap` in `rules` says how many stars you need on the map in `OpensWith`. `Amount` stays 0 |
| `SeaDives`, `DriftSeconds`, `KnightsRammed`, `BossLandings` | Over all rounds. Knights beaten by the car's weapons count too |
| `DropsInOneRound`, `PlacesInOneRound` | In one round |
| `JumpsInARow` | Jumps lasting at least 0.45 seconds with under 4 seconds on the ground between them |
| `IdleWave` | From this wave on, survive one whole wave without steering, gas, building or paying |
| `WinWithRepairs` | Win a full map with at most this many completed garage repairs |
| `RammedOnMap` | Surfers defeated by ramming on the specified map, across rounds |
| `DriftSecondsOnMap`, `MetersOnMap` | Total drifting time or ground distance on that map |
| `AirSecondsOnMap` | Total airtime on that map, excluding the first 0.3 seconds of each jump |
| `JumpSecondsOnMap` | Longest completed jump on that map |

The first time a player gets a super weapon or merges a pair of towers, they get its sticker and `NewSticker` points. The points are paid at once and only once for each kind, whatever the difficulty. The page "All upgrades" shows the sticker on every merge you've made.

**Points for a race.** `RaceFinish`, plus `RaceStyleHit` for each hit up to `RaceMostStyleHits`, plus `RaceWin` when you win, plus `RaceFirstWin` the first time you win that race. The difficulty doesn't count. Only a plain race counts as a first win: classic rules, seven rivals, your own car. A round whose win opens a map pays `NewMap` once on top, whatever the difficulty. `RaceMostStyleHits` is a limit, not points.

### What each level changes on the buggy

| Part | Number in `BuggyTuning` | New | Today (65%) | Full | Value from this level on |
|---|---|---:|---:|---:|---|
| Engine | `TopSpeed` | 14 | **21** | 22 | 1: 16.2, 4: 18.9, 7: 21, 10: 22 |
| Engine | `EngineAccel` | 6.5 | **13** | 16.5 | 1: 8.6, 4: 10.9, 7: 13, 8: 15, 10: 16.5 |
| Engine | `BoostTopSpeed` | 20.5 | **26.4** | 27.5 | 2: 23.3, 5: 26.4, 10: 27.5 |
| Engine | `BoostAccel` | 14 | **19** | 21 | 2: 16.2, 5: 19, 10: 21 |
| Engine | `BoostSeconds` | 3 | **4.5** | 5.3 | 3: 3.8, 6: 4.5, 9: 5.3 |
| Engine | `SteerAngleFast` | 22.667 | **15** | 13.905 | 1: 20.257, 4: 17.3, 7: 15, 10: 13.905 |
| Engine | `DriftHoldSpeed` | 10.667 | **16** | 16.762 | 1: 12.343, 4: 14.4, 7: 16, 10: 16.762 |
| Suspension | `DampingIn` | 0.16 | **0.32** | 0.368 | 1: 0.24, 5: 0.32, 8: 0.368 |
| Suspension | `DampingOut` | 0.13 | **0.26** | 0.299 | 1: 0.195, 5: 0.26, 8: 0.299 |
| Suspension | `LandingAbsorb` | 0.08 | **0.16** | 0.184 | 1: 0.12, 5: 0.16, 8: 0.184 |
| Suspension | `FlipReward` | 0.065 | **0.111** | 0.149 | 2: 0.088, 4: 0.111, 7: 0.13, 9: 0.149 |
| Suspension | `SpinReward` | 0.05 | **0.085** | 0.115 | 2: 0.068, 4: 0.085, 7: 0.1, 9: 0.115 |
| Suspension | `AirReward` | 0.015 | **0.025** | 0.034 | 2: 0.02, 4: 0.025, 7: 0.03, 9: 0.034 |
| Suspension | `Gravity` | 9.81 | **9.81** | 8.53 | 10: 8.53 |
| Suspension | `AirSteer` | 0.3 | **0.75** | 1 | 3: 0.5, 6: 0.75, 8: 1 |
| Tires | `DriftBoostPerSecond` | 0.035 | **0.07** | 0.1 | 3: 0.052, 6: 0.07, 8: 0.087, 9: 0.1 |
| Tires | `BrakeAccel` | 16.8 | **24** | 27.6 | 4: 24, 10: 27.6 |
| Tires | `HandbrakeAccel` | 10.5 | **15** | 17.25 | 4: 15, 10: 17.25 |
| Tires | `SideGrip` | 14.5 | **29** | 31.9 | 1: 20.88, 4: 29, 10: 31.9 |
| Tires | `SteerResponse` | 7.15 | **13** | 13 | 1: 9.75, 4: 13 |
| Tires | `TurnIn` | 4.4 | **8** | 8 | 1: 6, 4: 8 |
| Tires | `DriftTurn` | 17.6 | **32** | 32 | 1: 24, 4: 32 |
| Tires | `Sand` TopSpeed / Accel / Grip | 0.675 / 0.6 / 0.562 | **0.848 / 0.813 / 0.745** | 0.935 / 0.92 / 0.836 | 2: 0.762 / 0.707 / 0.654, 5: 0.848 / 0.813 / 0.745, 7: 0.935 / 0.92 / 0.836 |
| Tires | `Mud` TopSpeed / Accel / Grip | 0.5 / 0.5 / 0.37 | **0.696 / 0.719 / 0.49** | 0.87 / 0.88 / 0.55 | 2: 0.524 / 0.561 / 0.43, 5: 0.696 / 0.719 / 0.49, 7: 0.87 / 0.88 / 0.55 |
| Tires | `Water` TopSpeed / Accel / Grip | 0.5 / 0.55 / 0.518 | **0.743 / 0.789 / 0.686** | 0.89 / 0.91 / 0.77 | 2: 0.597 / 0.671 / 0.602, 5: 0.743 / 0.789 / 0.686, 7: 0.89 / 0.91 / 0.77 |

Armor changes no driving numbers:

| | New | Today (65%) | Full | Value from this level on |
|---|---:|---:|---:|---|
| `Health` | 91 | **130** | 160 | 1: 109, 4: 130, 10: 160 |
| `RamDamage` | 8 | **14** | 18 | 2: 11, 5: 14, 9: 18 |
| `RamSlowdown` | 1.4 | **1** | 1 | 3: 1 |
| `RamDamageTaken` | 1.25 | **1.25** | 1 | 8: 1 |
| Seconds in the drive-thru | 6.8 | **4** | 4 | 6: 5.2, 7: 4 |

**To try a car without compiling,** put one of these under the section line in `Game/Config/DefaultBuggy.ini`. Replace the `Sand`, `Mud` and `Water` lines that are there. To get back to today's buggy, undo the change in Git.

New buggy:

```ini
TopSpeed=14
EngineAccel=6.5
BoostTopSpeed=20.5
BoostAccel=14
BoostSeconds=3
SteerAngleFast=22.667
DriftHoldSpeed=10.667
DampingIn=0.16
DampingOut=0.13
LandingAbsorb=0.08
FlipReward=0.065
SpinReward=0.05
AirReward=0.015
AirSteer=0.3
DriftBoostPerSecond=0.035
BrakeAccel=16.8
HandbrakeAccel=10.5
SideGrip=14.5
SteerResponse=7.15
TurnIn=4.4
DriftTurn=17.6
Sand=(Grip=0.562,Accel=0.6,TopSpeed=0.675,Drag=3.4,Rumble=0.5)
Mud=(Grip=0.37,Accel=0.5,TopSpeed=0.5,Drag=3.2,Rumble=1.1)
Water=(Grip=0.518,Accel=0.55,TopSpeed=0.5,Drag=4.2,Rumble=0.3)
```

Full buggy:

```ini
TopSpeed=22
EngineAccel=16.5
BoostTopSpeed=27.5
BoostAccel=21
BoostSeconds=5.3
SteerAngleFast=13.905
DriftHoldSpeed=16.762
DampingIn=0.368
DampingOut=0.299
LandingAbsorb=0.184
FlipReward=0.149
SpinReward=0.115
AirReward=0.034
Gravity=8.53
DriftBoostPerSecond=0.1
BrakeAccel=27.6
HandbrakeAccel=17.25
SideGrip=31.9
Sand=(Grip=0.836,Accel=0.92,TopSpeed=0.935,Drag=3.4,Rumble=0.5)
Mud=(Grip=0.55,Accel=0.88,TopSpeed=0.87,Drag=3.2,Rumble=1.1)
Water=(Grip=0.77,Accel=0.91,TopSpeed=0.89,Drag=4.2,Rumble=0.3)
```

`node sim/feel.mjs` shows what a player notices at each level, and `node sim/feel.mjs TowTruck` does the same for another car.

### Drivers

Each driver has one bonus: `Stat`, `Op` and `Value` work like the effects. How you unlock them is in `unlocks`.

- **Sir Floats** ignores the first hit of every wave.
- **Kevin** gets the bonus of a random other driver every round.
- **Hidden places** for Lucky Lou are the spots in `map_loot_spots`. Getting within 9 m counts.
- **Five drivers open on their own map:** `RammedOnMap` counts surfers you beat by ramming, `DriftSecondsOnMap` and `AirSecondsOnMap` add up seconds, `MetersOnMap` adds up what you drive, and `JumpSecondsOnMap` is the longest single jump. The map stands in the same row.
- **A jump** for DJ Coconut lasts at least 0.45 seconds.

### Car extras

Decided. `Ready` means the car is in the game and can be bought. The tricks and tower bonuses of the lawnmower, bumper car, swan boat, dragster and stretch limo are in `NewCars.cpp` and `NewCarTricks.cpp`, see [docs/new-car-code.md](../docs/new-car-code.md). All five are off until their models are in. `sim/car-extras.mjs` shows how the simulation plays them.

- **Favorite ground:** on `FavoriteGround`, tricks and drifts fill `FavoriteBoost` times as much boost. `FavoriteFor` says what counts: `Tricks` (jumps and flips that land there), `Drifts` or `Both`. It never changes speed or grip.
- **Tower bonus:** works for towers within `TowerBonusRadius`, or for `TowerBonusSeconds` after driving past. `BarSpeed` lets them save XP faster, `Delivery` makes them fire faster, `Bodyguard` takes that share off their damage, `MoveTower` lets you tow one to a free square, and `Queue` adds tower damage against surfers who stand around the truck. `Compost` repairs that share of a tower's health when a hay bale rolls into it, `BouncyCastle` makes a tower you touch throw surfers back, `LongNeck` adds that share to towers' reach, `BurntRubber` slows surfers on your tire marks, and `VIP` adds that share of XP for everyone the closest tower beats.
- **Tower bonuses of the five cars that are at home on one map:** `Purr` gives towers that share of their health back every second. `FreeSamples` stops a surfer for `TowerBonusValue` seconds at a tower. `Encore` makes a tower fire once more every `TowerBonusSeconds`. `LostAndFound` gives a tower that share of its next upgrade's price when you race past. `TractorBeam` lifts a surfer away from a tower. Their tricks are `Hairball`, `HotPopcorn`, `HighNote`, `DirtyLaundry` and `TeaTime`, see [docs/home-cars.md](../docs/home-cars.md).
- **Trick:** can be used every `TrickEvery` seconds. It takes `TrickHealthShare` of a surfer's full health, or `TrickBossShare` of a boss's, so it stays useful in every wave. `TrickValue` is the extra fire rate of a wheelie, how much faster and harder each bump of Ding Ding makes the bumper car, how much faster the limo is on its carpet, and how much of a belly flop's circle lies under the truck. Everyone small enough for giant mode is beaten there, even fresh ones, and `TrickHealthShare` counts for the rest of the circle.

## Weapons

**`Ready`** is `True` when a weapon works in the game and may be offered. Only whoever builds it into the game changes this column. Set a super weapon to `Ready` in both `weapons` and `super_weapons`, and only when both its weapons are. `node sim/check-data.mjs` complains otherwise. It's fine if both weapons are ready and their super weapon isn't yet.

The simulation can play with weapons that aren't ready: `READY=11` or `READY=15` in front of a command, or a list of names. The two sets are in `sim/pool.mjs`.

**"Leads to" on the loot screen.** Look up the offered weapon or effect in `Weapon1`, `Weapon2`, `EffectNeeded` and `Effect2` of `super_weapons`. Only show rows that are `Ready`, or players will chase something they can't get.

**Mini evolutions.** A weapon at `WeaponMaxLevel` learns a new trick as soon as an effect that opens one of its merges has `EvolutionEffectLevel`. That effect isn't in `weapon_evolutions`, so the tables can't disagree: it's always `EffectNeeded` or `Effect2` of a merge with that weapon. `DamageShare` multiplies the damage of the last level. With `Ready` at `False` the weapon doesn't change, but it still counts as evolved for merging.

**Merging.** Both weapons evolved, plus the effect at `EffectLevelNeeded`. It never happens by itself: `MergeWaitSeconds` after the second one evolved, the next chest asks, and whoever says no is asked again by the first chest after `MergeAskAgainSeconds`. With 0 that's the very next one, as it was until 24 December. Nine merges have a second effect in `Effect2` that opens them just as well, and with both on the car the higher level counts. The others say `None` there. The super weapon takes one slot, has one level, and both old weapons are gone for the round.

**`Pattern`** says how a weapon works, so 44 weapons need only 13 pieces of code:

| Pattern | What happens every `Interval` seconds |
|---|---|
| `Ring` | Hits everyone within `Reach`, inside `ArcDegrees`. The arc points forward, except for the frost exhaust, which points back |
| `Pick` | Picks `Count` random surfers within `Reach`. Each hit also lands on everyone within `Radius`, or on that one only if it's 0 |
| `Bomb` | Drops `Count` hits of size `Radius` on the biggest crowds within `Reach` |
| `Ball` | `Count` balls that jump `Bounces` times and get `GrowPerHit` stronger with each |
| `Line` | Hits everyone in `Count` lines of length `Reach` and half-width `Radius`. `Bounces` 1 means it comes back and hits again |
| `Trail` | Covers the ground the car drove over since the last time, `Radius` to each side, without gaps |
| `Storm` | Starts `Count` storms of size `Radius` that chase crowds at 6 m/s |
| `Blast` | Hits everyone within `Radius` of the car. `Count` above 1 also hits nearby crowds. Damage grows with air time: × seconds in the air ÷ 1.1 |
| `Link` | Hits everyone within `Radius` of the lines between the car and its `Count` nearest towers within `Reach`. `Bounces` 1 also links each tower to its closest neighbor |
| `Spray` | One shot at the closest surfer and `Count` - 1 at others inside `ArcDegrees` around him. Each hits everyone within `Radius` |
| `Jet` | Hits everyone in a line of length `Reach` and half-width `Radius` through the closest surfer. A second jet goes for the closest one outside the first |
| `Chain` | `Count` shots at the closest surfers. Each jumps `Bounces` times to the closest one it hasn't hit yet, at most `Radius` away |
| `Ghost` | `Count` ghosts drive where the car was, each `Seconds` behind the last, and hit everyone within `Radius` |

**`Trigger`** says when a weapon works:

- `Always`
- `Boost`: only while boosting.
- `Landing`: once per landing. The damage grows with the time in the air, so small hops do little and don't need a rule of their own.
- `Drift`: after 2 seconds in one drift, a bit over half a circle. If `Interval` has passed too, the tornado starts.

**`Damage`** is per hit. For `Trail`, `Storm` and any `Bomb` with `Seconds` above 0 it's per second, and `Seconds` is how long the thing stays. `Slow` is a share of speed taken away for 2 seconds. `StopSeconds` is how long a surfer dances, floats, stumbles, slips or is frozen. It can't move or attack meanwhile, and `StunRestSeconds` applies afterward.

**Longer lasting** multiplies the number named in `LongerLastingStat` by (1 + bonus × `LongerLastingShare`). **More at once** adds to `Count`. Weapons without a count get `MoreAtOnceDamage` more damage per extra instead, and the personal wave also gets a 20% wider arc.

**Special cases.** The harpoon chain drags whoever it hits, see [above](#dragging-and-music). The roof tower's damage is in its own rows, but it should act like the tower it copies, such as making surfers wet or slowing them. XP from surfers beaten by the seagull swarm or crab bombers goes straight to you.

## How much is on screen

The simulation works out hits right away, so it never waits for a ball or tornado to finish. In the game they overlap, and extra effects multiply them. **Show at most this many. When a weapon would pass its limit, let the hit count and leave out the picture.**

| Weapon | Pieces at level 5 | With every effect | Show at most |
|---|---:|---:|---:|
| Personal wave | 2 | 15 | 6 |
| Shark pack | 12 | 27 | 18 |
| Beach ball | 6 | 54 | 12 |
| Coconut mortar | 3 | 12 | 8 |
| Rubber duck army | 8 | 11 | 11 |
| Boomerang surfboard | 6 | 24 | 12 |
| Whale drop | 2 | 5 | 3 |
| Tornado drift | 2 | 25 | 6 |
| Bubble blower | 16 | 55 | 20 |
| Meteor landing | 3 | 6 | 6 |
| Loud speakers | 1 | 8 | 3 |
| Disco ball | 1 | 8 | 1 |
| Harpoon chain | 4 | 14 | 8 |
| Giant octopus, arms | 4 | 7 | 8 |
| Popcorn cannon, kernels | 8 | 45 | 30 |
| Popcorn cannon, pops | 8 | 45 | 14 |
| Squirt gun, jets | 2 | 5 | 5 |
| Flip-flop launcher | 8 | 35 | 14 |
| Pinball | 25 | 176 | 8 |
| Tsunami, rings | 2 | 16 | 3 |
| Sharknado | 6 | 36 | 8 |
| Nuclear ducks | 6 | 18 | 10 |
| Meteor shower | 5 | 16 | 12 |
| Fire tornado | 4 | 40 | 8 |

Every effect means three More at once, Longer lasting, Faster firing, DJ Coconut and a charged-up car from the lightning tower. That's possible but very rare.

**Fire trail** is longer than it looks: one full boost of today's buggy covers up to about 119 m, or 60 of the 2 m tiles, and it burns for up to 15 seconds, or 30 with Longer lasting. Don't hide burning ground that's close to the car, because surfers would drop for no visible reason. Use longer tiles, show about 150 at most, and hide the ones farthest away first.

How many surfers and towers there are is in [docs/balance.md](../docs/balance.md#on-screen-at-once).

## Tower number names

| Name | Meaning |
|---|---|
| `Interval`, `Range`, `SplashRadius`, `Shots` | Seconds between shots, reach, blast size, crowds hit per shot |
| `Push`, `WetSeconds`, `SlideSeconds` | Meters pushed back, how long they stay wet, how long they lie down |
| `WaveLength` | The blast becomes a wave that hits this many meters of road |
| `RoadFloodEvery`, `…Damage`, `…Push` | The flood over the whole road |
| `LineLength`, `LineWidth` | The jet hits everyone in this line |
| `BurnShare`, `BurnSeconds` | Extra damage per second as a share of the hit |
| `TargetStrongest`, `StrongestDamage` | Aims at the healthiest enemy, which takes this many times the damage |
| `BeamRampPerSecond`, `BeamMostRamp` | How fast the beam grows, and its limit. Its damage per second is `Damage` ÷ `Interval` |
| `Slow`, `SlowSeconds`, `FreezeSeconds`, `IceRoadSlow` | Shares of speed taken away, and times |
| `SnowmanEvery`, `SnowmanHolds`, `SnowmanSeconds` | How often snowmen appear, how many surfers they stop, and for how long |
| `StormDps`, `BeamDps`, `TornadoDps` | Damage per second |
| `IceAgeEvery`, `IceAgeSeconds` | The whole-map freeze. Bosses resist it. However many freezers can do it, they take turns: the next one comes at the earliest `IceAgeRestSeconds` from `rules` after the last one started |
| `FrozenDamageTaken`, `ShatterShare`, `ShatterRadius` | Frozen enemies take this many times the damage, and burst for this share of their health |
| `BossFreezeSeconds`, `BossFreezeEvery`, `BossSmashDamage` | The boss freeze, and the damage of driving into a frozen boss once |
| `ConeDegrees`, `GroundSeconds` | Width of the fan's wind, and how long a flyer stays down |
| `LiftSeconds`, `FallDamage` | Small surfers hang in the air, then drop |
| `TornadoEvery`, `…Count`, `…Seconds`, `…Radius`, `…Chases` | The tornadoes |
| `HurricaneEvery`, `HurricaneDamage` | Hits one whole road and throws the survivors back to the start |
| `HelpRadius`, `JumpBonus`, `BoostFill`, `BoostEvery` | How close your car must be, extra jump height, share of boost filled, and the wait |
| `PullRange`, `GroundedDamageTaken` | Pulls flyers down, and they take this many times the damage on the ground |
| `LaunchSpeed`, `LaunchEvery`, `LaunchBlastDamage`, `LaunchBlastRadius` | The wind tunnel and the landing blast |
| `AllyRadius`, `AllyRange`, `AllyFireRate` | Which towers are helped, and how much farther or faster they shoot. The best bonus counts, they don't add up |
| `FlySeconds`, `FlyEvery`, `FlyDamage` | Flying time, the wait, and extra weapon damage while flying |
| `Jumps`, `JumpRange`, `WetDamage` | Extra targets, distance between them, and damage against wet enemies. Each jump does 10% less |
| `ShockRadius`, `ShockShare`, `StunSeconds` | Wet enemies shock others for this share of the hit |
| `CloudCount`, `…Every`, `…Radius`, `…Damage`, `…Reach` | Storm clouds, one per road in reach |
| `BigBangEvery`, `BigBangDamage` | The strike on every surfer |
| `CarChargeSeconds`, `CarChargeFireRate`, `CarChargeEvery` | How long and how much faster your weapons fire after driving past |
| `BatteryPerSecond`, `BatteryRadius` | Damage saved up each second of a wave. It lets go when the last group has landed |

### The decoy and the towers you unlock later

`sim/more-towers.mjs` shows exactly how each one works.

| Name | Meaning |
|---|---|
| `LureRange`, `LureSpeed`, `LureHolds`, `LureSeconds` | From how far away surfers fall for a decoy, how many times as fast they run there, how many it fools at once, and how long they stay once they get there. They leave the road and poke it. After that no decoy can fool them for `DecoyRestSeconds` |
| `SelfRepair`, `DamageTaken`, `HitBack` | Health it gets back per second, the share of damage it takes, and the damage to whoever pokes it and everyone within 2.5 m |
| `LuresAll`, `LureXp`, `LureXpChance` | Fools car hunters too. Fooled surfers may drop this much XP around it |
| `FlashEvery`, `…Radius`, `…Seconds`, `…Damage` | The camera flash |
| `PremiereEvery`, `…Seconds`, `…Damage` | Fools everyone on the busiest road at once |
| `SwingEvery`, `Swings`, `…Radius`, `…Damage`, `…Seconds`, `…BurnShare` | It topples toward the most surfers, 9 m from its middle, hits everyone there and stops them. Burning lasts 3 seconds |
| `RamEvery`, `RamSwing` | Ramming it makes it topple right away, this many times as hard |
| `RocketEvery`, `…Radius`, `…Damage`, `RocketRamSkip` | It lands on the biggest crowd on the map. Every ram saves this many seconds |
| `PoolCount`, `…Radius`, `…Seconds`, `…Dps` | Whirlpools. They pull surfers and kites to the middle and hold them. Heavy ones are only slowed |
| `HoldsBig`, `DizzySeconds` | Carriers and breakers are held too. Afterward surfers walk the wrong way |
| `StirDamage`, `StirRadius`, `StirReach` | Extra damage and size while you drift, and how close you have to be |
| `BigSlow` | How much slower the big ones get who are too heavy to be held, and everyone else who was held a moment ago and can't be held again yet |
| `FlushBelow` | Surfers in a whirlpool below this share of their health are gone at once. Not bosses |
| `GeyserDamage`, `GeyserRadius` | The blast where someone was flushed |
| `GulpEvery`, `GulpDamage` | Hits the strongest surfer in reach |
| `RoyalEvery`, `RoyalDamage`, `RoyalBack` | Hits the boss, or the strongest one, and moves it back this many meters |
| `MaelstromEvery`, `…Seconds`, `…Radius`, `…Dps` | The giant whirlpool |
| `RampReach`, `RampEvery`, `RampAir` | How close counts as driving over it, the wait, and seconds in the air. In the game this is a real ramp |
| `TrickFireRate`, `TrickMost`, `TrickSeconds` | How much faster it shoots per flip, how many flips count, and for how long |
| `LandDamage`, `LandRadius`, `LandBurnShare` | The blast where you land after using the ramp |
| `GawkRadius`, `GawkSeconds` | Surfers around you stop and stare when you take off |
| `StuntCars`, `TenPerFlip` | Extra landings on other crowds for 70% of the damage, and how much bigger the blast gets per flip |
| `KickEvery`, `KickCount`, `…Length`, `…Width`, `…Damage`, `KickHeavy` | A kicked surfer flies back down the road and hits everyone in the way. Heavy ones can be kicked too, for this much more damage |
| `GoldenEvery`, `GoldenWidth`, `GoldenDamage` | The same with the strongest one, along the entire road |
| `SweepSeconds`, `BeamWidth`, `BurnDps` | One turn of the beam, and the burn it leaves for `BurnSeconds`. Burns don't add up, the hotter one stays |
| `FollowRadius`, `BeamCount` | With your car in reach, the beam follows it and burns everyone this close to it. A second beam keeps turning |
| `FocusDps`, `FocusRadius` | The hot spot around your car, or around the first surfer |
| `SpreadRadius`, `SpreadShare` | Burning surfers set fire to others nearby, this much as hot |
| `NoonEvery`, `…Seconds`, `…Radius`, `…Dps` | Everyone around burns |
| `LitDamageTaken`, `LitSeconds` | Whoever the beam touched takes this many times the damage from everything |
| `CarArea` | Your weapons cover this much more ground within `AllyRadius` |
| `HornEvery`, `HornSkip` | Towers within `AllyRadius` shoot at once, and their special attacks come this many seconds sooner |
| `GuardRoads`, `GuardCount`, `GuardEvery` | Roads with lifeguards, how many on each, and the wait for new ones |
| `GuardHolds`, `GuardHealth`, `GuardDamage` | Surfers one lifeguard stops, its health, and its damage per second to each of them. Carriers and breakers count as 3 |
| `FlopDamage`, `FlopRadius` | The belly flop when a lifeguard arrives |
| `HunkEvery`, `…Health`, `…Holds`, `…Damage` | The giant lifeguard. He also stops bosses, who count as 12 |
| `RingEvery`, `RingCount`, `…Radius`, `…Seconds`, `…Damage`, `RingAnywhere` | Life rings that stop surfers and bring kites down. Anywhere on the map with the helicopter |
| `RepairRadius`, `RepairEvery`, `HealPerSecond` | Repairs one knocked-out tower nearby this often, and heals the others |
| `RideGuards`, `RideEvery`, `RideDamage` | Lifeguards who hop on your car, and their belly flop when they get off at the next crowd. They stay 14 seconds |
| `CarHealShare`, `CarHealEvery` | Share of your car's health repaired when you drive past |
| `AllyDamageTaken` | Share of damage that towers within `AllyRadius` take |
| `PepRadius`, `PepDamage` | Max Volume: how far he reaches, and how much harder those towers hit. The best boost counts, they don't add up |
| `KeynoteEvery`, `KeynoteSeconds`, `KeynoteDamage` | How often he turns all the way up, for how long, and how much comes on top of `PepDamage` |
| `TapeEvery`, `TapeCount`, `TapeReach` | Seconds between two stops of your car, tapes per stop, and how close you have to pass, at him and at the other tower |
| `TapeSeconds`, `TapeDamage`, `TapeFireRate` | How long a tape plays, and how much harder and faster that tower hits |
| `CarPep`, `CarPepSeconds` | How much harder your own weapons hit after a stop |
| `PodcastEvery` | He gives the busiest tower a tape himself |
| `LiveEvery`, `LiveSeconds` | Drive past and every tower gets a tape: the shortest wait, and how long it plays |
| `NapEvery`, `NapCount`, `NapMost`, `NapSeconds` | Auntie Ouch: how often she sends urchins out, how many at once, how many may lie there, and how long they sleep |
| `NapRadius`, `HopSeconds` | How wide one stings, and how long people hop |
| `RollReach`, `HopNext`, `TankRing` | How far they roll towards somebody, whether people hop on to the next one, and how close to the tank they also lie |
| `LiftCount`, `LiftReach` | How many ride on your bumper, 3 at most, and how close you have to pass |
| `SchoolEvery`, `SchoolCount`, `SchoolRadius`, `SchoolDamage` | School's out: how often, how many, how wide, and how hard |
| `LimpSlow`, `LimpSeconds`, `HopsBig` | How much slower they limp and for how long, and whether big ones hop too |
| `SisterEvery`, `SisterHits`, `SisterRadius`, `SisterDamage`, `SisterGrow` | The big sister: how often she comes, how many steps she takes, how wide, how hard, and how much more with every step |
| `SitEvery`, `SitRadius`, `SitSeconds`, `SitDamage` | The beanbag: how often, how wide, how long they sit, and how hard it pops |
| `WalkSpeed` | Sublet: how fast he walks, in metres a second. `Range` is how far he goes from his square |
| `FollowSeconds`, `FollowReach`, `FollowDamage` | How long he follows your car, how close you have to pass, and how much harder he hits meanwhile |
| `PotEvery`, `PotRange`, `PotRadius`, `PotDamage` | Flowerpots from the balcony: how often, how far, how wide, how hard |
| `BigDamage` | How many times harder his claw hits breakers and carriers |
| `HotelEvery`, `HotelHolds`, `HotelSeconds`, `HotelDamage` | The hotel: how often, how many guests, how long they stay, and what the laundry chute does |
| `RollDamage`, `RollRadius` | What running somebody over does, and how wide he is then |
| `MateCount`, `MateDamage`, `MateRadius` | His flatmates: how many, how hard, how wide |
| `ShipEvery`, `ShipRadius`, `ShipDamage` | Next-day delivery: how often, how wide, how hard |
| `TeamMost`, `TeamSeconds`, `ShirtCount` | Tank Topps: how many are on his team at once, how long a shirt lasts, and how many shirts per shot |
| `TeamHit`, `TeamRadius` | What a team member does in a second, as a share of its own full health, and how wide |
| `TeamEndShare` | Share of its full health it loses when the shirt shrinks |
| `TeamBig`, `HandDown`, `TrophySeconds` | Shirts fit big ones too, go on to the next one, and last longer for everybody the team beats |
| `CaptainHit`, `CaptainSeconds` | How many times harder the captain hits, and how long he stays |
| `HomeEvery`, `HomeShirts`, `HomeStop` | Home Game: how often, how many shirts, and how long the crowd does the wave |
| `BossEvery`, `BossSeconds`, `BossHit` | Signs a boss: how often, for how long, and a quarter of what he does in a second, as a share of his full health |
| `PointEvery`, `PointCount`, `PointLength`, `PointMost` | Norbert: how often he sends people another way, how many at once, how far, and how often one surfer believes any Norbert |
| `PointBig` | Breakers and carriers follow the sign too |
| `ArrowSeconds`, `ArrowReach` | How long the arrow points the way you drove, and how close you have to pass |
| `LapSeconds`, `LapRadius`, `FileSeconds` | First so long in a circle this wide, and then so long in single file |
| `KnotEvery`, `KnotRadius`, `KnotSeconds` | Spaghetti Junction: how often, how far, and how long they go round |
| `SlipSeconds` | How long they lie on the wet paint |
| `BusEvery`, `BusLength`, `BusWidth`, `BusDamage`, `BusBig` | The bus: how often, how far it drives at least, how wide, how hard, and how many times harder for big ones |
| `StopSeconds`, `StopRadius` | How long they wait for it in one heap, and from how far |
| `RushEvery`, `RushBuses`, `RushRadius`, `RushDamage` | Rush Hour: how often, how many buses, how far they come from, and twice what each of them does |
| `VaultMost`, `Interest`, `PayReach` | Clamantha: how much XP fits into the vault, what comes on top, and how close you have to pass to get it |
| `SnapReach` | Whoever comes this close gets snapped at |
| `CouponShare`, `CouponRadius` | How much cheaper upgrades get, and how close the tower has to be |
| `RainyRepairs`, `RainyRadius` | Free repairs in each wave, and how close the tower has to be |
| `DividendMost` | Dividend Day: the free upgrade may be worth so much |
| `CreditMost` | How far below zero you may go |
| `SharkEvery`, `SharkReach`, `SharkDamage`, `SharkXp` | The loan shark: how often, how far, how hard, and what he brings you |
| `RepoCount`, `RepoTaken`, `RepoSeconds` | Repo men: how many lose their gear, how much more damage they take, and for how long |
| `TakeEvery`, `TakeShare`, `TakeBossShare` | Hostile Takeover: how often, and which share of the full health, from a boss less |
| `RescueWaves`, `RescueDamage` | A wrecked car comes back with full health once in this many waves, with a blast around the post |

## Car ground

**Chests that enemies lose land only here.** The walking grids below know where surfers get to, and they also come up gangways and over railings where no car ever drives. One file per map. The game measures them with its own collision, so nothing is drawn by hand. Measure a map again whenever it changes:

`/Game/Maps/Ship -game -RoundTest=idle -Waves=Normal -nullrhi -ReachTest -ReachOut=<folder>`, then copy `reach-ship.bin.gz` from there to `data`. The log also says how many of 100 chests lie well, and `-ReachDrive=12` lets a brand new buggy fetch twelve of them without a boost.

Gzipped, little-endian, no padding. **Header, 28 bytes:** the letters `WBCG`, then int32 each: version (1), width, height, cell size in cm (200), x0 and y0 in cm. Then one byte per square, and then one uint16 per square with the metres to drive from the tank, 65535 for none. The bits of the byte:

- **1:** a car gets here somehow, also steeply or through a narrow gap. Stars that lie farther away from this than a car reaches move closer.
- **4:** a brand new car gets here easily and back: nothing steeper than 1 in 2, nothing in the way from a kerb to the roof, and at least some six metres of room on the whole way. The gangways on which surfers land don't count, and on the ship neither does anything within 36 m of its outer edge: that's the walk and the nets outside of the railing, where a car gets to through the openings but nobody fights.
- **2:** a chest may lie here. Five metres around it are just as easy, without an edge, and it's 25 m from the border.

These axes are the game's own, so Y points the other way than in the `map_*.csv` files.

## Walking grids

One file per map, for the game and the simulation. Don't edit them: run `art/map-coast/source/grid.py` again when a map changes. Gzipped, little-endian, no padding.

**Only drivable maps get one.** Before it writes a grid, `grid.py` measures all the ground a car can reach. If a place is too steep, it names it and writes nothing. What's steep on purpose stands with its reason in `art/map-<name>/source/steep-<name>.json`. `ground-checked.json` remembers which grid and which map file passed, and `sim/check-data.mjs` reports a map that wasn't checked or has changed since. So run `grid.py` last, once the map's .blend is saved and cleaned.

1. **Header, 32 bytes:** the letters `WBGR`, then int32 each: version (1), width, height, cell size in cm (100), x0 and y0 in cm, number of water stages.
2. **Heights:** width x height int16, in cm. The floor people walk on, without roofs and tree crowns. Where a road crosses a bridge, that's the bridge.
3. **Blocked:** width x height bytes. 1 can't be reached at any water level, 0 can.
4. **For each water stage:** int32 first wave, int32 height of the water in cm, then width x height uint16: the way to the tank in units of 10 cm. 65535 means there is none.

Cell number = row x width + column. Columns go along +X and rows along +Y of the `map_*.csv` files. x0, y0 is the outer corner of cell 0. The 8 neighbours connect without cutting corners, if the height step is at most 0.84 times the distance, or 35 cm, and nothing solid stands between them. Water is fine up to 0.9 m deep. The tank is everything within 12 m of its middle. The way is measured along the slope.
