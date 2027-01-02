# Road Trip List 4, Job 9: Every Word That Is New

- **Branch:** `trip-jobs/4-9-new-words`
- **Started from:** `origin/claude/project-thread-9mcjwf` at `18c58f3a4`
- **Scope:** Every player-facing word in `data/trip_dares.csv`, `data/trip_luggage.csv`, `data/trip_ranks.csv`, `data/trip_secrets.csv`, `data/trip_cards.csv`, `data/trip_goals.csv`, `data/trip_shop.csv`, `data/trip_features.csv`, companion Road Trip tables (`trip_laps.csv`, `trip_deals.csv`, `trip_detours.csv`, `trip_days.csv`, `trip_challenges.csv`, `trip_keepsakes.csv`, `trip_meetings.csv`, `trip_stops.csv`, `trip_vacations.csv`, `trip_routes.csv`, `trip_zones.csv`), and `Game/Source/WipeoutBuggy/Trip*.cpp`.
- **Policy:** Wrong facts and broken promises first. Old and new side by side. Tone: short, plain, and funny. No CSV numbers changed (proposed in tables below). Owner-reserved files (`TripHud.cpp`, `TripFeel.cpp`, `data/trip_routes.csv`, `data/trip_cars.csv`, etc.) are not edited — needed changes are described with file, line, and proposed text.

---

## 1. Proven Code Bugs (Where the Code Breaks Its Own Text)

These are real bugs where the game code does not do what the text promises, or prints broken text to the player. Non-reserved Road Trip code bugs are tracked for single-commit fixes with automated regression tests; shared/table bugs are documented here for the owner.

| # | Where | What the player sees | What the code actually does | Status |
|---|---|---|---|---|
| 1 | `data/trip_cards.csv:107` (`GoldenTicket`) & `TripMeta.cpp:559` | `"12% more luck and one more roll for new cards"` (`Stat2=Rolls, Value2=1`) | `FTripMeta::Give` only checks `if (Name == "SpareKey") Rolls += int32(P->Value) * Many;`. Picking up **Golden ticket** adds `"Rolls"` to `Sums`, which nothing reads — it grants **0 rolls**. | Fix in `TripMeta.cpp` (read `P->Stat == "Rolls"` and `P->Stat2 == "Rolls"`) |
| 2 | `data/trip_dares.csv:34,38` (`Everything`, `TheyAreHere`) & `Loadout.cpp:91` | `"A little more goes through on every trip"` (`Prize=ExtraHits, Value=0.05`) | `Loadout.cpp:91` does `Power.ExtraHits += FMath::RoundToInt(V)`. Even winning **both** dares totals `0.10`, which rounds to **0**. Both dare trophies (`Half a map` and `Blinking light`) do nothing. | Shared `Loadout.cpp` + CSV table — **report only** (recommend changing `Prize` to a float stat like `Damage 0.02` or `Area 0.02`, or storing fractional pierce chance) |
| 3 | `TripBook.cpp:575,589-590` (`WorldTour` unlock) | `"Drive through all eight lands"` (`Need = 8.f`) | `data/trip_zones.csv` now has **9** lands (including `Park` / `Lunatic Park`). `IsRouteOpen` requires all 9, so the progress bar shows **8 / 8** while the route stays locked. | Fix in `TripBook.cpp` (use `TripTables::Lands().Num()`) |
| 4 | `TripSecrets.cpp:125,965` | `"Look: DeckCaptain. ..."` / `"Look: RunwayLights. ..."` on screen; F1 menu shows `"%d of 8 found"` | Line 125 prints raw CamelCase `D.Reward.ToString()` to the player; line 965 hardcodes `8` when there are **9** land secrets (`ParkPinball` added). | Fix in `TripSecrets.cpp` (friendly look names + `AllDefs().Num()`) |
| 5 | `TripAlbum.cpp:19,163,182-191` | `"1 times so far"`; `"8 of a kind always do"`; Target unlock says `"Everything hits 10% harder"`; Ware reveal shows wrong icon | Lines 187–191 are unreachable duplicate `if` branches from a merge. Line 182 fabricates `"shop-" + FLootScreen::Icon(Name)` instead of reading `Icon` from `trip_shop.csv`. Line 183 says `"Everything"` when `FTripMeta::Known()` (`RoadTrip.cpp:435`) only boosts **weapons**. Line 163 says `"8 of a kind"` when `Least()` (line 117) is **3** for Stunts and Rules. Line 19 prints `"1 times so far"`. | Fix in `TripAlbum.cpp` |
| 6 | `TripDaily.cpp:204,206,249` | `"starts with the couch surfing"` / `"starts with the hold the line"`; `"Your best: 1 bosses"`; `"1 medals on 1 day"` | Line 204 hardcodes `" and starts with the "` before weapon names that are phrases or plural; lines 206 & 249 omit singular/plural checks. | Fix in `TripDaily.cpp` |
| 7 | `TripStop.cpp:229,298,425` | Pause: `"Six of them and 20 minutes win the trip."`; Weekly/Surprise win: `". There is a new one every day"`; Wreck tip: `"Almost: Stop thief!. ..."` / `"Almost: Are we there yet?. ..."` | Line 229 hardcodes `Six` and `20` instead of `TripSettings::BossGoal` and `TripSettings::GoalSeconds / 60`. Line 298 uses `Dare.bDay` (true for Weekly and Surprise trips too!) to say `"every day"`. Line 425 unconditionally appends `.` after `Goal.Title` even when it ends in `!` or `?`. | Fix in `TripStop.cpp` |
| 8 | `TripShop.cpp:80` | `", and 1 are still missing"` | Missing singular check (and Germanism *fehlen noch* -> `"need 1 more"`). | Fix in `TripShop.cpp` |
| 9 | `TripVacation.cpp:256` | `"1 minutes"` if any stop ever uses 1 minute | Missing singular check in `GoalOf`. | Fix in `TripVacation.cpp` |
| 10 | `TripHud.cpp:325` *(owner-reserved)* | `"1 seconds"` on job countdown | `FString::Printf(TEXT("%d seconds"), FMath::CeilToInt(Left))` has no singular check. | **Not edited** (see §7 Owner-Reserved Files) |

---

## 2. Wrong Facts & Number Mismatches (Old vs New Side by Side)

Every row below has been verified number-for-number against the C++ implementation.

### 2.1 `data/trip_shop.csv`

