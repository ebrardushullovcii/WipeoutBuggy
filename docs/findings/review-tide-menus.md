# Tower Defense Review — Part 2 of 3: Menus, Screens, HUD, and Input

- **Base commit:** `e83f3d55ae76149f2ecbc9b357ddfedf5b5ff74e` (`origin/claude/project-thread-u5ix0m`)
- **Branch:** `vm/review-tide-menus`
- **Read in full (31 files, 9,825 lines + `MenuScreens.h/.cpp` Tide/Modes diffs):**
  - Core board, HUD, cards, and input: `TideBoard.h` (475), `TideBoard.cpp` (965), `TideWheel.cpp` (117), `TideShelf.cpp` (291), `TideCard.cpp` (711), `TidePaint.cpp` (788)
  - Pages, progression, and overlays: `TidePages.cpp` (411), `TideIslesPage.cpp` (237), `TideBook.cpp` (233), `TideClub.cpp` (216), `TideSchool.cpp` (161), `TideCurseShow.cpp` (147), `TideRaceShow.cpp` (277), `TideWeekShow.cpp` (512), `TideMakerShow.h` (163), `TideMakerShow.cpp` (1397)
  - Menu integration, tests, and shared menu/sign helpers: `MenuTide.cpp` (1011), `MenuTideShow.cpp` (466), `MenuTideMaker.cpp` (222), `MenuTidePace.cpp` (128), `MenuTideWeek.cpp` (89), `MenuTideModes.cpp` (35), `MenuWay.h` (60), `MenuWay.cpp` (265), `MenuWayModes.cpp` (39), `MenuKit.h` (77), `MenuKit.cpp` (138), `GameModes.h` (42), `GameModes.cpp` (41), `TowerSigns.h` (37), `TowerSignsDraw.cpp` (74), plus the Tide/Modes hunks of `MenuScreens.h` and `MenuScreens.cpp`
  - Cross-checked (not reviewed for Part 1/Part 3 bugs): `TideDefense.h/.cpp`, `TideIslands.h`, `TideCareer.h`, `TideWeek.h/.cpp`, `TideRace.h/.cpp`, `TideCurses.h/.cpp`, `TideBag.cpp`, `TideRules.cpp`, `TideTowers.cpp`, `TideLegends.h/.cpp`, `TideTalents.cpp`, `TideHeroes.cpp`, `TideMaker.cpp`, `ButtonBindings.inl`
- **Not reviewed (out of scope — Parts 1 and 3):** Tower Defense simulation/rules (`TideAttack`, `TideRiders`, `TideWaves`, `TideEvents`, `TideQuirks`, `TideCourses`, `TideShape`, `TideRobot`, `TideMaker*` core) and 3D world/visuals/audio (`TideWorld`, `TideCrew`, `TideLand`, `TideMarks`, `TidePlays`, `TideSound`, `TideLooks`, `TideSprites`, `TideStones`, `TideAside`, `TideKeepsake`, `TideTalentShow`, `TideRankShow`, `TideMergeShow`, `TideHitShow`, `TideIslandShow`, `TideLegendShow`, `TideQuirkShow`, `TideRaceWorld`).

All 23 findings below were verified against the rules headers and implementations. None are guesses. Findings are ordered worst first.

---

## 1. Undefined behavior: 32-bit shift on `FTideBoard::Met` for the Surfer King (`Tide::King == 32`)

- **Severity:** High (C++ undefined behavior, broken unlock & intro card for the final boss)
- **Where:**
  - `Game/Source/WipeoutBuggy/TideBoard.h:134` (`uint32 Met = 0;`)
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:63`, `:115`, `:309`, `:318`
  - `Game/Source/WipeoutBuggy/TidePaint.cpp:685`
  - `Game/Source/WipeoutBuggy/TideBook.cpp:51`
- **Why it happens:** `Tide::Riders` is **33** (`TideDefense.h:17-19`), with `Tide::King == 32`. Shifting a 32-bit `uint32` by `32` (`1u << 32`, `Met >> 32`) is C++ undefined behavior.
  - On x86-64, 32-bit shift counts wrap modulo 32, so `1u << 32` becomes `1u << 0` (the plain Surfer's bit):
    - In `TideBook.cpp:51`, as soon as the player has met a plain Surfer on wave 1 of their first game, **the Surfer King is falsely unlocked in The Book** even though `Toll[Tide::King] == 0`.
    - In `TideBoard.cpp:318`, the Surfer King **never shows his `"New: Surfer King"` intro card** because bit 0 is already set.
  - On ARM64, a 32-bit shift by 32 evaluates to `0`, so the King's bit can never be set in `Met` and his `"New:"` card repeats every time.
- **How to trigger:** Play Wave 1 on Island 0 (so `Met` gets bit 0 for `Surfer`), then open **The book -> Surfers** and inspect the last entry (Surfer King). On x86-64 it is already unlocked without ever meeting or beating him.
- **Suggested fix:** Widen `Met` to `uint64` (33 bits fit exactly in JSON `double`, which is exact up to 53 bits).

```diff
--- a/Game/Source/WipeoutBuggy/TideBoard.h
+++ b/Game/Source/WipeoutBuggy/TideBoard.h
@@ -131,7 +131,7 @@ struct FTideBoard
 	void Refuse(const FString& Words) { Tell(Words); FTideSound::Did = FTideSound::EDid::Refused; }
 	void Backwash();
 	/** The riders this player has met, one bit each, and whose card is up. */
-	uint32 Met = 0;
+	uint64 Met = 0;
 	int Card = -1;
 	float CardLeft = 0;
 	void Introduce(float Dt);
--- a/Game/Source/WipeoutBuggy/TideBoard.cpp
+++ b/Game/Source/WipeoutBuggy/TideBoard.cpp
@@ -60,7 +60,7 @@ FTideBoard::FTideBoard()
 	double Known = 0;
 	if (Data->TryGetNumberField(TEXT("Crew"),Known)) Crew = FMath::Clamp(int(Known),1,int(Tide::Kinds));
 	else for (int I = 0; I < Tide::Maps; ++I) for (int D = 0; D < Tide::Levels; ++D) if (Best[I][D] || Farthest[I][D] > 1) Crew = Tide::Kinds;
-	if (Data->TryGetNumberField(TEXT("Met"),Known)) Met = uint32(FMath::Clamp(Known,0.,4294967295.));
+	if (Data->TryGetNumberField(TEXT("Met"),Known)) Met = uint64(FMath::Clamp(Known,0.,double((uint64(1) << Tide::Riders) - 1)));
 	if (Data->TryGetNumberField(TEXT("Glued"),Known)) Glued = uint32(FMath::Clamp(Known,0.,double((1u << Tide::Merges)-1)));
 	if (Data->TryGetNumberField(TEXT("Crowned"),Known)) Crowned = uint32(FMath::Clamp(Known,0.,double((1u << Tide::Kinds)-1)));
 	if (FString Line; Data->TryGetStringField(TEXT("Toll"),Line)) Recall(Line);
@@ -306,16 +306,16 @@ bool FTideBoard::Resume()
 
 void FTideBoard::Seen()
 {
-	if (Card >= 0 && !(Met & (1u << Card))) { Met |= 1u << Card; Write(); }
+	if (Card >= 0 && Card < Tide::Riders && !(Met & (uint64(1) << Card))) { Met |= uint64(1) << Card; Write(); }
 	Card = -1;
 }
 
 void FTideBoard::Introduce(float Dt)
 {
 	// A card about everybody new, one after another.
 	if (Card >= 0 && Toast <= 0 && Tool < 0 && (CardLeft -= Dt) <= 0) Seen();
 	if (Card >= 0) return;
-	for (const auto& Some : Game.Next().Coming) if (!(Met & (1u << Some.Type))) { Card = Some.Type; CardLeft = 7; return; }
+	for (const auto& Some : Game.Next().Coming) if (Some.Type >= 0 && Some.Type < Tide::Riders && !(Met & (uint64(1) << Some.Type))) { Card = Some.Type; CardLeft = 7; return; }
 }
