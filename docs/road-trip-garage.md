# Road Trip: everything between two trips

A trip should never end without something new to try in the next one. What Vampire Survivors and Megabonk do between runs is the measure: a long list of goals where nearly each one opens something real, and big things that open one by one.

## The garage

Four parts, and a red number wherever something is new:

- **Drive:** route, cars, drivers, first weapon, badges, freight
- **Specials:** dares, trip of the day, vacations
- **Grow:** shop, car stuff, ranks, packing
- **Collect:** challenges, album, secrets, scrapbook, records

The pages are in `FTripPages::EPage` (`TripScreens.h`), with one line each in `TripGarage::Pages` (`TripScreens.cpp`). A page with nothing on it isn't there.

## Challenges

`data/trip_challenges.csv` has the first 53, `data/trip_goals.csv` all later ones, and `data/trip_awards.csv` makes one for every route, car, set and super weapon.

| Column | What it is |
|---|---|
| Name, DisplayName, What | The name in the code, the title, and what to do, in one short line |
| Count | Which number counts, see below |
| Scope, Amount | `Trip` is the best of a single trip, `Total` is all trips together |
| OpensKind, Opens | `Card` (weapon, effect, stunt, souvenir or rule), `Car`, `Driver`, `Badge`, `Feature` (a line of `data/trip_features.csv`), `Dare`, `Look`, `Ware` (a line of `data/trip_shop.csv`), `Skill` and `Skill3` (this weapon comes at level 2 and at level 3), `Target` (weapons hit this surfer or boss 15% harder), `Local` (15% more XP and money in this land), or `Money` with the amount |
| After | Only in the list once this one is met. `None` for always |
| Secret | Hides its words until it's met |
| WasOpen | `True` when everybody had this before there was a challenge for it. Whoever played then keeps it |

Something without a challenge is open from the beginning. With several challenges for the same thing, any of them opens it.

**At the start** there are 9 weapons, 9 effects, 4 stunts, 8 souvenirs and 3 rules: whatever no challenge opens. Any new card needs a challenge, or `tripkeys` says so. The nine weapons have two pairs that merge (Pinball and Nuclear ducks) and every trick can be learned with the nine effects. A car's own weapon, its stunt and the driver's souvenir always come along, even when they are locked as cards.

**What is counted:** Kills, Rammed, BoostRammed, Shaves, Doughnuts, Flips, BestFlips, BestHops, AirSeconds, BestAir, DriftSeconds, BestDrift, TopSpeedSeconds, Metres, Minutes, Level, Zones, Bosses, Chests, Stars, Thieves, Jobs, Sights, Souvenirs, Evolutions, Merges, Gold, Money, LowSeconds, BestUnhurt, Trips, Wins.

- **Each of them for one place, car, driver, route or level alone:** `Kills@Moon`, `Flips@Motorcycle`, `Chests@LuckyLou`, `Minutes@SnowChains`, `Bosses@Hard`. It counts as soon as a challenge asks for it.
- **By name:** `Beat@KiteSurfer` (anybody in `data/enemies.csv`, also bosses), `With@SharkPack` (surfers beaten with that weapon), `Had@FuzzyDice` (cards the car had), `Trick@BeachBall` (a weapon learned its trick), `Super@Kraken`, `Set@Fire`, `Sight@` with a name from `data/trip_scenery.csv`, `Land@Moon`, `Route@SnowChains@Hard`, `Car@Dragster@Hard`.
- **Your own:** `Trip.Meta.Count("Name", 1)` adds, and `Trip.Meta.Best("Name", Value)` keeps the highest.

## Packing

**Opening cards must never make a trip harder.** It did: a robot with a new book won 9 of 12 trips on medium, with all weapons open 4 of 10, and with all effects open 5 of 10. Six weapons out of forty hardly ever fit together. Souvenirs, stunts and rules did no harm.

So every trip packs 10 weapons and 10 effects, about what a new player has (`TripPacking.cpp`):

- what the car starts with, up to three pinned ones, and up to two that were never on the car before
- a partner for each of these to merge with, then more pairs, until the trunk is full
- the effect each of these merges needs, one for the last trick of whoever goes alone, and others by chance

The garage page **Packing** pins cards and leaves others at home. The pause shows what is in the trunk until the first souvenir. A fair trip (trip of the day, vacation) packs the same for everybody, without pins. `play tripmore .. packing` tests it. `TRIP_OPEN=Weapon,Effect play trips ..` plays with a book that has only these open, and `TRIP_OPEN=all` with everything.

## The shop

