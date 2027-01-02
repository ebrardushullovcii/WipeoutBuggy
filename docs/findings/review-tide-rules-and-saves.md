# Tower Defense Review (Part 1 of 3): Rules and Saves

**Base commit:** `e83f3d55a` (`origin/claude/project-thread-u5ix0m`)
**Note on data tables:** There are no `data/tide_*.csv` files on this branch; all Tower Defense rules live in C++ under `Game/Source/WipeoutBuggy/Tide*.{h,cpp}`.

**What was read (complete Part 1 scope):**
- **Saves & persistence:** `SafeFile.h/cpp`, `TideBoard.h/cpp`, `TideWeekShow.cpp` (save/load/records/resume), `TideCurseShow.cpp`, `TideMakerShow.cpp` (save/load), `TideMakerCode.cpp`, `TideBook.cpp` (`Tolls`/`Recall`), `TideClub.cpp`, `TideShelf.cpp` (`Taken`/`StartDay`/`WinDay`), `TideCard.cpp` (`Open`/`Meet`/`Remember`/`Undo`), `TideRaceShow.cpp` (records/state), `TideSchool.cpp` (tutorial persistence).
- **Rules & simulation:** `TideDefense.h/cpp`, `TideRules.cpp`, `TideCurses.h/cpp`, `TideExtras.h`, `TideTowers.cpp`, `TideCareer.h/cpp`, `TideAttack.cpp`, `TideRiders.cpp`, `TideHeroes.cpp`, `TideTalents.h/cpp`, `TideLegends.h/cpp`, `TideQuirks.h/cpp`, `TideWeek.h/cpp`, `TideMaker.h/cpp`, `TideMakerPlay.cpp`, `TideWaves.cpp`, `TideEvents.h/cpp`, `TideBag.h/cpp`, `TideRace.h/cpp`, `TideCourses.cpp`, `TideIslands.h/cpp`, `TideMoreIslands.h/cpp`, `TideFarIslands.h/cpp`, `TideShape.cpp`, `TideRobot.h/cpp`.
- **Checked and confirmed visual-only (left to Parts 2 & 3):** `TideStones.h/cpp`, `TideLife.h/cpp`, `TideKeepsake.cpp`, `TideAside.cpp`, `TideRankShow.cpp`, `TideTalentShow.cpp`.
- **Not read (owned by Parts 2 & 3):** 3D world, visuals, audio, camera, and menu rendering (`TideCrew.*`, `TideLand.*`, `TideLooks.*`, `TideFarLooks.cpp`, `TidePaint.cpp`, `TideSound.*`, `TideIslandShow.*`, `TideLegendShow.*`, `TideMergeShow.cpp`, `TideQuirkShow.cpp`, `TideHitShow.cpp`, `TideMarks.*`, `TidePages.cpp`, `TideIslesPage.cpp`, `TidePlays.*`, `TideSprites.cpp`, `TideWheel.cpp`, `TideWorld.*`, `TideRaceWorld.*`, `TideArt.h`, `TideLens.h`).

Findings below are ordered **worst first** (Critical -> High -> Medium-High -> Medium -> Low).

---

## 1. Out-of-bounds read / crash on Wave 1 of any "Just bosses" custom island (`KingFor` returns `-1`)

- **Where:** `Game/Source/WipeoutBuggy/TideMakerPlay.cpp:29-36, 48, 55, 71, 129`, `Game/Source/WipeoutBuggy/TideMaker.cpp:35`, `Game/Source/WipeoutBuggy/TideDefense.cpp:226`
- **Severity:** Critical (deterministic out-of-bounds read / crash triggered by a built-in Island Maker preset)
- **How to trigger:**
  1. In the Island Maker, pick the built-in crowd preset **"Just bosses"** (`Crowds[7]`, `TideMaker.cpp:35`, which sets `D.Invited = 0`) and leave **"A boss every"** at its default (`10` waves, `Every = 10`).
  2. In `WaveOf(D, 1)` (`TideMakerPlay.cpp:48`): `bBoss` is `true` because `!D.Invited`.
  3. Line `71` calls `KingFor(D, (Every ? Number / Every : Number) - 1)`. For `Number = 1..9` and `Every = 10`, `Number / Every == 0`, so `Turn == -1`.
  4. In `KingFor(D, -1)` (`TideMakerPlay.cpp:29-36`): `-1 % Count` is `-1` in C++. The loop `if (D.Kings >> I & 1 && Turn-- == 0)` never hits `0`, so **`KingFor` returns `-1`**.
  5. Line `73` pushes `{ -1, 1, 9, 1.f }` into `Now`.
  6. `Spawn(-1, 0, -1)` (`TideDefense.cpp:226`) indexes **`Visitors[-1]`** on Wave 1 (and if `Pay == 0` or `First > 1`, `UsualCoins()` at `TideMakerPlay.cpp:129` already indexes `Visitors[-1]` inside `Install()` before the match even starts).
- **Fix:** Normalize `Turn` non-negative in `KingFor()`, and use `Number - 1` when `!D.Invited` (so Wave 1..N cycle through selected bosses instead of repeating boss 0 for the first `Every` waves):

