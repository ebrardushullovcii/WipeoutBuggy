# What was planned and isn't there for a player

**Found by an agent on 26 December 2026.** It followed every planned thing from the documents through tables, code and the packed seventh version. Nothing was played or compiled for it. [decisions.md](../decisions.md) says what the owner decided. A gap in this list isn't a decision to fill it.

**No. The clearest unfinished owner decision is loot.** In normal play the player must take an offer. There is no once-per-wave reroll, no way to exclude an offer for the round, and no promised set of three card hints. Separately, several visible choices have no effect, and some existing sounds cannot play.

Reviewed on 26 December against github/next at cbcd4ac3. The installed package identified itself as Development 2026-12-26_031624_3acb5d4f (v7). I read the package's own IoStore directory, loose data and available logs. The branch already contains later recovery, upgrade-screen and wave-art changes. This is a static review of what would carry forward, not certification of the eventual Shipping zip. I also reviewed the later changes through 42c1f1a6. The two optional steering changes deliberately remain off pending a driving trial. Line numbers are pinned to the initial snapshot. Source locations below are relative to Game/Source/WipeoutBuggy, table locations to data unless marked otherwise. I excluded the repair work identified in the brief. No game files changed.

## 1. Missing for a player, in order of likely visibility

### 1. Chests give no second choice and omit the decision aids — code

**Built later on 26 December:** one new roll per wave, one thing thrown out per round, the signs on every card, and the merge text with the real time. What follows is how it was before.

- **Decided** in docs/decisions.md:149–150. The three specific hints and excluding one thing for the rest of the round are in docs/game-plan.md:120–123. The instant pause and normal choice do work.
- LootField.cpp:254–316 generates the cards once and applies the choice. Loadout.cpp:206–268 rebuilds its pool from level, slot and merge eligibility. Removing a row at 252 just prevents duplicates in that deal. LootScreen.cpp:312–357,542–575 registers and accepts a card or a merge answer. Escape cannot leave. There is no reroll action, wave allowance or player exclusion set. A player with bad offers has to spend the chest on one of them. Extend the deal, input, UI and saved round state.
- LootScreen.cpp:189–291 shows type, rarity, name, description, one change, evolution and recipe information. It lacks the automatic versus player-triggered, strong now versus grows, and hits-flyers hints. Weapon trigger and flyer data exist in weapons.csv and Loadout.cpp:15. The kite symbols implemented for towers do not appear on these cards. Eight effects have a second stat, while the numeric chip at LootScreen.cpp:41–55 reports only the first. The description can still mention both.
- A smaller text error is at LootScreen.cpp:480. “The next chest asks again” conflicts with the actual two-minute rest in rules.csv:35 and LootField.cpp:257–258. The rest itself works as decided.

### 2. The race picker offers advantages a race never applies — code and text

- The race card leads to the same driver and car screen (docs/decisions.md:248, MenuRaces.cpp:151–171, MenuPrep.cpp:525,582,600–609,652–661). It shows the trick button, starting weapon, terrain and tower benefits, and each driver's usual bonus. Races have their own item and no corresponding round weapon, trick or tower system. This is misleading before a purchase. The plans do not require adding tower defense to a race.
- Of 15 drivers, the race's stat path gives Nana her longer boost and Bella her faster refill. RaceDirector.cpp:244–264 only multiplies a matching numeric car stat or explicitly handles BoostRefill. Crumbs changes PickupRadius in a temporary Stats map, but GameData.cpp:392–419 does not transfer that to driving and RaceDirector.cpp:1095–1104 picks up boxes within a fixed 210 cm horizontally. Tina's damage reduction is never used by Hit at 819–827. Kevin never rolls a race bonus. The other round-only bonuses have no general race application. Contrast drivers.csv:2–16 and RoundGame.cpp:267,365. The shortfall is most direct for the car damage and random-bonus claims. Scope the race text to the actual race benefits and connect the applicable car bonuses. No decision found to give a once-per-wave shield to a race.
- **Garage ramming upgrades stop at the track.** docs/how-to-run.md:103–109 says the car brings its upgrades. The Buggy alone sells 8 → 11 → 14 → 18 ram damage (cars.csv:2, garage_stats.csv:49,52,56, garage_upgrades.csv:33,36,40). There are 42 RamDamage rows across the fleet. RaceDirector.cpp:145 starts the player at 10. DressPlayer applies driving tuning and health, leaving that 10 in place. Contact uses By.Type.RamDamage at 803–812 and Hit subtracts the result at 823. Speed, mass and boost still affect collisions. RamDamageTaken is likewise absent. Use the bought values in the race damage path or make the scope clear in the garage. The plan leaves how much upgrades should help in races open (decisions.md:319).

