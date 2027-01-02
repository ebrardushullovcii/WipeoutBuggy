# Tower Defense "Says vs Does" Review (by Reading)

**Branch:** `vm/review-says-vs-does-tide` (from `origin/claude/project-thread-4cjhg6` at `f417623b9`).
**Scope:** Numbers and texts that contradict each other in Tower Defense — every tower, upgrade, merge, hero, hero talent, legend, rider, boss, island rule/quirk/event, special rule, prize, souvenir, curse, beach bag helper, workshop upgrade, job, weekly event, race spoil, custom-island maker rule, and UI tooltip/card/book/tutorial text against what the code and tables actually do. (Note: there are no `data/tide_*.csv` files on `f417623b9`; all Tower Defense tables live in `Game/Source/WipeoutBuggy/Tide*.cpp`.)
**Already-reported items omitted:** Findings already listed in `origin/vm/review-tide-rules-and-saves` (`review-tide-rules-and-saves.md`), `origin/vm/review-tide-menus` (`review-tide-menus.md`), `origin/vm/review-tide-islands` (`review-tide-islands.md`), and `origin/vm/review-all-texts` (`review-all-texts.md`, Part 2) are excluded.

**Files read (complete):**
- Core, towers, upgrades, merges & combat: `TideDefense.h`, `TideDefense.cpp`, `TideTowers.cpp`, `TideAttack.cpp`, `TideMergeShow.cpp`.
- Heroes, talents & legends: `TideHeroes.cpp`, `TideTalents.h`, `TideTalents.cpp`, `TideTalentShow.cpp`, `TideLegends.h`, `TideLegends.cpp`, `TideLegendShow.cpp`.
- Riders, waves, islands, quirks & events: `TideRiders.cpp`, `TideWaves.cpp`, `TideIslands.cpp`, `TideMoreIslands.h/.cpp`, `TideFarIslands.h/.cpp`, `TideQuirks.h/.cpp`, `TideEvents.h/.cpp`, `TideIslandShow.cpp`.
- Rules, prizes, souvenirs, curses, bag, career, week, races, maker, keepsakes, stones & school: `TideRules.cpp`, `TideCurses.cpp`, `TideBag.cpp`, `TideCareer.cpp`, `TideWeek.h/.cpp`, `TideRace.cpp`, `TideMaker.cpp`, `TideMakerPlay.cpp`, `TideSchool.cpp`, `TideKeepsake.cpp`, `TideStones.cpp`.
- UI tooltips, cards, book, shelf, board, menus & HUD: `TideBoard.h/.cpp`, `TideCard.cpp`, `TideBook.cpp`, `TideShelf.cpp`, `TidePages.cpp`, `TideIslesPage.cpp`, `TidePaint.cpp`, `TideClub.cpp`, `TideCurseShow.cpp`, `TideWeekShow.cpp`, `TideRaceShow.cpp`, `TideWheel.cpp`, `TideMakerShow.cpp`, `TideAside.cpp`, `MenuTide.cpp`.

**Not read:** Purely 3D visual/mesh/audio plumbing with no gameplay rules or UI numbers (`TideLand.cpp`, `TideLooks.cpp`, `TideFarLooks.cpp`, `TideWorld.cpp`, `TideCrew.cpp`, `TideSound.cpp`, `TideSprites.cpp`, `TideHitShow.cpp`, `TideRankShow.cpp`, `TidePlays.cpp`, `TideShape.cpp`, `TideLife.cpp`, `TideRaceWorld.cpp`, `TideCourses.cpp`, `TideRobot.cpp`, `StormTide.cpp`, `MenuTide{Maker,Modes,Pace,Show,Week}.cpp`).

---

## Summary Table (One Row per Contradiction, Worst First)