```diff
--- a/Game/Source/WipeoutBuggy/TideMakerPlay.cpp
+++ b/Game/Source/WipeoutBuggy/TideMakerPlay.cpp
@@ -30,7 +30,7 @@ namespace Tide
 	{
 		int Count = 0; for (int I = 0; I < ChiefKinds; ++I) Count += D.Kings >> I & 1;
 		if (!Count) return -1;
-		Turn %= Count;
+		Turn = ((Turn % Count) + Count) % Count;
 		for (int I = 0; I < ChiefKinds; ++I) if (D.Kings >> I & 1 && Turn-- == 0) return Chiefs[I];
 		return -1;
 	}
@@ -52,7 +52,8 @@ namespace Tide
 		bool bChanged = false, bHadBoss = false; int Turn = Number;
 		std::vector<Group> Now;
+		const int BossTurn = Who.empty() || !Every ? Number - 1 : Number / Every - 1;
 		for (Group G : S.Groups)
 		{
-			if (G.Type == Local) { if (bBoss) { G.Type = KingFor(D, (Every ? Number / Every : Number) - 1); Now.push_back(G); bHadBoss = true; } continue; }
+			if (G.Type == Local) { if (bBoss) { G.Type = KingFor(D, BossTurn); Now.push_back(G); bHadBoss = true; } continue; }
@@ -68,7 +69,7 @@ namespace Tide
 		if (bBoss && !bHadBoss)
 		{
-			const int King_ = KingFor(D, (Every ? Number / Every : Number) - 1);
+			const int King_ = KingFor(D, BossTurn);
 			// With nobody else around there are more of them the longer it goes on.
```

---

## 2. Resuming a shelved match corrupts merged towers (and can overwrite the hero with a merge)

- **Where:** `Game/Source/WipeoutBuggy/TideBoard.cpp:247, 254-291` and `Game/Source/WipeoutBuggy/TideHeroes.cpp:33`
- **Severity:** Critical (silent save corruption; strips merges from real towers and applies bogus `Merge`/`Mate` to another tower or to the hero)
- **How to trigger:**
  1. Start a match. Before sending Wave 1, build two towers, then switch to another driver/hero (`Match::Hire` at `TideHeroes.cpp:33` erases the old hero at index `0` and appends the new hero at the back of `Towers`).
  2. Later in the match, merge two towers that sit earlier in `Towers` than the hero, clear the wave (`Keep()` writes `Towers` in vector order: merged tower first, hero after it), and leave the match.
  3. Resume the shelved match (`FTideBoard::Resume()`):
     - Line `247` calls `Begin()`, which calls `Game.Hire(...)` at `TideBoard.cpp:482`, putting a default hero at `Game.Towers[0]`.
     - Lines `280-285` rebuild the saved merged tower at index `At` (e.g. `1`) and push `{ At, Mate }` into `Pairs`.
     - Later in the loop, line `267` calls `Game.Hire(K(13), Spot)` for the saved hero. Because `Game.Wave` is still `0`, `Match::Hire` (`TideHeroes.cpp:33`) **erases `Towers[0]`** and appends the hero at the back, shifting every previously rebuilt tower index down by 1.
     - Line `291` then writes `Pairs[I]` to `Game.Towers[Pairs[I].Key]`, which is now the **next** tower in `Game.Towers` — or the hero itself if the merged tower stood right before the hero. The real merged tower loses its merge (`Merge == -1`), while another tower or the hero receives bogus `Merge` and `Mate` data.
- **Fix:** Key `Pairs` by `Structure::Id` instead of raw vector index:

```diff
--- a/Game/Source/WipeoutBuggy/TideBoard.cpp
+++ b/Game/Source/WipeoutBuggy/TideBoard.cpp
@@ -253,7 +253,7 @@ bool FTideBoard::Resume()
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

## 3. Losing on Wave 1 with no towers deletes an unrelated shelved match and "Try again" loads the wrong island

- **Where:** `Game/Source/WipeoutBuggy/TideBoard.cpp:145, 411-418, 465-506, 586-587`
- **Severity:** High (destroys an unrelated shelved save on disk and teleports "Try again" to a different island with a 1-star cap)
- **How to trigger:**
  1. Play Island A to Wave 15 and return to the menu (`Kept` and `Shelved` hold Island A Wave 15).
  2. Start a fresh match on Island B (`Begin()` does not clear `Kept`).
  3. Build no towers (`Bare() == true`), send Wave 1 (`Keep()` at line `145` returns early because `!Game.Wave && Bare()`), and lose Wave 1.
  4. At `TideBoard.cpp:586-587`, `Lost = Kept;` copies Island A's Wave 15 save into `Lost`, and `Forget()` deletes Island A's shelved save from disk.
  5. Clicking "Try again" (`TryAgain()`, line `413`) loads Island A Wave 15 instead of Island B and sets `bHelped = true` (capping Island A to 1 star).
- **Fix:** Track whether `Kept` belongs to the active match (e.g. a `bool bKeptMine = false;` cleared in `Begin()` and set in `Keep()` / `Resume()`), and only copy `Kept` to `Lost` or call `Forget()` when `bKeptMine` is true:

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

## 4. Permanent collection progress (`Glued`, `Crowned`, `Toll`) is silently lost when leaving mid-match or finishing without a new best

- **Where:** `Game/Source/WipeoutBuggy/TideBoard.h:43`, `Game/Source/WipeoutBuggy/TideBoard.cpp:85, 91-109, 465-506, 768-769, 805-807`, `Game/Source/WipeoutBuggy/TideBook.cpp:218`
- **Severity:** High (permanent progression loss across sessions)
- **How to trigger:**
  1. Replay an island where you already hold 3 stars and a higher farthest wave — or play a special-rule match (`Game.Play != 0`), or play a custom island (`Drawn()`).
  2. Discover a new tower merge (`FuseWith()`, line `768`, sets `Glued |= ...`), ascend a new Legend (`Ascend()`, line `805`, sets `Crowned |= ...`), or rack up surfer kills (`Toll`).
  3. `FuseWith()` and `Ascend()` only call `Keep()` (shelved match), never `Write()` (profile `Scores`).
  4. `bSaved` initializes to `true` (`TideBoard.h:43`) and `Begin()` never resets it. At match end, `Save()` returns early without calling `Write()` at line `85` (`Drawn()`), line `95` (special rule lost or already medalled), or line `101` (`!bNewScore && Best >= Stars && Farthest >= Wave && bSaved`). Leaving mid-match also never calls `Write()`. Closing the game discards the new `Glued`, `Crowned`, and `Toll` progress.
- **Fix:** Call `Write()` immediately whenever `Glued` or `Crowned` gains a new bit (just like `Seen()` at line `309` does for `Met`), and flush `Write()` in `Save()` whenever `Toll` changed during the match:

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

## 5. Mother Goose / Big Brenda eggs spawned behind `Shoreline` are permanently untargetable and still hatch and heal

- **Where:** `Game/Source/WipeoutBuggy/TideWeek.cpp:207`, `Game/Source/WipeoutBuggy/TideRiders.cpp:32, 397, 426, 493`, `Game/Source/WipeoutBuggy/TideDefense.cpp:224, 304, 417`, `Game/Source/WipeoutBuggy/TideDefense.h:232`
- **Severity:** High (unstoppable boss healing and free enemy spawns with zero counterplay)
- **How to trigger:**
  1. Fight Boss of the Week **Mother Goose** (`Brenda`, especially Tiers 3–5) or normal Big Brenda with heavy front-loaded damage near the entrance.
  2. Burst a ring while she is early on the road (any `U.Along < 432` on Tier 5, or right after she laps from `Gulp()`).
  3. `TideWeek.cpp:207` queues `3 + Tier` (up to 8) `Egg`s at `U.Along - 50 - I * 36`. `TideDefense.cpp:417` clamps `Along` only to `std::max(1.f, K.Along)`, not `Shoreline` (`130.f`).
  4. `Spawn()` leaves `U.Ashore = false`; `Settle()` (`TideDefense.cpp:304`) sets `U.Ashore = U.Along >= Shoreline`. Because `Egg` has `Speed == 0` (`Stays`, `TideRiders.cpp:32`), any egg spawned at `Along < 130` never reaches `Shoreline`, stays permanently `U.Away() == true` (`TideDefense.h:232`), and **cannot be targeted or damaged by any tower, hero, or ability**.
  5. Five seconds later (`TideRiders.cpp:426`), each untargetable egg hatches two `Kid`s and calls `Mend(nullptr, .012f)`, healing Mother Goose with no way to break them as her hint instructs.
- **Fix:** Clamp stationary (`Stays`) spawned units to at least `Shoreline` inside `Spawn()`:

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

## 6. Nana Nitro's `Heavy shopping` (L3-0) and `Clear the aisle` (L9-1) collide on shared `T.TalentClock`

- **Where:** `Game/Source/WipeoutBuggy/TideTalents.cpp:235, 245, 257-259, 573`
- **Severity:** High (two talents of the same hero corrupt each other's mechanics)
- **How to trigger:**
  1. Play Nana Nitro, choose `Heavy shopping` at Level 3 (`Talent[0] == 0`) and `Clear the aisle` at Level 9 (`Talent[2] == 1`).
  2. Ram any surfer: `Heavy shopping` sets `T.TalentClock = 1.4f` (`:259`) as its bag-drop cooldown. Lines `:235` and `:245` check `T.TalentClock > 0` for `Clear the aisle`, so **every ram falsely activates `Clear the aisle`'s +30% speed and zero-slowdown-on-ram for 1.4s** without casting the L9 ability.
  3. Conversely, cast `What's in that bag?`: line `:573` sets `T.TalentClock = 6.f`. Because `Heavy shopping` gates on `T.TalentClock <= 0` (`:257`), **casting the L9 ability disables `Heavy shopping` for 6 full seconds**.
- **Fix:** Add a separate cooldown field on `Structure` (e.g. `float TalentCool = 0;` ticked alongside `TalentClock` in `TalentStep`) and use `TalentCool` for `Heavy shopping` at lines `257-259`.

---

## 7. `Structure::Dealt` overflows `int32` on save/resume in Endless mode

- **Where:** `Game/Source/WipeoutBuggy/TideDefense.h:167`, `Game/Source/WipeoutBuggy/TideBoard.cpp:148, 273, 289`
- **Severity:** High (undefined behavior / negative damage totals on shelved Endless games)
- **How to trigger:**
  1. Play deep Endless until a Legend or top tower exceeds `2,147,483,647` total damage (`Structure::Dealt` is `double` specifically to hold large Endless totals).
  2. Leave between waves (`Keep()`, line `148`) and resume (`Resume()`, lines `273` and `289`).
  3. `Keep()` casts `int(T.Dealt)` and formats `%d` (signed 32-bit overflow -> UB / negative); `Resume()` reads it back with `float(FCString::Atoi(...))`.
- **Fix:**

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

## 8. Custom islands with `First wave > 1` (`OwnFirst > 1`) grant back-to-back catch-up prizes — and a free prize before Wave 1 on resume

- **Where:** `Game/Source/WipeoutBuggy/TideMakerPlay.cpp:191`, `Game/Source/WipeoutBuggy/TideDefense.cpp:22`, `Game/Source/WipeoutBuggy/TideRules.cpp:77`, `Game/Source/WipeoutBuggy/TideBoard.cpp:303`
- **Severity:** Medium-High (broken prize cadence and free pre-wave-1 prize exploit on custom islands)
- **How to trigger:**
  1. Create or play a custom island with `First wave = 15` (`OwnFirst = 15`). `Match::Begin()` sets `Wave = 14` (`TideDefense.cpp:22`).
  2. `Match::Deal()` (`TideRules.cpp:77`) checks `Prized() >= Wave / PrizeEvery` (`PrizeEvery = 5`).
  3. On clearing the very first wave (`Wave = 15`), `Wave / 5 == 3` while `Prized() == 0`, so the game deals **three prizes back-to-back** on waves 15, 16, and 17 (every single wave) instead of every 5 waves played.
  4. Furthermore, if you build one tower before sending Wave 15, leave, and resume, `TideBoard.cpp:303` calls `Game.Deal()` with `Wave == 14`, granting a **free prize before the first wave has even started**.