### 3. Favorite terrain is disabled for the five original cars — switch in rounds

docs/proposals.md:94–102, game-plan.md:172 and car_extras.csv:2–6 promise extra boost. The picker repeats this at MenuPrep.cpp:89,608. NewCars.h:62 starts bOlderCars false. NewCars.cpp:69,115 excludes the five original models, so the drift and landing calculation at 160–165,344–348 adds zero. For example the starter buggy gets no extra 40% on grass, and the monster truck gets no extra 60% for sand landings. MenuBook.cpp:638–639 hides the line, but the car picker still shows it. The other ten cars pass this gate. This started as an intentional test-only setting (docs/new-car-code.md:123). Enabling it for everyone takes a default change and affects boost balance. The entire favorite-ground feature runs via RoundGame.cpp:598,1138, so that switch alone does not apply it to a race.

### 4. Ghost Cars promises copies of your shooting — code or corrected promise

docs/game-plan.md:84 and weapons.csv:10 say it repeats the last seconds of driving and shooting. The Dragster even starts with it. WeaponGhostCars.cpp:88–146,231–264 follows past positions and fires its own timed BOO area hit. No past shots are recorded and replayed. The separate source of extra shots in Arsenal.cpp:878–906 belongs to the Ghost Army merge. The evolution design at docs/weapon-evolutions.md:91 describes the scare, and the level-four text has already changed. Resolve the remaining base card and plan mismatch. This is a working damage weapon.

### 5. Six live sound requests go silently missing — import and importer fix

The six source WAVs exist in art/sound/effects. Neither imported Art/Sound nor the v7 directory contains the six packages. Game/Tools/build_round.py:468–476 only selects quoted, lowercase names containing an underscore from source code. It misses two single words and four names supplied by a CSV. SoundBoard.cpp:209–229,353–356 silently skips absent files.

| What goes quiet | Existing calls and packed Data/sounds.csv rows |
|---|---|
| Learning a mini evolution | evolve, Arsenal.cpp:128, row 519 |
| Pinball's jackpot | jackpot, WeaponPinball.cpp:237, row 807 |
| Coast tide rising and falling | tide_rises and tide_falls, map_events.csv:2, MovingWater.cpp:72–73,234–235, rows 1090 and 1098 |
| Redwater flood arriving and draining | flood_rises and flood_slurps, map_events.csv:3, same playback code, rows 1103 and 1112 |

The four water names should come through the importer's table scan and the two single words through its sound-name check. Reimport and cook them. The actual water, evolution and jackpot gameplay are independent.

### 6. Pipe Dream's bathtub, walking firs and toll booth play without their sound sequence — code only

docs/pipe-dream-surprises.md:11–20,50 promises the borrowed round sounds. The race spawns the sequence automatically (PipeDreamShows.cpp:44–47). The seven visual pieces are in Data/finale.json and the container, the three switches are on (PipeDreamShows.h:36–38), and PipeDreamShows.cpp:85–92,118–122 checks and draws them. At 171–173,191–197,253–264,282–286 it calls 16 distinct sounds. All 90 file variants are packed. RaceSound.cpp:22–25 opens the race-only sound bank. SoundBoard.cpp:210–212 filters out every one of these 16. RaceSound.h:18 calls Start directly, which returns when Find fails (SoundBoard.cpp:300,353–356). Include those existing families for Pipe Dream, including their numbered variants. The ordinary race soundtrack and item sounds follow a different path.

### 6b. The ten first drivers never say a word — code and import

Added by the lead agent. `art/sound/README.md`, from line 330 on, has lines for ten drivers with the moment for each: start, boost, jump, ouch, win and lose, 170 files. `sounds.csv` has their 4 seconds between two lines, `SoundBoard.cpp` keeps that pause, and F1 has a line for it. But no code ever asks for one. The importer only takes sounds whose name stands in the code, so most of them aren't in the package either. The four that are (`pinchy_boost`, `pinchy_win`, `professor_puddle_boost`, `tina_torque_boost`) are borrowed for other things. The five drivers from the newer maps have no lines.

### 7. Several late upgrades do less or something different — code unless noted