| # | Severity | Subject | What the Text Says | What the Code / Table Actually Does | Text File:Line | Code File:Line |
|---|---|---|---|---|---|---|
| 1 | High | Auntie Ouch A6 (`School's Out`) | `"Ability: the whole school rolls up every road"` (Path A, independent of Path B) | `Sweep` hardcodes `Rank = 6`; `Move`/`StepThings` decode `B = Rank % 16 = 6 >= 5`, secretly granting all Path B perks (B2 slow, B4 `+7%`/hit ramp, B5 armour strip & `2x` vs Large/Boss) even when `W.B == 0` | `TideTowers.cpp:81` | `TideAttack.cpp:1015, 960, 771-775, 860-864` |
| 2 | High | `Raincoats`, `Rubber boots`, `Helmets` curses | `"Water and cold / Lightning / Blows and spines do 40% / 60% / 75% less."` | `Shrugs()` uses `Only(Of)` (`(What & ~Of) == 0`), so **every dual-element attack** (`Water\|Wind`, `Water\|Heat`, `Cold\|Wind`, `Cold\|Blow`, `Shock\|Wind`, `Blow\|Heat`, `Water\|Blow`, `Blow\|Wind`) takes **100%** damage — even `Glacier Express` (`Cold\|Blow`) ignores both `Raincoats` and `Helmets` | `TideCurses.cpp:11-13` | `TideCurses.cpp:109-114` |
| 3 | High | Kevin L3-1 (`Shadowing`) | `"Parked beside a tower, copies sight and air and helps it."` | Copies `T.High` (air targeting), which is a complete no-op because Kevin already has `Cast[8].Air = true` and `Kits[Kinds].Air = true`, so `Can()` always lets him hit flyers | `TideTalents.cpp:135` | `TideTalents.cpp:751-766`, `TideHeroes.cpp:26`, `TideTowers.cpp:25`, `TideAttack.cpp:68` |
| 4 | High | Tank Topps A6 (`Home Game`) | A5 `"The next one puts on a dropped shirt"`; A6 `"Ability: a shirt for everyone in reach"` | Hardcodes `U->Team = 1` (drops prerequisite A5 `Hand-me-downs` bit `2` and cross-path B5 `Trophy cabinet` bit `4`), ignores B1/B2/A2 upgrades, and converts `Large` surfers even without B4 `Size XXXL` | `TideTowers.cpp:91, 93` | `TideAttack.cpp:1017` |
| 5 | High | Pinchy L3-1 (`Ambush claw`) | `"Parked, every fourth pinch is big and breaks boss moves."` | Fires on `Shots % 4 == 0` **in addition to** base `Shots % 6 == 0` (shots 4, 6, 8, 12 — five per 12, not every 4th), and never calls `Break(*U)` — only sets `Grip = 3`, so late boss moves are not broken unless raw damage empties `Grit` | `TideTalents.cpp:75` | `TideTalents.cpp:436-451`, `TideHeroes.cpp:698` |
| 6 | High | Freezer B4/B5 (`Double damage` / `Ice burst`) | `"Frozen surfers take double damage from everything"` / `"Frozen surfers explode into ice"` | Only applies to `Iced` surfers (Freezer B3 beam, `Absolute Zero`, `Glacier Express`, Brrnard `Shatter snap`) — NOT `Ice Age`, `Cold snap`, `Snowplough`, `Deep freeze`, or `Snow Globe`; and on Boss/Large, B3's `0.3s` beam only `Hold`s `0.06s`/`0.12s` (further shrunk by `Tired`), clearing `Iced` >80% of the time | `TideTowers.cpp:38` | `TideAttack.cpp:156, 192, 459-461, 200-209`, `TideRiders.cpp:330` |
| 7 | High | `Kite fever` curse | `"Every fourth / third / second plain surfer brings a kite."` | Does **not** spawn an extra kite — **replaces** the surfer with a Kite (`Swapped`), and affects 4 types (`Surfer`, `Kid`, `Rubber`, `Noodles`) using global spawn counter `Turn % (5-R) == 0` | `TideCurses.cpp:18` | `TideCurses.cpp:103-107` |
| 8 | High | `Black ice` event (`Iceberg` & Maker) | Announcement: `"They slide, but one push and they fall."` (Tip: `"Slow them down and they land on their nose."`) | `Push()` does **nothing** for Black Ice; code only checks `U.Slow > 0` (slowing makes them fall) | `TideFarIslands.cpp:108`, `TideMaker.cpp:60` | `TideQuirks.cpp:315-322` |
| 9 | High | `Task::Hands` job (`Day off for the driver`, `Hands off the wheel`, `No hands`, etc.) | `"Win without running anybody over with the car"` | Checks `Book.Rammed == 0`, which only increments on car **kills** (`if (U.Health <= 0)`), so running over surfers to damage them and pop swim rings without dealing the fatal blow still passes the job | `TideCareer.cpp:39` | `TideCareer.cpp:65`, `TideHeroes.cpp:662` |
| 10 | High | Island Maker `bBoxes` rule | `"Everybody hides in a box"` | Sets `Rule().Boxes = true`, which only hides **every fifth** non-boss surfer (`U.Id % 5 == 0`, 20% — same as `Special delivery`), not everybody | `TideMakerShow.cpp:652, 1104` | `TideMakerPlay.cpp:198`, `TideRiders.cpp:70` |
| 11 | Medium | Island selection lives counter | Shows `Grades[Level].Lives` (e.g. `20 lives` / `15 lives`) | Ignores selected `No mercy` rule (`1 life`), `Rubber duck` souvenir (`+2 lives`), and `Water tank` workshop (`+3 lives`) | `TideIslesPage.cpp:113` | `TideRules.cpp:27, 156, 160`, `TideDefense.cpp:25` |
| 12 | Medium | Endless Bargain `"A bag of XP"` card | Always prints raw `BagOfXp` (`"500 XP, right now."`) | Actual payout is `int(BagOfXp * max(0.2f, Pay()))` (e.g. `400 XP` in `Pay cut`, `560 XP` with `Tip jar`, `100 XP` in `Piggy bank`) | `TideCurseShow.cpp:45` | `TideRules.cpp:103` |
| 13 | Medium | Events plank `"N of 3 done"` / `"All three done"` | Reports Boss of the Week as `"done"` on the Events plank | `EventLine()` checks `RecordOf(Regular, ThisWeek()) != nullptr`, which is saved on **any** finished attempt with >0.05% damage on Tier 1 — even a defeat with 0 tiers beaten | `TideWeekShow.cpp:320-321` | `TideWeekShow.cpp:120, 145-149` |
| 14 | Medium | Special square tooltip `"No help for this tower"` on Clamantha | Says `"No help for this tower"` on `ForXp`, `ForStrong`, `ForCrowds`, `ForFlyers`, `ForSlow` squares | `Helps()` rejects `Tide::Bank` for every square except `ForFar`, even though Path B Clamantha attacks surfers (including flyers, `Air = true`) and receives all of those bonuses — and `Guides[Bank].Sign[0]` is `ForXp` | `TideCard.cpp:236-241, 258` | `TideAttack.cpp:145-152, 181`, `TideTowers.cpp:24, 120` |
| 15 | Medium | Ramp B6 (`Golden Boot`) | `"Ability: kick the strongest up the entire road"` | Pushes bosses only **40%** back (`Along *= .6f`) without mentioning the boss cap (unlike Whirlpool `Royal Flush`'s `"bosses halfway"`), and `Top` always prioritizes bosses | `TideTowers.cpp:63` | `TideAttack.cpp:955, 1005` |
| 16 | Medium | Pinchy base attack | `"Every sixth pinch hurts five times as much."` | Normal pinch deals `1.3 * P`, 6th pinch deals `5.0 * P` — actual ratio is **3.85x**, not `5x` (`Ambush claw` also uses `+3.7 * P` onto `1.3 * P`) | `TideHeroes.cpp:18` | `TideHeroes.cpp:698`, `TideTalents.cpp:441` |
| 17 | Medium | Pinchy L9-1 (`Pinch parade`) | `"Snip snap splashes onto neighbours around each pinch."` | Ignores the 20 random surfers Snip snap pinched and instead splashes around the first 12 alive surfers in `All` | `TideTalents.cpp:83` | `TideTalents.cpp:638-643`, `TideHeroes.cpp:735` |
| 18 | Medium | Clamantha A6 (`Dividend Day`) & A4–A6 wave rent | `"Every wave one upgrade up to 700 XP is free"`; A4–A6 omit rent growth | Multiple A6 Clamanthas only grant **one** free upgrade total (`bool bGift`), not one per tower; A4–A6 silently raise base rent `44 -> 56 -> 72 -> 92 XP` (and the upgrade card preview `TideCard.cpp:456` ignores `Pay()`, A2 wave bonus, and A5 2x) | `TideTowers.cpp:100-101`, `TideCard.cpp:456` | `TideAttack.cpp:1037, 1046-1047, 1057-1063`, `TideTowers.cpp:127` |
| 19 | Medium | Grand Landlord (`Crab` Legend) | `"Collects rent from the biggest foes anywhere with a crushing snap."` | Only collects XP rent when a pinched target is a **Boss** (`Target.Boss() && !bCollectedRent`), paying `0 XP` on all non-boss waves | `TideLegends.cpp:49` | `TideLegends.cpp:663-667` |
| 20 | Medium | `Bargain Bay` (`Quirk::Sale` & `Closing sale`) | `"Every wave another tower is half price, upgrades too."` / `"everything is half price"` | On merged towers, `Support()` only checks `Halved(T.Type)` (ignoring `T.Mate.Type`), so mate sales give 0% off while primary sales discount both halves; `LegendCost()` and `Glue()` never get the 50% discount even during `Closing sale` | `TideFarIslands.cpp:113, 132`, `TideMaker.cpp:62, 75` | `TideAttack.cpp:250`, `TideTowers.cpp:195`, `TideLegends.cpp:70-74` |
| 21 | Medium | `Gnorman` book entry | `"Unless a boss walks past... Then he needs three waves of rest."` | `Angler::Rest = 3` (`Again = Wave + 3`, `Wave < Again`) is **two** waves of rest (hook on wave 10 -> rests waves 11 & 12, active on wave 13), and Boss of the Week (`U.Titan`) is completely immune | `TideBook.cpp:170` | `TideDefense.h:270`, `TideRiders.cpp:256-260`, `TideCard.cpp:178` |
| 22 | Medium | Speed Trap merge (`Light + Guard`) | `"NO RUNNING! Everyone stops and pays a fine."` | Flyers are completely skipped (`if (U->Aloft()) break`) despite Lighthouse hitting air, and fines are capped at 8 surfers (`if (++Fines <= 8)`) | `TideTowers.cpp:141` | `TideAttack.cpp:894, 922` |
| 23 | Medium | Lifeguard base & A1 (`Double shift`) | Base: `"Tackles runners one by one"`; A1: `"A third lifeguard"` | Base Lifeguard tackles **2** runners at once (`A >= 5 ? 6 : A >= 1 ? 3 : 2`); base text contradicts both the code and A1 | `TideTowers.cpp:18, 114, 70` | `TideAttack.cpp:629` |
| 24 | Medium | Ramp B5 (`Heavy bowling`) | `"Kicks the big ones too, and they hit twice as hard"` | Direct hit is `2x` only on `Large` (not Bosses); bowling splash behind rises from `0.95x` to `1.5x` (**1.58x**, not `2x`) | `TideTowers.cpp:63` | `TideAttack.cpp:598-600` |
| 25 | Medium | Cardboard sneak vs Wind | `"Towers don't see him in his box. Water and wind ruin it, a lighthouse sees through it."` | Fan A6 (`Big gust`) and 3 of 4 Fan merges (`Snow Globe`, `Bad Hair Day`, `Wacky Walter`) deal `Wind` damage without setting `U->Shown` (box stays intact); `Sneak` is only weak to `Water`, not `Wind` | `TideRiders.cpp:20` | `TideAttack.cpp:967, 915, 918, 919` |
| 26 | Medium | Norbert A6 (`Spaghetti Junction`) | `"Ability: everyone in reach goes round in circles"` | Zero pushback/looping; directly sets `U->Held = 5s` (`1s` Boss, bypassing `Hold()` / `Roller` / `Chain` / `Curse::Coffee`) and adds an undocumented `+50%` vulnerability (`Weaken 6s, 0.5f`) | `TideTowers.cpp:96` | `TideAttack.cpp:1019` |
| 27 | Medium | Water Cannon B5 & Lightning B5 (when merged) | `"huge hits on the strongest"` / `"The bolt goes for the strongest"` | Upgrading to B5 only auto-switches `Prefer` to `Aim::Strong` when `T.Merge < 0`; merged towers keep their prior targeting mode | `TideTowers.cpp:33, 48` | `TideTowers.cpp:244` |
| 28 | Medium | Nana Nitro L6-1 (`Spare handbag`) | `"Flings a second bag at the surfer closest to the tank."` | Only searches within `1.45 * Reach` of Nana and skips flyers (`U.Aloft()`), even though Nana hits flyers with her main attack | `TideTalents.cpp:19` | `TideTalents.cpp:351-354`, `TideHeroes.cpp:10` |
| 29 | Medium | Decoy A5 (`Souvenir shop`) & Bug Zapper + Beachcomber | `"Fans pay 2 XP extra"` / `"One XP extra for each"` | Both check `if (!U->Purse)` so they never stack with each other; and when a Beachcomber steals a dead surfer's bounty, `U.Purse` is dropped instead of carried or paid | `TideTowers.cpp:51, 139` | `TideAttack.cpp:551, 920`, `TideRiders.cpp:527-528` |
| 30 | Medium | `Ice bucket` Beach Bag helper (distinct from `Hold()` bypass) | `"Everybody on the island freezes for 4 seconds."` | Bosses only freeze for `1.2 s`, AND it secretly tags every frozen surfer with `U.Iced = 1` (double damage from everything via `TideAttack.cpp:156`) | `TideBag.cpp:12` | `TideBag.cpp:48`, `TideAttack.cpp:156` |
| 31 | Medium | `Spring Cleaning` (`Quirk::Junk`) | `"Your driver clears junk by standing next to it."` | Only progresses **during a wave** (`State == Phase::Running`), never between waves, and silently pays `60 * Pay()` XP when a heap is cleared | `TideFarIslands.cpp:129` | `TideQuirks.cpp:212-223`, `TideQuirks.h:39-40` |
| 32 | Medium | `Union rules` curse on merged towers | `"From the fourth / third / second tower of a kind on, they work half as fast."` | Only counts `T.Type` (primary arm of a merged tower), ignoring `T.Mate.Type` completely | `TideCurses.cpp:9` | `TideCurses.cpp:133` |
| 33 | Medium | 2D pop floating XP text (`+N`) | Displays raw `Visitors[FX.Type].Bounty` on every wipeout | Ignores `Pay()`, `Gold Mile` (`0.5x`/`3x`), `Feast`, `U.Purse`, `Beachcomber` theft (`0 XP` earned), and `Piggy bank` (`0 XP` earned) | `TidePaint.cpp:330` | `TideRiders.cpp:523-529` |
| 34 | Medium | `Toll gates` race spoil | `"The gates stay up for the next wave and zap whoever walks through"` | Also secretly pops every surfer's swim ring (`U.Floats = false`), reveals boxed surfers (`U.Shown = 2s`), and zaps flying surfers too | `TideRace.cpp:11`, `TideRaceShow.cpp:18` | `TideRace.cpp:249-256` |
| 35 | Medium | Island Maker `bPure` rule summary | `"No crates, no backwash, no selling and no lives back."` (summary: `"No crates, no backwash, no selling"`) | Also silently disables **prizes** and **between-wave races** | `TideMakerShow.cpp:653, 1105` | `TideRules.cpp:77`, `TideRace.cpp:102` |
| 36 | Low | National Grid (`Zap` Legend) | `"Chains ten thousand volts across every wet and heavy surfer."` | Caps at the top **10** highest-scored surfers (hitting dry/light ones if <= 10 exist, skipping wet/heavy ones past 10) | `TideLegends.cpp:41` | `TideLegends.cpp:415-422` |
| 37 | Low | Main Attraction (`Decoy` Legend) | `"...the crowd piles in, burns and drops gold."` | Tower Defense uses **XP**, not gold (sets `Target->Purse = 4` XP) | `TideLegends.cpp:42` | `TideLegends.cpp:473` |
| 38 | Low | Ramp A4 (`Ooooh!`) | `"Every fifth shot makes everyone stop and stare"` | Only stuns ground surfers inside the Ramp tower's own `Reach` (`Group(T.Pos, Reach)`), not everyone | `TideTowers.cpp:61` | `TideAttack.cpp:602` |
| 39 | Low | Professor Puddle L6-0 (`Double suds`) | `"Every second bubble bursts twice and holds the crowd."` | Holds at most **3** surfers per burst (`++HeldN <= 3`), not the crowd | `TideTalents.cpp:63` | `TideTalents.cpp:418` |
| 40 | Low | Lifeguard B4 (`Life jackets`) | `"Towers nearby can't be put out of action"` | Silently adds a third `+1` tank life repair after each wave (`1 + (B>=1) + (B>=4)`) | `TideTowers.cpp:73` | `TideAttack.cpp:1043` |
| 41 | Low | Nana Nitro L9-0 (`Tea break`) | `"Full throttle wakes every tower and opens suitcases."` | Also silently reduces Full throttle's cooldown by `10 s` (`58 s -> 48 s`) | `TideTalents.cpp:22` | `TideTalents.cpp:565-569` |
| 42 | Low | Nana Nitro L3-1 (`Front porch`) | `"Parked, Nana guards nearby towers from sleep and bosses."` | Grants `Steady` (sleep/suitcase immunity) plus an undocumented `+18%` damage vs Bosses & Large, rather than blocking other boss moves | `TideTalents.cpp:15` | `TideTalents.cpp:711-716, 779-780` |
| 43 | Low | Scaredy Crow L3-1 (`Lookout post`) | `"Parked, spots hidden boxes for nearby towers and shoots far."` | Only adds `+10%` range (`Far *= 1.1f`) and only reveals `Unseen` on targets Crow hits (though nearby towers get `Sight = true` while parked) | `TideTalents.cpp:105` | `TideTalents.cpp:496, 740-746` |
| 44 | Low | Kevin L9-0 (`Temp cover`) | `"Using either trick shaves a quarter off the other's wait."` | Multiplies the **remaining** cooldown by `0.75f`, not a quarter of the full cooldown | `TideTalents.cpp:142` | `TideTalents.cpp:695-696` |
| 45 | Low | Kevin L6-1 (`Read the manual`) | `"Ramming teaches Kevin faster and shakes off hitchhikers."` | Shaking off hitchhikers happens simply by **driving** (`abs(Pace) >= 120`), no ramming required | `TideTalents.cpp:139` | `TideTalents.cpp:199-202` |
| 46 | Low | Board giant (`Giant` boss) | `"Hit him hard while he lifts the board, and he drops it."` | Breaking `Smash` only drops the frontal shield for `2.6 s` (`U.Soft = 2.6f`), not permanently | `TideRiders.cpp:36, 51` | `TideRiders.cpp:171`, `TideAttack.cpp:160` |
| 47 | Low | Planet Gouda (`Inhale` stunt) | `"She eats surfers to mend it, unless you stop her."` | Even when 0 surfers are near her (`N == 0`), `Inhale` still restores `+6` to `U.Ring` (`+ 6 + N*6`) | `TideRiders.cpp:41, 59` | `TideRiders.cpp:210-215` |
| 48 | Low | Lighthouse B1/B2 aura reach | `"Towers nearby reach farther"` / `"Towers nearby see hidden surfers"` | `Support()` subtracts `90` from Lighthouse's reach (`Reach - 90`), shorter than its displayed circle and shorter than B5 `Foghorn` (full `Reach`) | `TideTowers.cpp:67-68` | `TideAttack.cpp:281, 1007` |
| 49 | Low | `Iceberg` (`Quirk::Floes`) | `"Every five waves a floe drifts off. Full refund."` | First floe drifts off after wave **4** (`FloeFirst = 4`, then 9, 14, 19, 24, 29), and only 6 floes exist | `TideFarIslands.cpp:130` | `TideQuirks.h:42`, `TideQuirks.cpp:149` |
| 50 | Low | `Four Winds` (`Happens::Winds`) | `"The wind turns with every wave."` | Skips Wave 1 (`First = 2`) | `TideEvents.cpp:32`, `TideMaker.cpp:58` | `TideEvents.cpp:32, 65` |
| 51 | Low | Crate Hurry toast, `Cheering towers` spoil & `Beacon` quirk vs Hero | `"every tower is twice as fast"` / `"Every tower works faster"` / `"towers work twice as fast"` | All three check `if (T.Star < 0)` and skip the **Hero** (unlike `Applause` and `Fizzy drinks`, which hurry heroes too) | `TideBoard.cpp:452`, `TideRace.cpp:12`, `TideFarIslands.cpp:131` | `TideHeroes.cpp:552`, `TideRace.cpp:239`, `TideQuirks.cpp:233` |
| 52 | Low | `Ready` workshop gain | `"Its abilities are ready every wave and a third sooner"` | Cooldown multiplier is `0.65f` (35% sooner), and wave-end reset only runs when `bQuiet` (`Pack.empty()`), so it never resets in `No breaks` mode | `TideCareer.cpp:94` | `TideAttack.cpp:1027, 1054` |
| 53 | Low | `Singing fish` souvenir | `"The Backwash starts half full."` | Hardcodes `Charge = 15` instead of `SeaAt() / 2` (starts `15/26 = 58%` full with Tank Workshop `Sea`, or `< 50%` with `Lazy day`) | `TideRules.cpp:40` | `TideRules.cpp:161`, `TideCareer.cpp:105` |

---

## Detailed Findings (Worst First)

### 1. Auntie Ouch A6 (`School's Out`) silently grants all Path B perks (B2 slow, B4 ramp, B5 armour strip & 2x Large/Boss)
- **Text:** `Game/Source/WipeoutBuggy/TideTowers.cpp:81` — `{ "School's Out", "Ability: the whole school rolls up every road", 35 }`
- **Code:** `Game/Source/WipeoutBuggy/TideAttack.cpp:1015` calls `Sweep(Item::Urchin,40,7*M,260,4);`. `Sweep` (`TideAttack.cpp:960`) hardcodes `Rank = 6`. When those rolling urchins hit surfers in `Move`/`StepThings` (`TideAttack.cpp:771-775`, `860-864`), `X.Rank` is decoded as `const int B = X.Rank % 16;`, giving `B = 6` regardless of `W.B`. Because `B >= 5`, every rolling urchin from `School's Out` applies B2 slow (`Chill`), B4 `+7%`/hit ramp, and B5 armour strip (`U.Armour = 0`) plus `2x` damage vs `Large`/`Boss` even on a `6-0` Auntie Ouch.
- **How to trigger:** Upgrade Auntie Ouch to `6-0` (0 points in Path B), trigger `School's Out` on an armoured or boss wave, and inspect surfer armour/slow/damage.
- **Severity:** High — Path A's ability secretly includes the entire Path B upgrade tree.
- **Suggested diff:**
```diff
--- a/Game/Source/WipeoutBuggy/TideAttack.cpp
+++ b/Game/Source/WipeoutBuggy/TideAttack.cpp
@@ -1012,7 +1012,10 @@
 				break;
 			}
 			case Volume*2: T.Loud = 8; Support(); break;
-			case Urchin*2: Sweep(Item::Urchin,40,7*M,260,4); break;
+			case Urchin*2:
+				for (int R = 0; R < int(Roads.size()); ++R) for (int I = 0; I < 4; ++I)
+					Lay(T,Item::Urchin,R,Roads[R].Length-20-I*150,12,40,7*M,260,1000,W.A*16 + W.B);
+				break;
```

### 2. `Raincoats`, `Rubber boots`, and `Helmets` curses completely fail against every dual-element attack
- **Text:** `Game/Source/WipeoutBuggy/TideCurses.cpp:11-13` — `Raincoats`: `"Water and cold do 40% / 60% / 75% less."`; `Rubber boots`: `"Lightning does 40% / 60% / 75% less."`; `Helmets`: `"Blows and spines do 40% / 60% / 75% less."`
- **Code:** `Game/Source/WipeoutBuggy/TideCurses.cpp:109-114`:
  ```cpp
  const auto Only = [What](int Of) { return (What & Of) != 0 && (What & ~Of) == 0; };
  return Only(Water | Cold) ? Through[More.Rank(Curse::Raincoats)]
       : Only(Shock)        ? Through[More.Rank(Curse::Boots)]
       : Only(Blow | Spine) ? Through[More.Rank(Curse::Helmets)] : 1.f;
  ```
  Because `Only()` requires `(What & ~Of) == 0`, any attack with two harm bits from different curse groups returns `1.f` (0% reduction). That completely exempts `Car Wash` (`Water | Wind`), `Dunk Tank` (`Water | Blow`), `Snow Globe` (`Cold | Wind`), `Bad Hair Day` (`Shock | Wind`), `Wacky Walter` (`Blow | Wind`), `Speed Trap` (`Heat | Blow`), `Blockbuster` / `Perfect Ten` / `Main Attraction` / `Grand Stunt Arena` / `Grand Landlord` (`Blow | Heat`), `King Tide` (`Water | Heat`), `Central Bank` (`Heat | Blow`), and `Glacier Express` (`Cold | Blow` — ignores **both** `Raincoats` and `Helmets`!).
- **How to trigger:** Take `Raincoats III` (`-75%`) and `Helmets III` (`-75%`) in Endless, then watch `Glacier Express`, `King Tide`, `Dunk Tank`, `Car Wash`, or `Grand Stunt Arena` deal 100% full damage.
- **Severity:** High — breaks the core Endless counter-drafting mechanic across almost every merged tower and Legend.
- **Suggested diff:**
```diff
--- a/Game/Source/WipeoutBuggy/TideCurses.cpp
+++ b/Game/Source/WipeoutBuggy/TideCurses.cpp
@@ -109,8 +109,12 @@
 	float Match::Shrugs(int What) const
 	{
 		constexpr float Through[CurseTop+1] = { 1, .6f, .4f, .25f };
-		const auto Only = [What](int Of) { return (What & Of) != 0 && (What & ~Of) == 0; };
-		return Only(Water | Cold) ? Through[More.Rank(Curse::Raincoats)] : Only(Shock) ? Through[More.Rank(Curse::Boots)] : Only(Blow | Spine) ? Through[More.Rank(Curse::Helmets)] : 1.f;
+		float Keep = 1.f;
+		if (What & (Water | Cold)) Keep = std::min(Keep, Through[More.Rank(Curse::Raincoats)]);
+		if (What & Shock)          Keep = std::min(Keep, Through[More.Rank(Curse::Boots)]);
+		if (What & (Blow | Spine)) Keep = std::min(Keep, Through[More.Rank(Curse::Helmets)]);
+		return Keep;
 	}
```
*(Or average across active harm bits if mixed attacks are meant to be partially resisted rather than worst-case.)*

### 3. Kevin L3-1 (`Shadowing`) promises to copy air targeting, which is a dead no-op
- **Text:** `Game/Source/WipeoutBuggy/TideTalents.cpp:135` — `{ "Shadowing", "show-off", "Parked beside a tower, copies sight and air and helps it." }`
- **Code:** `Game/Source/WipeoutBuggy/TideTalents.cpp:751-766` sets `H.High = true;` when parked beside an air-capable tower. However, Kevin already has `Cast[8].Air = true` (`TideHeroes.cpp:26`) and `Kits[Kinds].Air = true` (`TideTowers.cpp:25`), so `Match::Can()` (`TideAttack.cpp:68`) always lets him hit flyers regardless of `T.High`.
- **How to trigger:** Hire Kevin, park him away from any air tower on wave 5 (`Kite`), and see he already attacks flyers; picking `Shadowing` beside an air tower adds no air capability.
- **Severity:** High — half of a Level 3 talent's advertised benefit does nothing.
- **Suggested diff (text fix, or add a flyer damage bonus when copying air):**
```diff
--- a/Game/Source/WipeoutBuggy/TideTalents.cpp
+++ b/Game/Source/WipeoutBuggy/TideTalents.cpp
@@ -132,7 +132,7 @@
 		{
 			{
 				{ "Coffee run", "snacks", "Drives faster and every crate pays bonus XP or Backwash." },
-				{ "Shadowing", "show-off", "Parked beside a tower, copies sight and air and helps it." }
+				{ "Shadowing", "show-off", "Parked beside a tower, copies its hidden sight and boosts its speed and reach." }
 			},
```

### 4. Tank Topps A6 (`Home Game`) drops prerequisite A5 (`Hand-me-downs`) and Path B upgrades, yet converts `Large` surfers without B4
- **Text:** `Game/Source/WipeoutBuggy/TideTowers.cpp:91, 93` — A5: `"The next one puts on a dropped shirt"`, A6: `"Ability: a shirt for everyone in reach"`, B4: `"Big surfers can join the team too"`, B5: `"Every wipeout adds time to the shirt"`.
- **Code:** `Game/Source/WipeoutBuggy/TideAttack.cpp:1017` hardcodes `U->Team = 1;` (only A4 `Pompoms`), dropping bit `2` (`Hand-me-downs`) and bit `4` (`Trophy cabinet`), ignores B1/B2/A2 duration/damage upgrades, and lacks a `!U->Is(Large) || W.B >= 4` check.
- **How to trigger:** Trigger `Home Game` on a `6-0` Tank Topps near `Breaker`/`Carrier` surfers; shirts never pass on (`Hand-me-downs`), yet `Large` surfers still get converted.
- **Severity:** High — breaks A5 inside its own A6 capstone ability.
- **Suggested diff:**
```diff
--- a/Game/Source/WipeoutBuggy/TideAttack.cpp
+++ b/Game/Source/WipeoutBuggy/TideAttack.cpp
@@ -1014,7 +1014,10 @@
 			case Volume*2: T.Loud = 8; Support(); break;
 			case Urchin*2: Sweep(Item::Urchin,40,7*M,260,4); break;
 			case Urchin*2+1: if (Top) { Top->Armour = 0; Hurt(&T,*Top,Spine,185*M); Hold(*Top,2,true); EffectAt(Cue::Blast,Top->Pos,Top->Pos,Urchin,.6f,70); } break;
-			case Shirt*2: for (Unit* U : In) if (!U->Boss() && !U->Is(Stays)) { U->Side = U->SideFull = 7.f/float(1+U->Worn); U->SideHit = 26*M; U->Team = 1; U->Burner = T.Id; U->Beat = 0; } break;
+			case Shirt*2: for (Unit* U : In) if (!U->Boss() && !U->Is(Stays) && (!U->Is(Large) || W.B >= 4)) {
+				U->Side = U->SideFull = (W.B >= 2 ? 9.f : 7.f)/float(1+U->Worn);
+				U->SideHit = (W.B >= 1 ? 36.f : 26.f)*M; U->Team = 1 | (W.A >= 5 ? 2 : 0) | (W.B >= 5 ? 4 : 0); U->Burner = T.Id; U->Beat = 0;
+			} break;
```

### 5. Pinchy L3-1 (`Ambush claw`) fires on pinches 4, 6, 8, 12 and never directly breaks boss moves
- **Text:** `Game/Source/WipeoutBuggy/TideTalents.cpp:75` — `"Parked, every fourth pinch is big and breaks boss moves."`
- **Code:** Base Pinchy (`TideHeroes.cpp:698`) already triggers big pinches on `T.Shots % 6 == 0`. `TalentShine` (`TideTalents.cpp:436-451`) adds a second trigger on `T.Shots % 4 == 0 && T.Shots % 6 != 0` (so big pinches fire on shots 4, 6, 8, 12 — 5 per 12 shots, not every 4th). More importantly, lines 441-443 only set `Grip = 3.f` without calling `Break(*U)` (unlike `Boss cracker` at `TideTalents.cpp:630-633`), so on late bosses (`Grit` up to `2200`, `TideRiders.cpp:159`) the pinch fails to break the stunt.
- **How to trigger:** Park Pinchy with `Ambush claw` beside a late boss winding up (`Smash`, `Midnight`, `Plunge`) and watch pinch #4 fail to interrupt the move.
- **Severity:** High — breaks the talent's primary boss-counter promise.
- **Suggested diff:**
```diff
--- a/Game/Source/WipeoutBuggy/TideTalents.cpp
+++ b/Game/Source/WipeoutBuggy/TideTalents.cpp
@@ -440,6 +440,7 @@
 				const float WasGrip = Grip;
 				Grip = 3.f;
 				Hurt(&T, *U, Spine, P * 3.7f);
+				if (U->Plan && U->GritFull < 1e8f && U->Health > 0.f) Break(*U);
 				Grip = WasGrip;
```

### 6. Freezer B4 (`Double damage`) & B5 (`Ice burst`) only apply to `Iced` surfers and drop off Boss/Large >80% of the time
- **Text:** `Game/Source/WipeoutBuggy/TideTowers.cpp:38` — B4: `"Frozen surfers take double damage from everything"`; B5: `"Frozen surfers explode into ice"`.
- **Code:** `TideAttack.cpp:156, 192` require `U.Iced > 0 && U.Held > 0` (`>= 2` for burst). `U.Iced` is only set by Freezer B3+ beam (`TideAttack.cpp:459-461`), `Absolute Zero` (`966`), `Glacier Express` (`TideLegends.cpp:365`), `Ice bucket` (`TideBag.cpp:48`), and Brrnard `Shatter snap` (`TideTalents.cpp:649`) — NOT by `Ice Age`, Brrnard `Cold snap`/`Snowplough`/`Deep freeze`, or `Snow Globe`/`Free Samples`. Moreover, Freezer B3 fires every `0.3s` (`TideAttack.cpp:26`) and calls `Hold(*First, .3f)` (`461`), which shrinks to `0.06s` on Bosses and `0.12s` on Large (`203-207`, further divided by `1 + Tired`); once `U.Held <= 0` (`TideRiders.cpp:330`), `U.Iced` resets to `0`, leaving B4/B5 inactive >80% of the time on Bosses and permanently off on `Roller`.
- **How to trigger:** Build a `0-5` Freezer targeting a Boss (or pair with `Ice Age`/Brrnard) and inspect `U.Held`/`U.Iced` between `0.3s` ticks.
- **Severity:** High — misleading synergy and weak uptime on Freezer's core Path B payoff.

### 7. `Kite fever` curse replaces four surfer types with Kites instead of "plain surfers bringing a kite"
- **Text:** `Game/Source/WipeoutBuggy/TideCurses.cpp:18` — `"Every fourth / third / second plain surfer brings a kite."`
- **Code:** `Game/Source/WipeoutBuggy/TideCurses.cpp:103-107`:
  `return R && (Type == Surfer || Type == Kid || Type == Rubber || Type == Noodles) && Turn % (5-R) == 0 ? int(Kite) : Type;`
  It replaces the surfer instead of adding an extra kite, applies to `Kid`, `Rubber`, and `Noodles` as well as `Surfer`, and keys off the wave's global spawn counter `Turn`.
- **How to trigger:** Take `Kite fever` in Endless on a `Kid`, `Rubber`, or `Noodles` wave and watch them turn into Kites instead of spawning alongside Kites.
- **Severity:** High — misstates both what changes (replacement vs addition) and which enemies are affected.
- **Suggested diff (text fix):**
```diff
--- a/Game/Source/WipeoutBuggy/TideCurses.cpp
+++ b/Game/Source/WipeoutBuggy/TideCurses.cpp
@@ -15,7 +15,7 @@
 		{ "Beach rent", "roof-tower", { "Each tower past the sixth costs 12 XP a wave.", "Each tower past the sixth costs 24 XP a wave.", "Each tower past the sixth costs 36 XP a wave." }, "Few towers, but big ones" },
 		{ "Good glue", "life-ring-8", { "Swim rings hold for 43% of the road.", "Swim rings hold for 56% of the road.", "Swim rings hold for 69% of the road." }, "Build close to the tank, or ram them" },
 		{ "Prima donna", "disco-ball", { "Your best tower sleeps for the first 12 seconds of a wave.", "Your best tower sleeps for the first 24 seconds of a wave.", "Your best tower sleeps for the first 36 seconds of a wave." }, "Max Volume wakes it, a second star helps" },
-		{ "Kite fever", "enemy-flyer", { "Every fourth plain surfer brings a kite.", "Every third plain surfer brings a kite.", "Every second plain surfer brings a kite." }, "Towers that reach up, and a fan" },
+		{ "Kite fever", "enemy-flyer", { "One in four basic surfers comes as a kite instead.", "One in three basic surfers comes as a kite instead.", "Half of all basic surfers come as kites instead." }, "Towers that reach up, and a fan" },
```

### 8. `Black ice` event announcement says `"one push and they fall"`, contradicting its own tip and code (`U.Slow > 0`)
- **Text:** `Game/Source/WipeoutBuggy/TideFarIslands.cpp:108` and `Game/Source/WipeoutBuggy/TideMaker.cpp:60` — `Soon`: `"The road will freeze! They slide, but one push and they fall."`; `Tip`: `"Slow them down and they land on their nose."`
- **Code:** `Game/Source/WipeoutBuggy/TideQuirks.cpp:315-322`:
  `if (U.Boss() || U.Away() || U.Is(Flies) || U.Slow <= 0 || ...) continue; Act.Done.push_back(U.Id); Hold(U, 1.6f);`
  Pushing (`Push()`) never triggers Black Ice; only slowing (`U.Slow > 0`) knocks surfers down.
- **How to trigger:** Play `Iceberg` (or a custom island with `Black ice`), build a pushing tower (`Giant fan`/`Ramp`/`Norbert`) with no slow towers, and observe no surfers falling during `Black ice`.
- **Severity:** High — sends players to build the wrong tower type before the wave starts.
- **Suggested diff:**
```diff
--- a/Game/Source/WipeoutBuggy/TideFarIslands.cpp
+++ b/Game/Source/WipeoutBuggy/TideFarIslands.cpp
@@ -105,7 +105,7 @@
 		case Far::Spring:
 			return { Happens::FleaMarket, "Flea market", "Flea market tomorrow! Everybody will stop at every stall.", "Three stalls, three stops. Aim there.", 3, 4, 10, 15 };
 		case Far::Iceberg:
-			return { Happens::BlackIce, "Black ice", "The road will freeze! They slide, but one push and they fall.", "Slow them down and they land on their nose.", 3, 4, 10, 12,
+			return { Happens::BlackIce, "Black ice", "The road will freeze! They slide, but one chill and they fall.", "Slow them down and they land on their nose.", 3, 4, 10, 12,
 				{}, 0, 0, 0, false, 0, 0, 0, 1.3f };
--- a/Game/Source/WipeoutBuggy/TideMaker.cpp
+++ b/Game/Source/WipeoutBuggy/TideMaker.cpp
@@ -57,7 +57,7 @@
 			{ Happens::Flood, "High water", "The water is rising. Every bridge will be under it!", "Nobody is fast on a wet bridge. Aim there.", 3, 4, 10, 18, {}, 0, 0, 0, false, 0, 0, 0, .42f, 1 },
 			{ Happens::Winds, "The wind turns", "The wind turns with every wave. Whoever has it behind them runs!", "Surfers into the wind crawl, so that road can wait.", 2, 1, 0, 1.e6f },
 			{ Happens::FleaMarket, "Flea market", "Flea market tomorrow! Everybody will stop at every stall.", "Three stalls, three stops. Aim there.", 3, 4, 10, 15 },
-			{ Happens::BlackIce, "Black ice", "The road will freeze! They slide, but one push and they fall.", "Slow them down and they land on their nose.", 3, 4, 10, 12, {}, 0, 0, 0, false, 0, 0, 0, 1.3f },
+			{ Happens::BlackIce, "Black ice", "The road will freeze! They slide, but one chill and they fall.", "Slow them down and they land on their nose.", 3, 4, 10, 12, {}, 0, 0, 0, false, 0, 0, 0, 1.3f },
```

### 9. `Task::Hands` job (`"Win without running anybody over with the car"`) only fails on car **kills**
- **Text:** `Game/Source/WipeoutBuggy/TideCareer.cpp:39` — `case Task::Hands: return "Win without running anybody over with the car" + On;`
- **Code:** `Game/Source/WipeoutBuggy/TideCareer.cpp:65` checks `Under(L.Rammed, 0);`. However, `Book.Rammed` is only incremented in `Game/Source/WipeoutBuggy/TideHeroes.cpp:662` inside `if (U.Health <= 0) { ++Book.Rammed; ... }`. Running over healthy surfers (dealing damage, knocking off swim rings, breaking boss moves) leaves `Book.Rammed == 0` as long as a tower deals the final hit.
- **How to trigger:** Play `Lazy River` / `Slippery Slope` / `Four Winds` / `Extension Cord` / `Lighthouse Point`, ram full-health heavy surfers or bosses to pop rings and damage them, let towers finish them, and win — the job succeeds.
- **Severity:** High — challenge rule does not enforce what it states.
- **Suggested diff (text fix, or track a separate `CarHits` counter if any ram should fail):**
```diff
--- a/Game/Source/WipeoutBuggy/TideCareer.cpp
+++ b/Game/Source/WipeoutBuggy/TideCareer.cpp
@@ -36,7 +36,7 @@
 		case Task::NoSea: return "Win without the Backwash" + On;
 		case Task::Small: return "Win without a tower past step 4" + On;
 		case Task::Quick: return "Win within " + std::to_string(J.Much) + " minutes on the island's clock" + On;
-		case Task::Hands: return "Win without running anybody over with the car" + On;
+		case Task::Hands: return "Win without beating anybody with the car" + On;
```

### 10. Island Maker `bBoxes` rule claims `"Everybody hides in a box"` while hiding only every fifth surfer
- **Text:** `Game/Source/WipeoutBuggy/TideMakerShow.cpp:652, 1104` — `TEXT("Everybody hides in a box")`.
- **Code:** `Game/Source/WipeoutBuggy/TideMakerPlay.cpp:198` sets `T.Boxes = Now.bBoxes;`, which feeds `Game/Source/WipeoutBuggy/TideRiders.cpp:70`: `if (Rule().Boxes && !U.Boss() && !U.Is(Stays) && U.Id%5 == 0) U.Boxed = 1;` — identical to `Special delivery` (`TideRules.cpp:21`: `"Every fifth surfer hides in a cardboard box."`), i.e. 20%, not 100%.
- **How to trigger:** Enable `"Everybody hides in a box"` in the Island Maker Rules tab and start a wave; 4 out of 5 surfers arrive unboxed.
- **Severity:** High — 5x exaggeration on a custom-island rule toggle and share summary.
- **Suggested diff:**
```diff
--- a/Game/Source/WipeoutBuggy/TideMakerShow.cpp
+++ b/Game/Source/WipeoutBuggy/TideMakerShow.cpp
@@ -649,7 +649,7 @@
 		All.Add(FString::Printf(TEXT("%s: %s"), *Uni(Tide::DialOf(Tide::Dial(I)).Name), *(FChar::IsAlpha(Value[0]) ? Value.ToLower() : Value)));
 	if (What.bNonstop) All.Add(TEXT("No breaks between waves"));
-	if (What.bBoxes) All.Add(TEXT("Everybody hides in a box"));
+	if (What.bBoxes) All.Add(TEXT("Every fifth surfer hides in a box"));
@@ -1101,7 +1101,7 @@
 	static const FFlag Flags[] = {
 		{ TEXT("Nonstop"), TEXT("No breaks between waves"), TEXT("Without breaks the next wave comes whether you're ready or not."), &Tide::Draft::bNonstop },
-		{ TEXT("Boxes"), TEXT("Everybody hides in a box"), TEXT("In boxes they are hard to see for most towers."), &Tide::Draft::bBoxes },
+		{ TEXT("Boxes"), TEXT("Every fifth surfer hides in a box"), TEXT("In boxes they are hard to see for most towers."), &Tide::Draft::bBoxes },
```

### 11. Island selection card displays raw `Grades[Level].Lives`, ignoring `No mercy`, `Rubber duck`, and `Water tank`
- **Text:** `Game/Source/WipeoutBuggy/TideIslesPage.cpp:113` — `{ FString::FromInt(Tide::Grades[Level].Lives), TEXT("lives") }`.
- **Code:** Actual starting lives (`TideRules.cpp:156, 160` and `TideDefense.cpp:25`) are `Rule().Lives` (`1` when `No mercy` is chosen — compare `TideWeekShow.cpp:422` which properly checks `T.Lives ? T.Lives : Grades[...].Lives`), or `Grades[Level].Lives + (Rubber duck ? 2 : 0) + (Water tank ? 3 : 0)`.
- **How to trigger:** Select `Rule: No mercy` on any island (or unlock Rubber duck / Water tank) and read the lives number on the right-hand island plate.
- **Severity:** Medium — shows `20 lives` directly above `Rule: No mercy` (which starts at `1 life`).
- **Suggested diff:**
```diff
--- a/Game/Source/WipeoutBuggy/TideIslesPage.cpp
+++ b/Game/Source/WipeoutBuggy/TideIslesPage.cpp
@@ -110,7 +110,9 @@
 	else
 	{
 		for (int D = 0; D < Tide::Levels; ++D) if (!Dares(Island,D) && Level == D) Level = 2;
-		const TPair<FString,FString> Facts[] = { { FString::FromInt(Tide::WavesOn(Island,Level)), TEXT("waves") }, { FString::FromInt(Tide::Grades[Level].Lives), TEXT("lives") }, HighScore[Island] > 0 ? TPair<FString,FString>{ Number(HighScore[Island]), TEXT("best score") } : TPair<FString,FString>{ Farthest[Island][Level] > 0 ? FString::FromInt(Farthest[Island][Level]) : FString(), TEXT("waves at best") } };
+		const int ShowLives = Tide::Twists[Twist].Lives ? Tide::Twists[Twist].Lives
+			: Tide::Grades[Level].Lives + ((Taken() >> int(Tide::Gift::Duck) & 1) ? 2 : 0) + (Tide::Has(Improved(), Tide::TankBench, Tide::Gain::Lives) ? 3 : 0);
+		const TPair<FString,FString> Facts[] = { { FString::FromInt(Tide::WavesOn(Island,Level)), TEXT("waves") }, { FString::FromInt(ShowLives), ShowLives == 1 ? TEXT("life") : TEXT("lives") }, HighScore[Island] > 0 ? TPair<FString,FString>{ Number(HighScore[Island]), TEXT("best score") } : TPair<FString,FString>{ Farthest[Island][Level] > 0 ? FString::FromInt(Farthest[Island][Level]) : FString(), TEXT("waves at best") } };
```

### 12. Endless Bargain `"A bag of XP"` always prints raw `500 XP`, ignoring `Pay()` scaling
- **Text:** `Game/Source/WipeoutBuggy/TideCurseShow.cpp:45` — `FString::Printf(TEXT("%s XP, right now."), *Number(Tide::BagOfXp))`.
- **Code:** `Game/Source/WipeoutBuggy/TideRules.cpp:103` — `Coins += int(BagOfXp * std::max(.2f, Pay()));`. With `Pay cut` (`0.8x`), `Tip jar` (`1.12x`), or `Piggy bank` (`0.0x` -> clamped to `0.2x`), actual payout is `400`, `560`, or `100 XP`, not `500 XP`.
- **How to trigger:** Take all 24 prizes in Endless on a `Pay cut`, `Tip jar`, or `Piggy bank` run and pick `"A bag of XP"`.
- **Severity:** Medium — card displays the wrong XP reward right before the player picks a curse for it.
- **Suggested diff:**
```diff
--- a/Game/Source/WipeoutBuggy/TideCurseShow.cpp
+++ b/Game/Source/WipeoutBuggy/TideCurseShow.cpp
@@ -42,7 +42,7 @@
 		P.Circle(C,76,Teal,6,Ink);
 		P.Image(bPrize ? UTF8_TO_TCHAR(Tide::Rewards[Won].Art) : TEXT("xp-star"),C-FVector2f(62,62+4*FMath::Sin(Age*2.4f+float(I))),{124,124});
 		L::Snug(P,bPrize ? UTF8_TO_TCHAR(Tide::Rewards[Won].Name) : TEXT("A bag of XP"),{Middle,At.Y+184},Size.X-50,EFont::Sign,40,Mustard,EAlign::Center);
-		P.Wrapped(bPrize ? FString(UTF8_TO_TCHAR(Tide::Rewards[Won].Line)) : FString::Printf(TEXT("%s XP, right now."),*Number(Tide::BagOfXp)),{At.X+30,At.Y+238},Size.X-60,EFont::Bold,27,Cream,1.08f,EAlign::Center);
+		P.Wrapped(bPrize ? FString(UTF8_TO_TCHAR(Tide::Rewards[Won].Line)) : FString::Printf(TEXT("%s XP, right now."),*Number(int(Tide::BagOfXp * FMath::Max(.2f, Game.Pay())))),{At.X+30,At.Y+238},Size.X-60,EFont::Bold,27,Cream,1.08f,EAlign::Center);
```

### 13. Events plank counts Boss of the Week as `"done"` after any defeated attempt
- **Text:** `Game/Source/WipeoutBuggy/TideWeekShow.cpp:317-322` — `"N of 3 done"` / `"All three done"`.
- **Code:** Line 320 checks `(RecordOf(Regular, ThisWeek()) ? 1 : 0)`. `SaveShow()` (`TideWeekShow.cpp:118-120, 145-149`) writes a record to `Records[Regular]` as soon as `Mark > 0.0005f` (dealing >0.05% damage to Tier 1 before losing). Even a defeat with **0 of 5 tiers beaten** makes the Events plank claim the weekly boss is `"done"`.
- **How to trigger:** Start Boss of the Week, deal 1% damage to Tier 1, lose, and look at the `Events` plank on the islands screen.
- **Severity:** Medium — false completion counter on the main Tower Defense menu.
- **Suggested diff:**
```diff
--- a/Game/Source/WipeoutBuggy/TideWeekShow.cpp
+++ b/Game/Source/WipeoutBuggy/TideWeekShow.cpp
@@ -317,7 +317,8 @@
 FString FTideBoard::EventLine() const
 {
 	const FShowRecord* Trial = RecordOf(Trials,ThisTrial());
-	const int Done = (Beaten(Today()) ? 1 : 0) + (RecordOf(Regular,ThisWeek()) ? 1 : 0) + (Trial && Trial->Medal ? 1 : 0);
+	const FShowRecord* Boss = RecordOf(Regular,ThisWeek());
+	const int Done = (Beaten(Today()) ? 1 : 0) + (Boss && Boss->Mark >= float(Tide::GiantTiers) ? 1 : 0) + (Trial && Trial->Medal ? 1 : 0);
 	return Done == 3 ? FString(TEXT("All three done")) : FString::Printf(TEXT("%d of 3 done"),Done);
 }
```

### 14. Special square tooltip tells players `"No help for this tower"` when placing Clamantha on `ForXp` or combat squares
- **Text:** `Game/Source/WipeoutBuggy/TideCard.cpp:258` — `"No help for this tower"`.
- **Code:** `Game/Source/WipeoutBuggy/TideCard.cpp:236-241`:
  `if (Type == Tide::Volume || Type == Tide::Bank) return false; // they hurt nobody`
  While base `0-0` Clamantha doesn't attack, Path B (`Small print`, `The loan shark`, `Hostile Takeover`) **does** attack surfers (including flyers, `Kits[Bank].Air = true`, `TideTowers.cpp:24`) and receives `ForCrowds`, `ForStrong`, `ForFlyers`, `ForSlow`, and `ForXp` bonuses in `TideAttack.cpp:145-152, 181`. Meanwhile `Guides[Bank].Sign[0]` (`TideTowers.cpp:120`) explicitly gives Clamantha the `ForXp` badge, so players placing her on an XP square are falsely warned it won't help.
- **How to trigger:** Pick Clamantha from the tray and hover over a `ForXp` or `ForStrong` special square.
- **Severity:** Medium — directly contradicts Clamantha's own XP sign and Path B combat mechanics.

### 15. Ramp B6 (`Golden Boot`) pushes bosses only 40% back without saying so
- **Text:** `Game/Source/WipeoutBuggy/TideTowers.cpp:63` — `"Ability: kick the strongest up the entire road"` (compare Whirlpool B6 `Royal Flush` at line 58, which explicitly says `"bosses halfway"`).
- **Code:** `Game/Source/WipeoutBuggy/TideAttack.cpp:955, 1005` — `Top` always selects a boss first, and line 1005 does `Top->Along *= Top->Boss() ? .6f : 0.f;` (40% pushback).
- **How to trigger:** Trigger `Golden Boot` on a boss wave; the boss moves back only 40% of its progress.
- **Severity:** Medium — misleads players expecting a full boss reset.

### 16. Pinchy base attack says `"five times as much"`, actual ratio is `3.85x`
- **Text:** `Game/Source/WipeoutBuggy/TideHeroes.cpp:18` — `"Pinches one at a time. Every sixth pinch hurts five times as much."`
- **Code:** `Game/Source/WipeoutBuggy/TideHeroes.cpp:698` — `Hurt(&T,*First,Spine,P*(++T.Shots%6 == 0 ? 5.f : 1.3f));`. `5.0 / 1.3 = 3.85x` (`Ambush claw` at `TideTalents.cpp:441` adds `3.7 * P` onto `1.3 * P` = `5.0 * P`, also `3.85x`).
- **How to trigger:** Hire Pinchy and compare damage on shots 1–5 vs shot 6.
- **Severity:** Medium — clear numerical mismatch on a hero's signature passive.

### 17. Pinchy L9-1 (`Pinch parade`) splashes around the first 12 surfers in `All`, not around Snip snap's pinches
- **Text:** `Game/Source/WipeoutBuggy/TideTalents.cpp:83` — `"Snip snap splashes onto neighbours around each pinch."`
- **Code:** `Snip snap` (`TideHeroes.cpp:735`) picks 20 random surfers from `All`. `TalentAct` (`TideTalents.cpp:638-643`) ignores those 20 targets and instead loops over the first 12 entries of `All` (`if (++Splashes > 12) break;`).
- **How to trigger:** Cast `Snip snap` with `Pinch parade` when >20 surfers are alive.
- **Severity:** Medium — splashes happen on unrelated surfers.

### 18. Clamantha A6 (`Dividend Day`) caps at one free upgrade across all Clamanthas, and A4–A6 silently raise base rent
- **Text:** `Game/Source/WipeoutBuggy/TideTowers.cpp:100-101` — A1 `"Pays 26 XP"`, A2 `"Pays 30 XP..."`, A3 `"Pays 44 XP..."`, A4–A6 omit rent values; A6 `"Every wave one upgrade up to 700 XP is free"`. Upgrade card (`TideCard.cpp:456`) prints raw `Rent(W.A) > Rent(Then.A)`.
- **Code:** `TideAttack.cpp:1037, 1047, 1057` uses a single `bool bGift` across all towers (so a 2nd A6 Clamantha gives no second free upgrade). `TideTowers.cpp:127` sets `Rent = { 20, 26, 30, 44, 56, 72, 92 }`, silently more than doubling base rent across A4–A6; and the card preview `TideCard.cpp:456` ignores `Pay()`, the A2 wave bonus, and A5's 2x multiplier.
- **How to trigger:** Build two `6-0` Clamanthas and end a wave.
- **Severity:** Medium — players buying a second A6 Clamantha waste 1500 XP expecting a second free upgrade, and the Book hides A4–A6's rent increase.

### 19. Grand Landlord (`Crab` Legend) collects zero XP rent on non-boss waves
- **Text:** `Game/Source/WipeoutBuggy/TideLegends.cpp:49` — `"Collects rent from the biggest foes anywhere with a crushing snap."`
- **Code:** `Game/Source/WipeoutBuggy/TideLegends.cpp:663-667`: `if (Target.Boss() && !bCollectedRent && Pay() > 0.f) { Coins += int(std::lround(10.f * Pay())); bCollectedRent = true; }`. On all 36 non-boss waves of a 40-wave game, `Grand Landlord` collects `0 XP`.
- **How to trigger:** Ascend `Sublet` to `Grand Landlord` and watch `Coins` on any non-boss wave.
- **Severity:** Medium — contradicts `"Collects rent from the biggest foes anywhere"`.

### 20. `Bargain Bay` (`Quirk::Sale` & `Closing sale`) ignores merged mates, `LegendCost()`, and `Glue()`
- **Text:** `Game/Source/WipeoutBuggy/TideFarIslands.cpp:113, 132` and `TideMaker.cpp:62, 75` — `"Every wave another tower is half price, upgrades too."` / `"Closing sale! For a few seconds everything is half price."`
- **Code:** `TideAttack.cpp:250` only checks `if (Halved(T.Type)) T.Cheap *= .5f;` (ignoring `T.Mate.Type` on merged towers), so when the mate's tower kind is on sale neither half is discounted, while when the primary arm is on sale both halves are discounted. `LegendCost()` (`TideLegends.cpp:70-74`) and `Glue()` never check `Halved()`, even during `Closing sale`.
- **How to trigger:** Merge two towers on `Bargain Bay` and wait for `T.Mate.Type` to go on sale, or trigger `Closing sale` and check Legend/Merge prices.
- **Severity:** Medium — broken discount logic on merged towers and late-game upgrades.

### 21. `Gnorman` book entry says `"three waves of rest"` (actual is 2) and omits Boss of the Week immunity
- **Text:** `Game/Source/WipeoutBuggy/TideBook.cpp:170` — `"Unless a boss walks past... Then he needs three waves of rest."`
- **Code:** `Game/Source/WipeoutBuggy/TideDefense.h:270` (`Rest = 3`), `TideRiders.cpp:256, 258, 260` (`Gnome.Again = Wave + 3;`, `if (Wave < Gnome.Again) return;`, `if (U.Boss() && !U.Titan && ...)`). Hooking a boss on wave 10 sets `Again = 13`, so Gnorman only rests during waves 11 and 12 (**2** waves, active on wave 13 — confirmed by `TideCard.cpp:178`), and completely ignores Boss of the Week (`U.Titan`).
- **How to trigger:** Place Gnorman on wave 10 (he is ready again on wave 13) or in Boss of the Week (he never hooks the giant).
- **Severity:** Medium — off-by-one cooldown and undocumented boss-mode immunity.

### 22. Speed Trap merge (`Light + Guard`) skips flyers and caps fines at 8 surfers
- **Text:** `Game/Source/WipeoutBuggy/TideTowers.cpp:141` — `"NO RUNNING! Everyone stops and pays a fine."`
- **Code:** `Game/Source/WipeoutBuggy/TideAttack.cpp:894, 922` skips `U->Aloft()` (despite Lighthouse hitting air) and caps fines at `++Fines <= 8`.
- **How to trigger:** Trigger Speed Trap on a Kite wave or >8 surfers.
- **Severity:** Medium — unexpected air immunity and unstated XP cap.

### 23. Lifeguard base text says `"one by one"` while tackling 2 at once (contradicting A1 `"A third lifeguard"`)
- **Text:** `Game/Source/WipeoutBuggy/TideTowers.cpp:18, 114, 70`.
- **Code:** `Game/Source/WipeoutBuggy/TideAttack.cpp:629` — `const int Most = A >= 5 ? 6 : A >= 1 ? 3 : 2;`.
- **How to trigger:** Place a `0-0` Lifeguard on wave 1; it tackles 2 surfers per attack.
- **Severity:** Medium — direct contradiction visible on the tower's own upgrade card.
- **Suggested diff:**
```diff
--- a/Game/Source/WipeoutBuggy/TideTowers.cpp
+++ b/Game/Source/WipeoutBuggy/TideTowers.cpp
@@ -15,7 +15,7 @@
 		{ "Whirlpool", "whirlpool", "Spin cycle", "Plughole", "Pulls a group together into one wet heap.", 105, 205, 2.5f, 13, Water, false },
 		{ "Ramp tower", "ramp", "Stunt show", "Kickboxer", "Heavy coconuts knock one surfer back.", 80, 205, 1.15f, 27, Blow, false },
 		{ "Lighthouse", "lighthouse", "Searchlight", "Lookout", "Burns from far away and sees what others can't.", 110, 290, 1.5f, 14, Heat, true },
-		{ "Lifeguard", "lifeguard", "Patrol", "Rescue", "Tackles runners one by one and patches up the tank.", 95, 190, 1.4f, 13, Blow, false },
+		{ "Lifeguard", "lifeguard", "Patrol", "Rescue", "Two lifeguards tackle runners and patch up the tank.", 95, 190, 1.4f, 13, Blow, false },
@@ -111,7 +111,7 @@
 		{ "Kicks heavy coconuts. Each hits one surfer hard and knocks them back.", { "Burning coconuts and more shots", "Harder kicks, farther away" }, { ForCrowds, ForStrong }, { NoSign, ForFar } },
 		{ "Burns from far away, kites even more. Sees the ones who hide.", { "Hotter light and more beams", "Helps towers nearby see and reach farther" }, { ForCrowds, ForHelp }, { ForFar, ForFar } },
-		{ "Tackles runners one by one, and repairs the tank after each wave.", { "More and stronger lifeguards", "Stops groups and saves the tank" }, { ForCrowds, ForSlow }, { NoSign, ForHelp } },
+		{ "Two lifeguards tackle runners, and repair the tank after each wave.", { "More and stronger lifeguards", "Stops groups and saves the tank" }, { ForCrowds, ForSlow }, { NoSign, ForHelp } },
```

### 24. Ramp B5 (`Heavy bowling`) says `"hit twice as hard"`, actual bowling splash is `1.58x` and `2x` only hits `Large` directly
- **Text:** `Game/Source/WipeoutBuggy/TideTowers.cpp:63` — `"Kicks the big ones too, and they hit twice as hard"`.
- **Code:** `Game/Source/WipeoutBuggy/TideAttack.cpp:598-600` — direct hit is `2.f` only when `U->Is(Large)`, while bowling splash behind is `P * (B >= 5 ? 1.5f : .95f)` (`1.58x`, not `2x`).
- **How to trigger:** Compare `0-4` vs `0-5` Ramp tower bowling splash damage.
- **Severity:** Medium — numerical mismatch.

### 25. Cardboard sneak says `"Water and wind ruin it"`, but Fan A6 and 3 of 4 Fan merges don't reveal it
- **Text:** `Game/Source/WipeoutBuggy/TideRiders.cpp:20` — `"Towers don't see him in his box. Water and wind ruin it, a lighthouse sees through it."`
- **Code:** Fan A6 `Big gust` (`TideAttack.cpp:967`) and `Snow Globe` (`915`), `Bad Hair Day` (`918`), `Wacky Walter` (`919`) deal `Wind` damage without setting `U->Shown = 1.e6f`, and `Visitors[Sneak].Weak` is only `Water`, not `Water | Wind`.
- **How to trigger:** Hit a boxed `Cardboard sneak` with Fan A6 or any of those three merges; it stays hidden.
- **Severity:** Medium — violates an explicit codex counter rule.
- **Suggested diff:** Set `U->Shown = 1.e6f;` in `TideAttack.cpp:915, 918, 919, 967`.

### 26. Norbert A6 (`Spaghetti Junction`) freezes directly (bypassing `Hold()`) and adds an undocumented `+50%` debuff
- **Text:** `Game/Source/WipeoutBuggy/TideTowers.cpp:96` — `"Ability: everyone in reach goes round in circles"`.
- **Code:** `Game/Source/WipeoutBuggy/TideAttack.cpp:1019` — directly sets `U->Held = std::max(U->Held, U->Boss() ? 1.f : 5.f); Weaken(*U, 6, .5f);` with zero pushback, bypassing `Roller`/`Chain`/`Curse::Coffee` immunities.
- **How to trigger:** Cast `Spaghetti Junction` on `Tire roller` or `Chain surfer`.
- **Severity:** Medium — hidden `+50%` vulnerability and immunity bypass.

### 27. Water Cannon B5 (`Sharpshooter`) & Lightning B5 (`Overload`) don't switch to `Aim::Strong` when merged
- **Text:** `Game/Source/WipeoutBuggy/TideTowers.cpp:33, 48`.
- **Code:** `Game/Source/WipeoutBuggy/TideTowers.cpp:244` guards `T.Prefer = Aim::Strong` with `T.Merge < 0`.
- **How to trigger:** Merge a `0-4` Cannon or Lightning and upgrade to B5; `Prefer` stays `Aim::First`.
- **Severity:** Medium — silent mismatch between merged and unmerged towers.

### 28. Nana Nitro L6-1 (`Spare handbag`) skips flyers and ignores surfers past `1.45 * Reach`
- **Text:** `Game/Source/WipeoutBuggy/TideTalents.cpp:19` — `"Flings a second bag at the surfer closest to the tank."`
- **Code:** `Game/Source/WipeoutBuggy/TideTalents.cpp:351-354` only searches `Near(T.Pos, Reach * 1.45f)` and skips `U->Aloft()` despite `Cast[0].Air = true`.
- **How to trigger:** Let a Kite or distant surfer approach the tank while Nana fights near the shore.
- **Severity:** Medium — misses the actual closest surfer to the tank.

### 29. Decoy A5 (`Souvenir shop`) & Bug Zapper don't stack with each other, and Beachcomber drops `U.Purse` on steal
- **Text:** `Game/Source/WipeoutBuggy/TideTowers.cpp:51, 139`.
- **Code:** `TideAttack.cpp:551, 920` both guard with `if (!U->Purse)`; and `TideRiders.cpp:527-528` only steals `Drop` into `F.Purse`, discarding `U.Purse` whenever `bStolen` is true.
- **How to trigger:** Tag a surfer with Bug Zapper then Decoy A5, or kill a tagged surfer within 135 units of a Beachcomber.
- **Severity:** Medium — lost bonus XP.

### 30. `Ice bucket` Beach Bag helper only freezes bosses for `1.2 s` and secretly applies `U.Iced = 1` (double damage)
- **Text:** `Game/Source/WipeoutBuggy/TideBag.cpp:12` — `"Everybody on the island freezes for 4 seconds."`
- **Code:** `Game/Source/WipeoutBuggy/TideBag.cpp:48` — `U.Held = std::max(U.Held, U.Boss() ? 1.2f : 4.f); U.Iced = std::max(U.Iced, 1);`. *(Distinct from `review-tide-rules-and-saves.md` #17, which covered bypassing `Hold()`.)* Setting `U.Iced = 1` doubles all damage dealt to every frozen surfer (`TideAttack.cpp:156`), completely unmentioned in the description.
- **How to trigger:** Use `Ice bucket` on a boss wave and observe 1.2 s boss freeze and 2x damage on all frozen surfers.
- **Severity:** Medium — major hidden damage multiplier and unstated boss cap.

### 31. `Spring Cleaning` (`Quirk::Junk`) only clears junk during a wave and silently pays `60 * Pay()` XP
- **Text:** `Game/Source/WipeoutBuggy/TideFarIslands.cpp:129` — `"Your driver clears junk by standing next to it."`
- **Code:** `Game/Source/WipeoutBuggy/TideQuirks.cpp:212-223`, `TideQuirks.h:39-40` — gated on `State == Phase::Running`, taking `20 s` of wave time and awarding `60 * Pay()` XP.
- **How to trigger:** Park the driver beside a junk heap between waves; progress stays at 0% until a wave starts. *(Note: the refusal toast at `TideBoard.cpp:713` does say `"during a wave"`, but the island rule text on the island screen omits it.)*
- **Severity:** Medium — confuses players trying to clear a spot before wave 1.

### 32. `Union rules` curse ignores `T.Mate.Type` on merged towers
- **Text:** `Game/Source/WipeoutBuggy/TideCurses.cpp:9` — `"From the fourth / third / second tower of a kind on, they work half as fast."`
- **Code:** `Game/Source/WipeoutBuggy/TideCurses.cpp:133` — `if (T.Star < 0 && ++Of[T.Type] > 4-Union) T.Fast *= .5f;`. Only `T.Type` is counted; the second half of a merged tower (`T.Mate.Type`) never increments `Of[]` or triggers the penalty.
- **How to trigger:** Under `Union rules III`, build a `Freezer` and merge another `Freezer` into `Slushie Machine` (`Cannon` is `T.Type`, `Ice` is `T.Mate.Type`); neither tower is penalized for sharing `Ice`.
- **Severity:** Medium — loophole that contradicts the curse's wording.

### 33. 2D pop floating XP text (`+N`) always prints base `Bounty`, ignoring all XP modifiers and thefts
- **Text:** `Game/Source/WipeoutBuggy/TidePaint.cpp:330` — `FString::Printf(TEXT("+%d"), Tide::Visitors[FX.Type].Bounty)`.
- **Code:** `Game/Source/WipeoutBuggy/TideRiders.cpp:523-529` computes actual XP using `Pay()`, `Worth(Way, Along)` (`0.5x`/`3x` on `Gold Mile`), `Feast`, `U.Purse`, and `0` when stolen by `Beachcomber` or in `Piggy bank`.
- **How to trigger:** Play `Piggy bank` or `Gold Mile` in 2D/browser mode; surfers pop `+3` while `Coins` gains `0`, `2`, or `9`.
- **Severity:** Medium — misleading live economy feedback.

### 34. `Toll gates` race spoil secretly pops swim rings, reveals hidden boxes, and zaps flyers
- **Text:** `Game/Source/WipeoutBuggy/TideRace.cpp:11`, `TideRaceShow.cpp:18` — `"The gates stay up for the next wave and zap whoever walks through"`.
- **Code:** `Game/Source/WipeoutBuggy/TideRace.cpp:249-256` sets `U.Shown = std::max(U.Shown, 2.f); U.Floats = false;` and has no `!U.Aloft()` filter.
- **How to trigger:** Win a `Toll gates` race before a wave with boxed surfers or flyers and watch swim rings pop and boxes open on gate crossing.
- **Severity:** Medium — major undocumented bonus effects (especially instant swim-ring removal on every surfer).

### 35. Island Maker `bPure` rule summary omits that prizes and between-wave races are also disabled
- **Text:** `Game/Source/WipeoutBuggy/TideMakerShow.cpp:653, 1105` — `"No crates, no backwash, no selling and no lives back."` (summary: `"No crates, no backwash, no selling"`).
- **Code:** `TideMakerPlay.cpp:198` sets `T.Pure = Now.bPure;`, which also disables prizes (`TideRules.cpp:77`) and between-wave races (`TideRace.cpp:102`).
- **How to trigger:** Enable `"No help at all"` in Island Maker and play past wave 3/5; neither races nor prizes appear.
- **Severity:** Medium — omits two major mechanics disabled by the toggle.

### 36–53. Lower-Severity Contradictions
- **#36 National Grid (`TideLegends.cpp:41` vs `415-422`):** Says `"across every wet and heavy surfer"`, caps at the top 10 highest-scored surfers (including dry/light ones if <= 10 exist).
- **#37 Main Attraction (`TideLegends.cpp:42` vs `473`):** Says `"drops gold"` instead of `"drops XP"`.
- **#38 Ramp A4 `Ooooh!` (`TideTowers.cpp:61` vs `TideAttack.cpp:602`):** Says `"makes everyone stop and stare"`, only stuns ground surfers within Ramp's own `Reach`.
- **#39 Professor Puddle L6-0 `Double suds` (`TideTalents.cpp:63` vs `418`):** Says `"holds the crowd"`, capped at 3 surfers (`++HeldN <= 3`).
- **#40 Lifeguard B4 `Life jackets` (`TideTowers.cpp:73` vs `TideAttack.cpp:1043`):** Silently adds a third `+1` tank life repair after each wave (`1 + (B>=1) + (B>=4)`).
- **#41 Nana Nitro L9-0 `Tea break` (`TideTalents.cpp:22` vs `565-569`):** Silently trims `10 s` off Full throttle's cooldown (`58 s -> 48 s`).
- **#42 Nana Nitro L3-1 `Front porch` (`TideTalents.cpp:15` vs `711-716, 779-780`):** Says `"guards nearby towers from sleep and bosses"`; grants `Steady` plus an undocumented `+18%` damage vs Bosses & Large.
- **#43 Scaredy Crow L3-1 `Lookout post` (`TideTalents.cpp:105` vs `496, 740-746`):** Only grants `+10%` range (`Far *= 1.1f`) for `"shoots far"`, and only strips `Unseen` on targets Crow hits (nearby towers do get `Sight = true` while parked).
- **#44 Kevin L9-0 `Temp cover` (`TideTalents.cpp:142` vs `695-696`):** Says `"shaves a quarter off the other's wait"`, actually multiplies *remaining* wait by `0.75f` instead of subtracting 25% of full cooldown.
- **#45 Kevin L6-1 `Read the manual` (`TideTalents.cpp:139` vs `199-202`):** Says `"Ramming teaches Kevin faster and shakes off hitchhikers"`, but shaking off hitchhikers only requires driving (`abs(Pace) >= 120`).
- **#46 Board giant (`TideRiders.cpp:36, 51` vs `TideRiders.cpp:171`, `TideAttack.cpp:160`):** Says `"Hit him hard while he lifts the board, and he drops it"`, but breaking `Smash` only drops his shield for `2.6 s` (`U.Soft = 2.6f`).
- **#47 Planet Gouda `Inhale` (`TideRiders.cpp:41, 59` vs `210-215`):** Says `"She eats surfers to mend it"`, but even with 0 nearby surfers (`N == 0`), `Inhale` still restores `+6` to `U.Ring`.
- **#48 Lighthouse B1/B2 aura reach (`TideTowers.cpp:67-68` vs `TideAttack.cpp:281, 1007`):** `Support()` uses `Reach - 90` for Lighthouse's B1/B2 auras, shorter than its visible range circle and shorter than B5 `Foghorn` (full `Reach`).
- **#49 `Iceberg` `Quirk::Floes` (`TideFarIslands.cpp:130` vs `TideQuirks.h:42`, `TideQuirks.cpp:149`):** Says `"Every five waves a floe drifts off"`, but the first floe drifts off after wave **4** (`FloeFirst = 4`, then 9, 14, 19, 24, 29; 6 floes total).
- **#50 `Four Winds` `Happens::Winds` (`TideEvents.cpp:32`, `TideMaker.cpp:58` vs `TideEvents.cpp:32, 65`):** Says `"The wind turns with every wave"`, skips Wave 1 (`First = 2`).
- **#51 Crate Hurry toast, `Cheering towers` spoil & `Beacon` quirk vs Hero (`TideBoard.cpp:452`, `TideRace.cpp:12`, `TideFarIslands.cpp:131` vs `TideHeroes.cpp:552`, `TideRace.cpp:239`, `TideQuirks.cpp:233`):** All say `"every tower"` / `"towers"` hurry, but skip the Hero (`T.Star < 0`), unlike `Applause` and `Fizzy drinks`.
- **#52 `Ready` workshop gain (`TideCareer.cpp:94` vs `TideAttack.cpp:1027, 1054`):** Says `"ready every wave and a third sooner"`, actually `35%` sooner (`0.65f`) and does not reset between waves in `No breaks` mode (`if (bQuiet)`).
- **#53 `Singing fish` souvenir (`TideRules.cpp:40` vs `TideRules.cpp:161`, `TideCareer.cpp:105`):** Says `"The Backwash starts half full"`, hardcodes `Charge = 15` instead of `SeaAt() / 2`.
