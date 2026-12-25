# Every text in the game — audit of `data/` and `Game/Source/WipeoutBuggy/`

**Findings by an agent, 25 December 2026.** Not decided by the owner. Full audit of every player-facing text in `data/*.csv` (43 text-bearing tables, 2,500+ rows) and `Game/Source/WipeoutBuggy/` (menus, HUD, cards, upgrade book, garage, settings, races, surprises, shrines, finale, and all 745 F1 menu lines) on `next` (`9de28c64`). Issues are ordered **worst first**; questions of taste, tone, and spelling convention are listed separately at the end and left untouched.

---

## Summary (worst first)

| Priority | Category | Count | Highlights |
|---|---|---:|---|
| **P1** | Factual / number mismatches against tables & code | **6** | `RoundScreens.cpp:2164` says roads open on wave 4 & 5 (30-wave game opens road 2 on wave 7); `LifeguardPost_Rescue_4` promises "half the damage" while `tower_stats.csv` sets `AllyDamageTaken = 0.65` (35% less); `Moon` wave themes (`M01`–`M30`) copy-pasted from `Dam` ("The lake is still full"); `InflatableFlamingo` L1/L2 say "Pecks one surfer at a time" / "Pecks faster" |
| **P2** | Development leftovers visible (or exposed) to players | **7** | `MenuPrep.cpp:363` tells players to use `"Unlock everything" in the F1 menu`; `RoundScreens.cpp:2082` shows F1/F2 dev hints; `effects.csv:12` has stray `(m)` in `Magnet`; `tower_upgrades.csv:46` repeats `"One huge bolt"` as its own description; `wheel_fields.csv` `What` column holds raw CSV docs |
| **P3** | One thing called by two or three names / stale names | **10** | Bosses `Joanie` & `King Kelvin` in `tank_hats.csv` never appear anywhere else (`Shark rider` / `Surfer king`); `Coast` has 3 names (`Sunbreak Cay`, `Hilly coast`, `the coast`); `CarHunter` vs `Goose knights`; 5 towers have generic UI names vs character F1 names; `Pinball_1` shortens `boomerang surfboard` to `boomerang` |
| **P4** | Typos, missing punctuation, and local inconsistencies | **4** | Missing commas in `effects.csv` (`MoreAtOnce`, `LongerLasting`); US `color` + UK `colours` in the same Settings screen (`GameSettings.cpp`); comma vs colon in F1 race page title (`BoardingLook.cpp:62`) |
| **P5** | Texts significantly longer than their neighbours | **15** | Character-count table across all 36 player-facing CSV columns and UI/F1 slots (`Lost Luggage International` 26 ch vs p90 18; `The run nobody has named` 24 ch vs p90 11; `Decoy_Stuntman_6` 99 ch vs p90 60; F1 max 113 ch vs p90 51) |
| **Info** | Taste, tone, and style consistency (list only) | **4** | UK vs US spelling mix, Title Case vs sentence case mix, trailing period mix, gendered vs neutral tower pronoun |

---

## P1 — Factual and number mismatches against tables and code

### 1.1 Stale wave numbers in loss tip (`RoundScreens.cpp:2164`)
- **Where:** `Game/Source/WipeoutBuggy/RoundScreens.cpp:2164` (`SRoundScreens::Lost`)
- **Text:** `"Wave 4 opens a third road and wave 5 the last one. Keep some XP for a tower there."`
- **Reality:** Maps now run 30 waves (not 15). In `data/waves.csv`, Coast (`Mode=Normal`) opens roads 1 and 2 on **wave 7** (never waves 4 and 5). The newer results screen (`MenuResults.cpp:396`) already fixed this to `"When a new road opens, keep some XP for a tower there."`
- **Repeat:** Lose a round by tank burst when `SRoundScreens::Lost` is shown (e.g. launching a map directly without the full menu flow), or inspect `RoundScreens.cpp:335, 2142–2164`.

### 1.2 Lifeguard post "Life jackets" promises half damage, table gives 35% less (`tower_upgrades.csv:107`)
- **Where:** `data/tower_upgrades.csv:107` (`LifeguardPost_Rescue_4`, `DisplayName = Life jackets`)
- **Text:** `"Nearby towers take half the damage"` (`0.50` multiplier)
- **Reality:** `data/tower_stats.csv` (`LifeguardPost_Rescue_4_AllyDamageTaken`) has **`0.65`** (35% less damage, not 50%), and `Game/Source/WipeoutBuggy/WhistlerAct.cpp:114–115` returns `Share` directly as the incoming damage multiplier.
- **Repeat:** `rg "LifeguardPost_Rescue_4" data/tower_upgrades.csv data/tower_stats.csv` and read `WhistlerAct.cpp:112–116`.
- **Owner decision needed:** Change text to `"Nearby towers take 35% less damage"` (or `"less damage"`), or change `AllyDamageTaken` to `0.5` in a balance pass.

