# Road Trip: everything between two trips

A trip should never end without something new to try in the next one. What Vampire Survivors and Megabonk do between runs is the measure: a long list of goals where nearly each one opens something real, and big things that open one by one.

## The garage

Three parts, and a red number wherever something is new:

- **Drive:** route, cars, drivers, first weapon, badges, dares, trip of the day
- **Grow:** shop, ranks, leave at home
- **Collect:** challenges, album, secrets, records

The pages are in `FTripPages::EPage` (`TripScreens.h`), with one line each in `PageInfos` (`TripScreens.cpp`). A page with nothing on it isn't there.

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

## The shop

`data/trip_shop.csv` has everything except the cars, and `TripShop.cpp` reads it and draws the page. Its groups: Body, Weapons, Driving, Cards, On the road, This car (for the picked car alone), Cars, and No end. About half of it is locked until a challenge opens it. Everything can be given back for what it cost.

- **Small numbers** use the stats from `data/trip_cards.csv`, and also BossDamage, SpecialRate, GoldShare, LevelHeal, BossHeal and BossMoney.
- **Things that change a trip:** WeaponPlace, EffectPlace and StuntPlace (one more place), FirstCards (one more card for the first picks), FirstRule (a rule before the trip begins), Delivery (chests at minutes 3, 8 and 13), StartSouvenirs, GunLevel and StuntLevel (what the car brings starts higher), SecondSpare, HeadStart, Rolls and Throws.

## A piece of your own

Bigger things each have a file of their own, `TripLadders`, `TripDares`, `TripDaily`, `TripDetours`, `TripLaps`, `TripSecrets`, `TripDeals` and `TripCurios`. Each is an `FTripExtra` (`TripExtras.h`). The trip calls all of them at the same moments, so none has to touch another or a shared file:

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