| Player sees | What the active path does | Evidence |
|---|---|---|
| Sublet's Worldwide Shipping after finishing the other path in endless | At 6/6 with the hotel finished first the visual tiers stay 6/2. The gameplay checks the parcel appearance, so paying for Shipping cannot start it. Read actual tiers for ability checks. | docs/endless.md:30–33, tower_upgrades.csv:145, Endless.cpp:146–161, TowerActor.cpp:728–731,775–779, TowerAct.cpp:45–57, SubletAct.cpp:73–76,181–196 |
| Whistler's Rescue helicopter drops rings anywhere | It can search globally only after a local surfer activates the ring check. On a quiet side it skips the distant crowd. This concerns rings, not the car rescue. | tower_upgrades.csv:108, tower_stats.csv:440, WhistlerAct.cpp:181–198 |
| Big Phony's World Premiere turns a whole road | Requires more than three nearby enemies, then gathers a radius of 26 m around one cluster. It misses the rest of the road. | proposals.md section H, tower_upgrades.csv:55, tower_stats.csv:204, PhonyAct.cpp:331–333,729–752 |
| Gurgle's Plughole removes nearly beaten surfers | Calls ordinary damage for health + 1, then counts the meal even if resistance left the victim alive. Rubber takes 20% water damage before its further reduction. | tower_upgrades.csv:70, GurgleAct.cpp:335–349, NewerEnemies.cpp:107–127, Crowd.cpp:1513, enemies.csv RubberSurfer |
| Conga Line against a lone boss or flyers | The replacement has to recruit someone before doing damage. Bosses cannot join and airborne enemies are removed. With nobody else to recruit it does nothing. The design explicitly keeps boss damage. | docs/weapon-evolutions.md:47,80, WeaponCongaLine.cpp:49–55,186–194,244–251, WeaponTrick.h:61,77–80, ArsenalWeapons.cpp:20–27 |
| Walkabout versus flying enemies | The ordinary drain can do half damage in air. The roaming version skips them for both grabbing and damage. | weapons.csv:21, WeaponBlackHoleDrain.cpp:270–283, WeaponWalkabout.h:178,285–297 |
| Walkies behind the car | Aims about 11 m ahead and off to one side. | docs/weapon-evolutions.md:90, weapon_evolutions.csv:13, WeaponWalkies.cpp:26–28,122–137 |
| A single huge lightning bolt | Overcharge 3 sets jumps to 1. The loop includes the first hit and one jump, so it can hit two even without the other path. Data or counting fix. | tower_upgrades.csv:46, tower_stats.csv:152, StormTowers.cpp:230–256 |
| Live on Air improves Max's tapes | The map-wide broadcast is there. Individual tape damage bonus falls from 75% to 65% at tier six. Data change if unintended. | tower_stats.csv:469,472, MaxAct.cpp:253,384–390,473–483 |
| Drain level 4 pulls harder | The normal slow already reached its 55% ceiling at level 2. The 60/65/70% higher rows cannot give the advertised increase on ordinary surfers. Area and timing still improve. | weapon_levels.csv:97–101, rules.csv:37, Arsenal.cpp:709, Crowd.cpp:1679 |
| More at once adds a shot each level | Hall of Mirrors divides count by two with integer rounding. At base count 2 the four outcomes are 1,1,2,2. The unevolved beams use the full count. | effects.csv:2, weapon_levels.csv:86, Arsenal.cpp:670, WeaponLaserHeadlights.cpp:85–115 |
| Longer lasting extends pets | The plan says so, but several pets receive damage or reach instead. Current driver and effect copy mostly reflects this. An older design difference, not an inactive card. | game-plan.md effects, effects.csv:5, drivers.csv:7, weapons.csv LongerLastingStat, Arsenal.cpp:669–675 |
| Every higher jump makes a bigger Meteor Landing | Air time increases damage and launch height. The hit radius only comes from the weapon and area modifiers. Faster firing also cannot create extra landings. | weapons.csv:9, ArsenalWeapons.cpp:356–375, Arsenal.cpp:941–945 |

### 8. Two race-only control problems — code

- The race's private input list includes “Throw item 1” and “Throw item 2” in addition to the real locked “Use your item” row (RaceSettings.cpp:19–34,437–473). The shared definition at GameSettings.h:78–82 already excludes both. The actual race always checks E, Y or LB (RaceDirector.cpp:475, docs/how-to-run.md:26,37). Rebinding a throw row changes the defense binding, not the race pickup.
- This has a concrete side effect. With defaults, select Throw item 2 (E), press the boost key (Left Shift) and accept Swap. RaceSettings.cpp:275–293 protects only the incoming key. GameSettings.cpp:343–345,355–363 swaps E into boost and saves. E can then boost and spend a race item together. MenuSettings.cpp:168–170 already guards the reverse swap. Share those checks. Also, the regular race pause/results routes only IE_Pressed (RaceController.cpp:118–136), unlike the settings route at RaceSettings.cpp:110. A second rapid click can be lost. A disconnected gamepad pauses without the round's specific notice (RaceController.cpp:37–40).

