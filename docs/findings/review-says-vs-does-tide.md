# Tower Defense "Says vs Does" Review (by Reading)

**Branch:** `vm/review-says-vs-does-tide` (from `origin/claude/project-thread-4cjhg6` at `f417623b9`).
**Scope:** Numbers and texts that contradict each other in Tower Defense (`Game/Source/WipeoutBuggy/Tide*.cpp`, `Tide*.h`, `MenuTide*.cpp`; note there are no `data/tide_*.csv` files on `f417623b9` — all Tower Defense tables live in C++).
**Already-reported items omitted:** Findings already listed in `origin/vm/review-tide-rules-and-saves` (`review-tide-rules-and-saves.md`), `origin/vm/review-tide-menus` (`review-tide-menus.md`), `origin/vm/review-tide-islands` (`review-tide-islands.md`), and `origin/vm/review-all-texts` (`review-all-texts.md`, Part 2) are excluded.

**Read so far (Checkpoint 1 — Parts 1 & 2):**
- Towers, upgrades, merges & combat: `TideDefense.h`, `TideDefense.cpp`, `TideTowers.cpp`, `TideAttack.cpp`, `TideMergeShow.cpp`.
- Heroes, talents & legends: `TideHeroes.cpp`, `TideTalents.h`, `TideTalents.cpp`, `TideTalentShow.cpp`, `TideLegends.h`, `TideLegends.cpp`, `TideLegendShow.cpp`.
- Riders & waves: `TideRiders.cpp`, `TideWaves.cpp`.

**Not read yet (upcoming checkpoints):**
- Part 3: Islands, quirks & events (`TideIslands.*`, `TideMoreIslands.*`, `TideFarIslands.*`, `TideQuirks.*`, `TideEvents.*`, `TideCourses.cpp`).
- Part 4: Rules, prizes, souvenirs, curses, bag, career, keepsakes, stones, week, races & school (`TideRules.cpp`, `TideCurses.*`, `TideBag.*`, `TideCareer.*`, `TideKeepsake.cpp`, `TideStones.*`, `TideWeek.*`, `TideRace.*`, `TideSchool.cpp`, `TidePlays.*`).
- Part 5: UI cards, book, shelf, board, menus & maker (`TideCard.cpp`, `TideBook.cpp`, `TideShelf.cpp`, `TideBoard.cpp`, `TidePaint.cpp`, `TidePages.cpp`, `TideIslesPage.cpp`, `TideAside.cpp`, `TideClub.cpp`, `MenuTide*.cpp`, `TideMaker*.cpp`, `Tide*Show.cpp`).

---

## Summary Table (One Row per Contradiction)