### 1.3 Moon wave themes are copy-pasted from Dam, and Redwater/Dam/Moon "First ..." wave themes disagree with `waves.csv` (`wave_scaling.csv`)
- **Where:** `data/wave_scaling.csv:127–156` (`Mode=Moon`, `M01`–`M30`), plus `L34, L45, L75, L77, L135, L137`
- **Mismatches:**
  - **All 30 rows of `Mode=Moon`** (`M01`–`M30`) are verbatim copies of `Mode=Dam` (`D01`–`D30`):
    - `L127` (`M01`): `"The lake is still full. One road along the shore"` (on the Moon!)
    - `L131` (`M05`): `"Kites over the lake"`
    - `L133` (`M07`): `"The water drops. A second road opens"`
  - **Enemy-introduction wave numbers disagree with `data/waves.csv`:**
    - `L45` (`R09`, Redwater W9), `L75` (`D09`, Dam W9), `L135` (`M09`, Moon W9) say `"First kite surfers"`, but `KiteSurfer` first spawns on **wave 5** in `data/waves.csv` for all three maps.
    - `L77` (`D11`, Dam W11) and `L137` (`M11`, Moon W11) say `"First car hunters"`, but `CarHunter` first spawns on **wave 7** in `data/waves.csv`.
    - `L34` (`P03`, Playtest W3) says `"A second road opens"`, though all Playtest rows in `data/waves.csv` spawn on road `0`.
- **Note:** C++ does not currently render `wave_scaling.csv::Theme` on screen, so players do not see these today, but any UI or wave banner reading `Theme` would display Dam lake descriptions on the Moon.
- **Repeat:** Compare `data/wave_scaling.csv` rows `D01`–`D30` against `M01`–`M30`, and check first wave of `KiteSurfer`/`CarHunter` per `Mode` in `data/waves.csv`.

### 1.4 Inflatable Flamingo L1 and L2 upgrade lines describe an old pecking attack (`weapon_levels.csv:132–133`)
- **Where:** `data/weapon_levels.csv:132–133` (`InflatableFlamingo_1`, `InflatableFlamingo_2`)
- **Text:**
  - L1: `"Pecks one surfer at a time"`
  - L2: `"Pecks faster"`
- **Reality:** `data/weapons.csv:28` accurately says `"Circles the car on a long rope and knocks everyone over"`. In `ArsenalWeapons.cpp` (`MoveBirds`), the flamingo swings in a circle around the car hitting every surfer along its swept path (not pecking one surfer), and L2 keeps the exact same base orbit speed (`160 deg/s`) and hit rest (`1.2 s`) as L1 — L2 increases `Damage` (`32 → 192`) and `Reach` (`7 → 8.6 m`). (L1–L5 `NewAtThisLevel` strings are shown on weapon cards in `LootScreen.cpp`.)
- **Repeat:** Compare `data/weapons.csv:28`, `data/weapon_levels.csv:132–136`, and `ArsenalWeapons.cpp` (`MoveBirds`).

### 1.5 Hardcoded `"buggy"` in loss banner regardless of driven car (`RoundScreens.cpp:2159`)
- **Where:** `Game/Source/WipeoutBuggy/RoundScreens.cpp:2159` (`SRoundScreens::Lost`)
- **Text:** `"Your buggy got wrecked on wave %d of %d."`
- **Reality:** There are 15 playable cars (plus Shopping cart). `MenuResults.cpp:379` already uses `"Your car got wrecked on wave %d of %d."`

### 1.6 Hardcoded `"the buggy stays yours"` when buying any new car (`MenuPrep.cpp:629`)
- **Where:** `Game/Source/WipeoutBuggy/MenuPrep.cpp:629`
- **Text:** `"It costs %s of your %s garage points. It has its own upgrades, and the buggy stays yours."`
- **Reality:** Shown on the purchase confirmation dialog for every car (including your 3rd through 15th car), not only when upgrading from the starter buggy. Saying `"your other cars stay yours"` (or `"your current car stays yours"`) fits every purchase.