### 9. Map-specific appearances and event actions — distinguish chosen details from sketches

- **Five returning bosses share their ordinary bodies.** The agent detail in decisions.md:262 and new-bosses.md:52–58 calls for new clothes, e.g. the van towing hay and Kelvin in a bowl. The correct fights are scheduled. Packed Data/crowd.json has only Van0–3, Giant0–3, Captain0–3, Shark0–3 and King0–3 for these bosses. Crowd.cpp:623,1951–1984, Bosses.cpp:86–89 and BossMoves.cpp:561 use damage stages, with no corresponding map-specific outfit selection. The ten newer ordinary enemies likewise select Redwater, Dam or default (SpecialEnemies.cpp:176). This is a visual difference. Code plus matching art would be needed. Kelvin actually orbiting Gouda is implemented at FreshFights.cpp:1178–1186.
- **Airport** — map_tricks.csv Airport_Sit is on, but AirportTrick.cpp:100–105 sets Idle. Riders stop and move back standing up. The runway has no explicit build exclusion in BuildRules.cpp:69–100. Ordinary road, slope and obstruction restrictions still apply. The departure-board mesh exists, but I did not find the proposed live status changes. These are agent details in docs/map-tricks.md:92–93,147–153. Code and a suitable pose. Flight 9 itself has a real plane and collision (AirportTrick.cpp:394–415). The ski-lift small event has riders in SmallSki.cpp, so the old list is stale there too.
- **Corn** — circling Brenda checks the angle and starts Lifted (FreshFights.cpp:481–482). The flap pushes the car and knocks surfers down without flattening the crop (443–464, docs/new-bosses/game-code.md:52). The regular UFO judging and crop-circle sequence in map-tricks.md:149 has no equivalent in CornTrick.cpp. The ship cube, combine and ski head are present as geometry drawn in code (ShipTrick.cpp:178–204, CornTrick.cpp:213 onward, SkiTrick.cpp:249–265). Do not count those entire events as absent.

### 10. Two missing quiet loads — local visual and collision effects

- **The gull nest can be driven through.** SmallCoast.cpp:164,341–357 keeps trying to add a hidden blocking mesh after 0.7 s. Art/Finds/Nest_Col.uasset is absent. Game/Tools/export_finds.py:8 only lists Nest_Col_Step, used by the Golden Duck at Finds.cpp:104. This does not remove the visible Nest, the birds or the reward. At SmallCoast.cpp:176–181 any car within 4.2 m horizontally and −1 to +4.2 m vertically can trigger it once XP is taken. At 191–203,318–339 it shows the nest and pays double (surprises.csv:21–25). A jump isn't enforced. Supply the intended shape or use a verified matching collision shape. Check dimensions before substituting the duck's step.
- **The drain uses a flat dark disc in place of the material opening.** Art/Props/MPC_Holes.uasset is absent. WeaponBlackHoleDrain.cpp:132–154 still draws the animated Drain and explicitly falls back to a dark disc. The four mouth positions and normals never reach a material (308–326). Capture, damage and ejection remain at 214–305. This is a material/import issue, with no evidence of a lost weapon or physics hole. The matching material must actually consume the parameters. The two preload references at RoundPreload.cpp:103,106 cannot supply missing packages.

### 11. A race F3 report is less complete than the instructions say — code or documentation

docs/play-log.md:7–13 promises an exact moment even in a race. F3 does open and can save a screenshot, level, position, car and up to 60 recent driving samples. PlayLog.cpp:132–153,516–521 records position, controls and speed, but puts zero in the health fields outside rounds. Problems.cpp:194–220 writes moment.json only with an ARoundGame and crowd. There is no restorable race state. ProblemZip.cpp:297–304,401–412 may include a previous defense log. The zip itself is independent. The report should distinguish the race from that earlier log.

### Recorded plans with different status

These do not have the same release status as the explicit loot decision. I would keep them separate under the 25 December content freeze.