--- a/Game/Source/WipeoutBuggy/TidePaint.cpp
+++ b/Game/Source/WipeoutBuggy/TidePaint.cpp
@@ -682,7 +682,7 @@ void FTideBoard::Paint(SMenuScreens& M, FPainter& P)
 		// Who is new, where it covers nothing. A tap puts it away.
 		const Tide::Visitor& W = Tide::Visitors[Card];
 		P.Image(RiderArt(Card),{LX+17,LY+6},{76,76});
-		const FString Who = FString(Met & (1u << Card) ? TEXT("") : TEXT("New: ")) + UTF8_TO_TCHAR(W.Name);
+		const FString Who = FString(Met & (uint64(1) << Card) ? TEXT("") : TEXT("New: ")) + UTF8_TO_TCHAR(W.Name);
 		Fitted(P,Who,{LX+106,LY+25},236,EFont::Sign,30,Mustard,EAlign::Left);
 		const FString Tip = UTF8_TO_TCHAR(W.Tip);
 		P.Wrapped(Tip,{LX+359,LY+(Measure(Tip,Font(EFont::Bold,25)).X > 620 ? 12.f : 28.f)},632,EFont::Bold,25,Cream,1.03f);
--- a/Game/Source/WipeoutBuggy/TideBook.cpp
+++ b/Game/Source/WipeoutBuggy/TideBook.cpp
@@ -48,7 +48,7 @@ void FTideBoard::ShowBook(SMenuScreens& M, Sign::FPainter& P, float X)
 	const TArray<int>& All = TideBookLocal::Folk();
 	const int Many = Chapter == 0 ? All.Num() : Chapter == 1 ? int(Tide::Kinds) + 1 : Chapter == 2 ? int(Tide::Merges) : Chapter == 3 ? int(Tide::Kinds) : int(Tide::Heroes), Row = Chapter == 0 ? 6 : Chapter == 4 ? 3 : 4;
 	const float Cell = 880.f / Row, Tall = FMath::Min(Cell, 760.f / ((Many + Row - 1) / Row));
-	const auto Knows = [&](int I) { return bAll || (Chapter == 0 ? Toll[All[I]] > 0 || (Met >> All[I] & 1) : Chapter == 1 ? (I == Tide::Kinds ? bGnorman : Open(I)) : Chapter == 4 ? Known(I) : ((Chapter == 2 ? Glued : Crowned) >> I & 1) != 0); };
+	const auto Knows = [&](int I) { return bAll || (Chapter == 0 ? Toll[All[I]] > 0 || ((Met >> All[I] & 1ull) != 0) : Chapter == 1 ? (I == Tide::Kinds ? bGnorman : Open(I)) : Chapter == 4 ? Known(I) : ((Chapter == 2 ? Glued : Crowned) >> I & 1) != 0); };
```

---

## 2. Stale `Kept` save hijacks `"Only that wave again"` and `"Continue"` across games, and deletes the older saved game

- **Severity:** High (cross-game save corruption / loss of a shelved game)
- **Where:**
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:142-145` (`Keep()` skips saving while `!Game.Wave && Bare()`)
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:465-506` (`Begin()` never clears `Kept`)
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:586-587` (`Lost = ... ? FString() : Kept; ... Forget();`)
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:823` (`Launch()` sends Wave 1 without clearing/updating `Kept`)
- **How to trigger:**
  1. Have a shelved game in `Kept` (e.g., Island 3, Wave 12).
  2. On the Islands page, pick Island 0 and click `"Start a new game here"`.
  3. Build no towers (`Bare() == true`) and click `"Start wave 1"`. `Keep()` was never called, so `Kept` still holds Island 3, Wave 12.
  4. Either:
     - **Lose Wave 1:** `TideBoard.cpp:586` sets `Lost = Kept` (Island 3, Wave 12!) and line 587 calls `Forget()`, wiping Island 3's save from disk. Clicking `"Only that wave again, for one star"` on Island 0's defeat screen loads **Island 3, Wave 12** with `bHelped = true`, capping that older game at 1 star.
     - **Leave during Wave 1:** `Back()` says `"You can continue later, from the start of this wave."`, you leave, and `"Continue"` loads Island 3, Wave 12 instead of Island 0.
- **Suggested fix:** When `Launch()` actually starts Wave 1 (`Game.Wave == 0` and `Bare()`), clear any stale `Kept` from an earlier game (keeping the nice property that backing out on Wave 0 before building or launching preserves the old `Kept`).

```diff
--- a/Game/Source/WipeoutBuggy/TideBoard.cpp
+++ b/Game/Source/WipeoutBuggy/TideBoard.cpp
@@ -820,7 +820,7 @@ void FTideBoard::Launch(SMenuScreens& M)
 	if (!bPaused && Game.Hurry()) { Play(M,TEXT("tide_wave_go"),7,.7f); Delay = 0; return; }
 	// A second tap right after sending a wave is a slip, not a pause.
 	if (Game.State == Tide::Phase::Running) { if (bPaused || Game.WaveAge > .4f) bPaused = !bPaused; }
-	else if (Game.Send()) { Undone.Reset(); Began.Reset(); for (const auto& T : Game.Towers) Began.Add(T.Id,T.Kills); Tally = 0; bPaused = false; Delay = 0; Toast = 0; Play(M,Game.Next().Boss >= 0 && bThrough ? TEXT("van_entrance") : TEXT("tide_wave_go"),Game.Next().Boss >= 0 && bThrough ? 1 : 7,.65f); /* in the real world each boss brings a sound of their own */ }
+	else if (Game.Send()) { if (Game.Wave == 1 && Bare()) Forget(); Undone.Reset(); Began.Reset(); for (const auto& T : Game.Towers) Began.Add(T.Id,T.Kills); Tally = 0; bPaused = false; Delay = 0; Toast = 0; Play(M,Game.Next().Boss >= 0 && bThrough ? TEXT("van_entrance") : TEXT("tide_wave_go"),Game.Next().Boss >= 0 && bThrough ? 1 : 7,.65f); /* in the real world each boss brings a sound of their own */ }
 }
```

---

## 3. Leaving Endless right after `"Keep going for a high score"` loses the entire game despite promising `"You can continue this game later."`

- **Severity:** High (data loss — entire 20–50 wave game discarded)
- **Where:**
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:581` (`Forget()` clears `Kept` on Win)
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:404-409` (`GoOn()` never calls `Keep()`)
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:838` (`Back()` tells the player `"You can continue this game later."`)
- **How to trigger:** Win the final wave of any island (`Update()` calls `Forget()`). Click `"Keep going for a high score"`. On the first bargain screen (before picking a card), press `Escape`, read `"You can continue this game later."`, and click `"Leave"`. On the Islands page, there is no `"Continue"` button — the run is gone.
- **Suggested fix:** Call `Keep();` in `FTideBoard::GoOn()`. (`Resume()` already restores `Game.Endless`, `Game.Wave`, and calls `Game.Deal()` at line 303, which deterministically re-deals the first bargain.)

```diff
--- a/Game/Source/WipeoutBuggy/TideBoard.cpp
+++ b/Game/Source/WipeoutBuggy/TideBoard.cpp
@@ -406,6 +406,7 @@ void FTideBoard::GoOn(SMenuScreens& M)
 	Game.GoOn();
 	Delay = 2.8f; M.Sound(TEXT("ui_click"),3);
 	Tell(TEXT("Now it never ends"));
+	Keep();
 }
```

---

## 4. Race course picker (`bCourses`) cannot be closed with `Escape`, `Right-click`, or `Gamepad B`; those inputs leak to `"Leave now?"` and driver movement