| File:Line (ID) | What the code really does | Old | New |
|---|---|---|---|
| `trip_shop.csv:40` (`LunchBox`) | `TripMeta.cpp:73`: `RandomSouvenir(0.f, false)` — gives a **random** souvenir, NOT one from the last trip. | `Every trip starts with a souvenir from the last one. One more with every level` | `Every trip starts with a random souvenir. One more with every level` |
| `trip_shop.csv:47` (`Wax`) | `Stat=Damage` (`TripMeta.cpp:259-262`, `TripStunts.cpp:27`): boosts weapons + ramming + stunts (at 50%), same stat as `SparkPlugs` (line 11, which says `"Weapons"`). Keep consistent across `SparkPlugs` and `Wax`! | `Everything hits 0.4% harder. There is always room for one more` | `Weapons and rams hit 0.4% harder. Always room for one more coat` |
| `trip_shop.csv:11` (`SparkPlugs`) | Same `Damage` stat as `Wax` (boosts weapons, ramming, and stunts at half rate). | `Weapons hit 3% harder with every level` | `Weapons and rams hit 3% harder with every level` |
| `trip_shop.csv:16` (`RacingFuel`) | `Arsenal.cpp:775`: `DamageAtTopSpeed` scales **weapons only**, not stunts or ramming. | `At top speed everything hits 5% harder with every level` | `At top speed weapons hit 5% harder with every level` |
| `trip_shop.csv:17` (`Wings`) | `Arsenal.cpp:757,775`: `AirDamage` scales **weapons only** (in air and 1.5 s after landing), not stunts or ramming. | `In the air everything hits 10% harder with every level` | `Weapons hit 10% harder in the air and right after landing, per level` |
| `trip_shop.csv:35` (`Magnet`) | `PerLevel=0.8` m (`Loadout.cpp:96`). `"almost a metre"` is cute, exact number is clearer. | `Picks up stars and money almost a metre farther away with every level` | `Pulls in stars and coins 0.8 m farther away with every level` |

*(Verified accurate: `MailOrder` `At[] = {180, 480, 780}` = minutes 3, 8, 13; `RoadMap` `Trip.Rank - 1 <= FirstCards` gives +1 card on picks 1..2 at L1, 1..4 at L2, 1..6 at L3; `Tuning` gives +3% health, +3% damage, +1% speed in `TripShop.cpp:195`; `LastTank` + `Breakdown` both stack `SecondSpare` via `UseUp`.)*

### 2.2 `data/trip_cards.csv`

| File:Line (ID) | What the code really does | Old | New |
|---|---|---|---|
| `trip_cards.csv:57` (`GlassDuck`) | `TripCurios2.cpp:661`: `Put("Damage", X.A > 0.f ? -.25f * Dear : .45f * Many * Good)` — **omits the −25% weapon damage penalty** during the 18 s mend! | `Weapons hit 45% harder until the car gets hit. Then it bursts, and takes 18 seconds to mend` | `Weapons hit 45% harder until you get hit. Then it bursts: 25% softer for 18 seconds while it mends` |
| `trip_cards.csv:79` (`BuoyBell`) | `TripSecrets.cpp:488-496`: ALSO fires a 14 m brass shockwave blast every 4 s when boost starts! | `Boost fills 10% faster and ramming hits 15% harder` | `Boost fills 10% faster, ramming hits 15% harder, and starting a boost rings a shockwave` |
| `trip_cards.csv:29` (`SpeedTicket`) | `TripStunts.cpp:162`: deals `10% * N` to regular surfers, ONLY `1.2%` (`0.8% + 0.4% * N`) to bosses — yet picks the highest-HP surfer in 45 m, which during a boss fight IS the boss! | `At top speed the biggest one near you gets fined 10% health every 3 seconds` | `At top speed the toughest surfer nearby loses 10% health every 3 seconds (1.2% on bosses)` |
| `trip_cards.csv:51` (`WaspNest`) | `TripCurios2.cpp:132-138`: damage per sting is unchanged (`12, 13%`); after a hit wasps sting **twice as fast** (`0.4 s` vs `0.8 s`) for 5 s, plus 1.5% self-sting. | `Wasps sting everybody near the car, and harder after it gets hit. Then they sting you too` | `Wasps sting everybody nearby, and twice as fast after you get hit. Then they sting you too` |
| `trip_cards.csv:55` (`SundaeDash`) | `TripCurios2.cpp:210,660`: fades linearly over 60 s from `+50%` down to `+5%`, then `-20%` once melted. | `Weapons hit 50% harder while it's fresh and 20% softer once it melts. Every chest has a new one` | `Weapons hit up to 50% harder while fresh and 20% softer once melted. Every chest brings a fresh one` |
| `trip_cards.csv:27` (`SnowGlobe`) | `TripStunts.cpp:229-232`: `if (!S->Info->bBoss)` — bosses aren't frozen (worth clarifying), and extra copies shorten the timer by 3 s down to 8 s. | `Freezes everybody around you every 20 seconds` | `Freezes surfers around you every 20 seconds (bosses just shiver)` |
| `trip_cards.csv:98` (`DiscoKeychain`) | `TripCurios.cpp:482-491`: also bursts nearby surfers, makes them cheer/stop for 3.4 s, and heals 4% HP in addition to firing all weapons. | `Every level up flashes a disco beam and fires all weapons at once` | `Every level up blasts the crowd into a cheer, patches the car and fires all weapons` |
| `trip_cards.csv:107` (`GoldenTicket`) | See Bug #1 (`TripMeta.cpp:559` ignored `Stat2=Rolls`, fixed in code). Text itself is right once code is fixed. | *(keep text; fix `TripMeta.cpp:559`)* | — |

### 2.3 `data/trip_dares.csv`