- **Secret car repair already assigned.** In this snapshot there are only three actual map pickup paths. The fourth is a Salt Rush row without the call promised at docs/finds.md:66. The normal four-wheel unlock cannot occur. For the assigned repair, the steering pull is already shared (BuggyPawn.cpp:322,334, FindsWheel.cpp:231–241), but the rolling squeak and fluttering receipt currently live only in the round's Finds.cpp:897–913 via RoundGame.cpp:609,814. The race bank also excludes shopping_cart_squeak. Merely supplying the missing model and wheel would not carry those touches into races.
- **All 14 tower merges are endless-only.** decisions.md:166 and game-plan.md:224 describe mostly endless and rare normal-round merges. The implementation guide merged-towers.md:93, tower-spots.md:40 and data/README.md:126 explicitly narrow this to endless. MergedTowers.cpp:130–148, MergedTowers.h:48 and MenuBook.cpp:388 agree. The distinction matters even if two adjacent towers reach tier six with 3,500 XP in hand. The testing override would also suppress sticker credit, so simply enabling it is not a production fix. This is a scope discrepancy, not 14 missing models.
- **A locked car cannot be test driven from the garage** despite proposals.md:187. MenuPrep.cpp:558–575,623–631,778–790 offers purchase or a lock, and there is no garage-yard level among the 15 cooked maps. This was a proposal under the agreed progression outline, absent from the later five-state car page in decisions.md:254. It would require a playable route, not an import toggle.
- **The ninth hat belongs to the Coast.** tank_hats.csv:4 is false. Both Hat_MoonCheese and its icon are packed, but TankHats.cpp:153–177,184 has no CheesePoints goal. There is no Big Cheese scoring source. The tide and flood themselves run at waves 21 and 17. The moon judge, scored surf ride and Redwater's skeleton regatta/chest sequence are earlier suggestions (storm-tide.md:3, the-drop.md:3, surprises-code.md:44,52). The active MovingWater code implements the water and floating scenery. The hat requires code and then a switch. No new event is authorized by that row. **Update, 26 December:** both shows and the hat's goal are built, see [water-shows.md](../water-shows.md).
- **The desert boundary sandstorm was put off for later.** BuggyPawn.cpp:666–670 still recovers the car when it leaves the map. No slowing/turning storm path found. It was designated for later. Likewise the Moon's proposed ending ride in next-maps/moon.md:75–87 is separate from the approved immediate win when Gouda falls (decisions.md:41).
- **Sound inventory beyond live calls.** Of 1,252 named rows and 4,026 variants, 3,371 variants are Sound packages and 273 are loose engine WAVs, overlapping by 16. That leaves 147 complete families / 398 variants with source WAVs but no playback assets in either location. The six live calls above are included. The other 141 are source-library coverage, not 141 proven silent events. They include driver barks, chain/leader cues, tower loops, vehicle tricks and the earlier water-event sketches. Some have substitutes. The appendix identifies each so import work can stay limited to intended calls.

## 2. Implemented, without proof somebody saw the result on this PC

No log can establish that nobody ever saw something. I found implementation and matching assets but no convincing end-to-end demonstration in the supplied evidence for a naturally found Gnorman subsequently catching a boss, both paths of every tower at 6/6, all 15 endless reactions, all 16 small events and their payouts, or each final boss's map-specific interaction in a normal save. Spawn logs for Gnorman are placement checks. A mesh waiting to load is not evidence of earning a hat. The v6 and v7 sheets cover selected scenes. The later recovery escalation, path layout and wave-art changes are outside the installed v7 baseline.

Evidence I did find includes nextbuild/tour.log:892–1718 (eight maps, seven races, zero reported problems, first waves and rivals moving), p-firsthour6p.log:904 (18/18 stops), p-motorcycle6.log:859 (15/15) and p-sounds6.log:997 (27/27 trick-test stops). The latter does not certify sound playback. The package check passed and notes one camera jump at the tank. Several logs are earlier builds. None of this proves a complete unaided campaign in the eventual friends' zip.

## 3. Checked and fine within the following limits