### Verified number checks (all matched their tables/code — no bug found)
- **`data/garage_upgrades.csv` (all 600 rows vs `cars.csv` + `garage_stats.csv`):** All 222 `Top speed` / `Boost speed` / `Car health` / `Ramming hurts` / `Boost lasts` claims and all `CornerGrip` / `Steering` / `BrakePower` / `SoftGroundSlowdown` / `SoftGroundGrip` / `RamSelfDamage` / `RamSlowdown` / `DriftBoost` / `TrickBoost` / `JumpBoost` / `AirSteering` / `RepairSeconds` claims match `GameData.cpp:383–398`.
- **`data/drivers.csv` (all 15 rows):** All percentages/values match `drivers.csv::Value`, `Loadout.h:51` (`CritDamage = 2.5f`), and `CarEffects.cpp:20` (`SockSeconds = 3.f`).
- **`data/effects.csv`:** `AirTime` `1.5 s` (`Arsenal.cpp:696`), `ChainReaction` `4 m` (`Arsenal.cpp:819`), `LastStand` `60%` (`Arsenal.cpp:696`), `WetSocks` `3 s` (`CarEffects.cpp:20`), `ShowOff` `5 s` (`CarEffects.cpp:22`) all match.
- **`data/tower_upgrades.csv`:** `MaxVolume_BigTalk_6` (`PepDamage 0.6 + KeynoteDamage 0.45 = +105%`, "more than twice as hard", `KeynoteEvery = 20`), `RampTower_Kickboxer_5` (`Heavy = 1 + KickHeavy = 2x` in `KickerAct.cpp:412`), `UrchinNursery_Playtime_6` (`20 s`), `ShirtCannon_TeamSpirit_6` (`30 s`, `12` shirts), `Signpost_ScenicRoute_6` (`25 s`), `Bank_LoanShark_6` (`15 s`, `0.1` share) all match.
- **`data/unlocks.csv` & `data/tank_hats.csv`:** All numeric targets in `What` match their `Amount` column and `Challenges.cpp` (`Beat = SinceLanding < 4.f`, `10 min = 600 s`, `2 min = 120 s`, `5 km = 5000 m`).
- **`MenuPrep.cpp:59–67, 98–104`:** All 15 hardcoded car starting weapons and all 15 tower titles match `data/cars.csv`, `data/weapons.csv`, and `data/towers.csv`.
- **`MenuBook.cpp:658`, `RoundScreens.cpp:1751, 1906`, `MenuResults.cpp:239`:** Off-path cap `2` matches `rules.OffPathTiers = 2`; endless star `5` waves matches `Profile.h:97` (`EndlessForStar = 5`).

---

## P2 — Development leftovers

### 2.1 Player-facing locked-map message tells players to use the F1 debug menu (`MenuPrep.cpp:363`)
- **Where:** `Game/Source/WipeoutBuggy/MenuPrep.cpp:363`
- **Text:** `"No race leads here yet. \"Unlock everything\" in the F1 menu opens it."`
- **Problem:** Shown in the main map-selection screen if a locked map has no race leading to it (`OpenedBy.IsNone()`). References an internal test/debug menu (`F1` → `"Unlock everything"`).

### 2.2 F1/F2 debug key hints on pause screen (`RoundScreens.cpp:2082`)
- **Where:** `Game/Source/WipeoutBuggy/RoundScreens.cpp:2082` (`SRoundScreens::Pause`)
- **Text:** `"F1 on the keyboard: try things out"` / `"F1: try things out     F2: next setup     H: show the controls"`
- **Note:** Intentional during development, but should be gated out for shipping builds (`MenuResults.cpp` pause screen already omits it).

### 2.3 Stray unit tag `(m)` in Magnet effect description (`data/effects.csv:12`)
- **Where:** `data/effects.csv:12` (`Magnet`)
- **Text:** `"Pulls in XP from farther away (m)"`
- **Problem:** Leftover table-column unit hint `(m)` shown directly on loot cards and the upgrade book. None of the other 19 effects include unit parentheses in `What` (`LootScreen.cpp:54` already formats the numeric line as `+%d m`).

### 2.4 Upgrade description repeats its own title verbatim (`data/tower_upgrades.csv:46`)
- **Where:** `data/tower_upgrades.csv:46` (`LightningTower_Overcharge_3`)
- **Text:** `DisplayName = "One huge bolt"`, `What = "One huge bolt"`
- **Problem:** Every other upgrade in `tower_upgrades.csv` (179 of 180 rows) explains what the upgrade changes; this row only repeats its title (actual effect in `tower_stats.csv`: `Damage = 10`, `Jumps = 1` — stops jumping to hit one target much harder).

### 2.5 Developer CSV documentation in `data/wheel_fields.csv` `What` column (`wheel_fields.csv:2–13`)
- **Where:** `data/wheel_fields.csv:2–13`
- **Text examples:**
  - `L3` (`SquareWheels`): `"The car bumps along. Value is the speed upward in m/s and Every the metres between two bumps"`
  - `L6` (`LuckyWheel`): `"Better choices and more rare loot. The same number as in effects.csv"`
  - `L8` (`ThickSkin`): `"The car takes less damage. The same number as in effects.csv"`
  - `L9` (`TenTons`): `"Slow to get going and falls like a stone. Value is the share of gas that is left and Every the extra fall in m/s each second"`
