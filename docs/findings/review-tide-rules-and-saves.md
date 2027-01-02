# Tower Defense Review (Part 1 of 3): Rules and Saves

**Base commit:** `e83f3d55a` (`origin/claude/project-thread-u5ix0m`)
**Note on data tables:** There are no `data/tide_*.csv` files on this branch; all Tower Defense rules live in C++ under `Game/Source/WipeoutBuggy/Tide*.{h,cpp}`.

**Read so far (Batch 1 of 3 — WIP, continuing):**
- Saves & persistence: `TideBoard.h`, `TideBoard.cpp`, `TideWeekShow.cpp` (save/load/records/resume), `TideCurseShow.cpp`, `TideMakerShow.cpp` (save/load), `TideMakerCode.cpp`, `TideBook.cpp` (persistence), `TideClub.cpp` (persistence), `TideShelf.cpp` (persistence), `TideCard.cpp` (persistence).
- Core rules: `TideDefense.h`, `TideDefense.cpp`, `TideRules.cpp`, `TideCurses.cpp`, `TideExtras.h`, `TideTowers.cpp`, `TideCareer.h`, `TideCareer.cpp`, `TideAttack.cpp`, `TideRiders.cpp`, `TideHeroes.cpp`, `TideTalents.h`, `TideTalents.cpp`, `TideLegends.h`, `TideLegends.cpp`, `TideQuirks.h`, `TideQuirks.cpp`, `TideWeek.h`, `TideWeek.cpp`.

**Still to read in Part 1:** `TideMaker.h`, `TideMaker.cpp`, `TideMakerPlay.cpp`, `TideWaves.cpp`, `TideEvents.h/cpp`, `TideBag.h/cpp`, `TideKeepsake.cpp`, `TideCurses.h`, `TideStones.h/cpp`, `TideLife.h/cpp`, `TideRace.h/cpp`, `TideCourses.cpp`, `TideIslands.h/cpp`, `TideMoreIslands.h/cpp`, `TideFarIslands.h/cpp`, `TideShape.h/cpp`, `SafeFile.h/cpp`.
**Left to Parts 2 & 3 (outside Part 1 scope):** 3D world, visuals, audio, camera, and menus (`TideCrew.*`, `TideLand.*`, `TideLooks.*`, `TidePaint.*`, `TideSound.*`, `TideIslandShow.*`, `TideLegendShow.*`, `MenuTide.*`, `GameModes.*`, `MenuScreens.*`, etc.).

Findings below are ordered **worst first** (Critical / High -> Medium -> Low).

---

## 1. Resuming a shelved match corrupts merged towers (and can overwrite the hero with a merge)

- **Where:** `Game/Source/WipeoutBuggy/TideBoard.cpp:247, 254-291` and `Game/Source/WipeoutBuggy/TideHeroes.cpp:33`
- **Severity:** Critical (silent save corruption; breaks merged towers or mutates the hero into a merged tower)
- **How to trigger:**
  1. Start a match. Before sending Wave 1, build two towers (or any tower), then switch to another driver/hero on Wave 0 (`Match::Hire` erases the old hero at index `0` and appends the new hero at the back of `Towers`).
  2. Later in the match, merge two towers that sit earlier in `Towers` than the hero, clear the wave (`Keep()` saves `Towers` in vector order: merged tower first, hero after it), and leave the match.
  3. Resume the shelved match (`FTideBoard::Resume()`):
     - Line `247` calls `Begin()`, which calls `Game.Hire(...)` at `TideBoard.cpp:482`, putting a default hero at `Game.Towers[0]`.
     - Lines `280-285` rebuild the saved merged tower at index `At` (e.g. `1`) and record `{ At, Mate }` in `Pairs`.
     - Later in the loop, line `267` calls `Game.Hire(K(13), Spot)` for the saved hero. Because `Game.Wave` is still `0`, `Match::Hire` (`TideHeroes.cpp:33`) **erases `Towers[0]`** and appends the hero at the back, shifting every previously rebuilt tower index down by 1.
     - Line `291` then applies `Pairs[I]` to `Game.Towers[Pairs[I].Key]`, which is now the **next** tower in `Game.Towers` — or the hero itself if the merged tower was immediately before the hero. The real merged tower loses its merge (`Merge == -1`), while another tower or the hero receives bogus `Merge` and `Mate` fields.
- **Fix:** Store tower IDs (or remove the default hero before the loop / erase before indexing) instead of raw indices before `Game.Hire` runs:

```diff
--- a/Game/Source/WipeoutBuggy/TideBoard.cpp
+++ b/Game/Source/WipeoutBuggy/TideBoard.cpp
@@ -253,8 +253,8 @@ bool FTideBoard::Resume()
 	// Two that merged need more room than one, so they become one only when everybody has their place.
-	TArray<TPair<int, Tide::Arm>> Pairs;
+	TArray<TPair<unsigned, Tide::Arm>> Pairs;
 	TArray<int> Merges;
 	for (int I = 10; I < Bits.Num(); ++I)
@@ -282,7 +282,7 @@ bool FTideBoard::Resume()
 		Tide::Structure& T = Game.Towers[At];
 		const auto Step = [](int V) { return FMath::Clamp(V,0,Tide::Steps); };
 		T.A = Step(K(1)); T.B = Step(K(2)); T.Paid = K(5);
-		if (K(6) >= 0 && K(7) >= 0) { Tide::Arm Mate; Mate.Type = K(7); Mate.A = Step(K(8)); Mate.B = Step(K(9)); Pairs.Add({ At, Mate }); Merges.Add(K(6)); }
+		if (K(6) >= 0 && K(7) >= 0) { Tide::Arm Mate; Mate.Type = K(7); Mate.A = Step(K(8)); Mate.B = Step(K(9)); Pairs.Add({ T.Id, Mate }); Merges.Add(K(6)); }
 		if (Of.Num() > 17) T.Under = unsigned(K(17));
 		if (Of.Num() > 19) { T.Goal[0] = Step(K(18)); T.Goal[1] = Step(K(19)); }
 		T.bLegend = Of.Num() > 20 && K(20) != 0;
 		T.Prefer = Tide::Aim(FMath::Clamp(K(10),0,3)); T.Kills = K(11); T.Dealt = float(K(12));
 	}
-	for (int I = 0; I < Pairs.Num(); ++I) { Tide::Structure& T = Game.Towers[Pairs[I].Key]; T.Merge = Merges[I]; T.Mate = Pairs[I].Value; }
+	for (int I = 0; I < Pairs.Num(); ++I)
+		for (Tide::Structure& T : Game.Towers)
+			if (T.Id == Pairs[I].Key) { T.Merge = Merges[I]; T.Mate = Pairs[I].Value; break; }
```

---

## 2. Losing on Wave 1 with no towers deletes an unrelated shelved match and "Try again" loads the wrong island

- **Where:** `Game/Source/WipeoutBuggy/TideBoard.cpp:145, 411-418, 465-506, 586-587`
- **Severity:** High (destroys an unrelated shelved save on disk and teleports "Try again" to a different island with 1-star cap)
- **How to trigger:**
  1. Play Island A to Wave 15 and return to the menu (shelved save is stored in `Kept` and on disk in `Shelved`).
  2. Start a fresh match on Island B (`Begin()` does **not** clear `Kept`).
  3. Build no towers (`Bare() == true`) and send Wave 1 (`Keep()` at line `145` returns early because `!Game.Wave && Bare()`), then lose Wave 1.
  4. At `TideBoard.cpp:586-587`: `Lost = Kept;` copies Island A's Wave 15 save into `Lost`, and `Forget()` deletes Island A's save from disk.
  5. Clicking "Try again" (`TryAgain()`, line `413`) loads Island A Wave 15 instead of Island B, and sets `bHelped = true` (capping Island A to 1 star).