`data/trip_shop.csv` has everything except the cars, and `TripShop.cpp` reads it and draws the page. Its groups: Body, Weapons, Driving, Cards, On the road, This car (for the picked car alone), Cars, and No end. About half of it is locked until a challenge opens it. Everything can be given back for what it cost.

- **Small numbers** use the stats from `data/trip_cards.csv`, and also BossDamage, SpecialRate, GoldShare, LevelHeal, BossHeal and BossMoney.
- **Things that change a trip:** WeaponPlace, EffectPlace and StuntPlace (one more place), FirstCards (one more card for the first picks), FirstRule (a rule before the trip begins), Delivery (chests at minutes 3, 8 and 13), StartSouvenirs, GunLevel and StuntLevel (what the car brings starts higher), SecondSpare, HeadStart, Rolls and Throws.

## A piece of your own

Bigger things each have a file of their own, `TripLadders`, `TripDares`, `TripDaily`, `TripDetours`, `TripVacation`, `TripLaps`, `TripSecrets`, `TripDeals` and `TripCurios`. Each is an `FTripExtra` (`TripExtras.h`). The trip calls all of them at the same moments, so none has to touch another or a shared file:

- `Start`, `Step`, `BossDown`, `End`, `Leave`: the moments of a trip. `Start` has to forget everything about the trip before.
- `Stats`: what it adds to the car, with the stats from `data/trip_cards.csv` and the shop (Damage, FireRate, Area, MaxHealth, DamageTaken, TopSpeed, Luck, Ram, Stunts, Money, XpGain, Regen, ExtraCount, ExtraHits, CritChance, Duration, PickupRadius, AirDamage, DamageAtTopSpeed, LowHealthDamage, CarSize and the others in `FLoadout::AddUp`). Call `Trip.Meta.Refresh(Trip)` when they change.
- **For harder trips:** Crowd, FoeHealth, FoeHits, BossHealth and Repairs. 0.5 is half as much again, and -1 is none at all.
- `Allows`: whether a card may come in this trip.
- `Keep` and `Resume`: for a trip that is left and goes on later.
- `Paint`: on the screen while driving.
- `Page`: its page in the garage. Fill a list of `FTripTile`, and `TripTiles.cpp` draws it, with filters, the big sign and all keys for mouse, keyboard and gamepad.

What stays between trips goes into the book: `FTripBook::Get().Note("Ladder.Buggy")` and `SetNote`. `Total` and `Best` read what trips have counted.

## Ranks

Every car climbs ten steps and every driver seven, by being driven. A mile counts for both at once, a slow car's miles count more, and about eight trips bring a car to the top. `data/trip_ranks.csv` has every step.

- **Cars:** a number, a first weapon to choose, a second stunt, something at the start, and at step 5 a rule that no other car has. Then the same again, bigger, with a souvenir, and at step 10 a rule that changes how the car is played.
- **Drivers:** numbers, a second souvenir, a special that charges sooner and does more, and at step 7 a second special to choose.
- **Together:** a car at the top can lend its step 5 rule to all the others, and a driver at the top rides along in the back and brings a souvenir. Challenges open both.
- **On the page** Enter goes through the first weapons of a car, or changes a driver's special.

`TripLadders.cpp` counts the miles and has the page and F1. `TripCarRules.cpp` has the 30 rules, each a few lines that read what the car did (`FTripMoves`). Waves, whirls, puddles and late bangs are in `FTripPush`, so a new rule only has to put one down. They never change how a car drives.

## The end of a trip

`TripReveal.cpp` shows everything a trip has opened, each with its picture, what it does and the challenge it came from, before the board with the numbers. It takes what it shows from `TripAlbum::TileOf`, so a new kind of prize needs a line there. Something that was open already isn't shown again. "Meet the next challenge now" in F1 (Road Trip) fills it.

## The album

`TripAlbum.cpp` shows everything there is to find. It reads what trips have counted, so a new weapon, souvenir, surfer, boss or sight is in it by itself.

## How to check it

- `harness/build/play tripkeys ..` has to end with "0 failed", and `play tripfuzz .. --regress` too.
- `python3 harness/trip_tables.py` finds rows the game would skip without a word, names that don't exist and challenges nobody can meet.
- `play tripmore ..` runs the tests of all pieces, and `play tripmore .. dares` one of them. A piece has its own in `harness/Trip<Piece>Tests.cpp`, and `harness/TripMore.h` shows how. No shared file needs a line for it.
- `python3 harness/trip_screens.py /tmp/out` makes a picture of every page without Unreal.
- `play builds .. career 4 10` drives four players who start with nothing through ten trips each.

## Dares and extra luggage