- **Impact:** `FindsWheel.cpp` currently displays only `DisplayName`, not `What`, so players do not see these today — but if the Wheel of Misfortune is ever added to the book or tooltips, raw CSV column docs (`effects.csv`, `Value`, `Every`) would leak to the player.

### 2.6 `"coming soon"` fallback strings across menus
- **Where:** `MenuPrep.cpp:365` (`"The road there is open. The map is coming soon."`), `MenuPrep.cpp:376` (`"Race: coming soon"`), `MenuPrep.cpp:522` (`"Coming soon"`), `MenuPrep.cpp:598` (`"Soon"`), `MenuRaces.cpp:108` (`"This race is coming soon."`), `MenuResults.cpp:301–302` (`", coming soon"`).
- **Impact:** Guarded by `UProfile::InGame(...)` and `FMenuHooks::Races(...)`, so they appear only for unfinished maps/races/cars/towers. Listed as pre-release checklist items.

### 2.7 Empty `What` cells for 10 tower unlocks (`data/unlocks.csv:10–13, 23–28`)
- **Where:** `data/unlocks.csv:10–13, 23–28` (`Tower_RampTower`, `Tower_Whirlpool`, `Tower_LifeguardPost`, `Tower_Lighthouse`, `Tower_MaxVolume`, `Tower_UrchinNursery`, `Tower_HermitCrab`, `Tower_ShirtCannon`, `Tower_Signpost`, `Tower_Bank`)
- **Impact:** `What` is blank while `Tower_Decoy` (`L9`) has `"Your first win on any map"`. Today `MenuResults.cpp:292–302` (`OpensText`) ignores `What` and builds the string from `Amount`, so nothing renders blank in-game, but the CSV is inconsistent.

---

## P3 — One thing called by two (or three) names, and stale names

### 3.1 Boss names in `data/tank_hats.csv` never appear anywhere else in the game
- **`SharkRider` (`data/enemies.csv:26`):** Displayed as **`Shark rider`** on boss banners (`RoundScreens.cpp:1058`), boss tips, and F1 (`BossPages.cpp:108`). Yet `data/tank_hats.csv:7` (`SharkFin`) says **`"Beat Joanie in Redwater without being wrecked once"`**. The name **`Joanie`** appears **0 times** anywhere else in `data/` or `Game/Source/`.
- **`SurferKing` (`data/enemies.csv:27`):** Displayed as **`Surfer king`** on boss banners, `MenuPrep.cpp:23`, and F1 (`BossPages.cpp:123`). Yet `data/tank_hats.csv:10` (`Crown`) calls him **`King Kelvin`** (`DisplayName = "King Kelvin's crown"`, `What = "Beat King Kelvin at the dam"`). **`King Kelvin`** appears **0 times** anywhere in C++ UI.
- **Owner decision needed:** Either keep `Shark rider` / `Surfer king` in `tank_hats.csv` (or clarify `"Joanie, the shark rider"` / `"King Kelvin, the surfer king"`), or put `Joanie` / `King Kelvin` into `enemies.csv::DisplayName`.

### 3.2 Every map has two or three different names across `maps.csv`, `MenuPrep.cpp`, `unlocks.csv`, `race_tracks.csv`, and `tank_hats.csv`

| Map ID | `data/maps.csv` (`DisplayName`) | `MenuPrep.cpp:21–28` (Map card title) | `unlocks.csv` / `race_tracks.csv` / `tank_hats.csv` / `RaceScreens.cpp` |
|---|---|---|---|
| `Coast` | `Hilly coast` | **`Sunbreak Cay`** | `the coast` (`unlocks.csv:2`, `tank_hats.csv:2–3`) |
| `Redwater` | `Redwater canyon` | **`Redwater`** | `Redwater` (`unlocks.csv:2–3`, `race_tracks.csv:2`, `tank_hats.csv:5–7`) |
| `Dam` | `Giant dam` | **`The giant dam`** (`MenuPrep.cpp:23, 204`) | `the giant dam` / `the dam` (`unlocks.csv:3–4`, `tank_hats.csv:10`, `RaceScreens.cpp:542`) |
| `Ship` | `Unsinkable 7` | `Unsinkable 7` | `the cruise ship` / `the ship` (`unlocks.csv:4–5, 34`, `race_tracks.csv:5`) |
| `Corn` | `Crop Circle County` | `Crop Circle County` | `the corn field` (`unlocks.csv:5–6, 33`, `race_tracks.csv:5`) |
| `Airport` | `Lost Luggage International` | `Lost Luggage International` | `the airport` (`unlocks.csv:6–7, 35`, `race_tracks.csv:6`) |
| `Ski` | `Off-Piste` | `Off-Piste` | `the ski valley` (`unlocks.csv:7–8, 36`, `race_tracks.csv:8`) |
| `Moon` | `Moon Beach` | `Moon Beach` | `the moon` (`unlocks.csv:8, 37`, `race_tracks.csv:8`) |