- **Severity:** High (broken cancel/back input + accidental leave prompt / driver movement behind overlay)
- **Where:**
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:854` (lets `Escape`, `RightMouseButton`, and `Gamepad_FaceButton_Right` pass through when `bCourses` is open)
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:870` (right-click sends the driver — missing `!bCourses`)
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:826-842` (`Back()` never checks `bCourses`)
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:774` (`if (bCourses) { bCourses = false; return; }` was mistakenly placed in `Merge()` instead of `Back()`)
- **How to trigger:** Between waves when a race is offered (e.g., after Wave 3), click the red `"Race for ..."` banner to open `"Pick a course"`.
  - Press `Escape` or `Gamepad B`: instead of closing `"Pick a course"`, `Back()` opens `"Leave now?"` on top of the still-open course picker.
  - Right-click anywhere in 3D mode: line 870 triggers `Send(M, Eye->Under(M.MouseAt))`, driving the hero behind the overlay instead of dismissing it.
- **Suggested fix:** Move the `bCourses` check from `Merge()` into `Back()`, and guard line 870 with `&& !bCourses`.

```diff
--- a/Game/Source/WipeoutBuggy/TideBoard.cpp
+++ b/Game/Source/WipeoutBuggy/TideBoard.cpp
@@ -771,7 +771,6 @@ void FTideBoard::FuseWith(int Partner)
 
 void FTideBoard::Merge()
 {
-	if (bCourses) { bCourses = false; return; }
 	if (bMerge) { bMerge = false; return; }
 	if (!Game.Valid(Selected)) return;
 	for (int I = 0; I < int(Game.Towers.size()); ++I) if (Game.RecipeFor(Selected,I) >= 0)
@@ -828,6 +827,7 @@ void FTideBoard::Back(SMenuScreens& M)
 	if (bRules) { bRules = false; M.PageAt = M.Now; M.Spots.Focus("Rules"); return; }
 	if (bSetup && View != EView::Islands) { M.Spots.Focus(View == EView::Today ? "Today" : View == EView::Workshop ? "Workshop" : View == EView::Book ? "Book" : "Souvenirs"); View = EView::Islands; M.PageAt = M.Now; return; }
 	if (bSetup) { if (Home && M.Owner.IsValid() && Home(M.Owner->GetWorld())) return; M.Open(EMenu::Modes); M.Spots.Focus("TowerDefense"); return; }
+	if (bCourses) { bCourses = false; return; }
 	if (bMerge) { bMerge = false; return; }
 	if (Game.Gnome.Is == Tide::Angler::InHand) { Game.Gnome = Tide::Angler(); return; }
 	if (Selected >= 0 || Tool >= 0) { Selected = Tool = -1; return; }
@@ -867,7 +867,7 @@ bool FTideBoard::Press(SMenuScreens& M, FKey Key)
 		if (Key == EKeys::Enter || Key == EKeys::Gamepad_FaceButton_Bottom || Key == EKeys::Up || Key == EKeys::Down || Key == EKeys::Left || Key == EKeys::Right || Key == EKeys::Gamepad_DPad_Up || Key == EKeys::Gamepad_DPad_Down || Key == EKeys::Gamepad_DPad_Left || Key == EKeys::Gamepad_DPad_Right) return false;
 	}
 	// The right button sends the driver, unless there is something to put away first.
-	if (Key == EKeys::RightMouseButton && Eye && !bSetup && !bRules && !Game.Finished() && Tool < 0 && !bMerge && Game.Hired() >= 0) { Send(M,Eye->Under(M.MouseAt)); return true; }
+	if (Key == EKeys::RightMouseButton && Eye && !bSetup && !bRules && !bCourses && !Game.Finished() && Tool < 0 && !bMerge && Game.Hired() >= 0) { Send(M,Eye->Under(M.MouseAt)); return true; }
 	if (Key == EKeys::Gamepad_FaceButton_Left && !bSetup && !Game.Finished() && Tool < 0 && (Selected < 0 || (Game.Valid(Selected) && Game.Towers[Selected].Star >= 0))) { Send(M,Cursor); return true; }
 	if (Key == EKeys::Escape || Key == EKeys::RightMouseButton || Key == EKeys::Gamepad_FaceButton_Right) { Back(M); return true; }
```

---

## 5. Beach Bag overlay (`bBag`) leaks gameplay hotkeys to the board behind it

- **Severity:** High (unintended Backwash, wave launch, undo, tower selection, or driver commands while the bag is open)
- **Where:** `Game/Source/WipeoutBuggy/TideBoard.cpp:861-868`
- **Why it happens:** Unlike `Asks()` (line 851 `return false;`) and `bCourses` (line 858 `return false;`), the `if (bBag && !bSetup)` block handles close keys, `1–6`, and arrow/Enter keys, and then **falls straight through** to lines 870–913 with no `return true;`!
- **How to trigger:** Open the Beach Bag (`V` or click `Bag`), then press `Space`, `F`, `Z`, `Q`, `E`, `Tab`, `R`, `7–0`, or `Gamepad X`. The action executes on the board behind the open bag.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TideBoard.cpp
+++ b/Game/Source/WipeoutBuggy/TideBoard.cpp
@@ -865,6 +865,7 @@ bool FTideBoard::Press(SMenuScreens& M, FKey Key)
 		static const FKey Six[] = { EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Six };
 		for (int I = 0; I < Tide::Helpers; ++I) if (Key == Six[I]) { UseHelper(M,I); return true; }
 		if (Key == EKeys::Enter || Key == EKeys::Gamepad_FaceButton_Bottom || Key == EKeys::Up || Key == EKeys::Down || Key == EKeys::Left || Key == EKeys::Right || Key == EKeys::Gamepad_DPad_Up || Key == EKeys::Gamepad_DPad_Down || Key == EKeys::Gamepad_DPad_Left || Key == EKeys::Gamepad_DPad_Right) return false;
+		return true;
 	}
```

---

## 6. Workshop's big mustard `"Build for N shells"` sign is a dead plate with no click handler

- **Severity:** High (prominent primary CTA does nothing when clicked with a mouse or tapped on touch)
- **Where:** `Game/Source/WipeoutBuggy/TidePages.cpp:130-136`
- **Why it happens:** The bottom-right plate (`Go(M.W-590, M.H-134)`, `Large(560, 104)`) sits in the exact primary-button slot used by every other Tower Defense page and even displays the `Accept` key cap, yet it only calls `P.Plate(...)` and never calls `M.Add(...)`. Buying only works by clicking the small bench card on the left. (Also, line 135 draws the key cap without checking `!Fingers::Used()` / `!bTouch`.)
- **How to trigger:** Open **Workshop** with at least 2 shells, hover any bench on the left, then click the big mustard `"Build for 2 shells"` sign on the bottom right. Nothing happens.
- **Suggested fix:** Extract the buy action into a lambda shared by the bench cards and an `M.Add("ShopBuy", Go, Large, ...)` button (matching `MenuWay.cpp:241`).

```diff
--- a/Game/Source/WipeoutBuggy/TidePages.cpp
+++ b/Game/Source/WipeoutBuggy/TidePages.cpp
@@ -66,6 +66,15 @@ void FTideBoard::ShowShop(SMenuScreens& M, Sign::FPainter& P, float X)
 	const float Room = M.W-34-624;
 	const int Across = FMath::Clamp(int(Room/210),6,9), Rows = (Tide::Benches+Across-1)/Across;
 	const float Wide = (Room-(Across-1)*12)/Across, Tall = FMath::Min((M.H-130-150-(Rows-1)*14)/Rows,300.f);
+	const auto BuyBench = [this,&M](int B, FName Id)
+	{
+		const int Had = Tide::Bought(Shop,B);
+		if (Had >= Tide::BenchSteps || ShellsLeft() < Tide::BenchCost[Had]) { M.Shake(Id); return; }
+		Shop = Tide::With(Shop,B,Had+1);
+		Lift[B].Speed = 7;
+		Play(M,TEXT("tower_upgrade"),3,.7f);
+		Write();
+	};
 	for (int B = 0; B < Tide::Benches; ++B) if (M.On(FName(*FString::Printf(TEXT("Bench%d"),B)))) Bench = B;
 	for (int B = 0; B < Tide::Benches; ++B)
 	{
@@ -91,15 +100,7 @@ void FTideBoard::ShowShop(SMenuScreens& M, Sign::FPainter& P, float X)
 			TideClubLocal::Shell(Q,{Wide-36,Tall-35},15);
 		}
 		P.Layer = Q.Layer;