`data/trip_dares.csv` has 40 odd trips, each with its own car, driver, route, level and rules. Whoever does what one asks for gets its trophy, and a trophy makes every later trip a little easier. `data/trip_luggage.csv` has things to switch on before an ordinary trip that make it harder and pay more. Both are made of the same rules, explained at the top of `TripDares.cpp`, so a new dare is a new line.

A dare doesn't count as a win, and it doesn't change what was picked in the garage: `FTripBook::Loan` lends its car, driver and route for that trip only.

## Trips of the day, the week and surprise trips

`TripDaily.cpp` makes one trip for every day, the same for everybody: a car, a driver, a route, a first weapon and a headline from `data/trip_days.csv`. The week's trip has two headlines and is longer, and surprise trips are as many as anybody wants. The last seven days can be caught up on.

- **Nothing from the shop or the ladders counts**, so a first evening and a hundredth start alike. Wins don't open routes either.
- **Medals:** 4, 7 and 10 minutes for a day, 2, 4 and 6 bosses for the week. Each medal pays once, and a wreck keeps what was reached.
- A headline that can't work with some cars names the ones it's for in `Cars`. Rules are the ones of the dares.
- `python3 harness/day_count.py player 8 Day 24` drives the next 24 days and says which medals came.

## Detours

Ten steps for every route, 90 in all, from `data/trip_detours.csv`. The first one opens with a win there. Each step adds something and keeps everything from the steps before, with the car, driver and shop you own. It counts as an ordinary win for challenges, and each step pays once. They are on the page of the dares.

## Wrong turns, bad habits and bucket lists

For whoever has been everywhere, which is after about ten hours. One page of the garage (`TripHabits.cpp`), there from the sixth trip on once a route was won on medium.

- **Wrong turns:** every route has an odd version of itself with a rule of its own, on the level that is picked but never on easy. Winning it pays 800 and brings a bad habit. It counts as an ordinary win too.
- **Bad habits** change how a trip is driven, with something good and something bad about each: weapons that only work in a drift, coins that make weapons stronger until a hit shakes them out, a wheel that spins every 40 seconds, no weapons at all. Twelve come from wrong turns and eight cost 2,500 to 7,500. One can be on at a time, two after four wrong turns and three after all twelve.
- **Bucket lists:** five deeds for every car, two of them its own. All five bring another version of the car, such as a bumper car without insurance and without weapons. Deeds count on medium or harder and pay 250 each.
- Dares, trips of the day, vacations and barefoot have none of it. What is on is kept with a saved trip.
- The garage shows one of them as the third of the nearest goals. The other two are something to do and something that fills by itself.

## Endless laps

After the win the trip goes on in laps of four minutes (`TripLaps.cpp`, `data/trip_laps.csv`). Each of the ten laps brings a twist that stays, a trophy in the album and a choice of three great prizes that only exist there. After the tenth everything keeps getting harder, so nobody drives forever. Records are kept for every car and every route. `harness/lap_count.py` says how far test drivers get.

## Deals at the roadside

`TripDeals.cpp` and `data/trip_deals.csv`: now and then a sign stands beside the road with something good and what it costs, such as a golden chest for a third of the car's health. Driving through it takes the deal, driving past is free.

## Plates in the corners

A piece that shows a plate while driving asks `TripExtras::PlaceLeft` or `PlaceRight` for its place, so that no plate lies on another, and tells `TripExtras::Cover` about it so that the arrows go around.

## Vacations

A vacation is a journey of seven stops on a map that is made anew each time. You choose the way, and the car keeps its weapons, levels and dents from stop to stop. Two wrecks are forgiven, the third ends it. The surfer king waits at the seventh stop, and beating him puts a stamp in the passport. Each vacation has four stamps, one per level, and comes back a level harder every time.

- `data/trip_vacations.csv`: the eight vacations with their car, driver, route, lands and rules. `Needs` is how many stamps open it.
- `data/trip_stops.csv`: the kinds of stops. `Drive` and `King` are trips with a goal of their own (`Amount` plus `PerRow` for every row of the map), `Inn`, `Shop` and `Meet` are answered on the page.
- `data/trip_keepsakes.csv`: what one picks after a stop. It counts until the vacation is over.
- `data/trip_meetings.csv`: people at the roadside with two answers each. `TripVacation.cpp` explains the words.

A stop is a dare with the name `Stop@LongWeekend@0@1234@2@1` (vacation, stamp, seed, row, lane), so `TripDares.cpp` plays it. Nothing from the shop counts, as on a trip of the day. Each row starts a little later in the day, so the crowd grows on the way even if the stops were short. What is under way stands in a file of its own, `RoadTripVacation.json`.

`python3 harness/vacation_count.py player 8 LongWeekend` lets a robot drive whole vacations.