- The sharpest clash is **`Coast`**: the map card calls it **`Sunbreak Cay`**, `data/maps.csv:2` calls it **`Hilly coast`** (used wherever `maps.csv::DisplayName` is read), and hats/unlocks call it **`the coast`**.

### 3.3 `CarHunter` is called `"Car hunter"` in `enemies.csv` and `"Goose knights"` in upgrades & unlocks
- `data/enemies.csv:7`: `DisplayName = "Car hunter"` (and `wave_scaling.csv`: `"First car hunters"`, `"The hunters know your car now"`).
- `data/tower_upgrades.csv:53` (`Decoy_Superstar_4`): `"Goose knights fall for it too and leave you alone"`.
- `data/unlocks.csv:17` (`Driver_SirFloats`): `"Knock 50 knights off their geese with your car. Its weapons count too"` (`RoundGame.cpp:870` counts `S.Info->Name == "CarHunter"`).
- `data/wave_scaling.csv:177, 207, 237`: `"Goose stampede"`.

### 3.4 Five towers have generic names in player UI and character names in the F1 menu
- `towers.csv` & `MenuPrep.cpp:98–104` use **`Decoy`**, **`Whirlpool`**, **`Ramp tower`**, **`Lighthouse`**, **`Lifeguard post`**.
- The F1 menu uses their character names from `docs/decisions.md:140`: **`Big Phony`** (`PhonyPage.cpp:17`, `PhonyAct.cpp:1507`), **`Gurgle`** (`GurglePage.cpp:10`), **`Kicker`** (`TowersPage.cpp:26`), **`Glare`** (`GlarePage.cpp:9`), **`Whistler`** (`WhistlerPage.cpp:26`).
- Meanwhile the six newer towers (`Max Volume`, `Auntie Ouch`, `Sublet`, `Tank Topps`, `Norbert`, `Clamantha`) use their character names in both `towers.csv` and the F1 menu.

### 3.5 `Pinball_1` truncates `"Boomerang surfboard"` to `"boomerang"` (`weapon_levels.csv:152`)
- **Where:** `data/weapon_levels.csv:152` (`Pinball_1`)
- **Text:** `"Replaces beach ball and boomerang"`
- **Neighbours:** All 15 other super weapons (`weapon_levels.csv:153–167`) spell out the full `DisplayName` of both component weapons (e.g. `"Replaces inflatable flamingo and saw wheels"`, `"Replaces popcorn cannon and flip-flop launcher"`). Should be `"Replaces beach ball and boomerang surfboard"`.

### 3.6 Race rival group called `"The Tank Chasers"` vs `"the surfer gang"`
- `data/race_tracks.csv:2–8` and `RaceScreens.cpp:499` consistently call the rivals **`The Tank Chasers`**.
- `MenuResults.cpp:236` calls them **`the surfer gang`** (`"Beat the surfer gang there to open the next map."`).

### 3.7 `Swan pedal boat` vs `Swan boat` in F1 menu
- `data/cars.csv:9` and `MenuPrep.cpp:63`: **`Swan pedal boat`**.
- `NewCarPages.cpp:62` (F1 page title): **`Swan boat`**.

### 3.8 Shortened weapon prefixes in F1 `Mini evolutions` page
- Several F1 mini-evolution labels shorten the weapon name (`Link, Static Cling` in `WeaponLightningLink.cpp:429`, `Saws, Loose Screws` in `WeaponSawWheels.cpp:368`, `Flamingo, Gulp` in `WeaponGulp.cpp:356`, `Sharks, Synchronised` in `WeaponSynchronisedSharks.cpp:203`, `Seagulls, Finders Keepers` in `WeaponSeagullSwarm.cpp:411`, `Rubber ducks, Nest Egg` in `WeaponNestEgg.cpp:162`, `Sunscreen, Strike!` in `WeaponSunscreen.cpp:218`) while siblings use the full name (`Giant octopus, Juggling Act`, `Popcorn cannon, Movie Night`, `Loud speakers, Wall of Sound`, `Tornado drift, Walkies`).

---

## P4 — Typos, missing punctuation, and local inconsistencies

*(Automated scan across all 6,851 multi-word strings in `data/` and `Game/Source/WipeoutBuggy/` found zero outright misspelled English words — the prose is notably clean. The clear punctuation/grammar issues found are below.)*