-		M.Add(Id,At,Size,[this,&M,B,Id]
-		{
-			const int Had = Tide::Bought(Shop,B);
-			if (Had >= Tide::BenchSteps || ShellsLeft() < Tide::BenchCost[Had]) { M.Shake(Id); return; }
-			Shop = Tide::With(Shop,B,Had+1);
-			Lift[B].Speed = 7;
-			Play(M,TEXT("tower_upgrade"),3,.7f);
-			Write();
-		},true);
+		M.Add(Id,At,Size,[BuyBench,B,Id] { BuyBench(B,Id); },true);
 	}
 
 	// ---- the one that is chosen
@@ -129,10 +130,11 @@ void FTideBoard::ShowShop(SMenuScreens& M, Sign::FPainter& P, float X)
 	// What a press on its card does, in the place where every page has its big sign.
 	const FKeyName Key = FGameSettings::Get().Hint(EAct::Accept);
 	const FVector2f Go(M.W-590,M.H-134), Large(560,104);
-	P.Plate(bCan ? EPlate::Mustard : bFull ? EPlate::Teal : EPlate::Off,Go,Large);
-	const float KW = bCan ? FPainter::KeyWidth(Key,P.bPad)+18 : 0;
+	P.Plate(bCan ? EPlate::Mustard : bFull ? EPlate::Teal : EPlate::Off,Go+FVector2f(M.ShakeOf("ShopBuy"),0),Large);
+	const float KW = bCan && !bTouch ? FPainter::KeyWidth(Key,P.bPad)+18 : 0;
 	MenuKit::Fitted(P,bFull ? FString(TEXT("All three done")) : bCan ? FString::Printf(TEXT("Build for %d shells"),Tide::BenchCost[Has]) : FString::Printf(TEXT("%d more shell%s"),Tide::BenchCost[Has]-Left,Tide::BenchCost[Has]-Left == 1 ? TEXT("") : TEXT("s")),Go+FVector2f((560-KW)*.5f,28),500-KW,EFont::Sign,36,bCan ? Ink : Cream,EAlign::Center);
-	if (bCan) P.Key(Key,Go+FVector2f(560-KW-12,31));
+	if (bCan && !bTouch) P.Key(Key,Go+FVector2f(560-KW-12,31));
+	M.Add("ShopBuy",Go,Large,[BuyBench,Which = Bench] { BuyBench(Which,"ShopBuy"); },true);
```

---

## 7. Maker's random-name Dice button silently erases win proof (`D.bProven`)

- **Severity:** High (loss of earned `"You have won it"` verification on custom islands)
- **Where:** `Game/Source/WipeoutBuggy/TideMakerShow.cpp:756` (compare with manual rename at `:322-325` and `Settle()` at `:156`)
- **Why it happens:** `Written()` explicitly preserves `D.bProven` across a rename (`// Another name doesn't make it another island.`). The Dice button at line 756 calls `Change(...)` directly without preserving `D.bProven`, so `Settle()` clears `D.bProven = false` and after 2 seconds `Keep()` overwrites the saved island on disk without its win proof.
- **How to trigger:** Beat your custom island so it shows `"You have won it"`, click the Dice button beside the island name, and wait 2 seconds (or press Back). The win proof is permanently gone.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TideMakerShow.cpp
+++ b/Game/Source/WipeoutBuggy/TideMakerShow.cpp
@@ -753,7 +753,7 @@ void FTideMaker::ShowBench(SMenuScreens& M, FPainter& P, float X)
 
 	M.Button(P, "Back", EPlate::Cream, { X + 26, 19 }, { 158, 74 }, TEXT("Back"), 30, [this, &M] { Back(M); }, nullptr, true);
 	NamePlate(M, P, "MakerName", 1, { X + 200, 19 }, { 470, 74 });
-	Chip(M, P, "Dice", { X + 682, 23 }, { 66, 66 }, FString(), false, [this] { Change([this](Tide::Draft& N) { N.Name = Tide::RandomName(++Luck); }); });
+	Chip(M, P, "Dice", { X + 682, 23 }, { 66, 66 }, FString(), false, [this] { const bool bProven = D.bProven; Change([this](Tide::Draft& N) { N.Name = Tide::RandomName(++Luck); }); D.bProven = bProven; });
```

---

## 8. F1 `"Game of the day, days ahead"` (`Ahead > 0`) bypasses `bOnlyTry` in Boss of the Week and Time Trials

- **Severity:** High (test slider pollutes real player save and permanently awards future `EventShells`)
- **Where:** `Game/Source/WipeoutBuggy/TideWeekShow.cpp:194` (compare with `TideShelf.cpp:35, 48`)
- **Why it happens:** `Today()` already adds `Ahead` (`TideShelf.cpp:35`). `StartShow()` checks:
  ```cpp
  bOnlyTry = From > 1 || C.Number > (C.Giant() ? Tide::WeekOf(Today()) : Tide::TrialOf(Today()));
  ```
  When `Ahead > 0` and `WeeksOn == 0` / `TrialsOn == 0`, both `C.Number` (from `ThisWeek()` / `ThisTrial()`) and `WeekOf(Today())` / `TrialOf(Today())` include `Ahead`, so `C.Number > ...` is **false** and `bOnlyTry` stays `false`! `WinDay()` guards against this (`if (Ahead || Beaten(Day)) return;`), but `StartShow()` does not.
- **How to trigger:** In F1 (`Tower Defense`), set `"Game of the day, days ahead"` to `7`, leave `WeeksOn`/`TrialsOn` at `0`, and win a tier of next week's Giant or finish next week's Time Trial. `SaveShow()` writes the future record and permanently adds `EventShells` to the real save.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TideWeekShow.cpp
+++ b/Game/Source/WipeoutBuggy/TideWeekShow.cpp
@@ -191,7 +191,7 @@ void FTideBoard::StartShow(SMenuScreens& M, Tide::Contest C)
 	Day = -1;
 	const int From = C.Giant() ? FMath::Clamp(TierFrom,1,int(Tide::GiantTiers)) : 1;
 	// What F1 reaches for ahead of its time doesn't count.
-	bOnlyTry = From > 1 || C.Number > (C.Giant() ? Tide::WeekOf(Today()) : Tide::TrialOf(Today()));
+	bOnlyTry = Ahead != 0 || From > 1 || C.Number > (C.Giant() ? Tide::WeekOf(Today()) : Tide::TrialOf(Today()));
 	Ticket = C;
 	Begin(C.Map,1,0,C.Seed);
```

---

## 9. Free Play (`bPlayful`) and `bPretend` games overwrite real race records (`Fastest` / `Shiny`) on disk