| # | Severity | Subject | What the Text Says | What the Code / Table Actually Does | Text Location | Code Location |
|---|---|---|---|---|---|---|
| 1 | High | Auntie Ouch A6 (`School's Out`) | `"Ability: the whole school rolls up every road"` (Path A, independent of Path B) | `Sweep` hardcodes `Rank = 6`; `StepThings`/`Move` decode `B = Rank % 16 = 6 >= 5`, secretly granting all Path B perks (B2 slow, B4 +7%/hit ramp, B5 armour strip & `2x` vs Large/Boss) even at `B == 0` | `TideTowers.cpp:81` | `TideAttack.cpp:1015, 960, 771-775, 860-864` |
| 2 | High | Kevin L3-1 (`Shadowing`) | `"Parked beside a tower, copies sight and air and helps it."` | Copies `T.High` (air targeting), which is a complete no-op because Kevin already has `Cast[8].Air = true` and `Kits[Kinds].Air = true`, so `Can()` always lets him hit flyers | `TideTalents.cpp:135` | `TideTalents.cpp:751-766`, `TideHeroes.cpp:26`, `TideTowers.cpp:25`, `TideAttack.cpp:68` |
| 3 | High | Tank Topps A6 (`Home Game`) | A5 `"The next one puts on a dropped shirt"`, A6 `"Ability: a shirt for everyone in reach"` | Hardcodes `U->Team = 1` (drops A5 `Hand-me-downs` bit `2` even though A5 is a prerequisite, and drops B5 `Trophy cabinet` bit `4`), ignores B1/B2/A2 upgrades, and converts `Large` surfers even without B4 `Size XXXL` | `TideTowers.cpp:91` | `TideAttack.cpp:1017` |
| 4 | High | Pinchy L3-1 (`Ambush claw`) | `"Parked, every fourth pinch is big and breaks boss moves."` | Triggers on `Shots % 4 == 0` in addition to the base `Shots % 6 == 0` (pinches 4, 6, 8, 12 — not every 4th), and never calls `Break(*U)` — only sets `Grip = 3` (cannot break a boss move unless the hit alone drains `Grit`) | `TideTalents.cpp:75` | `TideTalents.cpp:436-451`, `TideHeroes.cpp:698` |
| 5 | High | Freezer B4/B5 (`Double damage` / `Ice burst`) | `"Frozen surfers take double damage from everything"` / `"Frozen surfers explode into ice"` | Only applies to surfers tagged `Iced` by Freezer B3's own single beam (`Iced = 1/2`), `Absolute Zero`, `Glacier Express`, or Brrnard `Shatter snap` — NOT other frozen/held surfers; and on Boss/Large, B3's `0.3s` beam only `Hold`s for `0.06s`/`0.12s` (further shrunk by `Tired`), so `U.Held <= 0` most of the time and B4/B5 rarely trigger on them | `TideTowers.cpp:38` | `TideAttack.cpp:156, 192, 459-461, 200-209` |
| 6 | Medium | Ramp B6 (`Golden Boot`) | `"Ability: kick the strongest up the entire road"` | Pushes bosses only **40%** back (`Top->Along *= Top->Boss() ? .6f : 0.f`), never mentioning the boss cap (unlike Whirlpool `Royal Flush`'s `"bosses halfway"`), and `Top` always prioritizes bosses | `TideTowers.cpp:63` | `TideAttack.cpp:955, 1005` |
| 7 | Medium | Pinchy base attack | `"Every sixth pinch hurts five times as much."` | Normal pinch deals `P * 1.3f`, 6th pinch deals `P * 5.f` — ratio is **3.85x**, not 5x (same for `Ambush claw`, which adds `3.7 * P` onto `1.3 * P`) | `TideHeroes.cpp:18` | `TideHeroes.cpp:698`, `TideTalents.cpp:441` |
| 8 | Medium | Pinchy L9-1 (`Pinch parade`) | `"Snip snap splashes onto neighbours around each pinch."` | Ignores which surfers Snip snap actually pinched and instead splashes around the first 12 alive surfers in `All` | `TideTalents.cpp:83` | `TideTalents.cpp:638-643`, `TideHeroes.cpp:735` |
| 9 | Medium | Clamantha A6 (`Dividend Day`) & A4-A6 wave rent | `"Every wave one upgrade up to 700 XP is free"`; A4-A6 do not mention higher rent | Multiple A6 Clamanthas only grant **one** free upgrade total (`bool bGift`), not one per tower; and A4/A5/A6 silently raise base wave rent from `44` to `56`, `72`, and `92 XP` | `TideTowers.cpp:100-101` | `TideAttack.cpp:1037, 1046-1047, 1057-1063`, `TideTowers.cpp:127` |
| 10 | Medium | Grand Landlord (`Crab` Legend) | `"Collects rent from the biggest foes anywhere with a crushing snap."` | Only collects XP rent if one of the 4 pinched targets is a **Boss** (`Target.Boss() && !bCollectedRent`), paying `0 XP` on all non-boss waves | `TideLegends.cpp:49` | `TideLegends.cpp:663-667` |
| 11 | Medium | Speed Trap merge (`Light + Guard`) | `"NO RUNNING! Everyone stops and pays a fine."` | Flyers are completely skipped (`if (U->Aloft()) break`) even though Lighthouse hits air, and fines are capped at 8 surfers (`if (++Fines <= 8)`) | `TideTowers.cpp:141` | `TideAttack.cpp:894, 922` |
| 12 | Medium | Lifeguard base & A1 (`Double shift`) | Base: `"Tackles runners one by one"`; A1: `"A third lifeguard"` | Base Lifeguard actually tackles **2** runners at once (`A >= 5 ? 6 : A >= 1 ? 3 : 2`); base text contradicts both the code and A1 | `TideTowers.cpp:18, 114, 70` | `TideAttack.cpp:629` |
| 13 | Medium | Ramp B5 (`Heavy bowling`) | `"Kicks the big ones too, and they hit twice as hard"` | Direct hit is `2x` only on `Large` (not Bosses); bowling splash on surfers behind rises from `0.95x` to `1.5x` (**1.58x**, not 2x) | `TideTowers.cpp:63` | `TideAttack.cpp:598-600` |
| 14 | Medium | Cardboard sneak vs Wind | `"Towers don't see him in his box. Water and wind ruin it, a lighthouse sees through it."` | Fan `A6` (`Big gust`) and 3 of 4 Fan merges (`Snow Globe`, `Bad Hair Day`, `Wacky Walter`) deal `Wind` damage without setting `U->Shown` (box stays intact); `Sneak` is only weak to `Water`, not `Wind` | `TideRiders.cpp:20` | `TideAttack.cpp:967, 915, 918, 919` |
| 15 | Medium | Norbert A6 (`Spaghetti Junction`) | `"Ability: everyone in reach goes round in circles"` | Applies zero pushback/looping; instead directly freezes `U->Held = 5s` (1s Boss, bypassing `Hold()` / `Roller` / `Curse::Coffee`) and adds an undocumented `+50%` vulnerability (`Weaken 6s, 0.5f`) | `TideTowers.cpp:96` | `TideAttack.cpp:1019` |
| 16 | Medium | Water Cannon B5 & Lightning B5 (when merged) | `"huge hits on the strongest"` / `"The bolt goes for the strongest"` | Upgrading to B5 only auto-switches `Prefer` to `Aim::Strong` when `T.Merge < 0`; merged towers stay on their old targeting mode | `TideTowers.cpp:33, 48` | `TideTowers.cpp:244` |
| 17 | Medium | Nana Nitro L6-1 (`Spare handbag`) | `"Flings a second bag at the surfer closest to the tank."` | Only searches within `1.45 * Reach` of Nana and skips flying surfers (`U.Aloft()`), even though Nana hits flyers with her main attack | `TideTalents.cpp:19` | `TideTalents.cpp:351-354`, `TideHeroes.cpp:10` |
| 18 | Medium | Decoy A5 (`Souvenir shop`) & Bug Zapper + Beachcomber | `"Fans pay 2 XP extra"` / `"One XP extra for each"` | Both check `if (!U->Purse)` so they never stack with each other; and if a Beachcomber pockets a surfer's drop, `U.Purse` is dropped instead of added to `F.Purse` | `TideTowers.cpp:51, 139` | `TideAttack.cpp:551, 920`, `TideRiders.cpp:527-528` |
| 19 | Low | National Grid (`Zap` Legend) | `"Chains ten thousand volts across every wet and heavy surfer."` | Caps at the top **10** highest-scored surfers (`std::min<size_t>(10, Ranked.size())`), hitting dry/light surfers if fewer than 10 exist and skipping wet/heavy ones past the 10th | `TideLegends.cpp:41` | `TideLegends.cpp:415-422` |
| 20 | Low | Main Attraction (`Decoy` Legend) | `"...the crowd piles in, burns and drops gold."` | Tower Defense uses **XP**, not gold (sets `Target->Purse = 4` XP) | `TideLegends.cpp:42` | `TideLegends.cpp:473` |
| 21 | Low | Ramp A4 (`Ooooh!`) | `"Every fifth shot makes everyone stop and stare"` | Only stuns ground surfers within the Ramp tower's own `Reach` (`Group(T.Pos, Reach)`), not everyone on the road | `TideTowers.cpp:61` | `TideAttack.cpp:602` |
| 22 | Low | Professor Puddle L6-0 (`Double suds`) | `"Every second bubble bursts twice and holds the crowd."` | Holds at most **3** surfers per burst (`if (++HeldN <= 3)`), not the whole crowd | `TideTalents.cpp:63` | `TideTalents.cpp:418` |
| 23 | Low | Lifeguard B4 (`Life jackets`) | `"Towers nearby can't be put out of action"` | Silently adds a third `+1` tank life repair after each wave (`1 + (B>=1) + (B>=4)`) without mentioning it | `TideTowers.cpp:73` | `TideAttack.cpp:1043` |
| 24 | Low | Nana Nitro L9-0 (`Tea break`) | `"Full throttle wakes every tower and opens suitcases."` | Also silently reduces Full throttle's cooldown by `10 s` (`T.Ready -= 10.f`, from `58 s` to `48 s`) | `TideTalents.cpp:22` | `TideTalents.cpp:565-569` |
| 25 | Low | Nana Nitro L3-1 (`Front porch`) | `"Parked, Nana guards nearby towers from sleep and bosses."` | Grants `Steady` (blocks sleep/suitcases) plus an undocumented `+18%` damage bonus vs Bosses & Large, rather than blocking other boss effects | `TideTalents.cpp:15` | `TideTalents.cpp:711-716, 779-780` |
| 26 | Low | Scaredy Crow L3-1 (`Lookout post`) | `"Parked, spots hidden boxes for nearby towers and shoots far."` | Only grants `+10%` range (`Far *= 1.1f`) and only reveals `Unseen()` boxes on targets when Crow fires (`TalentShine`), though nearby towers do get `Sight = true` while parked | `TideTalents.cpp:105` | `TideTalents.cpp:496, 740-746` |
| 27 | Low | Kevin L9-0 (`Temp cover`) | `"Using either trick shaves a quarter off the other's wait."` | Multiplies the **remaining** cooldown by `0.75f`, not a quarter of the full cooldown (shaves nothing if ready, and very little if nearly ready) | `TideTalents.cpp:142` | `TideTalents.cpp:695-696` |
| 28 | Low | Kevin L6-1 (`Read the manual`) | `"Ramming teaches Kevin faster and shakes off hitchhikers."` | Shaking off hitchhikers triggers merely by **driving** (`abs(Pace) >= 120`), no ramming required | `TideTalents.cpp:139` | `TideTalents.cpp:199-202` |
| 29 | Low | Board giant (`Giant` boss) | `"Hit him hard while he lifts the board, and he drops it."` | Breaking `Smash` only sets `U.Soft = 2.6f`; after 2.6 s the frontal shield is back up (unlike Planet Gouda's `Inhale` break which zeroes `Ring`) | `TideRiders.cpp:36, 51` | `TideRiders.cpp:171`, `TideAttack.cpp:160` |
| 30 | Low | Planet Gouda (`Inhale` stunt) | `"She eats surfers to mend it, unless you stop her."` | Even if zero surfers are within `MarkWide` (`N == 0`), `Inhale` still adds `+6` to `U.Ring` (`+ 6 + N*6`) | `TideRiders.cpp:41, 59` | `TideRiders.cpp:210-215` |
| 31 | Low | Lighthouse B1/B2 aura reach | `"Towers nearby reach farther"` / `"Towers nearby see hidden surfers"` | `Support()` subtracts `90` from Lighthouse's reach (`R = Reach - 90`), so its B1/B2 aura is 90 units shorter than its displayed circle and shorter than B5 `Foghorn` (which uses full `Reach`) | `TideTowers.cpp:67-68` | `TideAttack.cpp:281, 1007` |

---

## Detailed Findings (Parts 1 & 2, Worst First)

### 1. Auntie Ouch A6 (`School's Out`) silently grants all Path B perks (B2 slow, B4 ramp, B5 armour strip & 2x Large/Boss)
- **Text:** `Game/Source/WipeoutBuggy/TideTowers.cpp:81` — `{ "School's Out", "Ability: the whole school rolls up every road", 35 }`
- **Code:** `Game/Source/WipeoutBuggy/TideAttack.cpp:1015` calls `Sweep(Item::Urchin,40,7*M,260,4);`. `Sweep` (`TideAttack.cpp:960`) passes `Rank = 6` (`Lay(T,What,R,Roads[R].Length-20-I*150,12,Size,Hit,Pace,1000,6)`). When those rolling urchins hit surfers in `Move`/`StepThings` (`TideAttack.cpp:771-775`, `860-864`), `X.Rank` is decoded as `const int B = X.Rank % 16;`, giving `B = 6` regardless of the tower's actual Path B level (`W.B`). Because `B >= 5`, every rolling urchin from `School's Out` applies B2 slow (`Chill`), B4 `+7%`/hit ramp, and B5 armour strip (`U.Armour = 0`) plus `2x` damage to `Large` and `Boss` surfers even on a `6-0` Auntie Ouch.
- **How to trigger:** Upgrade Auntie Ouch to `6-0` (0 points in Path B), trigger `School's Out` on an armoured or boss wave, and inspect surfer armour/slow/damage.
- **Severity:** High — Path A's ability secretly includes the entire Path B upgrade tree, inflating its power against bosses and armoured crowds well beyond what the upgrade card says.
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

### 2. Kevin L3-1 (`Shadowing`) promises to copy air targeting, which does nothing because Kevin already hits flyers
- **Text:** `Game/Source/WipeoutBuggy/TideTalents.cpp:135` — `{ "Shadowing", "show-off", "Parked beside a tower, copies sight and air and helps it." }`
- **Code:** `Game/Source/WipeoutBuggy/TideTalents.cpp:751-766` sets `H.High = true;` when parked beside a tower with `Kits[Ally.Type].Air || Ally.High`. However, Kevin already has `Cast[8].Air = true` (`TideHeroes.cpp:26`) and all heroes have `T.Type == Kinds` with `Kits[Kinds].Air == true` (`TideTowers.cpp:25`). `Match::Can` (`TideAttack.cpp:68`) checks `(!U.Aloft() || Kits[W.Type].Air || T.High)`, which is already unconditionally true for flyers on Kevin.
- **How to trigger:** Hire Kevin, park him away from any air-capable tower on wave 5 (`Kite`), and observe that he already shoots flyers before picking `Shadowing`; picking `Shadowing` beside an air tower adds no air capability.
- **Severity:** High — half of a Level 3 talent's advertised benefit is a dead no-op.
- **Suggested diff (text fix, or give a real air bonus such as `+25%` vs flyers when copying air):**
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

### 3. Tank Topps A6 (`Home Game`) drops A5 (`Hand-me-downs`) and Path B upgrades, yet converts `Large` surfers without B4
- **Text:** `Game/Source/WipeoutBuggy/TideTowers.cpp:91` — A5: `"The next one puts on a dropped shirt"`, A6: `"Ability: a shirt for everyone in reach"`; B4 (`TideTowers.cpp:93`): `"Big surfers can join the team too"`; B5: `"Every wipeout adds time to the shirt"`.
- **Code:** `Game/Source/WipeoutBuggy/TideAttack.cpp:1017`:
  `for (Unit* U : In) if (!U->Boss() && !U->Is(Stays)) { U->Side = U->SideFull = 7.f/float(1+U->Worn); U->SideHit = 26*M; U->Team = 1; U->Burner = T.Id; U->Beat = 0; }`
  It hardcodes `U->Team = 1` (only A4 `Pompoms`), omitting bit `2` (`Hand-me-downs`, which is a prerequisite of A6!) and bit `4` (`Trophy cabinet` when cross-pathed `6-5` or merged). It also ignores B1/B2/A2 damage and duration scaling, while missing a `!U->Is(Large) || W.B >= 4` check so `6-0` converts `Large` surfers even without `Size XXXL`.
- **How to trigger:** Upgrade Tank Topps to `6-0`, trigger `Home Game` on a crowd with `Breaker`/`Carrier`, and watch shirts fail to pass on (`Hand-me-downs`) while `Large` surfers still get shirts.
- **Severity:** High — directly breaks an A5 prerequisite upgrade inside its own A6 capstone ability.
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

### 4. Pinchy L3-1 (`Ambush claw`) fires on pinches 4, 6, 8, 12 and never directly breaks boss moves
- **Text:** `Game/Source/WipeoutBuggy/TideTalents.cpp:75` — `{ "Ambush claw", "cactus-hug", "Parked, every fourth pinch is big and breaks boss moves." }`
- **Code:** Base Pinchy (`TideHeroes.cpp:698`) already fires a big pinch whenever `T.Shots % 6 == 0`. `TalentShine` (`TideTalents.cpp:436-451`) adds a *second* check for `T.Shots % 4 == 0 && T.Shots % 6 != 0`, so parked Pinchy gets big pinches on shots 4, 6, 8, 12 (five per 12 shots instead of every 4th). More importantly, lines 441-443 only set `Grip = 3.f` while dealing `3.7f * P` bonus damage — it does **not** call `Break(*U)`, unlike `Boss cracker` (`TideTalents.cpp:630-633`) which explicitly calls `Break(*Top)`. On late-game bosses whose `Grit` is up to `2200` (`TideRiders.cpp:159`), `3 * 3.7 * P` is often too small to break the stunt.
- **How to trigger:** Park Pinchy with `Ambush claw` beside a late boss winding up (`Smash`, `Midnight`, `Plunge`) and watch shot 4 fail to interrupt the move while shots 4, 6, and 8 all trigger big pinches.
- **Severity:** High — players picking `Ambush claw` specifically as boss-stunt disruption will have boss stunts go through un-interrupted.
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
*(Also clarify text or adjust the `% 6` schedule if truly "every fourth" is intended rather than "every fourth as well as every sixth".)*

### 5. Freezer B4 (`Double damage`) & B5 (`Ice burst`) only apply to Freezer's own `Iced` beam target, and drop off Boss/Large ~80% of the time
- **Text:** `Game/Source/WipeoutBuggy/TideTowers.cpp:38` — B4: `"Frozen surfers take double damage from everything"`, B5: `"Frozen surfers explode into ice"`.
- **Code:** `TideAttack.cpp:156` checks `if (U.Iced > 0 && U.Held > 0) Power *= 2;` and `TideAttack.cpp:192` checks `if (U.Iced >= 2 && U.Held > 0)`. `U.Iced` is only set by Freezer B3+ beam (`TideAttack.cpp:459-461`), Freezer B6 `Absolute Zero` (`966`), `Glacier Express` (`TideLegends.cpp:365`), and Brrnard L9-0 `Shatter snap` (`TideTalents.cpp:649`). Surfers frozen by Freezer A6 `Ice Age`, Brrnard `Cold snap`/`Snowplough`/`Deep freeze`, or `Snow Globe`/`Free Samples` never get `Iced` and receive neither effect. Furthermore, Freezer B3 fires every `0.3s` (`TideAttack.cpp:26`) and calls `Hold(*First, .3f)` (`461`). Inside `Hold()` (`TideAttack.cpp:203-207`), Boss duration is multiplied by `0.2` (`0.06s`) and Large by `0.4` (`0.12s`), then divided by `1 + Tired`; when `U.Held <= 0` (`TideRiders.cpp:330`), `U.Iced` is cleared to `0`. So on Bosses, `Double damage` is active for at most `0.06s` out of every `0.30s` (under 20% uptime, decaying further with `Tired`), and `Roller` is completely immune to `Hold()`.
- **How to trigger:** Build a `0-5` Freezer targeting a Boss (or pair it with `Ice Age`/Brrnard) and inspect `U.Held` and `U.Iced` between `0.3s` beam ticks.
- **Severity:** High — B4 and B5 are the core Path B payoff of Freezer, yet the wording claims synergy with all freezes and implies steady double damage on the beamed target.
- **Suggested diff (text clarification if single-target beam-only is intended, or keep `Iced` while beam locks on):**
```diff
--- a/Game/Source/WipeoutBuggy/TideTowers.cpp
+++ b/Game/Source/WipeoutBuggy/TideTowers.cpp
@@ -35,7 +35,7 @@
 			{ { "Deep chill", "Slows more" }, { "Icy roads", "Everyone in reach is always a bit slower" }, { "Giant snowballs", "Big snowballs that really hurt" },
 			  { "Snowmen", "Snowmen block the road" }, { "Snowstorm", "Everyone in reach is slowed and hurt all the time" }, { "Ice Age", "Ability: freeze the whole island", 45 } },
 			{ { "Spyglass", "Reaches farther" }, { "Longer freeze", "Frozen for longer" }, { "Constant beam", "Holds one surfer frozen and hurts it" },
-			  { "Double damage", "Frozen surfers take double damage from everything" }, { "Ice burst", "Frozen surfers explode into ice" }, { "Absolute Zero", "Ability: freeze the strongest, even a boss, and shatter it", 35 } } },
+			  { "Double damage", "The beamed surfer takes double damage while frozen" }, { "Ice burst", "The beamed surfer explodes into ice when beaten while frozen" }, { "Absolute Zero", "Ability: freeze the strongest, even a boss, and shatter it", 35 } } },
```

### 6. Ramp B6 (`Golden Boot`) pushes bosses only 40% back without saying so
- **Text:** `Game/Source/WipeoutBuggy/TideTowers.cpp:63` — `{ "Golden Boot", "Ability: kick the strongest up the entire road", 30 }` (compare Whirlpool B6 `Royal Flush` at line 58, which explicitly says `"bosses halfway"`).
- **Code:** `Game/Source/WipeoutBuggy/TideAttack.cpp:955, 1005` — `Top` always selects a boss first, and line 1005 does `Top->Along *= Top->Boss() ? .6f : 0.f;` (only 40% pushed back, less than halfway).
- **How to trigger:** Trigger `Golden Boot` on wave 10 when the boss is near the tank; it moves back 40% of its progress rather than to the start.
- **Severity:** Medium — misleads players saving `Golden Boot` as a boss emergency reset.
- **Suggested diff:**
```diff
--- a/Game/Source/WipeoutBuggy/TideTowers.cpp
+++ b/Game/Source/WipeoutBuggy/TideTowers.cpp
@@ -60,7 +60,7 @@
 			{ { "Springy ramp", "Knocks them farther" }, { "Score cards", "Every wipeout makes it shoot faster for a while" }, { "Ring of fire", "Burning coconuts burst" },
 			  { "Ooooh!", "Every fifth shot makes everyone stop and stare" }, { "Stunt team", "Three shots at once" }, { "Perfect Ten", "Ability: ten stunt buggies land on the road", 30 } },
 			{ { "Better aim", "Shoots farther" }, { "Heavy coconuts", "Hits harder" }, { "Bowling kick", "Kicks a surfer into everyone behind" },
-			  { "One-two", "Two kicks at once" }, { "Heavy bowling", "Kicks the big ones too, and they hit twice as hard" }, { "Golden Boot", "Ability: kick the strongest up the entire road", 30 } } },
+			  { "One-two", "Two kicks at once" }, { "Heavy bowling", "Kicks the big ones too, and they hit harder" }, { "Golden Boot", "Ability: kick the strongest to the start, bosses two-fifths back", 30 } } },
```

### 7. Pinchy base attack says "five times as much", actual ratio is 3.85x
- **Text:** `Game/Source/WipeoutBuggy/TideHeroes.cpp:18` — `"Pinches one at a time. Every sixth pinch hurts five times as much."`
- **Code:** `Game/Source/WipeoutBuggy/TideHeroes.cpp:698` — `Hurt(&T,*First,Spine,P*(++T.Shots%6 == 0 ? 5.f : 1.3f));`. Because normal pinches deal `1.3 * P` and every 6th deals `5.0 * P`, the 6th pinch is `5.0 / 1.3 = 3.85x` a normal pinch (not `5x`). `Ambush claw` (`TideTalents.cpp:441`) mirrors this (`+3.7 * P` on top of `1.3 * P` = `5.0 * P`, also `3.85x`).
- **How to trigger:** Hire Pinchy and compare damage dealt on shots 1–5 vs shot 6.
- **Severity:** Medium — clear numerical mismatch on a hero's signature passive.
- **Suggested diff (text fix, preserving current balance):**
```diff
--- a/Game/Source/WipeoutBuggy/TideHeroes.cpp
+++ b/Game/Source/WipeoutBuggy/TideHeroes.cpp
@@ -15,7 +15,7 @@
 			{ "Snack time", "Everyone beaten in the next 10 seconds pays 1 XP more", 65 }, { "Seagull swarm", "Gulls hit everyone and bring flyers down", 60 } },
 		{ "Professor Puddle", "driver-professor-puddle", "Blows bubbles that soak a whole group.", 240, 205, 1.1f, 12, Water, true,
 			{ "Bubble trouble", "Puts the strongest ten in bubbles", 40 }, { "Pop quiz", "Waves roll up every road and wash off all armour", 45 } },
-		{ "Pinchy", "driver-pinchy", "Pinches one at a time. Every sixth pinch hurts five times as much.", 280, 210, .5f, 25, Spine, true,
+		{ "Pinchy", "driver-pinchy", "Pinches one at a time. Every sixth pinch hurts nearly four times as much.", 280, 210, .5f, 25, Spine, true,
```

### 8. Pinchy L9-1 (`Pinch parade`) splashes around the first 12 surfers in `All`, not around Snip snap's pinches
- **Text:** `Game/Source/WipeoutBuggy/TideTalents.cpp:83` — `{ "Pinch parade", "faster-firing", "Snip snap splashes onto neighbours around each pinch." }`
- **Code:** `Snip snap` (`TideHeroes.cpp:735`) picks 20 random surfers from `All` (with replacement) and pinches each. Then `TalentAct` (`TideTalents.cpp:638-643`) ignores those 20 targets and instead iterates sequentially over the first 12 elements of `All` (`if (++Splashes > 12) break;`).
- **How to trigger:** Cast `Snip snap` with `Pinch parade` on a wave with >20 surfers; the splash blasts happen on the first 12 spawned surfers rather than around the 20 random pinches.
- **Severity:** Medium — misses targets that were actually pinched in late-wave clusters.

### 9. Clamantha A6 (`Dividend Day`) caps at one free upgrade across all Clamanthas, and A4–A6 silently raise wave rent
- **Text:** `Game/Source/WipeoutBuggy/TideTowers.cpp:100-101` — A1 `"Pays 26 XP"`, A2 `"Pays 30 XP, plus up to 45 the later it gets"`, A3 `"Pays 44 XP plus the extra"`, A4 `"Upgrades near her cost 15% less"`, A5 `"Pays double while the tank is under half"`, A6 `"Every wave one upgrade up to 700 XP is free"`.
- **Code:**
  1. `TideAttack.cpp:1037, 1047, 1057`: `bool bGift = false; ... bGift |= W->A >= 6; ... if (bGift) { ... }` — building two or more A6 Clamanthas still grants only **one** free upgrade per wave total, not one per tower.
  2. `TideTowers.cpp:127`: `Rent(Step) = { 20, 26, 30, 44, 56, 72, 92 }` — A4, A5, and A6 silently raise base income (`44 -> 56 -> 72 -> 92 XP`) even though A1–A3 explicitly stated their XP numbers and A4–A6 omit them.
- **How to trigger:** Build two `6-0` Clamanthas and finish a wave: only one tower gets a free upgrade, and each Clamantha pays `92 + wave bonus` XP instead of `44 + wave bonus`.
- **Severity:** Medium — players buying a second A6 Clamantha waste 1500 XP expecting a second free upgrade, and players evaluating A4–A6 don't know they more than double base income.

### 10. Grand Landlord (`Crab` Legend) collects zero rent on non-boss waves
- **Text:** `Game/Source/WipeoutBuggy/TideLegends.cpp:49` — `"Collects rent from the biggest foes anywhere with a crushing snap."`
- **Code:** `Game/Source/WipeoutBuggy/TideLegends.cpp:663-667`:
  `if (Target.Boss() && !bCollectedRent && Pay() > 0.f) { Coins += int(std::lround(10.f * Pay())); bCollectedRent = true; }`
  While the damage formula has a `RentShare` term for both bosses and non-bosses (`line 654`), actual XP rent is only paid when `Target.Boss()` is true (at most once per trigger). On 36 of 40 regular waves, Grand Landlord collects 0 XP.
- **How to trigger:** Ascend a `Sublet` into `Grand Landlord` and watch `Coins` during any non-boss wave.
- **Severity:** Medium — directly contradicts "Collects rent from the biggest foes anywhere".

### 11. Speed Trap merge (`Light + Guard`) skips flyers and caps fines at 8 surfers
- **Text:** `Game/Source/WipeoutBuggy/TideTowers.cpp:141` — `"NO RUNNING! Everyone stops and pays a fine."`
- **Code:** `Game/Source/WipeoutBuggy/TideAttack.cpp:894, 922`: `if (U->Aloft()) break;` skips all flying surfers (even though Lighthouse hits air), and `if (++Fines <= 8) Coins += int(std::lround(Pay()));` caps income at 8 fines per trigger.
- **How to trigger:** Trigger Speed Trap during a Kite wave or a large wave of >8 surfers.
- **Severity:** Medium — unexpected air immunity on a Lighthouse merge and unstated cap on XP generation.

### 12. Lifeguard base text says "one by one" while tackling 2 at once (contradicting A1 "A third lifeguard")
- **Text:** `Game/Source/WipeoutBuggy/TideTowers.cpp:18` (`"Tackles runners one by one and patches up the tank."`), `TideTowers.cpp:114` (`"Tackles runners one by one, and repairs the tank after each wave."`), `TideTowers.cpp:70` (`"A third lifeguard"`).
- **Code:** `Game/Source/WipeoutBuggy/TideAttack.cpp:629` — `const int Most = A >= 5 ? 6 : A >= 1 ? 3 : 2;`. Base Lifeguard tackles **2** surfers at once, which matches A1's `"A third lifeguard"` but directly contradicts both base descriptions.
- **How to trigger:** Place an unupgraded Lifeguard on wave 1 and watch it tackle 2 surfers per attack.
- **Severity:** Medium — immediate text-vs-text and text-vs-code contradiction visible on the tower's own upgrade card.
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

### 13. Ramp B5 (`Heavy bowling`) says "they hit twice as hard", actual bowling splash is 1.58x and 2x only hits `Large` directly
- **Text:** `Game/Source/WipeoutBuggy/TideTowers.cpp:63` — `"Kicks the big ones too, and they hit twice as hard"`.
- **Code:** `Game/Source/WipeoutBuggy/TideAttack.cpp:598-600`:
  Direct hit: `Hurt(&T,*U,Blow,P*(B >= 5 && U->Is(Large) ? 2.f : 1.f));` (2x only on `Large`, not `Boss` without `Large`, and not regular surfers).
  Bowling splash on surfers behind: `Hurt(&T,F,Blow,P*(B >= 5 ? 1.5f : .95f));` (`1.5 / 0.95 = 1.58x`, not `2x`).
- **How to trigger:** Compare `0-4` vs `0-5` Ramp tower bowling damage on surfers behind a kicked surfer.
- **Severity:** Medium — stated multiplier (`2x`) does not match bowling splash (`1.58x`).

### 14. Cardboard sneak says "Water and wind ruin it", but Fan A6 and 3 of 4 Fan merges don't reveal it
- **Text:** `Game/Source/WipeoutBuggy/TideRiders.cpp:20` — `"Towers don't see him in his box. Water and wind ruin it, a lighthouse sees through it."`
- **Code:** Regular Giant Fan (`TideAttack.cpp:485`), Tornado (`781, 870`), `Car Wash` merge (`912`), `Eye of the Gale` (`TideLegends.cpp:392`), and Crumbs (`TideHeroes.cpp:696, 728`) set `Shown = 1.e6f`. However, Fan A6 `Big gust` (`TideAttack.cpp:967`) and three Wind merges — `Snow Globe` (`915`), `Bad Hair Day` (`918`), and `Wacky Walter` (`919`) — deal `Wind` damage without setting `Shown`. Also `Visitors[Sneak].Weak` (`TideRiders.cpp:20`) is only `Water`, not `Water | Wind`.
- **How to trigger:** Trigger Fan `Category 6` or `Snow Globe`/`Bad Hair Day`/`Wacky Walter` on a boxed `Cardboard sneak`; it takes `Wind` damage and stays hidden in its box.
- **Severity:** Medium — violates an explicit enemy counter rule in the codex.
- **Suggested diff:**
```diff
--- a/Game/Source/WipeoutBuggy/TideAttack.cpp
+++ b/Game/Source/WipeoutBuggy/TideAttack.cpp
@@ -912,11 +912,11 @@
 			case 1: U->Armour = 0; U->Wet = 5; U->Shown = 1.e6f; Push(*U,R.Push,true); Hurt(&T,*U,Water|Wind,Hit); break;
 			case 2: Hold(*U,R.Hold); Hurt(&T,*U,Shock,Hit); break;
 			case 3: U->Wet = 6; Hold(*U,R.Hold,true); Hurt(&T,*U,Water|Blow,Hit); break;
-			case 4: Hold(*U,R.Hold,true); Hurt(&T,*U,Cold|Wind,Hit*(U->Is(Flies) ? 1.6f : 1.f)); break;
+			case 4: U->Shown = 1.e6f; Hold(*U,R.Hold,true); Hurt(&T,*U,Cold|Wind,Hit*(U->Is(Flies) ? 1.6f : 1.f)); break;
 			case 6: Hold(*U,R.Hold,true); Weaken(*U,5,.4f); Hurt(&T,*U,Cold,Hit); break;
-			case 7: if (U->Is(Flies)) U->Low = 5; Gather(*U); Hold(*U,R.Hold); Hurt(&T,*U,Shock|Wind,Hit*(1+.06f*std::min(12.f,float(In.size())))); break;
-			case 8: Hold(*U,R.Hold,true); Hurt(&T,*U,Blow|Wind,Hit); Push(*U,R.Push,true); break;
+			case 7: if (U->Is(Flies)) U->Low = 5; U->Shown = 1.e6f; Gather(*U); Hold(*U,R.Hold); Hurt(&T,*U,Shock|Wind,Hit*(1+.06f*std::min(12.f,float(In.size())))); break;
+			case 8: U->Shown = 1.e6f; Hold(*U,R.Hold,true); Hurt(&T,*U,Blow|Wind,Hit); Push(*U,R.Push,true); break;
@@ -964,7 +964,7 @@
 			case Cannon*2: Sweep(Item::Wave,95,34*M,620,3); break;
 			case Ice*2: for (Unit* U : All) { U->Held = std::max(U->Held,U->Boss() ? 1.2f : 4.5f); Hurt(&T,*U,Cold,18*M); } break;
 			case Ice*2+1: if (Top) { Top->Held = std::max(Top->Held,4.f); Top->Iced = 2; Hurt(&T,*Top,Cold,190*M); EffectAt(Cue::Blast,Top->Pos,Top->Pos,Ice,.6f,120); } break;
-			case Fan*2: for (Unit* U : Near(T.Pos,Reach*1.4f)) { if (U->Is(Flies)) U->Low = 5; Hurt(&T,*U,Wind,45*M); Push(*U,900,true); } break;
+			case Fan*2: for (Unit* U : Near(T.Pos,Reach*1.4f)) { if (U->Is(Flies)) U->Low = 5; U->Shown = 1.e6f; Hurt(&T,*U,Wind,45*M); Push(*U,900,true); } break;
```

### 15. Norbert A6 (`Spaghetti Junction`) freezes directly (bypassing `Hold()`) and applies an undocumented +50% damage debuff
- **Text:** `Game/Source/WipeoutBuggy/TideTowers.cpp:96` — `"Ability: everyone in reach goes round in circles"`.
- **Code:** `Game/Source/WipeoutBuggy/TideAttack.cpp:1019` — `for (Unit* U : In) if (!U->Is(Stays)) { U->Held = std::max(U->Held,U->Boss() ? 1.f : 5.f); Weaken(*U,6,.5f); }`. There is no pushback or looping; it directly assigns `U->Held` (so it also holds `Roller` and `Chain`, which are normally immune to `Hold()`, and ignores `Curse::Coffee`), and secretly applies `+50%` vulnerability (`Weaken 6s, 0.5f`).
- **How to trigger:** Trigger `Spaghetti Junction` on `Tire roller` or `Chain surfer` and inspect `Held` and `WeakBy`.
- **Severity:** Medium — hides a huge `+50%` damage debuff and bypasses immunity rules.

### 16. Water Cannon B5 (`Sharpshooter`) & Lightning B5 (`Overload`) don't switch to `Aim::Strong` when merged
- **Text:** `Game/Source/WipeoutBuggy/TideTowers.cpp:33` (`"Far reach, and huge hits on the strongest"`), `TideTowers.cpp:48` (`"The bolt goes for the strongest and hits bosses harder"`).
- **Code:** `Game/Source/WipeoutBuggy/TideTowers.cpp:244`: `if (T.Merge < 0 && Way == 1 && T.B == 5 && (T.Type == Cannon || T.Type == Zap)) T.Prefer = Aim::Strong;`. On a merged tower (`T.Merge >= 0`), upgrading the primary arm to B5 (or merging before B5) never changes `Prefer`, and upgrading `T.Mate` to B5 never changes `Prefer` either.
- **How to trigger:** Merge a `0-4` Water Cannon or Lightning, then upgrade it to B5; `Prefer` stays `Aim::First` unless changed manually.
- **Severity:** Medium — silent behaviour difference between unmerged and merged towers.

### 17. Nana Nitro L6-1 (`Spare handbag`) skips flyers and ignores surfers farther than `1.45 * Reach`
- **Text:** `Game/Source/WipeoutBuggy/TideTalents.cpp:19` — `"Flings a second bag at the surfer closest to the tank."`
- **Code:** `Game/Source/WipeoutBuggy/TideTalents.cpp:351-354`: loops over `Near(T.Pos, Reach * 1.45f)` and skips `U->Aloft()` (`if (U->Aloft()) continue;`), even though Nana's own attacks hit flyers (`Cast[0].Air = true`, `TideHeroes.cpp:10`).
- **How to trigger:** Let a Kite or distant surfer approach the tank while Nana attacks near the shore; `Spare handbag` neither reaches it nor hits flyers.
- **Severity:** Medium — fails when a flyer or far surfer is actually closest to the tank.

### 18. Decoy A5 (`Souvenir shop`) & Bug Zapper don't stack with each other, and Beachcomber drops `U.Purse` on steal
- **Text:** `Game/Source/WipeoutBuggy/TideTowers.cpp:51` (`"Fans pay 2 XP extra when they wipe out"`), `TideTowers.cpp:139` (`"One XP extra for each"`).
- **Code:** `TideAttack.cpp:551` (`if (!U->Purse) U->Purse = 2`) and `TideAttack.cpp:920` (`if (!U->Purse) U->Purse = 1`) — if a surfer is hit by Bug Zapper first (`Purse = 1`), Decoy A5's `+2 XP` is completely ignored (`!U->Purse` is false). Additionally, in `TideRiders.cpp:527-528`, when a Beachcomber steals a dead surfer's drop (`F.Purse += Drop; bStolen = true;`), `U.Purse` is neither added to `F.Purse` nor paid out (`else if (!bStolen) Drop += U.Purse`), so the bonus XP vanishes permanently.
- **How to trigger:** Hit a surfer with Bug Zapper then Decoy A5, or kill a Decoy-A5-tagged surfer within 135 units of a Beachcomber.
- **Severity:** Medium — lost XP that contradicts the tower descriptions.

### 19–31. Lower-Severity Contradictions (Parts 1 & 2)
- **#19 National Grid (`TideLegends.cpp:41` vs `415-422`):** Says `"across every wet and heavy surfer"`, actually chains to at most 10 highest-scored surfers (including dry/light ones if <= 10 exist).
- **#20 Main Attraction (`TideLegends.cpp:42` vs `473`):** Says `"drops gold"` instead of `"drops XP"`.
- **#21 Ramp A4 `Ooooh!` (`TideTowers.cpp:61` vs `TideAttack.cpp:602`):** Says `"makes everyone stop and stare"`, actually only stuns ground surfers inside Ramp's own `Reach`.
- **#22 Professor Puddle L6-0 `Double suds` (`TideTalents.cpp:63` vs `418`):** Says `"holds the crowd"`, actually capped at 3 surfers (`++HeldN <= 3`).
- **#23 Lifeguard B4 `Life jackets` (`TideTowers.cpp:73` vs `TideAttack.cpp:1043`):** Silently adds a third `+1` tank heal per wave (`1 + (B>=1) + (B>=4)`) without mentioning it.
- **#24 Nana Nitro L9-0 `Tea break` (`TideTalents.cpp:22` vs `565-569`):** Silently trims `10 s` off Full throttle's cooldown (`58 s -> 48 s`) without mentioning it.
- **#25 Nana Nitro L3-1 `Front porch` (`TideTalents.cpp:15` vs `711-716, 779-780`):** Says `"guards nearby towers from sleep and bosses"`; grants `Steady` plus an undocumented `+18%` damage bonus against Bosses & Large rather than blocking non-sleep boss effects.
- **#26 Scaredy Crow L3-1 `Lookout post` (`TideTalents.cpp:105` vs `496, 740-746`):** Only grants `+10%` range (`Far *= 1.1f`) for `"shoots far"`, and only strips `Unseen` from targets Crow shoots (though nearby towers do get `Sight = true` while parked).
- **#27 Kevin L9-0 `Temp cover` (`TideTalents.cpp:142` vs `695-696`):** Says `"shaves a quarter off the other's wait"`, actually multiplies *remaining* wait by `0.75f` instead of subtracting `0.25 * full cooldown`.
- **#28 Kevin L6-1 `Read the manual` (`TideTalents.cpp:139` vs `199-202`):** Says `"Ramming teaches Kevin faster and shakes off hitchhikers"`, but shaking off hitchhikers happens simply by driving (`abs(Pace) >= 120`).
- **#29 Board giant (`TideRiders.cpp:36, 51` vs `TideRiders.cpp:171`, `TideAttack.cpp:160`):** Says `"Hit him hard while he lifts the board, and he drops it"`, but breaking `Smash` only drops the frontal shield for `2.6 s` (`U.Soft = 2.6f`).
- **#30 Planet Gouda `Inhale` (`TideRiders.cpp:41, 59` vs `210-215`):** Says `"She eats surfers to mend it"`, but even when 0 surfers are near her (`N == 0`), `Inhale` still restores `+6` to `U.Ring`.
- **#31 Lighthouse B1/B2 aura reach (`TideTowers.cpp:67-68` vs `TideAttack.cpp:281, 1007`):** `Support()` uses `Reach - 90` for Lighthouse's B1/B2 auras (shorter than its visible range ring and shorter than B5 `Foghorn`, which uses full `Reach`).