- **Fix:** Measure waves actually played (`const int Played = Map == Homemade ? std::max(0, Wave - (OwnFirst - 1)) : Wave;`) in `TideRules.cpp:77`:

```diff
--- a/Game/Source/WipeoutBuggy/TideRules.cpp
+++ b/Game/Source/WipeoutBuggy/TideRules.cpp
@@ -74,7 +74,8 @@ namespace Tide
 	{
 		if (More.bNoPrizes && !bGift) return false;
 		if (Endless && Wave >= Last() && !bGift) return DealBargain();
-		if (Choosing() || Rule().Pure || Finished() || (!bGift && Prized() >= Wave/PrizeEvery)) return false;
+		const int Played = Map == Homemade ? std::max(0, Wave - (OwnFirst - 1)) : Wave;
+		if (Choosing() || Rule().Pure || Finished() || (!bGift && Prized() >= Played/PrizeEvery)) return false;
```

---

## 9. Island Maker validator (`Worries`) counts `Max Volume` as an attacking tower while rejecting `Decoy`, `Signpost`, and `Bank`

- **Where:** `Game/Source/WipeoutBuggy/TideMaker.cpp:297` (compare `Game/Source/WipeoutBuggy/TideTowers.cpp:115`)
- **Severity:** Medium-High (allows unplayable "Max Volume only" islands to pass validation while blocking valid islands)
- **How to trigger:**
  1. In the Island Maker, ban every tower except **Max Volume** (`D.Towers = 1u << Volume`).
  2. `Worries()` (`TideMaker.cpp:297`) checks `Has({ Cannon, Ice, Fan, Zap, Whirlpool, Ramp, Light, Guard, Volume, Urchin, Crab, Shirt })`. Because `Volume` is in the list, `Playable(D)` returns `true` even though Max Volume **never attacks** (`TideTowers.cpp:115`: `"Doesn't attack."`) and cannot damage any surfer.
  3. Conversely, allowing only `Decoy` (which damages on Path B), `Signpost` (Heavy signs / Bus on Path B), or `Bank` (Small print / Loan shark on Path B) is rejected with `Trouble::NoTowers`. (Also line `302` `NoSight` omits `Urchin`, whose road spikes pop `Sneak`s.)
- **Fix:** Remove `Volume` from the damaging-tower list at `TideMaker.cpp:297` (and optionally include `Decoy`/`Signpost`/`Bank` if upgrades are allowed, i.e. `D.Get(Dial::Roof) >= 1`, and add `Urchin` to `NoSight` at line `302`):

```diff
--- a/Game/Source/WipeoutBuggy/TideMaker.cpp
+++ b/Game/Source/WipeoutBuggy/TideMaker.cpp
@@ -294,12 +294,12 @@ namespace Tide
 			else if (Room < 9) All.push_back({ Trouble::LittleRoom, false, Tank, "Only a few towers fit here. That can be fun, or very short." });
 		}
 		const auto Has = [&D](std::initializer_list<int> Some) { for (const int K : Some) if (D.Towers >> K & 1) return true; return false; };
-		if (!Has({ Cannon, Ice, Fan, Zap, Whirlpool, Ramp, Light, Guard, Volume, Urchin, Crab, Shirt })) All.push_back({ Trouble::NoTowers, true, Tank, "No tower here can stop anybody. Allow at least one that hurts." });
+		if (!Has({ Cannon, Ice, Fan, Zap, Whirlpool, Ramp, Light, Guard, Urchin, Crab, Shirt }) && !(D.Get(Dial::Roof) >= 1 && Has({ Decoy, Signpost, Bank }))) All.push_back({ Trouble::NoTowers, true, Tank, "No tower here can stop anybody. Allow at least one that hurts." });
 		else
 		{
 			bool bAir = false; for (int K = 0; K < Kinds; ++K) bAir |= (D.Towers >> K & 1) && Kits[K].Air;
 			if (!bAir && Brings(D, { Kite, Balloon })) All.push_back({ Trouble::NoAir, false, Tank, "Somebody here flies, and no tower you allow can hit them." });
-			if (!Has({ Cannon, Fan, Whirlpool, Light }) && Brings(D, { Sneak })) All.push_back({ Trouble::NoSight, false, Tank, "Nobody here can see the sneaks in their boxes. A lighthouse, water or wind would help." });
+			if (!Has({ Cannon, Fan, Whirlpool, Light, Urchin }) && Brings(D, { Sneak })) All.push_back({ Trouble::NoSight, false, Tank, "Nobody here can see the sneaks in their boxes. A lighthouse, water or wind would help." });
 		}
```

---

## 10. Race course generator (`Terrain::Feel`) ignores island-quirk obstacles (corn hedges, junk heaps, power sockets)

- **Where:** `Game/Source/WipeoutBuggy/TideCourses.cpp:26-38, 62-97`, `Game/Source/WipeoutBuggy/TideFarIslands.cpp:53, 59, 82, 128-135`
- **Severity:** Medium-High (between-wave races place gates and route cars through solid obstacles)
- **How to trigger:**
  1. Play **Lost in the Corn** (`Far::Maze`), **Spring Cleaning** (`Far::Spring`), or **Extension Cord** (`Far::Cord`) and trigger a between-wave race.
  2. On these three islands, the 11 corn hedges (`TideFarIslands.cpp:133-135`), 6 junk heaps (`:129`), and 2 power sockets (`:128`) are stored only in `CustomOf(Map).Where`, **not** in `Islands[Map].Stands`.
  3. `Terrain::Feel()` (`TideCourses.cpp:87`) only marks `Islands[Map].Stands` as blocked (`bDry = false`) and never consults `CustomOf(Map)`. (`Print(Map)` at lines `26-38` also omits `CustomOf(Map)`.)
  4. `CoursesOn(Map)` therefore routes race lines and places gates directly through corn hedges, uncleared junk heaps, and power sockets.