- **Severity:** Medium-High (violates Free Play's `"Nothing counts here"` guarantee; test/cheat state writes permanent records)
- **Where:** `Game/Source/WipeoutBuggy/TideRaceShow.cpp:88-95` (compare `TideClub.cpp:184`, `TideBoard.cpp:85`)
- **Why it happens:** `RaceStep()` saves `Fastest[Map][K]` and `Shiny[Map][K]` and calls `Write()` whenever `R.Took > 0 && !bRobot`, without checking `!bPlayful && !bPretend` (and calls `Write()` even when `Drawn()`, where `Write()` doesn't persist `Homemade` anyway).
- **How to trigger:** Start Free Play (`"Try what you like. Nothing counts here"`), skip to Wave 3, win a race. The time and medal overwrite the island's permanent race record on disk.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TideRaceShow.cpp
+++ b/Game/Source/WipeoutBuggy/TideRaceShow.cpp
@@ -85,13 +85,13 @@ void FTideBoard::RaceStep(SMenuScreens& M, float Dt)
 	if (bWheel && !R.bTowed) { bWheel = false; Game.Park(); }
 	Play(M,R.Last == Tide::Medal::None ? TEXT("race_finish_lose") : TEXT("race_finish_win"),0,.8f);
 	const int Map = Game.Map, K = FMath::Clamp(R.Which,0,Tide::CoursesEach-1);
-	if (R.Took > 0 && !bRobot)
+	if (R.Took > 0 && !bRobot && !bPlayful && !bPretend)
 	{
 		const int Time = FMath::RoundToInt(R.Took*100);
 		bRecord = !Fastest[Map][K] || Time < Fastest[Map][K];
 		if (bRecord) Fastest[Map][K] = Time;
 		Shiny[Map][K] = FMath::Max(Shiny[Map][K],int(R.Last));
-		Write();
+		if (!Drawn()) Write();
 	}
 	Keep();
 }
```

---

## 10. Driving through any race gate triggers `"In the crate: +0 for the Backwash"` and silences crate hints

- **Severity:** Medium (false toast text + breaks crate onboarding hint for the rest of the match)
- **Where:**
  - `Game/Source/WipeoutBuggy/TideRace.cpp:201` (`EffectAt(Cue::Opened, ..., -1, .5f);`)
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:441-445` (`else if (E.What == Tide::Cue::Opened)`)
- **Why it happens:** `Match::Clock()` reuses `Cue::Opened` with `Type = -1, Size = 0` when the car passes a race gate. `FTideBoard::Listen()` assumes every `Cue::Opened` is a supply crate, falls through `Coins`/`Hurry` to the `else` branch, sets `bUnpacked = true` (disabling future crate tutorial toasts), and calls `Tell("In the crate: +0 for the Backwash")`.
- **How to trigger:** Start any race between waves and cross Gate 1, then immediately finish or quit (within 2.2 seconds). The HUD displays `"In the crate: +0 for the Backwash"`, and later crates in the match no longer announce themselves.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TideBoard.cpp
+++ b/Game/Source/WipeoutBuggy/TideBoard.cpp
@@ -438,7 +438,7 @@ void FTideBoard::Listen(SMenuScreens& M, float Seconds)
 		Note(E);
 		if (E.What == Tide::Cue::Ram && E.Type >= 0) { ++Bowled; BowledFor = .9f; }
 		else if (E.What == Tide::Cue::Parcel) { if (!bUnpacked) Tell(bWheel ? TEXT("A crate fell from the sky. Go and get it!") : TEXT("A crate! Click it, and your driver gets it")); }
-		else if (E.What == Tide::Cue::Opened)
+		else if (E.What == Tide::Cue::Opened && E.Type >= 0)
 		{
 			bUnpacked = true;
 			Tell(E.Type == int(Tide::Treat::Coins) ? FString::Printf(TEXT("In the crate: %d XP"),int(E.Size)) : E.Type == int(Tide::Treat::Hurry) ? FString::Printf(TEXT("In the crate: every tower is twice as fast for %d seconds"),int(E.Size)) : FString::Printf(TEXT("In the crate: +%d for the Backwash"),int(E.Size)));
```

---

## 11. Maker `TabWave`: editing a 41st wave directly bypasses `MostByHand` and silently deletes the highest-numbered hand-made wave

- **Severity:** Medium (silent data loss in the island maker)
- **Where:**
  - `Game/Source/WipeoutBuggy/TideMakerShow.cpp:1004-1012` (`Edit_` appends unconditionally) vs `:1041` (`"My way"` checks `D.ByHand.size() < Tide::Draft::MostByHand`)
  - `Game/Source/WipeoutBuggy/TideMaker.cpp:170-172` (`Mend()` sorts `ByHand` by wave number and resizes to `MostByHand = 40`)
- **How to trigger:** On a 50-wave custom island, make 40 waves `"My way"` (e.g., waves 11–50). Navigate to Wave 5 (`"As usual"`) and click `+` on `How many` (or change a rider face) without clicking `"My way"`. `Edit_` pushes Wave 5 (41st entry), and `Mend()` silently drops Wave 50 with no warning.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TideMakerShow.cpp
+++ b/Game/Source/WipeoutBuggy/TideMakerShow.cpp
@@ -1006,7 +1006,7 @@ void FTideMaker::TabWave(SMenuScreens& M, FPainter& P, FVector2f At)
 		Change([&](Tide::Draft& N)
 		{
 			Tide::HandWave* W = Find(N, HandNo);
-			if (!W) { N.ByHand.push_back(Tide::AsMade(N, HandNo)); W = &N.ByHand.back(); }
+			if (!W) { if (int(N.ByHand.size()) >= Tide::Draft::MostByHand) { Say(TEXT("Forty waves by hand are enough for anybody.")); return; } N.ByHand.push_back(Tide::AsMade(N, HandNo)); W = &N.ByHand.back(); }
 			Do(*W);
 		});
 	};
```

---

## 12. Resuming a game during a race break after Bronze/Silver shows `"Gold is 0.00 s"`

- **Severity:** Medium (wrong number shown to the player after Continue)
- **Where:**
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:190-200` (`ResumeMore()` never sets `R.Par[0..2]`)
  - `Game/Source/WipeoutBuggy/TideRaceShow.cpp:132` (`Gold is %s s` reads `R.Par[0]`)
- **How to trigger:** Win Bronze or Silver on a race between waves (leaving 1–2 tries left), press `Escape` -> `"Leave"`, then click `"Continue"`. The red race banner reads `"Race again for silver or gold"` / `"Gold is 0.00 s, 2 more tries"`.
- **Suggested fix:** Fall back to `Gold(R.Which)` in `RaceDoor` when `R.Par[0] <= 0` (or populate `R.Par` in `ResumeMore()`).

```diff
--- a/Game/Source/WipeoutBuggy/TideRaceShow.cpp
+++ b/Game/Source/WipeoutBuggy/TideRaceShow.cpp
@@ -129,7 +129,8 @@ void FTideBoard::RaceDoor(SMenuScreens& M, FPainter& P)
 	else
 	{
 		Top = FString::Printf(TEXT("Race again for %s"),R.Best == Tide::Medal::Bronze ? TEXT("silver or gold") : TEXT("gold"));
-		Under = FString::Printf(TEXT("Gold is %s s, %d more %s"),*Seconds(R.Par[0]),R.Left,R.Left == 1 ? TEXT("try") : TEXT("tries"));
+		const float Target = R.Par[0] > 0 ? R.Par[0] : R.Which >= 0 && R.Which < int(All.size()) ? Gold(R.Which) : 0.f;
+		Under = FString::Printf(TEXT("Gold is %s s, %d more %s"),*Seconds(Target),R.Left,R.Left == 1 ? TEXT("try") : TEXT("tries"));
 	}
```

---

## 13. Homemade islands always play Corn battle music instead of their chosen Look's music

- **Severity:** Medium (wrong music on every custom island whose Look isn't Corn)
- **Where:** `Game/Source/WipeoutBuggy/MenuTide.cpp:96` (compare with `:109` in `Band()` and `TideIslesPage.cpp:24` in `Photo()`)
- **Why it happens:** `Band()` correctly resolves `Island == Tide::Homemade` via `Tide::DressOf(Tide::Installed().Look)`, but `Song()` does `Tunes_[FMath::Clamp(Island, 0, Tide::Maps - 1)]`, clamping `Tide::Homemade (24)` to index `23` (`"Corn"`).
- **How to trigger:** Create or play a custom island with Look set to Coast, Ski, Moon, or Airport and start Wave 1. Ambient audio matches the Look, while battle music always plays Corn's track.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/MenuTide.cpp
+++ b/Game/Source/WipeoutBuggy/MenuTide.cpp
@@ -93,7 +93,7 @@ FTideBoard::~FTideBoard()
 int32 FTideBoard::Song() const
 {
 	if (FMapMusic::OnlyPiece > 0) return FMapMusic::OnlyPiece - 1;
-	const FTune& Tune = Tunes_[FMath::Clamp(Island, 0, Tide::Maps - 1)];
+	const FTune& Tune = Tunes_[Island == Tide::Homemade ? Tide::DressOf(Tide::Installed().Look) : FMath::Clamp(Island, 0, Tide::Maps - 1)];
 	bool bKing = false;
 	for (const auto& Some : Game.Next().Coming) bKing |= Some.Type == Tide::King;
 	return FModeMusic::TidePiece(Tune.Place, Game.Wave + int32(Game.State == Tide::Phase::Ready) + 2 * int32(Tune.bTurned), bKing);
```

---

## 14. 2D/browser tower panel omits `ForHelp` and `ForXp` sign badges

- **Severity:** Medium (missing role badges on 4 of 15 towers in the 2D panel)
- **Where:**
  - `Game/Source/WipeoutBuggy/TidePaint.cpp:572` (`TowerSigns::Draw(P, Tide::Guides[Type].Sign[Side], ...)`)
  - `Game/Source/WipeoutBuggy/TowerSignsDraw.cpp:23` (`if (Kind < 0 || Kind >= Count) return;`, `Count == 5`)
  - Compare with `TideCard.cpp:19-26` (`Mark()`) and `TideBook.cpp:20-28` (`PathSign()`), which handle `Tide::ForHelp (5)` and `Tide::ForXp (6)`.
- **How to trigger:** Open Tower Defense in the 2D/browser layout (`!Below()`). Look at **Max Volume** (0 of 2 badges drawn), **Clamantha** (missing left `XP` badge), **Giant fan** (missing right `+` badge), and **Lighthouse** (missing right `+` badge).
- **Suggested fix:** Share the `Mark` / `PathSign` helper (e.g. in `TideArt.h`) and call it from `TidePaint.cpp:572`, `TideCard.cpp`, and `TideBook.cpp`.

```diff
--- a/Game/Source/WipeoutBuggy/TidePaint.cpp
+++ b/Game/Source/WipeoutBuggy/TidePaint.cpp
@@ -569,7 +569,16 @@ void FTideBoard::Panel(SMenuScreens& M, FPainter& P, float X)
 		P.Standing(Art(Type),Pos+FVector2f(23,8),{135,101},Allowed ? FLinearColor::White : FLinearColor(.2f,.22f,.27f));
 		const FLinearColor C = Can ? Ink : Cream;
 		Fitted(P,UTF8_TO_TCHAR(K.Name),Pos+FVector2f(90,111),146,EFont::Sign,21,C);
-		if (Allowed) for (int Side = 0; Side < 2; ++Side) TowerSigns::Draw(P,Tide::Guides[Type].Sign[Side],Pos+FVector2f(Side ? 161 : 21,24),14);
+		if (Allowed) for (int Side = 0; Side < 2; ++Side)
+		{
+			const int Kind = Tide::Guides[Type].Sign[Side];
+			const FVector2f C_ = Pos+FVector2f(Side ? 161 : 21,24);
+			if (Kind >= 0 && Kind < TowerSigns::Count) TowerSigns::Draw(P,Kind,C_,14);
+			else if (Kind == Tide::ForXp) { P.Circle(C_,14,Mustard,2.1f,Ink); P.Star(C_,9.5f,Ink); }
+			else if (Kind == Tide::ForHelp) { P.Circle(C_,14,Hex(0xF08FB6),2.1f,Ink); P.Fill(C_-FVector2f(8.1f,2.7f),{16.2f,5.4f},Ink,2); P.Fill(C_-FVector2f(2.7f,8.1f),{5.4f,16.2f},Ink,2); }
+		}
```

---

## 15. Earned prize icons and their hover tooltip overlap the driving minimap while `bWheel` is active

- **Severity:** Medium (HUD collision; tooltip also clips off-screen in 2D mode)
- **Where:**
  - `Game/Source/WipeoutBuggy/TidePaint.cpp:757-768` (draws prize icons at `X = 22 + N*58, Y = Rim - 46` when `bWheel` is true, tooltip at `At.Y + 60`)
  - `Game/Source/WipeoutBuggy/TideWheel.cpp:97` (draws `372 × 226` minimap at `(24, 830)`..`(396, 1056)`)
- **How to trigger:** Take any prize (Wave 5+), then press **Drive** (`bWheel = true`). The prize circles draw directly on top of the minimap at bottom-left, and hovering them paints the tooltip across the minimap (or off the bottom edge when `Rim > 962`).
- **Suggested fix:** Hide prize icons while driving, matching `CurseHud` (`TideCurseShow.cpp:74`: `if (bWheel || ...) return;`).

```diff
--- a/Game/Source/WipeoutBuggy/TidePaint.cpp
+++ b/Game/Source/WipeoutBuggy/TidePaint.cpp
@@ -754,9 +754,9 @@ void FTideBoard::Paint(SMenuScreens& M, FPainter& P)
 		else M.Button(P,"Horn",Game.Charge>=Game.SeaAt()?EPlate::Mustard:EPlate::Teal,Sea,SeaBox,Game.Charge>=Game.SeaAt()?TEXT("Backwash!"):FString::Printf(TEXT("Backwash  %d/%d"),Game.Charge,Game.SeaAt()),bLow ? 25 : 29,[this] { Backwash(); },nullptr,true);
 		if (bLow && Game.Hired() >= 0) WheelButton(M,P,Sea-FVector2f(0,84),SeaBox);
 		// What was won so far. Pointing at one says what it does.
-		for (int I = 0, N = 0; I < Tide::Prizes; ++I) if (Game.Taken >> I & 1)
+		if (!bWheel) for (int I = 0, N = 0; I < Tide::Prizes; ++I) if (Game.Taken >> I & 1)
 		{
-			const FVector2f At((bLow ? 22.f : X+28)+N++*58,bWheel ? Rim-46 : 182);
+			const FVector2f At((bLow ? 22.f : X+28)+N++*58,182);
 			P.Circle(At+FVector2f(26,26),26,Navy,3,Cream);
```

---

## 16. Free Play HUD (`FreeHud`) overlaps the Endless score and prize/curse HUD

- **Severity:** Medium (HUD overlap from frame 1 of Free Play)
- **Where:**
  - `Game/Source/WipeoutBuggy/TideClub.cpp:183` (`StartFree()` sets `Game.Endless = true;`)
  - `Game/Source/WipeoutBuggy/TideClub.cpp:193-207` (`FreeHud` draws at `(20, 182)`)
  - `Game/Source/WipeoutBuggy/TidePaint.cpp:759` (prizes at `(22, 182)`) and `TideCurseShow.cpp:75, 90` (`CurseHud` draws `"Score 0"` at `(26, 190)` / `(22, 244)`)
- **How to trigger:** Open Free Play. `CurseHud` draws `"Score 0"` at `(26, 190)` directly under `FreeHud` (`(20, 182)`), and any prizes or curses earned in Free Play are hidden behind the `400 × 236` Free Play panel.
- **Suggested fix:** Skip `CurseHud` when `bPlayful` (Free Play has no score that counts) and move `FreeHud` below the prize row when `Game.Taken != 0` (or hide prizes/shift `FreeHud.Y` to `Game.Taken ? 244.f : 182.f`).

```diff
--- a/Game/Source/WipeoutBuggy/TideCurseShow.cpp
+++ b/Game/Source/WipeoutBuggy/TideCurseShow.cpp
@@ -71,7 +71,7 @@ void FTideBoard::TakeBargain(SMenuScreens& M, int Which)
 /** Below the prizes, one for each curse. Pointing at one says what it does. */
 void FTideBoard::CurseHud(SMenuScreens& M, FPainter& P, float X)
 {
-	if (bWheel || (!Game.More.bCursed && !Game.Endless)) return;
+	if (bWheel || bPlayful || (!Game.More.bCursed && !Game.Endless)) return;
 	const float Start = Below() ? 22.f : X+28, Top = Game.Taken ? 244.f : 182.f;
--- a/Game/Source/WipeoutBuggy/TideClub.cpp
+++ b/Game/Source/WipeoutBuggy/TideClub.cpp
@@ -190,7 +190,7 @@ void FTideBoard::FreeHud(SMenuScreens& M, Sign::FPainter& P)
 	using namespace Sign;
 	using namespace TideArt;
 	if (!bPlayful || bWheel) return;
-	const FVector2f Box(20, 182);
+	const FVector2f Box(20, Game.Taken ? 244.f : 182.f);
```

---

## 17. `MergeSheet` XP shortfall text omits Clamantha's credit (`Game.Credit()`)

- **Severity:** Medium (wrong XP shortfall displayed whenever Clamantha's credit line is active)
- **Where:** `Game/Source/WipeoutBuggy/TideCard.cpp:330` (compare with `:156` and `:460`, which subtract `Game.Credit()`)
- **How to trigger:** Build Loan Shark Clamantha (`Credit() == 150` or `700`), spend XP so `Coins + Credit() < Game.Glue()`, and open the Merge sheet on a merge-ready tower. The button shows `Game.Glue() - Game.Coins` (overstating the missing XP by `Credit()`).
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TideCard.cpp
+++ b/Game/Source/WipeoutBuggy/TideCard.cpp
@@ -327,7 +327,7 @@ void FTideBoard::MergeSheet(SMenuScreens& M, FPainter& P, float Low, float Right
 		const FVector2f Pay = A+FVector2f(788,126), Wide(250,56);
 		if (M.On(Id)) P.FocusRing(Pay,Wide);
 		P.Plate(bPays ? EPlate::Mustard : EPlate::Off,Pay,Wide);
-		Fitted(P,bPays ? FString::Printf(TEXT("Merge  %d XP"),Game.Glue()) : FString::Printf(TEXT("%d XP more"),Game.Glue()-Game.Coins),Pay+FVector2f(125,12),230,EFont::Sign,26,bPays ? Ink : Cream);
+		Fitted(P,bPays ? FString::Printf(TEXT("Merge  %d XP"),Game.Glue()) : FString::Printf(TEXT("%d XP more"),Game.Glue()-Game.Coins-Game.Credit()),Pay+FVector2f(125,12),230,EFont::Sign,26,bPays ? Ink : Cream);
 		M.Add(Id,A,Box,[this,Mate = With[I]] { FuseWith(Mate); },true);
```

---

## 18. Time Trial card displays cumulative medal shells (`+2`, `+3`) instead of the remaining payout

- **Severity:** Medium (misleading reward numbers — players expect +3 shells for upgrading Silver to Gold and receive +1)
- **Where:** `Game/Source/WipeoutBuggy/TideWeekShow.cpp:475` (compare with payout at `:137`: `Tide::TrialShells[Medal] - Tide::TrialShells[R.Medal]`)
- **How to trigger:** Earn Bronze or Silver in the current Time Trial, then view the Time Trial card on the Events page. Bronze shows `Done`, Silver still shows `+2` (actual gain: `+1`), and Gold shows `+3` (actual gain: `+2` from Bronze or `+1` from Silver).
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TideWeekShow.cpp
+++ b/Game/Source/WipeoutBuggy/TideWeekShow.cpp
@@ -472,7 +472,7 @@ void FTideBoard::ShowEvents(SMenuScreens& M, FPainter& P, float X)
 			MedalAt(P,C-FVector2f(50,0),25,3-I);
 			P.Text(I < 2 ? Clock(Tide::MedalTime(Race,Tide::Medal(3-I)),false) : FString(TEXT("Hold")),C+FVector2f(-14,-32),EFont::Black,32,Cream);
 			if (bHas) P.Text(TEXT("Done"),C+FVector2f(-14,4),EFont::ExtraBold,24,Green);
-			else { P.Text(FString::Printf(TEXT("+%d"),Tide::TrialShells[3-I]),C+FVector2f(-14,2),EFont::ExtraBold,26,Foam); TideClubLocal::Shell(P,C+FVector2f(38,19),12); }
+			else { const int Gain = Tide::TrialShells[3-I] - (Mine3 ? Tide::TrialShells[Mine3->Medal] : 0); P.Text(FString::Printf(TEXT("+%d"),Gain),C+FVector2f(-14,2),EFont::ExtraBold,26,Foam); TideClubLocal::Shell(P,C+FVector2f(38,19),12); }
 		}
```

---

## 19. `"Where to?"` action plank draws the `Accept` key cap even when `KW == 0` (mouse hover / phone)

- **Severity:** Medium (key badge overlaps the right edge of the `"To the islands"` / `"Hit the road"` plank on mouse hover and phones)
- **Where:** `Game/Source/WipeoutBuggy/MenuWay.cpp:232-239`
- **Why it happens:** Line 232 sets `KW = M.bPointing ? 0.f : FPainter::KeyWidth(Key, P.bPad) + 18.f` so the plank width and text centering exclude the key cap when using a mouse, but line 239 calls `Q.Key(Key, { X + TW + 18.f, 27 })` unconditionally.
- **How to trigger:** Open `"More ways to play"` (`Where to?`) and hover a postcard with the mouse (or on touch). The mustard plank below the postcard draws the `Enter` key badge off-center near/over its right edge.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/MenuWay.cpp
+++ b/Game/Source/WipeoutBuggy/MenuWay.cpp
@@ -236,7 +236,7 @@ void FMenuWay::Paint(SMenuScreens& M, FPainter& P)
 		Q.Plate(EPlate::Mustard, { 0, 0 }, Size);
 		const float X = (Size.X - TW - KW) * .5f;
 		Q.Text(D.Verb, { X, 20 }, EFont::Sign, 40, Ink);
-		Q.Key(Key, { X + TW + 18.f, 27 });
+		if (KW > 0.f) Q.Key(Key, { X + TW + 18.f, 27 });
 		P.Layer = Q.Layer;
```

---

## 20. Race course picker cards are off-center when an island has only 1 or 2 courses

- **Severity:** Low-Medium (visual misalignment on custom islands with fewer than 3 courses)
- **Where:** `Game/Source/WipeoutBuggy/TideRaceShow.cpp:152`
- **Why it happens:** `At(Mid + (float(I) - 1) * Apart - 220, ...)` hardcodes 3 cards (`(3 - 1) / 2 == 1`). On a custom island with 1 course (`I = 0`), the single card sits 470 px left of center; with 2 courses, both sit shifted left.
- **How to trigger:** Play a custom island with room for only 1 or 2 race courses and open `"Pick a course"`.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TideRaceShow.cpp
+++ b/Game/Source/WipeoutBuggy/TideRaceShow.cpp
@@ -149,7 +149,7 @@ void FTideBoard::RaceCards(SMenuScreens& M, FPainter& P)
 		const float U = FMath::Clamp((Age-.1f*float(I))*3.6f,0.f,1.f), Up = 1-FMath::Pow(1-U,3.f)*(1+2.2f*U);
 		if (U <= 0) continue;
 		const Tide::Course& C = All[I];
-		const FVector2f Size(440,640), At(Mid+(float(I)-1)*Apart-220,270+420*(1-Up));
+		const FVector2f Size(440,640), At(Mid+(float(I)-float(All.size()-1)*.5f)*Apart-220,270+420*(1-Up));
 		const FName Id(*FString::Printf(TEXT("Course%d"),I));
```

---

## 21. F1 `"See how a win ends"` / `"See how a defeat ends"` leaves `bWheel = true` if triggered while driving

- **Severity:** Low (F1 test action leaves keyboard input trapped in `WheelKey` on the end screen)
- **Where:** `Game/Source/WipeoutBuggy/TideBoard.cpp:960` and `:551` vs `:578`
- **Why it happens:** The F1 lambda sets `Game.State = Won/Lost` directly. On the next `Update()`, line 551 returns early because `Game.Finished()` is true, skipping `if (Game.Finished()) AtWheel(M, false);` at line 578. `SMenuScreens::AtWheel()` stays true, routing keys to `WheelKey()` instead of the end-screen buttons.
- **How to trigger:** Press Drive (`bWheel = true`), open F1, and click `"See how a win ends"` or `"See how a defeat ends"`.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TideBoard.cpp
+++ b/Game/Source/WipeoutBuggy/TideBoard.cpp
@@ -957,7 +957,7 @@ void FTideBoard::Tuning(FTunePage& P, UTunePanel&)
 	P.Action(TEXT("Pick a prize now"),[] { if (auto* B = Live; B && !B->bSetup) B->Game.Deal(true); });
 	P.Action(TEXT("Give all prizes back"),[] { if (auto* B = Live) { auto& G = B->Game; if (G.Won(Tide::Prize::Lives)) { G.Full = FMath::Max(1, G.Full - 6); G.Life = FMath::Min(G.Life, G.Full); } G.Taken = 0; for (int& I : G.Three) I = -1; G.Support(); } });
 	// Only to look at, so neither of them counts.
-	const auto Finish = [](bool bWon) { if (auto* B = Live; B && !B->bSetup && !B->Game.Finished()) { B->bPretend = true; B->Game.Life = bWon ? B->Game.Full : 0; B->Game.State = bWon ? Tide::Phase::Won : Tide::Phase::Lost; } };
+	const auto Finish = [](bool bWon) { if (auto* B = Live; B && !B->bSetup && !B->Game.Finished()) { B->bPretend = true; B->bWheel = false; B->Game.Park(); B->Game.Life = bWon ? B->Game.Full : 0; B->Game.State = bWon ? Tide::Phase::Won : Tide::Phase::Lost; } };
```

---

## 22. Defeat screen header and stat box disagree by 1 wave

- **Severity:** Low (contradictory wave count shown on the same screen)
- **Where:** `Game/Source/WipeoutBuggy/TidePages.cpp:259` vs `:271`
- **Why it happens:** On defeat, the header subtitle at line 259 prints `FMath::Max(Game.Wave - 1, 0)` (`"held for 9 of 30 waves"`), while the `"waves"` counter directly below at line 271 prints `Game.Wave` (`"10 waves"`).
- **How to trigger:** Lose on any wave (e.g., Wave 10). The sign reads `"held for 9 of 30 waves"` and the box underneath reads `"10 waves"`.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TidePages.cpp
+++ b/Game/Source/WipeoutBuggy/TidePages.cpp
@@ -268,7 +268,7 @@ void FTideBoard::ShowEnd(SMenuScreens& M, Sign::FPainter& P, float X)
 		const FPainter Q = P.Faded(L);
 		Q.Plate(EPlate::Navy,A,Large);
 		float Line = A.Y+(bTop ? 76.f : 30.f);
-		const TPair<FString,FString> Numbers[] = { { FString::FromInt(Game.Wave), TEXT("waves") }, { Number(Game.Popped), Game.Popped == 1 ? TEXT("wipeout") : TEXT("wipeouts") }, { FString::FromInt(Game.Life), Game.Life == 1 ? TEXT("life left") : TEXT("lives left") } };
+		const TPair<FString,FString> Numbers[] = { { FString::FromInt(bWon ? Game.Wave : FMath::Max(Game.Wave-1,0)), TEXT("waves") }, { Number(Game.Popped), Game.Popped == 1 ? TEXT("wipeout") : TEXT("wipeouts") }, { FString::FromInt(Game.Life), Game.Life == 1 ? TEXT("life left") : TEXT("lives left") } };
```

---

## 23. Minor card/button edge cases: `TideCard.cpp:486` substring chop, `bNoSelling` check, and silent Clamantha debt sell refusal

- **Severity:** Low (latent string bug + minor missing UI feedback)
- **Where:**
  - `Game/Source/WipeoutBuggy/TideCard.cpp:486`: `Does = Does.Mid(FMath::Max(0, Does.Find(TEXT("Ability: ")) + 9));` — if `"Ability: "` is ever absent (`Find` returns `INDEX_NONE == -1`), `-1 + 9 == 8`, so `Does.Mid(8)` silently chops off the first 8 characters. (Currently all 24 tower ability strings in `TideTowers.cpp` contain `"Ability: "` and Heroes bypass `Power`, so this is latent.)
  - `Game/Source/WipeoutBuggy/TideCard.cpp:543`: Sell button checks `!Game.Rule().Pure` but omits `&& !Game.More.bNoSelling` (whereas `Match::Sell()` at `TideTowers.cpp:251` blocks selling when `More.bNoSelling` is true).
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:810-815`: If `Game.Sell(Selected)` returns `false` (e.g., selling Clamantha while negative XP depends on her credit line at `TideTowers.cpp:253-260`), `FTideBoard::Sell()` does nothing and shows no refusal message or sound.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TideCard.cpp
+++ b/Game/Source/WipeoutBuggy/TideCard.cpp
@@ -483,7 +483,7 @@ void FTideBoard::Compare(SMenuScreens& M, FPainter& P, float Low, float Right)
 		const bool bGo = T.Ready <= 0;
 		P.Plate(bGo ? EPlate::Mustard : EPlate::Teal,Pos,Box);
 		Fitted(P,UTF8_TO_TCHAR(Power->Name),Pos+FVector2f(16,12),170,EFont::Sign,24,bGo ? Ink : Cream,EAlign::Left);
-		FString Does = FString(UTF8_TO_TCHAR(Power->Line)); Does = Does.Mid(FMath::Max(0,Does.Find(TEXT("Ability: "))+9)); if (Does.Len()) Does = Does.Left(1).ToUpper()+Does.Mid(1);
+		FString Does = FString(UTF8_TO_TCHAR(Power->Line)); if (const int32 Pos_ = Does.Find(TEXT("Ability: ")); Pos_ != INDEX_NONE) Does = Does.Mid(Pos_+9); if (Does.Len()) Does = Does.Left(1).ToUpper()+Does.Mid(1);
 		Fitted(P,bGo ? Does : FString::Printf(TEXT("%d s"),FMath::CeilToInt(T.Ready)),Pos+FVector2f(196,15),320,EFont::Bold,21,bGo ? Ink : Cream,EAlign::Left);
 		M.Add("Power",Pos,Box,[this,&M] { Unleash(M,Selected); },true);
 		Down += 62;
@@ -540,7 +540,7 @@ void FTideBoard::Compare(SMenuScreens& M, FPainter& P, float Low, float Right)
 	const bool bAims = T.Star >= 0 || T.Merge >= 0 || (T.Type != Tide::Volume && (T.Type != Tide::Bank || T.B > 0)); // nobody to aim at otherwise
 	if (bAims) M.Button(P,"Aim",EPlate::Teal,At+FVector2f(22,Down+2),{294,54},Aims[int(T.Prefer)],20,[this] { Aim(); },bTouch ? nullptr : &AimKey,true);
 	if (bHero) Fitted(P,bTouch ? TEXT("Tap the ground: drive there") : TEXT("Right click: drive there"),At+FVector2f(433,Down+16),236,EFont::ExtraBold,20,Cream);
-	else if (!Game.Rule().Pure) M.Button(P,"Sell",EPlate::Red,At+FVector2f(322,Down+2),{231,54},FString::Printf(TEXT("Sell  +%d XP"),T.Paid*3/4),23,[this] { Sell(); },nullptr,true);
+	else if (!Game.Rule().Pure && !Game.More.bNoSelling) M.Button(P,"Sell",EPlate::Red,At+FVector2f(322,Down+2),{231,54},FString::Printf(TEXT("Sell  +%d XP"),T.Paid*3/4),23,[this] { Sell(); },nullptr,true);
 }
--- a/Game/Source/WipeoutBuggy/TideBoard.cpp
+++ b/Game/Source/WipeoutBuggy/TideBoard.cpp
@@ -809,9 +809,10 @@ void FTideBoard::Ascend(SMenuScreens& M)
 
 void FTideBoard::Sell()
 {
-	if (Game.Rule().Pure) { Refuse(TEXT("No selling in this game")); return; }
+	if (Game.Rule().Pure || Game.More.bNoSelling) { Refuse(TEXT("No selling in this game")); return; }
 	const Tide::Match Was = Game;
 	if (Game.Sell(Selected)) { FTideSound::Did = FTideSound::EDid::Sold; Remember(Was); Selected = -1; bMerge = false; Keep(); }
+	else if (Game.Valid(Selected) && Game.Towers[Selected].Star < 0) Refuse(TEXT("Pay off your credit first"));
 }
```