- **Data and import coverage.** All 77 repo CSVs, 11,460 rows, matched the loose v7 tables at the initial review snapshot. github/next advanced during review to 326e0db9, adding difficulty columns after that comparison. The directory held 14,538 game assets and 15 levels. All 978 distinct explicit /Game object paths extracted from packaged JSON resolved. Of 37 distinct simple literal object paths found in game source, the two absent ones are explained above. This does not cover every constructed string.
- **The route.** All eight maps have 30 distinct standard waves, four roads and 12 loot sites each. The short first start has separate First rows, a boss and no map star or race (Profile.cpp:458–480). All seven race cards have a level and picture, Salt Rush using the race-start fallback (MenuRaces.cpp:17–21). The seven unlock rows line up with the destination maps. Profile.cpp:364–369,563–572 saves wins, opens the next map and credits the same Bank spent by the garage. RaceDirector.cpp:666–693,698–723 handles finishes, records and no payout for a timeout or missed flight. A first win pays 280 before style, a repeat win 30, a finished loss 10. The first ten style hits pay four each. No unconsumed race reward found. Times also return to the card at MenuRaces.cpp:115–125.
- **Race-only paths.** Seven rivals and three types, four weighted box items, box boost, use, gull stealing and handback, hit scoring and the bridge path are wired in RaceDirector.cpp:80–106,475,819–890,1013–1203,1312–1353. The four item icons, seven basic box/projectile meshes and seagull assets exist. All 39 race-prefixed sound families checked are packaged. The race bank covers these. The other race mechanics have dedicated flood, lean, corn, belt/plane, gravity and jump-assist paths. I did not measure every placed box or shortcut. FChallenges is advanced in rounds. Drifting, jumps and similar feats in races do not advance the driver challenges. I found no explicit promise that race actions count, or that a race awards a star, a shrine or a tower. The fourth wheel is the explicit exception.
- **Cars, drivers and secrets.** All 15 regular body packages and their starting weapons are present. The 14 non-starter drivers have challenge rows and driver folders, with the starter separately packaged. The 600 garage levels and 849 stat rows are present. Gnorman has 24 possible spawn rows, a real mesh, icon, persistent pickup, next-round kind and boss action (Finds.cpp:885–894,963–967, FindsGnorman.cpp:66–150). The four shrine rewards have handlers including three epic offers, free tower choice and a random weapon raised to max (Finds.cpp:396–438, FindsWheel.cpp). Eight active hats have goal handlers. The ninth is explained above.
- **Combat.** 30 base weapons with five levels, 30 evolutions, 20 effects, 16 merges covering all 30 parents, 10 alternate-effect recipes, two throwable items, 15 regular towers, 30 paths, 180 tier rows, 14 tower merges and 15 endless reactions. All weapon/effect icons and all 14 merge icons resolve. All 14 tower merge names occur in the packed model manifest. All 945 tower entries declaring a LOD count have their base asset. Of 1,251 total part records, 18 names without a base mesh also lack a LOD count and include animation pivots such as CL_Nod. I did not count those as missing meshes. All 92 primary crowd looks in 28 model groups resolve, with noodles, kitchen armor and chains using shared surfer bodies. The ten bosses have tip entries and map-card code (MenuPrep.cpp:380–386, RoundScreens.cpp:1044–1067). Table membership is not a claim that every combination plays correctly.
- **Old reports rechecked.** Flood from tier 4 still applies the immediate splash in air and off road, with the following ground wave avoiding double hits (TowerActor.cpp:1119–1130, RoundGame.cpp:1265–1276). Absolute Zero reads all three boss stats at TowerActor.cpp:1173–1181, and Art/Items/Snowman.uasset is packed (FxField.cpp:72). The favorite-ground issue remains as above. Tsunami and Pinball now have their own merge implementations. Goat timing reads WorksAfter (ItemActs.cpp:136), and the default uses, wake threshold and speed in Items.h:76–83 agree with the table even where hardcoded. The five newer maps' map_events.csv Ready values measure water timing, not enable flags. Their Show events use MapEventClock.h:52–85 and MapTrick.cpp:280–289.
- **Other table differences.** rules.csv:8 DragDamageShare is unused. The chain hits on release (ArsenalWeapons.cpp:1015–1040), an explicit later choice at decisions.md:251. The five-wave endless schedule is represented by endless_waves.csv, so the unused duplicate EndlessBossEvery is not a missing boss. The two Interval rows for Lighthouse and LifeguardPost have no direct timer in their custom acts. The continuous beam and separate guard/ring schedules operate. In contrast to the old audit, drift-triggered tornadoes still pass through the ordinary rate calculation after two seconds of drift (Arsenal.cpp:943–951). I did not reproduce the old tire-speed dead levels from current stock settings. The first upgraded soft-ground multiplier is now below the clamping threshold for mud and water (Game/Config/DefaultBuggy.ini:7–8, GameData.cpp:412–416). Several visual strips are available without named runtime uses. No specific missing mechanic inferred from those spare assets.

**Limits.** I read the decision and core plan texts, programmatically scanned the full text of the 155 distinct Markdown targets linked from the index, including the design subpages, and followed relevant passages into code, data and the package. Five art documents missing from the slim checkout were read from the local full project. I did not manually verify every sentence, line, animation frame, procedural placement, sound mix, or stage of every upgrade. The read-only brief excluded playing, compiling, importing or running test scenarios. Source plus packaged filenames establishes what can load, not what was actually rendered or heard. No changes were made to either checkout or the package.

## Appendix — packed sound rows absent from both delivery paths