- **Fix:** Only copy `Kept` into `Lost` and call `Forget()` when `Kept` belongs to the current match (or clear `Kept` / track `bHasKept` per match in `Begin()` and set it in `Keep()`, and avoid deleting another match's shelved save on a wave-1 bare loss):

```diff
--- a/Game/Source/WipeoutBuggy/TideBoard.cpp
+++ b/Game/Source/WipeoutBuggy/TideBoard.cpp
@@ -583,8 +583,9 @@ void FTideBoard::Step(SMenuScreens& M, float Dt)
 	else if (Game.State == Tide::Phase::Lost)
 	{
 		// The usual game may try the wave again. Special rules, the game of the day and an endless one are over.
-		Lost = Game.Endless || Game.Play || Shared() ? FString() : Kept;
-		Save(); Forget(); Play(M,TEXT("tank_burst"),1,.8f); M.Spots.Focus(Lost.Len() ? "Retry" : "Again");
+		const bool bMine = Game.Wave > 1 || !Bare();
+		Lost = !bMine || Game.Endless || Game.Play || Shared() ? FString() : Kept;
+		Save(); if (bMine) Forget(); Play(M,TEXT("tank_burst"),1,.8f); M.Spots.Focus(Lost.Len() ? "Retry" : "Again");
 	}
```

---

## 3. Permanent collection progress (`Glued`, `Crowned`, `Toll`) is silently lost when leaving mid-match or finishing without a new best

- **Where:** `Game/Source/WipeoutBuggy/TideBoard.h:43`, `Game/Source/WipeoutBuggy/TideBoard.cpp:91-109, 465-506, 768-769, 805-807`, `Game/Source/WipeoutBuggy/TideBook.cpp:218`
- **Severity:** High (permanent progression loss across sessions)
- **How to trigger:**
  1. Replay an island where you already hold 3 stars and have reached a higher wave before (or play a special-rule match, `Game.Play != 0`, and lose or replay a rule you already won).
  2. Discover a new tower merge (`FuseWith()`, line `768`, sets `Glued |= ...`) or ascend a new Legend (`Ascend()`, line `805`, sets `Crowned |= ...`), or collect kill milestones (`Toll`).
  3. `FuseWith()` and `Ascend()` only call `Keep()` (which writes `Shelved`, not `Scores`), never `Write()`.
  4. `bSaved` starts `true` (`TideBoard.h:43`) and `Begin()` never sets `bSaved = false`.
  5. At match end, `Save()` returns early without calling `Write()` at line `95` (special rule lost or already won) or line `101` (`!bNewScore && Best >= Stars && Farthest >= Wave && bSaved`). Leaving mid-match also never calls `Write()`. Closing the game loses `Glued` and `Crowned`.
- **Fix:** Call `Write()` immediately whenever `Glued` or `Crowned` gains a new bit (just as `Seen()` at line `309` does for `Met`), and track dirty state in `Save()` when `Toll` or other profile fields changed:

```diff
--- a/Game/Source/WipeoutBuggy/TideBoard.cpp
+++ b/Game/Source/WipeoutBuggy/TideBoard.cpp
@@ -765,7 +765,8 @@ void FTideBoard::FuseWith(int Partner)
 	const Tide::Match Was = Game;
 	const int I = Game.Fuse(Selected,Partner);
 	if (I < 0) { Refuse(!Game.Afford(Game.Glue()) ? FString::Printf(TEXT("Merging costs %d XP"),Game.Glue()) : FString(TEXT("Pick one of its partners"))); return; }
-	Remember(Was); Selected = I; bMerge = false; Glued |= 1u << Game.Towers[I].Merge;
+	const unsigned Bit = 1u << Game.Towers[I].Merge;
+	Remember(Was); Selected = I; bMerge = false; if (!(Glued & Bit)) { Glued |= Bit; Write(); }
 	Tell(UTF8_TO_TCHAR(Tide::Recipes[Game.Towers[I].Merge].Name)); Keep();
 }
@@ -802,7 +803,8 @@ void FTideBoard::Ascend(SMenuScreens& M)
 		M.Sound(TEXT("ui_denied"),2);
 		return;
 	}
-	Remember(Was); Selected = I; bMerge = bGives = false; Crowned |= 1u << Kind;
+	const unsigned Bit = 1u << Kind;
+	Remember(Was); Selected = I; bMerge = bGives = false; if (!(Crowned & Bit)) { Crowned |= Bit; Write(); }
 	Tell(FString::Printf(TEXT("A legend: %s!"),UTF8_TO_TCHAR(Tide::LegendTable[Kind].Name)));
 	FTideSound::Crowned(M,Kind); Keep();
 }
```

---

## 4. Mother Goose / Big Brenda eggs spawned behind `Shoreline` are permanently untargetable and still hatch and heal

- **Where:** `Game/Source/WipeoutBuggy/TideWeek.cpp:207`, `Game/Source/WipeoutBuggy/TideRiders.cpp:32, 397, 426, 493`, `Game/Source/WipeoutBuggy/TideDefense.cpp:224, 304, 417`, `Game/Source/WipeoutBuggy/TideDefense.h:232`
- **Severity:** High (unstoppable boss healing and free enemy spawns with zero counterplay)
- **How to trigger:**
  1. Fight Boss of the Week **Mother Goose** (`Brenda`, especially Tiers 3–5) or normal Big Brenda with strong front-loaded damage near the beach entrance.
  2. Burst a ring while she is early on the road (e.g. `U.Along < 432` on Tier 5, or right after she laps from `Gulp()`).
  3. `TideWeek.cpp:207` queues `3 + Tier` (up to 8) `Egg` units at `U.Along - 50 - I * 36`. `TideDefense.cpp:417` clamps spawn `Along` only to `std::max(1.f, K.Along)`, not `Shoreline` (`130.f`).
  4. `Spawn()` starts `U.Ashore = false`. `Settle()` (`TideDefense.cpp:304`) sets `U.Ashore = U.Along >= Shoreline`. Because `Egg` has `Speed == 0` (`Stays`, `TideRiders.cpp:32`), any egg spawned at `Along < 130` never moves, stays `!U.Ashore`, is permanently `U.Away() == true` (`TideDefense.h:232`), and **cannot be targeted or damaged by any tower, hero, or ability**.
  5. Five seconds later (`TideRiders.cpp:426`), each untargetable egg hatches two `Kid`s and calls `Mend(nullptr, .012f)`, healing Mother Goose with no way to break them as her hint demands.
- **Fix:** Clamp stationary (`Stays`) spawned units to at least `Shoreline` (and set `Ashore = true` when spawned at `>= Shoreline`):

```diff
--- a/Game/Source/WipeoutBuggy/TideDefense.cpp
+++ b/Game/Source/WipeoutBuggy/TideDefense.cpp
@@ -221,7 +221,8 @@ namespace Tide
 		U.Lane = U.Boss() ? 0.f : Lanes[Turn / Count % 3];
 		++Turn;
 		const Trail& R = Roads[U.Way];
-		U.Along = std::clamp(Along,0.f,R.Length-1);
+		const float Floor = Visitors[Type].Is(Stays) ? Shoreline : 0.f;
+		U.Along = std::clamp(Along,Floor,R.Length-1);
 		U.Pos = R.At(U.Along) + R.Side(U.Along) * U.Lane;
```

---

## 5. Nana Nitro's `Heavy shopping` (L3-0) and `Clear the aisle` (L9-1) collide on `T.TalentClock`

- **Where:** `Game/Source/WipeoutBuggy/TideTalents.cpp:235, 245, 257-259, 573`
- **Severity:** High (two talents of the same hero break each other)
- **How to trigger:**
  1. Play Nana Nitro, pick `Heavy shopping` at Level 3 (`Talent[0] == 0`) and `Clear the aisle` at Level 9 (`Talent[2] == 1`).
  2. Ram any surfer: `Heavy shopping` sets `T.TalentClock = 1.4f` (`:259`) as its bag-drop cooldown. Lines `:235` and `:245` read `T.TalentClock > 0` for `Clear the aisle`, so **every single ram falsely grants `Clear the aisle`'s +30% speed and zero-slowdown-on-ram for 1.4s** without ever casting the L9 ability.
  3. Conversely, cast `What's in that bag?`: line `:573` sets `T.TalentClock = 6.f`. Because `Heavy shopping` checks `T.TalentClock <= 0` (`:257`), **casting the L9 ability completely disables `Heavy shopping` for 6 full seconds**.
- **Fix:** Give `Heavy shopping` its own cooldown field on `Structure` (or separate `TalentClock` and `TalentCool` fields) so the two Nana talents do not share a timer.

---

## 6. `Structure::Dealt` overflows `int32` on save/resume in Endless mode

- **Where:** `Game/Source/WipeoutBuggy/TideDefense.h:167`, `Game/Source/WipeoutBuggy/TideBoard.cpp:148, 273, 289`
- **Severity:** High (undefined behavior / negative damage counters on shelved Endless games)
- **How to trigger:**
  1. Play deep Endless until a Legend or high-DPS tower exceeds `2,147,483,647` total damage (`Structure::Dealt` is `double` specifically to avoid `float`/`int32` limits).
  2. Leave between waves (`Keep()`, line `148`) and resume (`Resume()`, lines `273` and `289`).
  3. `Keep()` casts `int(T.Dealt)` and formats with `%d` (signed 32-bit overflow -> UB / negative value); `Resume()` reads it back with `float(FCString::Atoi(...))`.
- **Fix:** Format as `long long` (`%lld`) and read back with `double(FCString::Atoi64(...))`:

```diff
--- a/Game/Source/WipeoutBuggy/TideBoard.cpp
+++ b/Game/Source/WipeoutBuggy/TideBoard.cpp
@@ -145,7 +145,7 @@ void FTideBoard::Keep()
 	if (bSetup || Game.State != Tide::Phase::Ready || (!Game.Wave && Bare())) return;
 	Kept = FString::Printf(TEXT("%s%s|%d|%d|%d|%d|%d|%d|%d|%d|%d"),Drawn() ? TEXT("*") : TEXT(""),*FString(UTF8_TO_TCHAR(Tide::Islands[Island].Name)).Replace(TEXT("|"),TEXT("")).Replace(TEXT("#"),TEXT("")),Level,Game.Wave,Game.Life,Game.Coins,Game.Popped,Game.Charge,Game.Endless ? 1 : 0,Game.Play,int(Seed));
 	for (const Tide::Structure& T : Game.Towers)
-		Kept += FString::Printf(TEXT("|%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d"),T.Type,T.A,T.B,int(T.Pos.X),int(T.Pos.Y),T.Paid,T.Merge,T.Mate.Type,T.Mate.A,T.Mate.B,int(T.Prefer),T.Kills,int(T.Dealt),T.Star,T.Role,T.Level,T.Learned,int(T.Under),T.Goal[0],T.Goal[1],T.bLegend ? 1 : 0,T.Talent[0],T.Talent[1],T.Talent[2]);
+		Kept += FString::Printf(TEXT("|%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%lld,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d"),T.Type,T.A,T.B,int(T.Pos.X),int(T.Pos.Y),T.Paid,T.Merge,T.Mate.Type,T.Mate.A,T.Mate.B,int(T.Prefer),T.Kills,(long long)std::llround(T.Dealt),T.Star,T.Role,T.Level,T.Learned,int(T.Under),T.Goal[0],T.Goal[1],T.bLegend ? 1 : 0,T.Talent[0],T.Talent[1],T.Talent[2]);
@@ -270,7 +270,7 @@ bool FTideBoard::Resume()
 				Tide::Structure& T = Game.Towers[H];
 				if (Game.Rolls(Spot)) T.Pos = T.Goto = Spot;
-				T.Role = FMath::Clamp(K(14),0,Tide::Heroes-1); T.Level = FMath::Clamp(K(15),1,Tide::TopLevel); T.Learned = K(16); if (Of.Num() > 17) T.Under = unsigned(K(17)); T.Kills = K(11); T.Dealt = float(K(12));
+				T.Role = FMath::Clamp(K(14),0,Tide::Heroes-1); T.Level = FMath::Clamp(K(15),1,Tide::TopLevel); T.Learned = K(16); if (Of.Num() > 17) T.Under = unsigned(K(17)); T.Kills = K(11); T.Dealt = double(FCString::Atoi64(*Of[12]));
@@ -286,7 +286,7 @@ bool FTideBoard::Resume()
 		if (Of.Num() > 19) { T.Goal[0] = Step(K(18)); T.Goal[1] = Step(K(19)); }
 		T.bLegend = Of.Num() > 20 && K(20) != 0;
-		T.Prefer = Tide::Aim(FMath::Clamp(K(10),0,3)); T.Kills = K(11); T.Dealt = float(K(12));
+		T.Prefer = Tide::Aim(FMath::Clamp(K(10),0,3)); T.Kills = K(11); T.Dealt = double(FCString::Atoi64(*Of[12]));
```

---

## 7. `Match::Sell()` uses stale credit limit (`500`) instead of `700` for Clamantha `Better credit`

- **Where:** `Game/Source/WipeoutBuggy/TideTowers.cpp:202, 258`
- **Severity:** Medium-High (player locked out of selling towers while legitimately using Clamantha's credit)
- **How to trigger:**
  1. Upgrade Clamantha to path B step 4 (`Better credit`: "You may go 700 XP below zero", `Credit()` at line `202` returns `700`) or ascend her to `Central Bank`.
  2. Spend down to between `-501` and `-700` XP.
  3. Try to sell any cheap tower whose 75% refund leaves `Coins + Refund < -500`. `Sell()` line `258` still hardcodes `500`, so the sale is wrongly rejected even though `Credit()` allows `-700` and Clamantha is still standing.
- **Fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TideTowers.cpp
+++ b/Game/Source/WipeoutBuggy/TideTowers.cpp
@@ -255,7 +255,7 @@ namespace Tide
 			int Left = 0;
 			for (int I = 0; I < int(Towers.size()); ++I) if (I != Index)
 				for (const Arm* W : { static_cast<const Arm*>(&Towers[I]), static_cast<const Arm*>(&Towers[I].Mate) })
-					if (W->Type == Bank) Left = std::max(Left, (Towers[I].bLegend || W->B >= 4) ? 500 : W->B >= 2 ? 150 : 0);
+					if (W->Type == Bank) Left = std::max(Left, (Towers[I].bLegend || W->B >= 4) ? 700 : W->B >= 2 ? 150 : 0);
 			if (Coins + Refund < -Left) return false;
 		}
```

---

## 8. Pinchy's `Clean clip` (L6-0) fails to execute `Pots and pans` and `Helmets`-cursed surfers

- **Where:** `Game/Source/WipeoutBuggy/TideTalents.cpp:455-456` vs `Game/Source/WipeoutBuggy/TideAttack.cpp:142-143, 376-377`
- **Severity:** Medium-High (execute talent silently leaves enemies alive when it says "finish surfers under a quarter health")
- **How to trigger:**
  1. Play Pinchy with `Clean clip` (`Talent[1] == 0`).
  2. Land a big pinch on a `Pots and pans` surfer (tough against `Spine`: `0.35x` damage) or any surfer under `Helmets` curse (`0.6x` / `0.4x` / `0.25x` `Spine`) below 25% HP.
  3. Line `456` calls `Hurt(&T, First, Spine, First.Health + 1.f)`. After `Spine` resistance (down to `0.35 * 0.25 = 8.75%`), `First` survives instead of being finished.
- **Fix:** Pass `Direct = true` with sufficient damage (or scale past resistances as `Bermuda Plughole` does in `TideLegends.cpp:511`):

```diff
--- a/Game/Source/WipeoutBuggy/TideTalents.cpp
+++ b/Game/Source/WipeoutBuggy/TideTalents.cpp
@@ -453,7 +453,7 @@ namespace Tide
 		if (T.Star == 4 && T.Talent[1] == 0 && bBig && !First.Boss() && First.Health > 0 && First.Health < First.Max * .25f)
 		{
-			Hurt(&T, First, Spine, First.Health + 1.f);
+			Hurt(&T, First, Spine, std::max(1.e6f, First.Health * 16.f), true);
 			EffectAt(Cue::Pop, First.Pos, First.Pos, First.Type, .4f);
 		}
```

---

## 9. Hero pathfinding cache stays stale after editing a custom island's water/coastline/stands (and never tracks broken ice floes)

- **Where:** `Game/Source/WipeoutBuggy/TideHeroes.cpp:85-104, 132, 179-203`
- **Severity:** Medium-High (car drives through newly added ponds/stands or refuses to cross newly added dry land; on Floes islands, route grid ignores floes)
- **How to trigger:**
  1. Edit a custom (`Homemade`) island in the island maker: add or move ponds, stands, or reshape the coast without changing road waypoints, then play it.
  2. `SameRoads()` (`TideHeroes.cpp:85-98`) only checks `M.Map` and `M.Roads` node coordinates — it does **not** check `Tide::Drawings` (or `Tide::Grounds`), `Pools`, or `Stands`.
  3. `CachedOpen` and `CachedOpen10` reuse the previous solid grid, routing the hero across newly drawn water/stands or blocking dry land.
- **Fix:** Include `M.Map == Homemade ? Tide::Grounds : 0` (and for `Quirk::Floes`, `M.Odd.Broken`) in the cache key alongside `KnownMap` and `Known`.

---

## 10. Turntable rotation never refreshes tower auras/discounts (`Support()`) after moving towers

- **Where:** `Game/Source/WipeoutBuggy/TideQuirks.cpp:236-268`
- **Severity:** Medium (stale Max Volume / Lighthouse / Clamantha coupon buffs between waves after the turntable spins)
- **How to trigger:**
  1. Play a Turntable island (`Quirk::Turntable`) with a Clamantha (path A step 4 `Coupons`) or Max Volume / Lighthouse on or next to the turntable.
  2. Clear a wave: `OddEvening()` queues `Odd.Owes += Quarter` (`:273`). Between waves (`Phase::Ready`), `OddStep()` rotates every tower on the disc by 90 degrees (`:250`) and stops (`:244`), **without ever calling `Support()`**.
  3. While upgrading towers between waves, towers that rotated into Clamantha's range do not receive the 15% upgrade discount (`Cheap`), while towers that rotated out keep the old discount until something else triggers `Support()`. Max Volume / Lighthouse / Hero auras are also stale on the UI range preview until the next wave starts.
- **Fix:** Call `Support()` when the turntable finishes a rotation (`if (Odd.Owes == 0)` at `TideQuirks.cpp:244`, or periodically while rotating if `State == Phase::Ready`).

---

## 11. `Quirk::Floes` deletes towers on a breaking floe without updating `FTideBoard::Selected` (and strands the hero car on open water)

- **Where:** `Game/Source/WipeoutBuggy/TideQuirks.cpp:275-290` and `Game/Source/WipeoutBuggy/TideBoard.cpp:572-598`
- **Severity:** Medium (selection jumps to the wrong tower or becomes invalid; hero parked on a floe is left on open water)
- **How to trigger:**
  1. On a Floes island, select a tower on a floe (or any tower with a higher index than a tower on the floe that breaks at Wave 4, 9, or 14).
  2. Clear that wave: `OddEvening()` erases the floe's towers from `Game.Towers`. `FTideBoard::Step()` never clears or adjusts `Selected`, so `Selected` either points to a different tower or becomes out of bounds (`Selected >= Game.Towers.size()`).
  3. Also, if the hero car is parked on the breaking floe, line `281` skips `Star >= 0`, leaving the hero sitting in open water after `Odd.Broken` increments.
- **Fix:** In `FTideBoard::Step()`, validate/reset `Selected` if `Game.Towers` shrank (or track selection by `Structure::Id`). For a hero on a breaking floe, relocate the hero back to `Door()` (or nearest dry land) just as `Gnome` is returned to hand at line `288`.

---

## 12. `Starter kit` (`Gain::Head`) ignores `Structure::Roof` upgrade caps on custom islands

- **Where:** `Game/Source/WipeoutBuggy/TideDefense.cpp:151-152`
- **Severity:** Medium (bypasses custom-island upgrade limits)
- **How to trigger:**
  1. Play a custom island with a tower upgrade cap (`Roof < StartSteps`) while owning the `Starter kit` workshop upgrade (or check if `Shop` is disabled on `Homemade` — **Note:** `TideBoard.cpp:472` zeroes `Carry` on `Homemade`, but `Game.Tune.Shop = Improved()` at line `476` is **not** zeroed on `Homemade`!).
  2. Wait — this also means **workshop upgrades (`Tune.Shop`) leak onto custom (`Homemade`) islands** despite the comment at `TideBoard.cpp:470`: `"An island somebody drew is the same for everybody: its own level, and no souvenirs or workshop."`
  3. When `StartSteps > T.Roof`, lines `151-152` set `T.A = T.B = StartSteps` without clamping to `T.Roof`.
- **Fix:**
  1. Clamp `T.A` and `T.B` to `std::min(StartSteps, T.Roof)` in `TideDefense.cpp:151-152`.
  2. In `TideBoard.cpp:476`, set `Game.Tune.Shop = Which == Tide::Homemade ? 0u : Improved();` (confirming against `Shared()` in `TideBoard.h`).

---

## 13. `Wave == Last()` prevents winning if `Wave` ever exceeds `Last()`

- **Where:** `Game/Source/WipeoutBuggy/TideDefense.cpp:444`
- **Severity:** Medium (non-Endless match can become unwinnable if `Wave > Last()`)
- **How to trigger:**
  1. In a non-Endless match, if `Wave` exceeds `Last()` (e.g. via F1 `Skip` or custom island start wave > last wave), line `444` checks `Wave == Last() && !Endless ? Phase::Won : Phase::Ready`.
  2. Because `Wave > Last()`, the match stays in `Phase::Ready` forever and never enters `Phase::Won`.
- **Fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TideDefense.cpp
+++ b/Game/Source/WipeoutBuggy/TideDefense.cpp
@@ -441,7 +441,7 @@ namespace Tide
 		Special.Count = 0;
 		if (Pack.empty()) Surge = -1;
 		if (Act.On()) { Act.Age = -1; Act.Leaps.clear(); Support(); }
-		State = Wave == Last() && !Endless ? Phase::Won : Phase::Ready;
+		State = Wave >= Last() && !Endless ? Phase::Won : Phase::Ready;
 		Deal();
```

---

## 14. `Golden Boot`, `Transfer of the Century`, `Main Attraction`, and `Bermuda Plughole` act on stationary `Stays` units (Sandcastles / Goose eggs), and abilities bypass Endless anti-stall

- **Where:** `Game/Source/WipeoutBuggy/TideAttack.cpp:992, 1005, 1011, 1018`, `Game/Source/WipeoutBuggy/TideLegends.cpp:465, 499`
- **Severity:** Medium (breaks stationary hazards; lets active push abilities stall Endless indefinitely)
- **How to trigger:**
  1. `Golden Boot` (`TideAttack.cpp:1005`) does not check `!Top->Is(Stays)`, so it can kick a Sandcastle or Goose egg to `Along = 0` (putting it behind `Shoreline` where it becomes permanently untargetable and still hatches!).
  2. `Transfer of the Century` (`TideAttack.cpp:1018`) does not check `!Top->Is(Stays)`, so it can sign a Sandcastle or Goose egg onto your team.
  3. `Main Attraction` (`TideLegends.cpp:465`) and `Bermuda Plughole` (`TideLegends.cpp:499`) pull units toward `AnchorAlong` without checking `!Target->Is(Stays)`, dragging Goose eggs (and for Whirlpool, Sandcastles) along the road.
  4. `Royal Flush` (`:992`), `Golden Boot` (`:1005`), and `The Big Hunk` (`:1011`) run inside `Match::Use()` outside `Match::Step()`'s `Were[I]` rollback check (`TideDefense.cpp:391-396`), bypassing both `U.Mood()` diminishing returns and Endless `bMarch` anti-stall.
- **Fix:** Exclude `Is(Stays)` from target selection / pull in those four places, and apply `U.Mood()` / `!bMarch` when pushing inside `Match::Use()`.

---

## 15. `Melon dad` and Boss of the Week `Gulp()` bypass Beach Bag sandbags (`Bags`)

- **Where:** `Game/Source/WipeoutBuggy/TideRiders.cpp:430`, `Game/Source/WipeoutBuggy/TideWeek.cpp:248` (compare `Game/Source/WipeoutBuggy/TideDefense.cpp:406-408`)
- **Severity:** Medium (paid Beach Bag sandbags do nothing against Melon dad throws or Giant boss sips)
- **How to trigger:**
  1. Bring Sandbags from the Beach Bag (`Game.Bags > 0`).
  2. Let a Melon dad throw a melon at the tank (`TideRiders.cpp:430`) or let a Boss of the Week reach the tank and sip (`TideWeek.cpp:248`).
  3. Both subtract directly from `Life` without decrementing `Bags`.
- **Fix:** Deduct `const int Caught = std::min(Bags, Takes); Bags -= Caught;` before subtracting `Takes - Caught` from `Life` (matching `TideDefense.cpp:406-408`).

---

## 16. Single-target / all-target abilities waste their full cooldown when fired before any surfer crosses `Shoreline`

- **Where:** `Game/Source/WipeoutBuggy/TideAttack.cpp:935-1029`
- **Severity:** Medium (player loses a 20–45s cooldown for zero effect)
- **How to trigger:**
  1. Press Send Wave, then immediately click a tower ability (`Absolute Zero`, `Mega Battery`, `Golden Boot`, `Please Sit Down`, `Transfer of the Century`, `Hostile Takeover`, `Blockbuster`) during the first second before the leading surfer crosses `Shoreline` (`130.f`).
  2. `All` is empty / `Top == nullptr`, yet `Match::Use()` has already set `T.Special = Cool(...)` and returns `true`, eating the entire cooldown with no effect.
- **Fix:** Check `All.empty()` / `!Top` before committing cooldown and returning `true` for abilities that require at least one target.

---

## 17. Captain Crumbs's `All you can eat` (L9-0) ignores `More.bNoCrates`, and Kevin's `Promoted!` leaves auras stale between waves

- **Where:** `Game/Source/WipeoutBuggy/TideTalents.cpp:594, 800-805`
- **Severity:** Low-Medium
- **How to trigger:**
  1. **Crumbs (`:594`):** In a mode/rule with `More.bNoCrates == true`, casting `Snack time` with `All you can eat` still drops a crate because line `594` skips the `More.bNoCrates` check.
  2. **Kevin (`:800-805`):** With `Promoted!`, `TalentEvening()` rotates `T.Role` to a new hero at the end of a wave, but never calls `Support()`. Any aura from the newly copied hero (Nana, DJ Coconut, Auntie Gravity) and range preview stay stuck on the previous hero until the next build/upgrade or 0.2s into the next wave.
- **Fix:** Guard `:594` with `if (!More.bNoCrates)` and call `Support()` after rotating `T.Role` at `:804`.

---

## 18. Brittle `Felled` boss wall length check wipes all Boss of the Week trophies if another Giant is ever added

- **Where:** `Game/Source/WipeoutBuggy/TideWeekShow.cpp:97-98`
- **Severity:** Low-Medium (forward-compatibility save loss)
- **How to trigger:**
  1. If `Tide::Giants` is ever increased from `10`, existing saves have `Wall.Len() == 20 != 2 * Tide::Giants`.
  2. Lines `97-98` require exact equality (`Wall.Len() == 2 * Tide::Giants`), silently discarding all existing `Felled` records instead of reading `FMath::Min(Wall.Len(), 2 * Tide::Giants)`.
- **Fix:** Read up to `FMath::Min(Wall.Len(), 2 * Tide::Giants)` instead of requiring exact equality.

---

## 19. Partial Junk-clearing progress (`Odd.Work[8]`) is dropped on save/resume, and `Quirk::Junk` lacks a bounds guard for `> 8` heaps

- **Where:** `Game/Source/WipeoutBuggy/TideBoard.cpp:182, 208`, `Game/Source/WipeoutBuggy/TideQuirks.h:54`, `Game/Source/WipeoutBuggy/TideQuirks.cpp:218-221`
- **Severity:** Low-Medium (lost clearing progress on shelve/resume; latent OOB write if a map ever defines `> 8` heaps)
- **How to trigger:**
  1. On a `Quirk::Junk` island, partially clear a junk heap during a wave (e.g. 18s of the 20s needed), finish the wave, leave, and resume. `Odd.Work` is not serialized in `KeepMore()` (`#odd=`), so clearing progress resets to `0`.
  2. `Odd.Work` is fixed at 8 elements (`float Work[8]`), while `TideQuirks.cpp:218` loops up to `C.Where.size()` with no `< 8` check (and `Odd.Tidy` is masked to `& 255u` at `TideBoard.cpp:208`).

---

## 20. Dead duplicate helper `Match::Move()` in `TideAttack.cpp`

- **Where:** `Game/Source/WipeoutBuggy/TideAttack.cpp:734-787`
- **Severity:** Low (maintainability hazard; diverges silently from `Match::StepThings()`)
- **Details:** `Match::Move()` duplicates `Match::StepThings()` and is never called from `Match::Step()`. Future bug fixes applied to one can miss the other.