1. **Missing commas in list (`data/effects.csv:2`, `MoreAtOnce`):**
   - Current: `"Extra sharks ducks balls and so on for every weapon"`
   - Clear fix: `"Extra sharks, ducks, balls and so on for every weapon"` (CSV-quoted)
2. **Missing commas in list (`data/effects.csv:5`, `LongerLasting`):**
   - Current: `"Sharks ducks trails and tornadoes stay longer"`
   - Clear fix: `"Sharks, ducks, trails and tornadoes stay longer"` (CSV-quoted)
3. **Mixed US `color` and UK `colours` on the same Settings screen (`GameSettings.cpp:47, 50, 69`):**
   - `L47`: `"Danger still changes color."` / `L50`: `"Danger color"`
   - `L69`: `"Fast gives the highest frame rate while keeping edges crisp and colours clean."`
4. **Comma instead of colon in F1 page title (`Game/Source/WipeoutBuggy/BoardingLook.cpp:62`):**
   - Current: `"Final Boarding Call, the look"`
   - Siblings (`order = 39`): `"Down the Drain: the look"` (`DrainSky.cpp:50`), `"Abandon Ship: what you see"` (`AbandonShipLook.cpp:66`), `"Black Run: what you see"` (`BlackRunLook.cpp:41`).

---

## P5 — Texts too long for their place compared with neighbours

Character lengths measured across every player-facing `data/*.csv` column (`n`, median, 90th percentile = known-to-fit neighbour baseline, and maximum) and across C++ UI / F1 slots. Entries flagged **`<<<`** exceed p90 by `>= 8` characters and `>= 1.18×` (or reach `>= 85` characters).

### 5.1 `data/*.csv` length comparison table

| Table::Column | Rows | Med | p90 (fits) | Max | Ratio vs p90 | Longest entry (file:line) |
|---|---:|---:|---:|---:|---:|---|
| `map_roads.csv::DisplayName` | 32 | 9 | 11 | **24** | **2.18×** | `L29` (`Ski_4`): `"The run nobody has named"` (`<<<` 2nd longest is 15 ch) |
| `tower_upgrades.csv::What` | 180 | 39 | 60 | **99** | **1.65×** | `L61` (`Decoy_Stuntman_6`): `"Rockets into the sky and lands on the biggest crowd on the map. Ramming it makes that happen sooner"` (`<<<` also `MaxVolume_BigTalk_6` 86 ch) |
| `tower_upgrades.csv::DisplayName` | 180 | 11 | 14 | **23** | **1.64×** | `L109` (`LifeguardPost_Rescue_6`): `"Nobody Gets Left Behind"` & `L157` (`ShirtCannon_StarSigning_6`): `"Transfer of the Century"` (`<<<`) |
| `enemies.csv::DisplayName` | 31 | 12 | 15 | **24** | **1.60×** | `L3` (`SurferNoodles`): `"Surfer with pool noodles"` & `L4` (`SurferKitchen`): `"Surfer in kitchen armor"` (`<<<`) |
| `wave_scaling.csv::Theme` | 245 | 19 | 33 | **52** | **1.58×** | `L103` (`S07`): `"A second gangway. Nobody checks tickets there either"` (`<<<`) |
| `map_loot_spots.csv::DisplayName` | 96 | 10 | 16 | **25** | **1.56×** | `L93` (`Moon_Loot_08`): `"Right corner of the mouth"` (`<<<` also `Moon_Loot_07` 24 ch) |
| `weapon_levels.csv::NewAtThisLevel` | 166 | 17 | 37 | **55** | **1.49×** | `L9` (`SharkPack_3`): `"A third shark. They jump and bite everyone they land on"` (`<<<`) |
| `maps.csv::DisplayName` | 8 | 12 | 18 | **26** | **1.44×** | `L7` (`Airport`): `"Lost Luggage International"` (`<<<` next longest is `Crop Circle County` 18 ch; `MenuPrep.cpp:26` uses the same 26-ch title) |
| `reactions.csv::DisplayName` | 15 | 10 | 14 | **20** | **1.43×** | `L15` (`MagneticPersonality`): `"Magnetic Personality"` (`<<<`) |
| `merged_towers.csv::DisplayName` | 14 | 12 | 15 | **21** | **1.40×** | `L15` (`GoodCoachBadCoach`): `"Good Coach, Bad Coach"` (`<<<`) |
| `drivers.csv::What` | 15 | 35 | 53 | **73** | **1.38×** | `L7` (`ProfessorPuddle`): `"Trails and tornadoes last 12% longer and pets hit harder or reach farther"` (`<<<` next longest is `ScaredyCrow` 63 ch) |
| `weapon_evolutions.csv::DisplayName` | 30 | 11 | 14 | **19** | **1.36×** | `L3` (`SharkPack`): `"Synchronised Sharks"` (`<<<`) |
| `tank_hats.csv::DisplayName` | 9 | 10 | 14 | **19** | **1.36×** | `L10` (`Crown`): `"King Kelvin's crown"` (`<<<`) |
| `race_tracks.csv::DisplayName` | 7 | 10 | 14 | **19** | **1.36×** | `L7` (`FinalBoardingCall`): `"Final Boarding Call"` (`<<<`) |
| `map_tricks.csv::Line` | 78 | 26 | 37 | **50** | **1.35×** | `L62` (`Moon_WhyAtBoss`): `"WHY again when the last boss is down to 66 and 33%"` (`<<<`) |
| `car_extras.csv::GroundWhat` | 15 | 46 | 52 | **69** | **1.33×** | `L16` (`FlyingSaucer`): `"Jumps and flips that land on dirt and moon dust fill a lot more boost"` (`<<<`) |
| `car_extras.csv::TrickWhat` | 15 | 64 | 73 | **96** | **1.32×** | `L15` (`LostLuggage`): `"Bursts open. Whoever gets the laundry on their head can only stand there until they trip over it"` (`<<<`) |
| `reactions.csv::What` | 15 | 46 | 51 | **67** | **1.31×** | `L2` (`Popsicle`): `"He freezes into a giant ice pop and bursts over the ones beside him"` (`<<<`) |
| `garage_upgrades.csv::What` | 600 | 36 | 55 | **71** | **1.29×** | `L25, L65, L105, ...` (`*_Tires_4`): `"Corners with 39% more grip and steers 33% quicker and brakes 43% harder"` (`<<<`) |
| `towers.csv::What` | 15 | 52 | 70 | **87** | **1.24×** | `L12` (`UrchinNursery`): `"Lays sleeping urchins in the sand before anyone arrives. Whoever steps on one hops away"` (`<<<`) |
| `effects.csv::What` | 20 | 50 | 60 | **73** | **1.22×** | `L19` (`ShowOff`): `"Flips and long drifts reload weapons and make them stronger for 5 seconds"` (`<<<`) |
| `merged_towers.csv::What` | 14 | 79 | 87 | **94** | 1.08× | `L14` (`GoWithTheFlow`): `"Surfers drift down a giant whirlpool with their eyes closed. Drift around it to turn it faster"` (long overall, uniform with neighbours) |
| `race_tracks.csv::LostText` | 7 | 61 | 86 | **92** | 1.07× | `L6` (`ShortCut`): `"The Tank Chasers got to the airport first. They thank you for the road. Beat them next time."` |
| `unlocks.csv::What` | 26 | 48 | 91 | **94** | 1.03× | `L6` (`Race_Airport`): `"The race from the corn field. Win the corn field to enter and win the race to open the airport"` |