The six confirmed live calls are marked **live**. Other rows are inventory only. Source names are relative to art/sound/effects. The row number is in the packed Data/sounds.csv.

| Row | Family | Versions | Status |
|---:|---|---:|---|
| 17 | cannon_beam_start | 1 | catalogue |
| 18 | cannon_beam_loop | 1 | catalogue |
| 19 | cannon_beam_end | 1 | catalogue |
| 25 | freezer_snowball_loop | 1 | catalogue |
| 108 | kite_fly_loop | 1 | catalogue |
| 109 | kite_voice | 5 | catalogue |
| 115 | goose_run_loop | 1 | catalogue |
| 119 | carrier_walk_loop | 1 | catalogue |
| 126 | small_run_loop | 1 | catalogue |
| 131 | van_drive_loop | 1 | catalogue |
| 146 | tiny_stunned_loop | 1 | catalogue |
| 149 | fan_blades_loop | 1 | catalogue |
| 152 | fan_tornado_loop | 1 | catalogue |
| 155 | fan_jump | 3 | catalogue |
| 159 | fan_circus_loop | 1 | catalogue |
| 161 | bolt_jump | 6 | catalogue |
| 162 | bolt_wet | 4 | catalogue |
| 164 | bolt_stun | 4 | catalogue |
| 165 | bolt_idle_loop | 1 | catalogue |
| 166 | bolt_cloud_loop | 1 | catalogue |
| 170 | bolt_battery_loop | 1 | catalogue |
| 172 | breaker_step | 8 | catalogue |
| 173 | breaker_growl | 5 | catalogue |
| 181 | tower_down_loop | 1 | catalogue |
| 188 | boost_full | 3 | catalogue |
| 266 | surfer_voice_icecream | 6 | catalogue |
| 375 | flamingo_peck | 9 | catalogue |
| 376 | flamingo_pump | 4 | catalogue |
| 519 | evolve | 1 | **live** |
| 560 | nana_nitro_start | 2 | catalogue |
| 561 | nana_nitro_boost | 4 | catalogue |
| 562 | nana_nitro_jump | 3 | catalogue |
| 563 | nana_nitro_ouch | 4 | catalogue |
| 564 | nana_nitro_win | 2 | catalogue |
| 565 | nana_nitro_lose | 2 | catalogue |
| 566 | big_tuna_start | 2 | catalogue |
| 567 | big_tuna_boost | 4 | catalogue |
| 568 | big_tuna_jump | 3 | catalogue |
| 569 | big_tuna_ouch | 4 | catalogue |
| 570 | big_tuna_win | 2 | catalogue |
| 571 | big_tuna_lose | 2 | catalogue |
| 572 | dj_coconut_start | 2 | catalogue |
| 573 | dj_coconut_boost | 4 | catalogue |
| 574 | dj_coconut_jump | 3 | catalogue |
| 575 | dj_coconut_ouch | 4 | catalogue |
| 576 | dj_coconut_win | 2 | catalogue |
| 577 | dj_coconut_lose | 2 | catalogue |
| 578 | captain_crumbs_start | 2 | catalogue |
| 579 | captain_crumbs_boost | 4 | catalogue |
| 580 | captain_crumbs_jump | 3 | catalogue |
| 581 | captain_crumbs_ouch | 4 | catalogue |
| 582 | captain_crumbs_win | 2 | catalogue |
| 583 | captain_crumbs_lose | 2 | catalogue |
| 584 | pinchy_start | 2 | catalogue |
| 586 | pinchy_jump | 3 | catalogue |
| 587 | pinchy_ouch | 4 | catalogue |
| 589 | pinchy_lose | 2 | catalogue |
| 590 | professor_puddle_start | 2 | catalogue |
| 592 | professor_puddle_jump | 3 | catalogue |
| 593 | professor_puddle_ouch | 4 | catalogue |
| 594 | professor_puddle_win | 2 | catalogue |
| 595 | professor_puddle_lose | 2 | catalogue |
| 596 | tina_torque_start | 2 | catalogue |
| 598 | tina_torque_jump | 3 | catalogue |
| 599 | tina_torque_ouch | 4 | catalogue |
| 600 | tina_torque_win | 2 | catalogue |
| 601 | tina_torque_lose | 2 | catalogue |
| 602 | lucky_lou_start | 2 | catalogue |
| 603 | lucky_lou_boost | 4 | catalogue |
| 604 | lucky_lou_jump | 3 | catalogue |
| 605 | lucky_lou_ouch | 4 | catalogue |
| 606 | lucky_lou_win | 2 | catalogue |
| 607 | lucky_lou_lose | 2 | catalogue |
| 608 | sir_floats_start | 2 | catalogue |
| 609 | sir_floats_boost | 4 | catalogue |
| 610 | sir_floats_jump | 3 | catalogue |
| 611 | sir_floats_ouch | 4 | catalogue |
| 612 | sir_floats_win | 2 | catalogue |
| 613 | sir_floats_lose | 2 | catalogue |
| 614 | kevin_start | 2 | catalogue |
| 615 | kevin_boost | 4 | catalogue |
| 616 | kevin_jump | 3 | catalogue |
| 617 | kevin_ouch | 4 | catalogue |
| 618 | kevin_win | 2 | catalogue |
| 619 | kevin_lose | 2 | catalogue |
| 622 | rubber_pump | 3 | catalogue |
| 624 | leader_loop | 1 | catalogue |
| 625 | leader_command | 5 | catalogue |
| 626 | leader_beaten | 4 | catalogue |
| 627 | leader_chest | 2 | catalogue |
| 628 | chain_link | 4 | catalogue |
| 629 | chain_cancan_loop | 1 | catalogue |
| 630 | chain_weak | 6 | catalogue |
| 631 | chain_close | 3 | catalogue |
| 632 | chain_look_up | 3 | catalogue |
| 633 | chain_torn | 5 | catalogue |
| 634 | tough_hit | 7 | catalogue |
| 637 | tough_off_small | 4 | catalogue |
| 700 | trick_ready | 1 | catalogue |
| 701 | flop_falls | 2 | catalogue |
| 702 | flop_lands | 3 | catalogue |
| 703 | flop_judges | 3 | catalogue |
| 704 | flop_judges_leave | 2 | catalogue |
| 716 | crowdsurf_up | 3 | catalogue |
| 717 | crowdsurf_loop | 1 | catalogue |
| 718 | crowdsurf_down | 3 | catalogue |
| 779 | bouncer_no | 5 | catalogue |
| 807 | jackpot | 1 | **live** |
| 827 | max_baby | 5 | catalogue |
| 831 | lullaby_snore_loop | 1 | catalogue |
| 834 | lullaby_bonk | 3 | catalogue |
| 836 | melon_aims | 3 | catalogue |
| 844 | hitch_ride_loop | 1 | catalogue |
| 847 | twins_loop | 1 | catalogue |
| 850 | twins_attack | 3 | catalogue |
| 851 | twins_hug | 3 | catalogue |
| 852 | comber_loop | 1 | catalogue |
| 855 | comber_flees_loop | 1 | catalogue |
| 861 | sneak_loop | 1 | catalogue |
| 863 | builder_loop | 1 | catalogue |
| 868 | builder_swats | 3 | catalogue |
| 869 | builder_down | 2 | catalogue |
| 871 | balloon_loop | 1 | catalogue |
| 873 | tire_loop | 1 | catalogue |
| 1090 | tide_rises | 1 | **live** |
| 1091 | tide_wave_loop | 1 | catalogue |
| 1092 | tide_wave_breaks | 4 | catalogue |
| 1093 | tide_sweep | 6 | catalogue |
| 1094 | tide_munch | 4 | catalogue |
| 1095 | tide_score | 8 | catalogue |
| 1096 | tide_laughs | 2 | catalogue |
| 1098 | tide_falls | 1 | **live** |
| 1099 | barry_puffs | 3 | catalogue |
| 1100 | barry_deflates | 1 | catalogue |
| 1101 | flood_wobbles | 3 | catalogue |
| 1102 | flood_plip | 1 | catalogue |
| 1103 | flood_rises | 1 | **live** |
| 1104 | regatta_wakes | 1 | catalogue |
| 1105 | regatta_starts | 1 | catalogue |
| 1106 | regatta_loop | 1 | catalogue |
| 1107 | regatta_knocks | 6 | catalogue |
| 1108 | regatta_head | 5 | catalogue |
| 1109 | regatta_chest | 3 | catalogue |
| 1110 | regatta_jump | 3 | catalogue |
| 1111 | river_splash | 6 | catalogue |
| 1112 | flood_slurps | 1 | **live** |
| 1113 | flood_hiccup | 1 | catalogue |

### Pipe Dream families present on disk but filtered out

boots_step, bubble_pop, cannon_splash, castle_flag, drain_open, guard_snore, kraken_paper, lifeguard_whistle, palm_leave, rubber_boing, small_voice_hurt, surfer_voice_cheer, surfer_voice_wipeout, tiny_step, walkabout_gulp, whirlpool_geyser.