| File:Line (ID) | What the code really does | Old | New |
|---|---|---|---|
| `trip_dares.csv:34` (`Everything`) | `Crowd .8` (**+80%**, not double!), `FoeHits 1` (**double enemy damage**, unmentioned!), `Swap 15`, `Levels 8` (8 starting levels, unmentioned!). | `Double the crowd and new weapons every 15 seconds. Last 8 minutes` | `80% more surfers, double their hits, 8 free levels and new weapons every 15 seconds. Last 8 minutes` |
| `trip_dares.csv:32` (`CloseCalls`) | `Gentle .01` (`TripDares.cpp:228`): ramming a surfer does **not** fail the dare — it costs 1% health per hit. | `Drive past 60 surfers by a hair in 5 minutes and into none of them` | `Close-shave 60 surfers in 5 minutes. Every bumper hit costs health` |
| `trip_dares.csv:21` (`PocketSize`) | `CarSize -.55` (45% size), `Ram -.3` (-30% ram), `FoeHits .8` (+80% enemy damage). `"ramming hurts more than it helps"` sounds like ramming damages you. | `The car is half as big and ramming hurts more than it helps. Last 8 minutes` | `Nearly half-sized car, weaker ram, and surfers hit 80% harder. Last 8 minutes` |
| `trip_dares.csv:8` (`BossParade`) | `TripDares.cpp:247`: first boss arrives at **25 s** (`50 * 0.5`), then every 50 s. | `A boss every 50 seconds and 14 levels to begin with. Beat 4 in 6 minutes` | `14 starting levels and a boss every 50 seconds (first after 25). Beat 4 in 6 minutes` |
| `trip_dares.csv:26` (`RushOfBosses`) | `TripDares.cpp:247`: first boss arrives at **17.5 s** (`35 * 0.5`), then every 35 s. | `A boss every 35 seconds and 22 levels to begin with. Beat 8 in 8 minutes` | `22 starting levels and a boss every 35 seconds (first right away). Beat 8 in 8 minutes` |
| `trip_dares.csv:40` (`GlassKing`) | `Glass .3` (**30% health**, same `"Hardly any health"` phrase as `LastDrop`'s 10%!), `Levels 20` (unmentioned!), `Bosses 60` (first boss at 30 s). | `Hardly any health and a boss every minute. Beat 3 in 7 minutes` | `30% max health, 20 starting levels and a boss every minute. Beat 3 in 7 minutes` |
| `trip_dares.csv:25` (`LastDrop`) | `Glass .1|Fast 45` — omits exact numbers (`10%` health, `45 km/h`) that neighboring dares show. | `Hardly any health and no time to brake. Last 5 minutes` | `Only 10% max health and below 45 km/h the car falls apart. Last 5 minutes` |
| `trip_dares.csv:41` (`TheWorst`) | `Swap 40|Fast 30|Levels 10`, `Crowd .4`, `Wipeout` — omits 40 s swap, 30 km/h floor, 10 levels, +40% crowd. | `The hardest level and weapons that come and go and no stopping. Last 10 minutes` | `Wipeout crowd (+40%), 10 starting levels, new weapons every 40 s and stay above 30 km/h. Last 10 minutes` |
| `trip_dares.csv:35` (`CheeseRush`) | `Levels 16|Boss PlanetGouda 30`, `BossHealth 3` (**4× health!**) — omits 16 levels and 4× boss health. | `The cheese planet comes after 30 seconds. Beat it in 3 minutes` | `16 starting levels, then a 4x tougher Planet Gouda after 30 seconds. Beat it in 3 minutes` |
| `trip_dares.csv:36` (`StraightToTheKing`) | `Levels 26|Boss SurferKing 40`, `BossHealth 3.5` (**4.5× health!**) — omits 40 s wait and 4.5× boss health. | `26 levels and then the king. Beat him in 5 minutes` | `26 starting levels, then a super-sized king after 40 seconds. Beat him in 5 minutes` |
| `trip_dares.csv:2` (`BumperCars`) | `Unarmed`, `Ram 1|MaxHealth .5` — omits double ram and +50% health. | `No weapons at all. Ram 550 surfers in 5 minutes` | `No weapons, double ram and 50% more health. Ram 550 surfers in 5 minutes` |
| `trip_dares.csv:20` (`SundayDriver`) | `Unarmed`, `Ram .6|Repairs .5` — omits +60% ram and +50% repairs. | `No weapons and no hurry. Last 6 minutes` | `No weapons, stronger ram and 50% better repairs. Last 6 minutes` |
| `trip_dares.csv:27` (`BigBoys`) | `Levels 8`, `FoeHealth 1.8|Crowd -.35|FoeHits .5` — omits +50% enemy hits and 8 levels. | `Fewer surfers and each of them nearly three times as tough. Beat 4,000 in 7 minutes` | `Fewer surfers, nearly 3x as tough and 50% meaner (8 free levels). Beat 4,000 in 7 minutes` |
| `trip_dares.csv:34,38` (`Everything`, `TheyAreHere`) | `Prize=ExtraHits, Value=0.05` rounds to **0** in `Loadout.cpp:91` (see Bug #2). | `A little more goes through on every trip` | *(Change `Prize` in CSV from `ExtraHits 0.05` to a working float stat, e.g. `Damage 0.02`: `"Weapons hit 2% harder on every trip"`, or support fractional `ExtraHits` in `Loadout.cpp`)* |

### 2.4 `data/trip_features.csv`

| File:Line (ID) | What the code really does | Old | New |
|---|---|---|---|
| `trip_features.csv:23` (`DealGrace`) | `TripDeals.cpp:324`: `bGrace ? 6.f : 0.f` — adds **6 seconds**, NOT minutes! | DisplayName: `Extra minutes` | DisplayName: `Extra seconds` (or `Borrowed time`) |
| `trip_features.csv:27` (`Breakfast`) | `TripDaily.cpp:162`: `if (!TripDares::IsOrdinary() ...)` — runs on **every ordinary trip**, NOT "every other trip" (which in English means alternating 1st/3rd/5th trips!). | `A medal on the trip of the day puts a souvenir on the seat of every other trip until midnight` | `A daily medal puts a random souvenir on the seat of every normal trip until midnight` |
| `trip_features.csv:35` (`KeepOne`) | `TripVacation.cpp:493`: `if (!TripDares::IsOrdinary() ...)` — runs on **every normal trip**, NOT every second trip! | `Every other trip starts with a random keepsake from your vacations` | `Every normal trip starts with a random vacation keepsake` |
| `trip_features.csv:36` (`KeepTwo`) | Same as `KeepOne`. | `One more random keepsake on every other trip` | `One more random vacation keepsake on every normal trip` |
| `trip_features.csv:18` (`LapVeto`) | `TripLaps.cpp:260-264`: `++Trip.Meta.Rolls; ++Trip.Meta.Throws;` — adds to normal card rolls & throw-outs, does **not** let you toss a lap prize (and uses `"swap and toss"` instead of `"roll"`/`"throw out"`). | DisplayName: `Toss a lap prize` / What: `Every new endless lap gives an extra swap and toss` | DisplayName: `Fresh lap hand` / What: `Every new endless lap gives one more card roll and throw-out` |
| `trip_features.csv:39` (`SideTrip`) | `TripVacation.cpp:376,439,617`: gives 4 choices only after winning a **driving** stop (`Arrive`), NOT at Gift Shop (3) or Meetings (3). | `One more keepsake to choose from after every stop` | `One more keepsake to choose from after every driving stop` |
| `trip_features.csv:8` (`LongWay`) | `TripLadders.cpp`: measures distance in **metres** (`km` everywhere else), calls them `miles` here and in `TripLadders.cpp:139`. | `Cars and drivers get a quarter more out of every mile` | `Cars and drivers earn 25% more progress every kilometre` *(or keep `"mile"` consistently only if intentional flavor — see §4)* |

### 2.5 `data/trip_goals.csv` (and `data/trip_challenges.csv`)

| File:Line (ID) | What the code really does | Old | New |
|---|---|---|---|
| `trip_goals.csv:271` (`DayMedals5`) | `TripDaily.cpp:181`: `DayMedals` counts daily, weekly, **and** surprise trips. Line 271 omits surprise trips; line 272 omits weekly trips! | `Win 5 medals on trips of the day or of the week` | `Win 5 medals on daily, weekly or surprise trips` |
| `trip_goals.csv:272` (`DayMedals20`) | Same `DayMedals` counter — contradicts line 271 by omitting weekly trips! | `Win 20 medals on trips of the day or surprise trips` | `Win 20 medals on daily, weekly or surprise trips` |
| `trip_goals.csv:283` (`DetourNinety`) | `data/trip_routes.csv` now has **10** routes (`NightShift` added), so `Detours=90` is any 90 of 100 steps, NOT "all ten steps on nine routes". | `Win all ten steps on nine routes` | `Win 90 detour steps in total` |
| `trip_challenges.csv:29` (`WorldTour`) | `data/trip_zones.csv` now has **9** lands (`Park` added), so `Zones=8` is 8 of 9 lands, NOT "all 8 kinds of land". | `See all 8 kinds of land in one trip` | `See 8 kinds of land in one trip` |
| `trip_goals.csv:63` (`WholeFamily`) & `trip_challenges.csv:6-7` | `Count=Wins`: wrecking does not count, only **winning** does (compare `trip_goals.csv:189` `"Win 4 trips"`). | `Finish 8 trips` / `Finish a trip` / `Finish 6 trips` | `Win 8 trips` / `Win a trip` / `Win 6 trips` |
| `trip_goals.csv:293` (`StampTwentyFour`) | `data/trip_vacations.csv` has 8 vacations × 4 stamps = **32** total stamps (`StampSixteen` = `"Half the passport"`). At 24 stamps there are still 8 stamps (2 pages) left! | DisplayName: `No pages left` | DisplayName: `Almost out of pages` (or `Passport full of tape`) |
| `trip_goals.csv:188,330` (`OpenPawnShark`, `SmallPrint`) | Exact duplicate trigger (`Money, Total, 9000`) with near-identical titles (`Small print` vs `Read the small print`) and different verbs (`Earn` vs `Collect`). | `Earn 9,000 gas money` / `Collect 9,000 gas money` | Unify verb (`Collect 9,000 gas money`) and distinguish title (e.g. `Loan agreement` for `LoanShark`) |
| `trip_goals.csv:129` (`KnowTowerBreaker`) | `TowerBreaker` spawns in Road Trip (`TripFoes.cpp:535`), where there are no towers — name comes from main game `enemies.csv`. | `Beat 1,000 tower breakers` | *(Accurate to `enemies.csv:DisplayName`, though funny in a mode with no towers — flag for owner if `TowerBreaker` ever gets a Road Trip nickname)* |

### 2.6 `data/trip_ranks.csv`

| File:Line (ID) | What the code really does | Old | New |
|---|---|---|---|
| `trip_ranks.csv:31` (`MonsterTruck10`) | `TripCarRules.cpp:550`: also adds `+16% Ram` and `-2.5% DamageTaken` per stack (up to +80% ram, -12.5% damage taken). | `Grows a size with every 25 rammed surfers, five times. It shrinks when it gets bored` | `Grows every 25 rams (up to 5x) for heavier rams and tougher armor. Shrinks when bored` |
| `trip_ranks.csv:101` (`StretchLimo10`) | `TripCarRules.cpp:553`: also adds `+1.5% XP` per guest (up to +15% XP). | `A guest gets in every 14 seconds, up to ten. Each makes weapons 3.5% stronger. A hard hit and two get out` | `A guest hops in every 14 s (max 10): +3.5% weapon power and +1.5% XP each. A hard hit shakes two out` |
| `trip_ranks.csv:85,115,243` (`Dragster4`, `PopcornHarvester4`, `CaptainJetlag1`) | `Value=0.3` (`BoostSeconds`) — omits the exact `0.3 s` number, unlike every other `Number` row in `trip_ranks.csv`! | `More boost in the tank` | `Boost lasts 0.3 seconds longer` |
| `trip_ranks.csv:158-256` (all 15 Driver S7 `Second` rows) | `TripDriverRanks.cpp:39` copies `S->Words` verbatim into `Special.What`, so `TripTips.cpp:48` displays `"Your special: Tea time — A second special to choose: everybody bows..."` during a live trip! | `A second special to choose: <desc>` | Strip prefix in `TripDriverRanks.cpp:39` (or move `"A second special to choose:"` to the garage ladder display) so active-trip tips read cleanly |

### 2.7 `data/trip_luggage.csv`

| File:Line (ID) | What the code really does | Old | New |
|---|---|---|---|
| `trip_luggage.csv:2` (`TourBus`) | `Stats = Crowd .35` (**+35%**, not 33.3%). Neighboring rows (`Vitamins` 40%, `Elbows` 40%, `ThinMetal` 40%, `LeadShoes` 15%) use exact `%`. | `A third more people on the road` | `35% more people on the road` |
| `trip_luggage.csv:5` (`NoSpares`) | `Repairs -1` blocks healing (verified in `HealCar`: scales by `1 + Sum("Repairs")`). Clear and accurate! | *(accurate)* | — |

### 2.8 Companion Road Trip CSVs (`trip_laps.csv`, `trip_deals.csv`, `trip_keepsakes.csv`, `trip_meetings.csv`)

| File:Line (ID) | What the code really does | Old | New |
|---|---|---|---|
| `trip_laps.csv:10` (`LastCallLap` / `NoBreather`) | `TripLaps.cpp:299`: `Put("Repairs", -.25f); Put("DamageTaken", .35f * LapBite);` — does **NOT** pierce half your armor! It adds +35% damage taken and cuts repairs by 25%. | `Bosses come back sooner and hit right through half your armor` | `Bosses return sooner, everything hits 35% harder and repairs heal a quarter less` |
| `trip_laps.csv:15` (`IronBumper`) | `TripLaps.cpp:291`: `Stat2=MaxHealth, Value2=0.2` — omits `+20% max health`! | `Ramming hits twice as hard and bowling through packs patches up the car` | `Ramming hits twice as hard, +20% max health, and bowling through packs patches you up` |
| `trip_laps.csv:16` (`ShockwaveTires`) | `TripLaps.cpp:291`: `Stat=AirDamage 0.5, Stat2=Stunts 0.25` — omits `+50% air damage` and `+25% stunt damage`! | `Every landing and long drift blasts nearby surfers out of the way` | `Landings and long drifts blast nearby surfers. +50% air damage and +25% stunt power` |
| `trip_laps.csv:21` (`ClearTheRoad`) | `TripLaps.cpp:291`: `Stat=TopSpeed 0.2` — omits `+20% top speed`! | `Every 18 seconds a wave clears surfers around you and pulls in every star` | `20% faster car, and every 18 seconds a wave clears surfers and pulls in every star` |
| `trip_deals.csv:2` (`CursedCard`) | `TripDeals.cpp:455-457`: ALSO adds `+10% FoeHealth` and `-12% Repairs`! | `Surfers hit 22% harder` | `Surfers hit 22% harder, get 10% tougher, and repairs weaken` |
| `trip_deals.csv:6` (`ScrapSwap`) | `TripDeals.cpp:464-465`: ALSO adds `+12% FireRate`! | `Level up and +18% damage` | `Level up, +18% damage and +12% fire rate` |
| `trip_keepsakes.csv:7` (`Sunburn`) | `Stat2=Regen 0.2` — omits slow self-repair! | `Hits up to 35% harder the worse the car looks` | `Hits up to 35% harder the worse you look, plus slow repairs` |
| `trip_meetings.csv:8` (`Penguin`) | `GetA = Hurt .1|Spare 1` — `"and a tenth of the car's health"` sounds like a bonus instead of a cost! | `One more spare day and a tenth of the car's health` | `One more spare day for a tenth of the car's health` |
| `trip_meetings.csv:7` (`Wedding`) | `GetA = Hurt .15|Cash 70|Chest 1` — omits 15% health cost! | `Rice in every vent. 70 vacation money and a chest` | `Rice in every vent (-15% health), 70 vacation money and a chest` |
| `trip_meetings.csv:9` (`Photographer`) | `GetA = Chest 2|Hurt .12` — hides 12% health cost behind a joke. | `Two chests and your patience` | `Two chests, and 12% of your health (and patience)` |
| `trip_meetings.csv:11` (`Crab`) | `GetB = Hurt .18|Cash 60` — omits both numbers (`-18%` health, `+60` cash). | `He pinches. But the cash box was open` | `He pinches (-18% health), but you grab 60 vacation money` |
| `trip_meetings.csv:13` (`Parking`) | `GetA = Cash -25|Heal .15|Up 1` — omits 15% repair. | `25 vacation money for a clear conscience and a level` | `25 vacation money for a clear conscience, 15% repair and a level` |
| `trip_meetings.csv:15` (`Dog`) | `GetA = Hurt .15|Up 2` — omits 15% health cost. | `Two levels. He was faster` | `Two levels for 15% health. He was faster` |
| `trip_meetings.csv:14,17` (`Karaoke`, `Statue`) | `Heal .1` / `Heal .15` — says `"a tenth/sixth of the car"` without `"repaired"`, matching Penguin's cost phrasing. | `30 vacation money and a tenth of the car` / `A level and a sixth of the car` | `30 vacation money and a 10% repair` / `A level and a 15% repair` |

---

## 3. Two Things With One Name (Road Trip Collisions)

Excluding intentional pairs (`trip_arms.csv` <-> `trip_arm_merges.csv`, or a goal named after the exact thing it unlocks), these **unrelated Road Trip items share the exact same name**:

| Duplicate Name | Where it collides | Proposed Rename (Old -> New) |
|---|---|---|
| `Crosswind` | `trip_cards.csv:78` (Rule card) vs `trip_laps.csv:5` (Lap 4 twist) | `trip_laps.csv:5`: `Crosswind` -> `Side gust` |
| `Holiday traffic` | `trip_cards.csv:72` (Rule card) vs `trip_detours.csv:2` (Detour step 1) | `trip_detours.csv:2`: `Holiday traffic` -> `Bank holiday` |
| `Hot sauce` | `trip_cards.csv:25` (Souvenir card) vs `trip_keepsakes.csv:15` (Vacation keepsake) | `trip_keepsakes.csv:15`: `Hot sauce` -> `Chili bottle` |
| `Barbecue` | `trip_dares.csv:28` (Dare) vs `trip_sets.csv:3` (Fire set) | `trip_dares.csv:28`: `Barbecue` -> `Grill master` |
| `No brakes` | `trip_dares.csv:31` (Dare) vs `trip_days.csv:8` (Daily modifier) | `trip_days.csv:8`: `No brakes` -> `Foot to the floor` |
| `Thin ice` | `trip_dares.csv:17` (Dare) vs `trip_days.csv:3` (Daily modifier) | `trip_days.csv:3`: `Thin ice` -> `Glass cannon` |
| `Odd jobs` | `trip_dares.csv:24` (Dare) vs `trip_stops.csv:7` (Vacation stop) | `trip_stops.csv:7`: `Odd jobs` -> `Side hustle` |
| `Running on fumes` | `trip_dares.csv:9` (Dare) vs `trip_goals.csv:53` (Goal) vs `trip_stops.csv:11` (Stop) | `trip_goals.csv:53`: `Running on fumes` -> `Empty gauge`; `trip_stops.csv:11`: `Dry tank` |
| `Lost and found` | `trip_dares.csv:5` (Dare) vs `trip_ranks.csv:136` (`LostLuggage5` Rule) vs `trip_letters.csv:55` | `trip_dares.csv:5`: `Lost and found` -> `Chest hunt` |
| `Lost property` | `trip_arms.csv:7` (Weapon) vs `trip_goals.csv:136` (Beachcomber goal) vs `trip_stops.csv:9` (Stop) | `trip_goals.csv:136`: `Lost property` -> `Finder's fee`; `trip_stops.csv:9`: `Trunk sale` |
| `Crop circle` / `Crop Circle` | `trip_ranks.csv:61` (`Lawnmower10` Rule) vs `trip_secrets.csv:7` (Corn secret) | `trip_ranks.csv:61`: `Crop circle` -> `Lawn ring` |
| `Tourist trap` | `trip_cards.csv:86` (Rule card) vs `trip_goals.csv:15` (Goal unlocking `Money:150`, NOT the card!) | `trip_goals.csv:15`: `Tourist trap` -> `Guided tour` |
| `Are we there yet?` / `Are we there yet` | `trip_challenges.csv:8` (25 min) vs `trip_goals.csv:286` (1st vacation stop) — **two goals in the same list!** | `trip_goals.csv:286`: `Are we there yet` -> `First postcard` |
| `Honeymoon` | `trip_goals.csv:193` (`OpenTinCans`) vs `trip_vacations.csv:8` (Vacation) | `trip_goals.csv:193`: `Honeymoon` -> `Just married` |
| `Guest list` | `trip_detours.csv:5` (Detour step 4) vs `trip_ranks.csv:101` (`StretchLimo10` Rule) | `trip_detours.csv:5`: `Guest list` -> `VIP arrivals` |
| `Red carpet` | `trip_ranks.csv:96` (`StretchLimo5` Rule) vs `trip_stops.csv:6` (Vacation stop) | `trip_stops.csv:6`: `Red carpet` -> `Celebrity lane` |
| `Growth spurt` | `trip_days.csv:7` (Daily modifier) vs `trip_ranks.csv:31` (`MonsterTruck10` Rule) | `trip_days.csv:7`: `Growth spurt` -> `Big day out` |
| `Full house` | `trip_arm_evolutions.csv:2` (`CouchSurfing` evo) vs `trip_ranks.csv:11` (`Buggy10` Rule) | `trip_ranks.csv:11`: `Full house` -> `Grand slam` |
| `Pull the plug` | `trip_ranks.csv:193` (`ProfessorPuddle7` Special) vs `trip_recipes.csv:18` (Recipe) | `trip_recipes.csv:18`: `Pull the plug` -> `Drain swirl` |
| `Double trouble` / `Double trouble pay` | `trip_deals.csv:7` (`RushHour` deal) vs `trip_features.csv:19` (`LapTwinBounty` — twin bosses, not the deal!) | `trip_features.csv:19`: `Double trouble pay` -> `Twin boss pay` |
| `Rush hour` | `trip_challenges.csv:12` vs `trip_days.csv:2` vs `trip_minutes.csv:10` vs `trip_stops.csv:3` (4 distinct things!) | `trip_challenges.csv:12`: `Bumper crop`; `trip_stops.csv:3`: `Gridlock` |
| `Last call` / `Last Call` | `trip_routes.csv:7` (Route, owner-reserved) vs `trip_zones.csv:8` (Airport land) | Describe for `trip_routes.csv:7`: `Last call` -> `Boarding call` |
| `Night shift` | `trip_routes.csv:11` (Park route) vs `TripVacation.cpp:554` (Motel choice) | `TripVacation.cpp:554`: `Night shift` -> `All-nighter` |
| `Down the drain` | `trip_routes.csv:4` (`Sluice` route) vs `trip_goals.csv:103` (`GoodBlackHoleDrain`) | `trip_goals.csv:103`: `Down the drain` -> `Plughole pro` |
| `Garage sale` | `trip_arms.csv:16` (Merged weapon) vs `trip_days.csv:6` (Daily modifier) | `trip_days.csv:6`: `Garage sale` -> `Swap meet` |
| `Petting zoo` | `trip_sets.csv:4` (Animals set) vs `trip_days.csv:18` (Daily modifier) | `trip_days.csv:18`: `Petting zoo` -> `Open zoo` |
| `Two for one` | `trip_challenges.csv:39` (First merge) vs `trip_detours.csv:8` (Detour step 7) | `trip_detours.csv:8`: `Two for one` -> `Double date` |
| `Heavy traffic` | `trip_laps.csv:8` (Lap 7 twist) vs `trip_minutes.csv:18` (Minute event) | `trip_laps.csv:8`: `Heavy traffic` -> `Elite rush` |
| `Open road` | `trip_days.csv:23` (Daily modifier) vs `trip_stops.csv:2` (Vacation stop) | `trip_days.csv:23`: `Open road` -> `Scenic cruise` |
| `Catch of the day` / `Jump start` / `Saturday night` / `Excuse me` / `Bubble bath` | `trip_recipes.csv` (5 recipes) colliding with `trip_goals.csv` / `trip_challenges.csv` / `trip_arm_evolutions.csv` | Rename the recipe or goal variants (e.g. goals `CatchOfTheDay` -> `Fresh catch`, `CurioSpareBattery` -> `Static shock`, `GoodDiscoBall` -> `Dance floor`) |
| `Back seat` vs `Folding back seat` | `trip_features.csv:10` (`Passenger` — 2nd driver) vs `trip_shop.csv:34` (`BackSeat` — 7th effect slot) | `trip_features.csv:10`: `Back seat` -> `Co-driver` |

---

## 4. Two Names For One Thing (Inconsistent Terms)

| Concept | Competing terms in use | Recommended single term |
|---|---|---|
| Re-rolling / banning a card | `roll` & `throw out` (`trip_shop.csv:27-28`, `trip_features.csv:33`, `trip_luggage.csv:10`, `trip_cards.csv:30,107`) vs `swap and toss` (`trip_features.csv:18`) | Always **`roll`** and **`throw out`** |
| Weapon evolution | `Teach weapons their trick` (`trip_goals.csv:51,62`, `trip_challenges.csv:37-38`, `TripBook.cpp:499`) vs `Evolve 40 weapons` (`trip_goals.csv:186`) | Always **`teach a weapon its trick`** (`trip_goals.csv:186`: `"Teach 40 weapons their trick"`) |
| 360° circle stunt | `doughnuts` (`trip_cards.csv:6`, `trip_dares.csv:16`, `trip_goals.csv:206,326`) vs `full circles` (`trip_challenges.csv:18`, `trip_goals.csv:27,233`, `trip_ranks.csv:36`) vs `circles` (`TripBook.cpp:619`) | Always **`doughnuts`** (plain, punchy, funny) |
| Near-miss stunt (`Shaves`) | `close shaves` (`trip_cards.csv:4,88`, `trip_goals.csv`) vs `near misses` (`trip_cards.csv:4`, `trip_ranks.csv:16`, `TripBook.cpp:618`) vs `drive past by a hair` (`trip_dares.csv:32`) | Always **`close shaves`** |
| Winning a trip (`Wins`) | `Win N trips` (`trip_goals.csv:189`) vs `Finish N trips` (`trip_goals.csv:63`, `trip_challenges.csv:6-7`, `TripBook.cpp:623`) | Always **`win`** for `Wins` (`finish` sounds like wrecking counts) |
| Distance units | `km` / `m` / `km/h` everywhere (`trip_cards.csv`, `trip_shop.csv`, `trip_dares.csv`, `trip_luggage.csv`, `trip_ranks.csv`, `TripBook.cpp:613`) vs `mile`/`miles` (`trip_features.csv:8`, `TripLadders.cpp:139`) | Metric everywhere (**`km` / `m` / `km/h`**) |
| Air time units | `Spend 3/10/30 minutes in the air` (`trip_goals.csv:14,20,227`) vs `Spend 700 seconds in the air` (`trip_goals.csv:197`) | Clean minutes or round seconds (`700 s` -> `11m 40s` or change text to `Spend over 11 minutes in the air` — or propose `Amount=720` = `12 minutes`) |
| Land names in `trip_goals.csv` | Mixes casual nicknames (`on the beach`, `at the dam`, `in the canyon`, `in the corn`, `in the snow`, `on the moon`, `on the ship`, `at the airport`) with proper names (`Sunburn Beach`, `the Spillway`, `Redwater Canyon`, `Popcorn County`, `Powder Pass`, `Cheddar Moon`, `All Aboard`, `Last Call`, `Lunatic Park`) | Prefer the official `trip_zones.csv` DisplayName (at least for all new goals, so players recognize them on the route screen) |
| Roadside sights (`Sights`) | `Hold your ground at N sights` (`trip_goals.csv:15,160`) vs `Visit 30 sights` (`207`) vs `Stop at 10 roadside sights` (`223`) | Always **`Hold your ground at N sights`** (merely driving past does not count!) |
| Critical hits (`CritChance`) | `chance to hit much harder` (`trip_cards.csv:13`, `trip_dares.csv:6,32`, `trip_ranks.csv`, `trip_laps.csv:22`) vs `critical hits` (`trip_shop.csv:15`) | Pick one: **`critical hits`** is shorter and clearer on small tiles |

---

## 5. Grammar, Singular/Plural, Germanisms, Punctuation & Spelling (Old vs New)

| File:Line | Issue | Old | New |
|---|---|---|---|
| `TripCurios2.cpp:234` | Germanism (*Rate* = installment) | `"The shark takes his rate"` | `"The shark takes his cut"` |
| `TripShop.cpp:80` | Singular/plural + Germanism (*fehlen noch*) | `", and %s are still missing"` | `", you need %s more"` |
| `TripAlbum.cpp:19` | `"1 times so far"` | `"%s times so far"` | `N == 1 ? "Once so far" : "%s times so far"` |
| `TripDaily.cpp:204` | `"starts with the couch surfing"` / `"the hold the line"` | `" and starts with the " + Title.ToLower()` | `" and starts with " + Title` |
| `TripDaily.cpp:206` | `"Your best: 1 bosses"` | `"\nYour best: %d bosses"` | `"\nYour best: %d %s"` (`boss` / `bosses`) |
| `TripDaily.cpp:249` | `"1 medals on 1 day"` | `"%d medals on %d %s"` | `"%d %s on %d %s"` (`medal` / `medals`) |
| `TripVacation.cpp:256` | `"1 minutes"` if `Sec == 60` | `"%d minutes"` | `"%d %s"` (`minute` / `minutes`) |
| `TripStop.cpp:425` | Double punctuation `?.` / `!.` | `Goal.Title + TEXT(". ") + Goal.What + TEXT(".")` | Skip `.` when `Goal.Title` ends in `!` or `?` |
| `TripMeta.cpp:276` | Double punctuation `!!` / `?!` | `Goal.Title + TEXT("!   /   ")...` | Skip `!` when `Goal.Title` ends in `!` or `?` |
| `trip_cards.csv:88` | Verb agreement (`Every few` + singular) | `Every few close shaves slow time for a second with a bright flash` | `Every few close shaves flash bright and slow time for a second` |
| `trip_cards.csv:94` | Verb agreement (`Every 25 stars ... blast`) | `Every 25 stars picked up blast confetti ahead and make surfers dance` | `Every 25 stars burst into confetti ahead and make surfers dance` |
| `trip_cards.csv:100` | Verb agreement (`Every 40 knockouts lob`) | `Every 40 knockouts lob a blazing fireball down the road` | `Every 40 knockouts launch a blazing fireball down the road` |
| `trip_dares.csv:12` | Stiff phrasing (`none of them is fit`) | `Twice as many people and none of them is fit. Beat 9,000 in 6 minutes` | `Twice the crowd, half as sturdy. Beat 9,000 in 6 minutes` |
| `trip_secrets.csv:2-10` | Title Case (`Three Buoys`, `Human Pinball`) vs sentence case in every other Road Trip CSV | `Three Buoys`, `Lost Goose`, `Dry Harbour`, `Ducks in a Row`, `Captain's Rounds`, `Crop Circle`, `Last Free Space`, `Alpine Run`, `Human Pinball` | Sentence case + US spelling (`Harbor`): `Three buoys`, `Lost goose`, `Dry harbor`, `Ducks in a row`, `Captain's rounds`, `Crop circle`, `Last free space`, `Alpine run`, `Human pinball` |
| `trip_secrets.csv:4`, `trip_laps.csv:11`, `trip_meetings.csv:13`, `trip_shop.csv:35` | Mixed UK (`Harbour`, `Chequered`, `apologise`, `metre`) vs US (`armor`, `tire`, `traveler`, `license`, `flavors`) | `Dry Harbour`, `Chequered flag`, `apologise`, `metre` | `Dry harbor`, `Checkered flag`, `apologize`, `meter` (pick US consistently across all Road Trip CSVs) |
| `TripFoes.cpp:866` | `.ToLower()` on enemy DisplayName (safe for current 3 elite kinds, fragile if a named enemy is ever added) | `S.Info->DisplayName.ToLower()` | Keep note: safe today (`Surfer`, `SurferNoodles`, `SurferKitchen`), watch if named elites are added |

---

## 6. Lines Too Long & Short/Plain/Funny Polish

Tile cards (`TripTiles.cpp`), card picks (`TripDeck.cpp`), and vacation popups (`TripVacation.cpp`) have narrow wrapped boxes (often 260–340 px wide). Entries over ~85–90 characters shrink fonts or wrap to 4+ lines. Tighter rewrites below keep every fact intact:

| File:Line (ID) | Len | Old | New (shorter & punchier) |
|---|---|---|---|
| `trip_ranks.csv:214` (`SirFloats7`) | 116 | `A second special to choose: everybody bows for 4 seconds. The car gets its tea and is repaired, more for every guest` | `Everybody bows for 4 seconds while the car has its tea and repairs itself, more per guest` *(89 chars; prefix handled by ladder UI)* |
| `trip_ranks.csv:11` (`Buggy10`) | 111 | `A drift, a jump, a boost and five rams within 12 seconds: a giant splash, and all weapons go wild for 7 seconds` | `Drift, jump, boost and ram 5 surfers within 12 s: giant splash and weapons go wild for 7 s` *(90 chars)* |
| `trip_ranks.csv:91` (`Dragster10`) | 109 | `A gear for every 300 m without slowing down, up to six. Each one booms down the road and makes weapons faster` | `Shift up every 300 m at speed (max 6 gears): each booms ahead and fires weapons 5% faster` *(89 chars)* |
| `trip_ranks.csv:179` (`CaptainCrumbs7`) | 107 | `A second special to choose: every star on the ground goes off like a firecracker. You still get to eat them` | `Every star on the ground pops like a firecracker. You still get to eat them` *(75 chars)* |
| `trip_ranks.csv:207` (`LuckyLou7`) | 105 | `A second special to choose: heads it rains money. Tails somebody big comes for you, and they have a chest` | `Heads: it rains gas money. Tails: an elite comes for you with a chest` *(69 chars)* |
| `trip_secrets.csv:9` (`SkiSlalom` H3) | 111 | `Pass through all three blinking slalom gates at Powder Pass in order then boost or jump through the finish ring` | `Weave through all three blinking gates at Powder Pass in order, then boost or jump the finish ring` *(98 chars)* |
| `trip_secrets.csv:6` (`ShipDeck` H3) | 107 | `Stop at the glowing buffet station then reverse into the lifeboat station and boost through the bridge ring` | `Stop at the buffet, reverse into the lifeboat bay, then boost through the bridge ring` *(85 chars)* |
| `trip_cards.csv:52` (`PaperCrown`) | 94 | `Everybody around bows every 12 seconds and a big crowd pays. But the car takes 25% more damage` | `Surfers bow every 12 s and big crowds tip you. You take 25% more damage` *(71 chars)* |
| `trip_cards.csv:60` (`BlackCat`) | 92 | `A cat crosses the road. Drive around its path and everybody trips, drive over it and you pay` | `Dodge the crossing cat to trip the crowd. Cross its path and you pay` *(68 chars)* |
| `trip_features.csv:27` (`Breakfast`) | 93 | `A medal on the trip of the day puts a souvenir on the seat of every other trip until midnight` | `A daily medal puts a random souvenir in every normal trip until midnight` *(72 chars)* |
| `TripVacation.cpp:731` | 117 | `No spare days left. You made it past %d of %d stops, and that pays %s gas money. The postcards will say it was great.` | `Out of spare days after %d of %d stops (%s gas money). The postcards will say it was great.` *(91 chars)* |
| `TripVacation.cpp:728` | 104 | `The ice machine hums all night and the pool is closed until further notice. One thing fits into a night.` | `The ice machine hums and the pool is closed. Pick one thing for the night.` *(74 chars)* |
| `TripBook.cpp:515` | 81+ | `Every trip starts with one of this set. With two: %s. With four: %s. With six: %s` *(expands to ~260+ chars!)* | Use newline per tier: `Starts every trip with one card of this set.\n2: %s\n4: %s\n6: %s` |

---

## 7. Owner-Reserved Files (Described Only, Not Edited)

Per Road Trip Rule 8 / (h), these files were **not modified**:

1. **`Game/Source/WipeoutBuggy/TripHud.cpp:325`**
   - Current:
     ```cpp
     P.Text(R.Jobs.Since < 7.f ? J->Line : FString::Printf(TEXT("%d seconds"), FMath::CeilToInt(Left)), ...);
     ```
   - Issue: Prints `"1 seconds"` on the last second of a roadside job.
   - Proposed:
     ```cpp
     const int32 Sec = FMath::CeilToInt(Left);
     P.Text(R.Jobs.Since < 7.f ? J->Line : FString::Printf(TEXT("%d %s"), Sec, Sec == 1 ? TEXT("second") : TEXT("seconds")), ...);
     ```

2. **`data/trip_routes.csv:7` (`LastCall`)**
   - Current: `LastCall,Last call,...`
   - Issue: Exact name collision with `data/trip_zones.csv:8` (`Airport,Last Call,...`).
   - Proposed: `LastCall,Boarding call,...` (or `Final boarding`).

---

## 8. How It Was Proven & What Stays Unproven

- **Commits pushed on `trip-jobs/4-9-new-words`** (started from `origin/claude/project-thread-9mcjwf` at `18c58f3a4`):
  - `6d02a8abe` — Initial report (`docs/findings/trip-4-9-new-words.md`) and automated checker (`harness/trip_words_check.py`).
  - `00753c055` — `TripMeta.cpp`: grant `Rolls` from any souvenir with `Stat`/`Stat2 == "Rolls"` (fixes `GoldenTicket` granting 0 rolls).
  - `e7e273883` — `TripBook.cpp`: use `TripTables::Lands().Num()` for `WorldTour` unlock text and `Need` (fixes 8/8 locked bar on 9 lands).
  - `d1ddfb697` — `TripSecrets.cpp`: show readable Look titles (`Deck captain`, `Runway lights`, `Brass compass`, `Grand explorer`) instead of raw CamelCase `FName`s, and use `AllDefs().Num()` in F1 menu.
  - `8c3e6a7de` — `TripAlbum.cpp`: fix `"1 times so far"`, Home page minimum text, unreachable duplicate `TileOf` branches, `Ware` CSV icon, and `Target` `"Weapons"` wording.
  - `7dce2859e` — `TripDaily.cpp`: fix `"starts with the "` weapon prefix, `"1 bosses"`, and `"1 medals"`.
  - `3ffe6205f` — `TripShop.cpp`: fix `"1 are still missing"` (`", you need %s more"`).
  - `94a251880` — `TripStop.cpp`, `TripVacation.cpp`, `TripCurios2.cpp`: use `TripSettings` in pause goal, distinguish daily/weekly/surprise win text, avoid double punctuation `?.`/`!.`, fix `"1 minutes"`, and replace Germanism `"takes his rate"` with `"takes his cut"`.
  - `e02563a40` — `harness/TripWordsTests.cpp`: C++ regression suite (`play tripmore .. words`).
- **Proven failing before fixes / passing after:**
  - `./build/play tripmore .. words`: **12 failed** before commits `00753c055..94a251880` -> **18/18 ok, 0 failed** after.
  - `python3 harness/trip_words_check.py`: **15** `Trip*.cpp` text/code bugs before -> **0** after (still flags the 2 unedited CSV `ExtraHits 0.05` zero-rounding rows and 43 cross-table name collisions for owner decision).
- **Road Trip Rule 3 checks (fresh build `OUT=build`):**
  - `./build/play tripkeys ..` -> **`0 failed`**
  - `./build/play foes ..` -> **`0 failed`**
  - `python3 harness/names.py` -> empty (0 issues)
- **Line-by-line C++ verification:** Every number in all 8 target CSVs and companion CSVs was checked directly against `Trip*.cpp`, `RoadTrip.cpp`, `Loadout.cpp`, and `Arsenal.cpp`.
- **What stays unproven:**
  - No CSV numbers or texts were edited (proposed side-by-side above per List 4 rules).
  - Owner-reserved files (`TripHud.cpp:325`, `data/trip_routes.csv:7`) were not edited (described in §7).
  - Visual pixel wrapping/clipping inside Unreal Slate at every aspect ratio and phone screen size was not rendered in Unreal (only `Fit(...)`/`Block(...)` budgets and character counts were checked in code).
  - `trip_count.py` 24-trip win-rate sweep was not run because no gameplay balance numbers were changed (only `GoldenTicket` roll bug and UI text/icon bugs were fixed).