### 5.2 C++ UI & F1 menu length outliers

- **F1 menu line labels (745 lines scanned: median `30 ch`, p90 `51 ch`, p95 `60 ch`):**
  - `TunePages.cpp:120` (**113 ch**, `2.22×` p90): `"Big map pieces without a wall, like a plane's tail or a line of pennants, turn see-through in the way like houses"`
  - `BalancePage.cpp:63` (**101 ch**, `1.98×` p90): `"A full tank lasts at least this long, however many surfers are at it (0: no limit, bosses never wait)"`
  - `LoadPage.cpp:36` (**98 ch**, `1.92×` p90): `"The car, its weapons and the view get their sharp pictures behind the loading screen, not after it"`
  - `RaceSpeed.cpp:288` (**94 ch**, `1.84×` p90): `"Long pictures on this level, each in the log with its reason (Enter turns the watch on or off)"`
  - `EnemiesPage.cpp:52` (**89 ch**, `1.75×` p90): `"Kitchen armor comes off when washed or carried away (Heavy duty, Repo men, Mum tidies up)"`
  - `WeaponAct.cpp:74` (**84 ch**, `1.65×` p90): `"Flamingo uses Faster firing; Fire trail and Sunscreen use Interval and Faster firing"`
- **Main UI longest strings against sibling slots:**
  - `TuneView.cpp:207` (**106 ch**): F1 footer help line (`"Keys: arrows, Enter, Tab: next page, Delete: reset a line, Backspace: reset all, F2: next setup, F1: close"`).
  - `MenuSettings.cpp:271` (**102 ch**): Keybind help line (`"Hints in the game change with it. Menus always work with arrows, Enter and Esc, or the D-pad, A and B."`).
  - `MenuResults.cpp:239` (**94 ch** vs sibling cards `49–71 ch`): Endless tide win card (`"Keep going with this car and these towers. Your win is safe, and five more waves bring a star."`).
  - `MenuPrep.cpp:629` (**89 ch**): Car purchase confirmation (`"It costs %s of your %s garage points. It has its own upgrades, and the buggy stays yours."`).
  - `EndlessScreen.cpp:594` (**84 ch**): Tower move prompt (`"Pick an empty square on the map. Its upgrades, its XP bar and its health go with it."`).