- **Fix:** Block `CustomOf(Map)` obstacles (`Quirk::Maze` hedge segments, `Quirk::Cord` sockets, `Quirk::Beam` lighthouse radius, and optionally `Quirk::Junk` heaps) inside `Terrain::Feel()` (and include `CustomOf(Map)` in `Print(Map)`).

---

## 11. `Match::Sell()` uses stale credit limit (`500`) instead of `700` for Clamantha `Better credit`

- **Where:** `Game/Source/WipeoutBuggy/TideTowers.cpp:202, 258`
- **Severity:** Medium-High (player locked out of selling towers while legitimately using Clamantha's credit)
- **How to trigger:**
  1. Upgrade Clamantha to path B step 4 (`Better credit`: `"You may go 700 XP below zero"`, `Credit()` at line `202` returns `700`) or ascend her to `Central Bank`.
  2. Spend down to between `-501` and `-700` XP.
  3. Try to sell any cheap tower whose 75% refund leaves `Coins + Refund < -500`. `Sell()` line `258` still hardcodes `500`, wrongly rejecting the sale even though Clamantha remains standing and `Credit()` permits `-700`.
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

## 12. Pinchy's `Clean clip` (L6-0) fails to execute `Pots and pans` and `Helmets`-cursed surfers

- **Where:** `Game/Source/WipeoutBuggy/TideTalents.cpp:455-456` vs `Game/Source/WipeoutBuggy/TideAttack.cpp:142-143, 376-377`
- **Severity:** Medium-High (execute talent silently leaves enemies alive despite saying `"finish surfers under a quarter health"`)
- **How to trigger:**
  1. Play Pinchy with `Clean clip` (`Talent[1] == 0`).
  2. Land a big pinch on a `Pots and pans` surfer (`0.35x` Spine resistance) or any surfer under `Helmets` curse (`0.6x` / `0.4x` / `0.25x` Spine) below 25% HP.
  3. Line `456` calls `Hurt(&T, First, Spine, First.Health + 1.f)`. After Spine resistance (down to `8.75%`), `First` survives.
- **Fix:**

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

## 13. Hero pathfinding cache stays stale after editing a custom island's water/coastline/stands (and ignores broken ice floes)

- **Where:** `Game/Source/WipeoutBuggy/TideHeroes.cpp:85-104, 132, 179-203`
- **Severity:** Medium-High (car drives through newly drawn ponds/stands or refuses to cross dry land)
- **How to trigger:**
  1. Edit a custom (`Homemade`) island in the Island Maker: add/move ponds or change `Shore` without moving road corners, then play it.
  2. `SameRoads()` (`TideHeroes.cpp:85-98`) only checks `M.Map` and `M.Roads` node coordinates — never `Tide::Grounds`, `Pools`, or `Stands`.
  3. `CachedOpen` and `CachedOpen10` reuse the old solid grid, routing the hero across new water or blocking newly open ground.
- **Fix:** Include `M.Map == Homemade ? Tide::Grounds : 0` (and `M.Odd.Broken` on `Quirk::Floes`) in the cache key checked by `SameRoads()`.

---

## 14. Turntable rotation never refreshes tower auras/discounts (`Support()`) after moving towers

- **Where:** `Game/Source/WipeoutBuggy/TideQuirks.cpp:236-268`
- **Severity:** Medium (stale Clamantha upgrade discounts and Max Volume / Lighthouse / Hero auras between waves)
- **How to trigger:**
  1. Play **Carousel** (`Quirk::Turntable`) with Clamantha (`Coupons`) or Max Volume / Lighthouse on or next to the turntable.
  2. Clear a wave: `OddEvening()` adds `Odd.Owes += Quarter` (`:273`). Between waves (`Phase::Ready`), `OddStep()` rotates every tower on the disc by 90 degrees (`:250`) and stops (`:244`) **without calling `Support()`**.
  3. Towers that rotated into Clamantha's range do not get the 15% upgrade discount (`Cheap`) between waves, while towers that rotated out keep the old discount until something else triggers `Support()`. Max Volume / Lighthouse / Hero range previews are also stale until the next wave starts.
- **Fix:** Call `Support()` when `Odd.Owes` reaches `0` at `TideQuirks.cpp:244`:

```diff
--- a/Game/Source/WipeoutBuggy/TideQuirks.cpp
+++ b/Game/Source/WipeoutBuggy/TideQuirks.cpp
@@ -241,7 +241,8 @@ namespace Tide
 		Odd.Pace += std::clamp(Want-Odd.Pace, -3*Dt, 1.2f*Dt);
 		const float By = std::min(Odd.Owes, std::max(.05f,Odd.Pace)*Dt);
 		Odd.Owes -= By; Odd.Angle += By;
-		if (Odd.Owes < 1e-4f) { Odd.Owes = 0; Odd.Pace = 0; }
+		const bool bDone = Odd.Owes < 1e-4f;
+		if (bDone) { Odd.Owes = 0; Odd.Pace = 0; }
 		if (Odd.Angle > Circle) Odd.Angle -= Circle;
@@ -255,6 +256,7 @@ namespace Tide
 		for (Parcel& X : Parcels) if (Distance(X.Pos,Mid) < R) X.Pos = Round(X.Pos,Mid,By);
 		if (Gnome.Is == Angler::Sitting && Distance(Gnome.Pos,Mid) < R) Gnome.Pos = Round(Gnome.Pos,Mid,By);
+		if (bDone) Support();
```

---

## 15. `Quirk::Floes` deletes towers on a breaking floe without updating `FTideBoard::Selected` (and strands the hero on open water)

- **Where:** `Game/Source/WipeoutBuggy/TideQuirks.cpp:275-290` and `Game/Source/WipeoutBuggy/TideBoard.cpp:572-598`
- **Severity:** Medium (selection jumps to wrong tower or goes out of bounds; hero parked on a floe is left sitting on open water)
- **How to trigger:**
  1. On **Iceberg** (`Quirk::Floes`), select a tower on the floe that breaks at Wave 4, 9, or 14 (or any tower with a higher index in `Towers`).
  2. Clear the wave: `OddEvening()` erases the floe's towers (`TideQuirks.cpp:285`). `FTideBoard::Step()` never clears or adjusts `Selected`, so `Selected` silently shifts to a different tower or points past `Game.Towers.size()`.
  3. If the hero car was parked on the breaking floe, line `281` skips `Star >= 0`, leaving the hero parked on open sea.
- **Fix:** In `FTideBoard::Step()`, validate/clear `Selected` (and `bMerge`) when `Game.Towers` count changes across `Game.Advance()`; in `TideQuirks.cpp:288`, relocate a hero standing on the broken floe back to `Door()` (just as `Gnome` is returned to hand).

---

## 16. Stationary `Stays` hazards (Sandcastles / Goose eggs) can be kicked, signed, dragged, jumped, or looped — and push abilities bypass Endless anti-stall

- **Where:** `Game/Source/WipeoutBuggy/TideAttack.cpp:992, 1005, 1011, 1018`, `Game/Source/WipeoutBuggy/TideLegends.cpp:465, 499`, `Game/Source/WipeoutBuggy/TideEvents.cpp:109, 168`, `Game/Source/WipeoutBuggy/TideMoreIslands.cpp:153`
- **Severity:** Medium (stationary hazards teleport/slide/convert; active push abilities can stall Endless past `bMarch`)
- **How to trigger:**
  1. `Golden Boot` (`TideAttack.cpp:1005`) lacks `!Top->Is(Stays)` and can kick a Sandcastle or Goose egg to `Along = 0` (putting it behind `Shoreline` if `Ashore` resets, or across the whole map).
  2. `Transfer of the Century` (`TideAttack.cpp:1018`) lacks `!Top->Is(Stays)` and can sign a Sandcastle or Goose egg onto the player's team.
  3. `Main Attraction` (`TideLegends.cpp:465`), `Bermuda Plughole` (`TideLegends.cpp:499`), `Shortcut` (`TideEvents.cpp:109`), moving events (`TideEvents.cpp:168`), and `Roundabout` (`TideMoreIslands.cpp:153`) all omit `!U.Is(Stays)`, dragging/teleporting stationary Sandcastles and Goose eggs.
  4. `Royal Flush` (`TideAttack.cpp:992`), `Golden Boot` (`:1005`), and `The Big Hunk` (`:1011`) run inside `Match::Use()` outside `Match::Step()`'s `Were[I]` rollback check (`TideDefense.cpp:391-396`), bypassing both `U.Mood()` diminishing returns and Endless `bMarch` anti-stall.
- **Fix:** Exclude `Is(Stays)` from target selection / movement in each site above, and respect `U.Mood()` and Endless `U.Stuck > 9.5f` when pushing inside `Match::Use()`.

---

## 17. Beach Bag `Ice bucket` bypasses `Hold()` (freezing unholdable `Tire roller`s, `Chain`s, friendly converted surfers, and ignoring `Strong coffee`)

- **Where:** `Game/Source/WipeoutBuggy/TideBag.cpp:48`
- **Severity:** Medium (Beach Bag helper breaks enemy immunities, freezes friendly converted surfers, and ignores Endless curse)
- **How to trigger:**
  1. Use **Ice bucket** (`Helper::Bucket`) while `Tire roller` ("nobody can hold him"), linked `Chain` surfers ("nobody can push or stop them"), `Down` twins, `Under`ground sharks, or Shirt-converted friendly surfers (`Side > 0`) are on the map, or under the `Strong coffee` curse (`Curse::Coffee`).
  2. Line `48` writes `U.Held = std::max(U.Held, ...)` directly instead of calling `Hold(U, ...)` and only checks `U.Health > 0 && U.Ashore` (not `!U.Away()`), bypassing every immunity and curse check.
- **Fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TideBag.cpp
+++ b/Game/Source/WipeoutBuggy/TideBag.cpp
@@ -45,7 +45,7 @@ namespace Tide
 			// Somebody has to have sent it. Who did counts its wipeouts.
 			for (int I = 0; I < int(Roads.size()); ++I) Lay(Towers.front(),Item::Bus,I,Roads[size_t(I)].Length-15,5,95,40+9.f*float(Wave),430,1000,Steps);
 			break;
-		case Helper::Bucket: for (auto& U : Pack) if (U.Health > 0 && U.Ashore) { U.Held = std::max(U.Held,U.Boss() ? 1.2f : 4.f); U.Iced = std::max(U.Iced,1); } break;
+		case Helper::Bucket: for (auto& U : Pack) if (!U.Away()) { Hold(U, U.Boss() ? 1.2f : 4.f); if (U.Held > 0) U.Iced = std::max(U.Iced,1); } break;
 		case Helper::Sand: Bags = Sandbags; break;
```

---

## 18. `Melon dad` and Boss of the Week `Gulp()` bypass Beach Bag sandbags (`Bags`)

- **Where:** `Game/Source/WipeoutBuggy/TideRiders.cpp:430`, `Game/Source/WipeoutBuggy/TideWeek.cpp:248` (compare `Game/Source/WipeoutBuggy/TideDefense.cpp:406-408`)
- **Severity:** Medium (paid Sandbags fail to absorb Melon dad throws or Giant boss sips)
- **How to trigger:**
  1. Activate Sandbags from the Beach Bag (`Game.Bags > 0`).
  2. Let a `Melon dad` throw a melon (`TideRiders.cpp:430`) or let a Boss of the Week drink from the tank (`TideWeek.cpp:248`).
  3. Both subtract directly from `Life` without decrementing `Bags`.
- **Fix:** Deduct `const int Caught = std::min(Bags, Takes); Bags -= Caught;` before subtracting `Takes - Caught` from `Life` (matching `TideDefense.cpp:406-408`).

---

## 19. Single-target / all-target abilities waste their full cooldown when fired before any surfer crosses `Shoreline`

- **Where:** `Game/Source/WipeoutBuggy/TideAttack.cpp:935-1029`
- **Severity:** Medium (player loses a 20–45s cooldown for zero effect)
- **How to trigger:**
  1. Press Send Wave, then immediately trigger a tower ability (`Absolute Zero`, `Mega Battery`, `Golden Boot`, `Please Sit Down`, `Transfer of the Century`, `Hostile Takeover`, `Blockbuster`) during the first second before any surfer reaches `Shoreline` (`130.f`).
  2. `All` is empty / `Top == nullptr`, yet `Match::Use()` has already assigned `T.Special = Cool(...)` and returns `true`.
- **Fix:** Validate `!All.empty()` / `Top != nullptr` before committing cooldown and returning `true` for abilities that require a target.

---

## 20. `Wave == Last()` prevents winning if `Wave` ever exceeds `Last()`

- **Where:** `Game/Source/WipeoutBuggy/TideDefense.cpp:444`
- **Severity:** Medium (non-Endless match cannot finish if `Wave > Last()`)
- **How to trigger:** If `Wave` ever exceeds `Last()` in a non-Endless match (e.g. via F1 `Skip`), line `444` evaluates `Wave == Last() && !Endless` as `false` and loops in `Phase::Ready` forever.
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

## 21. `Starter kit` (`Gain::Head`) ignores `Structure::Roof` upgrade caps

- **Where:** `Game/Source/WipeoutBuggy/TideDefense.cpp:151-152`
- **Severity:** Medium (bypasses `Rule().Roof` whenever workshop upgrades are active, e.g. via F1 `Benchful == 1` or any future roofed special rule)
- **How to trigger:** Enable workshop upgrades (`Gain::Head` on a tower) in a match whose `Rule().Roof` is `0` (e.g. custom island with F1 `"The workshop" = "Everything"`). Lines `151-152` set `T.A = T.B = StartSteps` without clamping to `T.Roof`.
- **Fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TideDefense.cpp
+++ b/Game/Source/WipeoutBuggy/TideDefense.cpp
@@ -148,8 +148,8 @@ namespace Tide
 		// The workshop: a few extra steps from the start, free.
 		if (Has(Tune.Shop, Type, Gain::Head))
 		{
-			T.A = StartSteps;
-			T.B = StartSteps;
+			T.A = std::min(StartSteps, T.Roof);
+			T.B = std::min(StartSteps, T.Roof);
 		}
```

---

## 22. Free Play (`bPlayful` / `bPretend`) still overwrites permanent race records (`Fastest`, `Shiny`)

- **Where:** `Game/Source/WipeoutBuggy/TideRaceShow.cpp:88-95`
- **Severity:** Medium (Free Play — `"Try what you like. Nothing counts here"` — writes permanent profile records)
- **How to trigger:**
  1. Start Free Play (`StartFree()`, `TideClub.cpp:178-184`, sets `bPlayful = bPretend = true`) or use F1 cheats (setting `bPretend = true` or raising `Tune.Parole`).
  2. Complete a between-wave race: `RaceStep()` (`TideRaceShow.cpp:88`) only checks `if (R.Took > 0 && !bRobot)`, ignoring `bPretend` and `bPlayful`, and writes `Fastest[Map][K]`, `Shiny[Map][K]`, and `Write()` to the permanent profile.
- **Fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TideRaceShow.cpp
+++ b/Game/Source/WipeoutBuggy/TideRaceShow.cpp
@@ -85,7 +85,7 @@ void FTideBoard::RaceStep(SMenuScreens& M, float Dt)
 	Play(M,R.Last == Tide::Medal::None ? TEXT("race_finish_lose") : TEXT("race_finish_win"),0,.8f);
 	const int Map = Game.Map, K = FMath::Clamp(R.Which,0,Tide::CoursesEach-1);
-	if (R.Took > 0 && !bRobot)
+	if (R.Took > 0 && !bRobot && !bPretend && !bPlayful)
 	{
 		const int Time = FMath::RoundToInt(R.Took*100);
```

---

## 23. `DealBargain()` checks `Rule().Lives` instead of `Rule().Lives == 1`, excluding life prizes on custom islands

- **Where:** `Game/Source/WipeoutBuggy/TideCurses.cpp:70` (compare `Game/Source/WipeoutBuggy/TideRules.cpp:82`)
- **Severity:** Low-Medium (inconsistent rule logic)
- **How to trigger:** Enter Endless on any custom island (`TideMakerPlay.cpp:195` sets `T.Lives = Now.Get(Dial::Lives)`, which is always `>= 1`, e.g. `20` or `100`). `Deal()` (`TideRules.cpp:82`) only excludes `Prize::Lives` and `Prize::Breath` when `Rule().Lives == 1`, whereas `DealBargain()` (`TideCurses.cpp:70`) checks `&& Rule().Lives`, banning both prizes on every custom island regardless of life count.
- **Fix:** Change `&& Rule().Lives` to `&& Rule().Lives == 1` at `TideCurses.cpp:70`.

---

## 24. Captain Crumbs's `All you can eat` (L9-0) ignores `More.bNoCrates`, and Kevin's `Promoted!` leaves auras stale between waves

- **Where:** `Game/Source/WipeoutBuggy/TideTalents.cpp:594, 800-805`
- **Severity:** Low-Medium
- **How to trigger:**
  1. **Crumbs (`:594`):** In any mode/rule setting `More.bNoCrates = true`, casting `Snack time` with `All you can eat` still drops a crate.
  2. **Kevin (`:800-805`):** With `Promoted!`, `TalentEvening()` rotates `T.Role` at wave end without calling `Support()`, leaving the newly copied hero's aura (Nana, DJ Coconut, Auntie Gravity) and range preview stale until the next build/upgrade or 0.2s into the next wave.
- **Fix:** Guard `:594` with `if (!More.bNoCrates)` and call `Support()` at `:804`.

---

## 25. Forward-compatibility save hazards: brittle `Felled` length check and `Shop` JSON `double` bit-width ceiling

- **Where:** `Game/Source/WipeoutBuggy/TideWeekShow.cpp:97-98`, `Game/Source/WipeoutBuggy/TideBoard.cpp:50, 117`
- **Severity:** Low-Medium (silent profile data loss on future content updates)
- **Details:**
  1. `TideWeekShow.cpp:97-98`: `RecallShows()` requires exact length `Wall.Len() == 2 * Tide::Giants`. Adding an 11th Giant boss in a future update will silently wipe every player's `Felled` boss wall to 0 on load. Fix: iterate up to `FMath::Min(Wall.Len(), 2 * Tide::Giants)`.
  2. `TideBoard.cpp:50, 117`: `Shop` is a 64-bit bitmask (`unsigned long long`) serialized as a JSON `double` (53 exact integer bits). With `15` tower kinds + `CarBench` + `TankBench` = `17` benches x 3 gains = **51 bits** already in use, adding **one** more tower kind (`18 * 3 = 54` bits) will silently corrupt low bits of `Shop` on save/load. Fix: serialize `Shop` as a hex/decimal string (with numeric fallback on load).

---

## 26. Partial Junk-clearing progress (`Odd.Work[8]`) is dropped on save/resume, and `Quirk::Junk` lacks a `< 8` bounds guard

- **Where:** `Game/Source/WipeoutBuggy/TideBoard.cpp:182, 208`, `Game/Source/WipeoutBuggy/TideQuirks.h:54`, `Game/Source/WipeoutBuggy/TideQuirks.cpp:218-221`
- **Severity:** Low-Medium
- **How to trigger:**
  1. On **Spring Cleaning** (`Quirk::Junk`), partially clear a heap (e.g. 18s of 20s), finish the wave, leave, and resume. `Odd.Work` is not serialized in `#odd=`, resetting clearing progress to `0`.
  2. `Odd.Work` has fixed size `8` (and `Odd.Tidy` is masked to `& 255u` at `TideBoard.cpp:208`), while `TideQuirks.cpp:218` loops over all `C.Where.size()` entries with no `< 8` guard (safe on Spring Cleaning's 6 heaps today, OOB write if a map ever adds `> 8` heaps).

---

## 27. `Robot::Act()` checks `Charge == 30` instead of `Charge >= SeaAt()`, disabling Backwash after `Prize::Sea`

- **Where:** `Game/Source/WipeoutBuggy/TideRobot.cpp:86`
- **Severity:** Low (Island Maker difficulty-grading robot stops using Backwash once it picks `Spring tide`)
- **How to trigger:** When the Island Maker's `Verdict` robot picks `Prize::Sea` (`SeaAt() == 20`), `Game.Charge` caps at `20` and never equals `30`, so line `86` (`Game.Charge == 30`) never fires `Game.Ring()` again.
- **Fix:** Change `Game.Charge == 30` to `Game.Charge >= Game.SeaAt()`.

---

## 28. Minor edge cases & maintenance items

- **`Mend()` troop caps (`Game/Source/WipeoutBuggy/TideMaker.cpp:181`):** `std::clamp(T.Many, 1, std::max(1, std::min(MostInTroop, Room)))` still grants `1` per subsequent troop even after `Room` reaches `0`, allowing up to `MostChiefs + 3 = 9` bosses or `MostInWave + 1 = 151` riders in one hand-made wave.
- **`LineUp()` mutates state before `Draw()` check (`Game/Source/WipeoutBuggy/TideRace.cpp:127-140`):** Overwrites `Race.Which`, `Race.Track`, `Race.Ghost`, and `Race.Quickest` before `if (bHit && !Draw(C, Ground, &Shut)) return false;`.
- **Unbounded static caches (`Game/Source/WipeoutBuggy/TideCourses.cpp:399, 407`):** `TerrainOn()` and `CoursesOn()` cache every edited custom island hash forever without eviction.
- **`Spoils::Sea` offered when `More.bNoSea` (`Game/Source/WipeoutBuggy/TideRace.cpp:112`):** `Kindle()` skips `Spoils::Purse` when `Pay() <= 0`, but does not skip `Spoils::Sea` when `More.bNoSea` is set.
- **Dead duplicate `Match::Move()` (`Game/Source/WipeoutBuggy/TideAttack.cpp:734-787`):** Uncalled duplicate of `Match::StepThings()` that can drift silently as fixes land in `StepThings()`.