---

## Questions of taste, tone, and style (listed only — not changed)

1. **UK vs US English mix across the game:**
   - UK spellings in use: `neighbours` (`reactions.csv:14`, `Problems.cpp:307`), `colours` (`GameSettings.cpp:69`, `DeckPage.cpp:68`, `DriversViewPage.cpp:101,103`), `metres`/`metre` (`race_places.csv:11,78`, `wheel_fields.csv:3,4`, `HomeCarPages.cpp:24`), `Synchronised` (`weapon_evolutions.csv:3`).
   - US spellings in use: `neighbors`/`neighbor` (`tower_upgrades.csv:137`, `TowersPage.cpp:54–55`), `color` (`GameSettings.cpp:47,50`, `EnginePicturePage.cpp:78,93`, `StripsPage.cpp:105`), `armor` (`effects.csv:14`, `enemies.csv:4`, `tower_upgrades.csv:66`, `MenuPrep.cpp:53`), `tire`/`tires` (`car_extras.csv:10`, `enemies.csv:22`, `TunePages.cpp:232`), `Favorite` (`NewCarPages.cpp:30`), `meter` (`TunePages.cpp:204`, "Jump meter" = gauge, which is US/UK normal for a gauge).
2. **Title Case vs sentence case in display names:**
   - `maps.csv`: rows 2–4 use sentence case (`Hilly coast`, `Redwater canyon`, `Giant dam`), rows 5–9 use Title Case (`Unsinkable 7`, `Crop Circle County`, `Lost Luggage International`, `Off-Piste`, `Moon Beach`).
   - `cars.csv`: rows 2–11 use sentence case (`Monster truck`, `Tow truck`, `Ice cream truck`, `Bumper car`, `Swan pedal boat`, `Stretch limo`), rows 12–16 use Title Case (`Snow Cat`, `Popcorn Harvester`, `Runaway Piano`, `Lost Luggage`, `Flying Saucer`). F1 pages also capitalize `Tow Truck` / `Ice Cream Truck` (`TruckPages.cpp:13, 44`).
   - `items.csv`: `Grandpa's Nap` (Title Case) vs `Angry goat` (sentence case).
   - `drivers.csv`: `Kevin the intern` (lowercase `intern`) vs all other titles (`Captain Crumbs`, `Professor Puddle`, `Sir Floats`, `Captain Jetlag`, `Auntie Gravity`).
   - `race_places.csv:71, 74`: `First DROP`, `Second DROP` (all-caps `DROP` vs sentence case on all other 76 place names).
3. **Trailing periods:** `race_tracks.csv` (`WonText`/`LostText`) and `MenuPrep.cpp` (`Maps`, `Drivers`, `HowHardText`) end sentences with `.`; `towers.csv`, `weapons.csv`, `effects.csv`, `drivers.csv`, `tower_upgrades.csv`, `merged_towers.csv`, `unlocks.csv`, `tank_hats.csv`, and `MenuPrep.cpp` (`Cars`, `TowerFaces`) omit the trailing `.`.
4. **Tower pronoun (`MenuPrep.cpp:100` vs `towers.csv:8`):** `MenuPrep.cpp:100` says `"Her ramp makes you fly"` for `Ramp tower`, while `towers.csv:8` uses neutral `"it"` (`"Shoots at surfers and your car can launch off it"`).

---

## How this audit was run (repeat steps)

- Inspected every text-bearing CSV in `data/` (43 files) and all player-facing C++ `TEXT("...")` strings across 348 `.cpp` and `.h` files in `Game/Source/WipeoutBuggy/` on `next` (`9de28c64`).
- Cross-checked numeric claims programmatically against `data/cars.csv`, `data/garage_stats.csv`, `data/tower_stats.csv`, `data/weapon_levels.csv`, `data/waves.csv`, `data/rules.csv`, `data/drivers.csv`, `data/effects.csv`, `data/unlocks.csv`, `data/tank_hats.csv`, and C++ implementations (`Arsenal.cpp`, `CarEffects.cpp`, `GameData.cpp`, `KickerAct.cpp`, `Loadout.h`, `Profile.h`, `WhistlerAct.cpp`, `Finds.cpp`, `FindsWheel.cpp`).
- Computed per-column character length distributions (median, p90, max) across all 36 player-facing CSV columns and all 745 F1 menu labels.
- **Not checked in Unreal:** Live rendered pixel clipping in Unreal Slate widgets (no layout, font, or widget changes were part of this audit; character counts against known-to-fit neighbours were used instead).
