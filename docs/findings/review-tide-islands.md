# Tower Defense Review — Part 3 of 3: Islands, Island Editor, and Shared Codes

**Base commit:** `e83f3d55a` (`origin/claude/project-thread-u5ix0m`).
**Read in full:** `TideMakerCode.cpp`, `TideMaker.h`, `TideMaker.cpp`, `TideMakerPlay.cpp`, `TideMakerShow.h`, `TideMakerShow.cpp`, `TideRobot.h`, `TideRobot.cpp`, `MenuTideMaker.cpp`, `TideIslands.h`, `TideIslands.cpp`, `TideMoreIslands.h`, `TideMoreIslands.cpp`, `TideFarIslands.h`, `TideFarIslands.cpp`, `TideShape.h`, `TideShape.cpp`, `TideLand.h`, `TideLand.cpp`, `TideLandTest.cpp`, `TideLooks.h`, `TideLooks.cpp`, `TideFarLooks.cpp`, `TideStones.h`, `TideStones.cpp`, `TideLife.h`, `TideLife.cpp`, `TideCourses.cpp`, `TideIslandShow.h`, `TideIslandShow.cpp`, `TideQuirkShow.cpp`, `TideIslesPage.cpp`, `TideWorld.h`, `TideWorld.cpp`, plus the custom-island integration points in `TideBoard.h`, `TideBoard.cpp`, `TidePaint.cpp`, and `TidePages.cpp`.
**Left to Parts 1 & 2 (not re-reviewed here):** combat/tower/hero/legend/talent rules (`TideDefense.cpp`, `TideAttack.cpp`, `TideTowers.cpp`, `TideHeroes.cpp`, `TideLegends.cpp`, `TideTalents.cpp`, `TideRiders.cpp`, `TideWaves.cpp`, `TideRules.cpp`, `TideEvents.cpp`, `TideQuirks.cpp`), 3D crew/tower visuals (`TideCrew.*`, `TideMarks.*`, `TideLegendShow.cpp`, `TideMergeShow.cpp`, `TideHitShow.cpp`, `TideTalentShow.cpp`, `TideRaceWorld.*`), and unrelated UI/audio (`TideCard.cpp`, `TideShelf.cpp`, `TideBook.cpp`, `TideClub.cpp`, `TideWeek*`, `TideSound.*`).
**Method:** Static reading and adversarial field-by-field limit analysis of `ISLE` shared codes and downstream consumers. No game code or data was modified on this branch.

---

## Findings (Worst First)

### 1. Out-of-bounds read / crash (`Visitors[-1]`) from the built-in "Just bosses" preset or any pasted `ISLE` code with `Invited == 0` and `Bosses != 1`

- **Severity:** Critical — immediate out-of-bounds read / crash triggered either by pasting a valid-checksum `ISLE` code from another player or by clicking the built-in `"Just bosses"` crowd button in the Island Maker.
- **Where:**
  - `Game/Source/WipeoutBuggy/TideMakerPlay.cpp:29-36` (`KingFor`)
  - `Game/Source/WipeoutBuggy/TideMakerPlay.cpp:48, 55, 71` (`WaveOf`)
  - `Game/Source/WipeoutBuggy/TideMakerPlay.cpp:129` (`UsualCoins` reads `Visitors[K.Type].Bounty`)
  - `Game/Source/WipeoutBuggy/TideMaker.cpp:35` (`Crowds[7]`, `"Just bosses"`, sets `Guests = 0`)
  - `Game/Source/WipeoutBuggy/TideMakerShow.cpp:457, 528-538, 968, 1117` (Workbench robot judge, Paste -> `Stand`, Rules tab)
  - `Game/Source/WipeoutBuggy/TideDefense.cpp:226` (`Spawn(-1)` indexes `Visitors[-1]`)
- **How to trigger:**
  1. **Via the UI:** Open *Your islands* -> edit any island -> go to the **Surfers** tab -> click **Just bosses** (`D.Invited = 0`, `D.Kings = (1 << ChiefKinds) - 1`, default `Dial::Bosses = 10`). Within ~0.5 s the background workbench robot starts Wave 1 (`WaveOf(D, 1)`), or switching to the **Rules** tab calls `UsualCoins(D)` every frame, or clicking **Play** starts Wave 1.
  2. **Via a shared code:** Paste any valid `ISLE` code with `Invited == 0`, `Kings != 0`, `Dial::Bosses` at its default (`10`), and either `Dial::Pay == 0` or `Dial::First > 1` (so `Install()` -> `UsualCoins()` runs immediately inside `Paste()` -> `Stand(Guest)`).
  3. In `WaveOf(D, 1)`: `Every` is `10`, `D.Invited` is `0`, so `bBoss` is `true` (`:48`). Line `:71` (or `:55` on a boss wave) calls `KingFor(D, (Every ? Number / Every : Number) - 1)` = `KingFor(D, (1 / 10) - 1)` = **`KingFor(D, -1)`**.
  4. In C++, `Turn %= Count` at `:33` keeps `-1` negative (`-1 % Count == -1`). In the loop at `:34`, `Turn-- == 0` never becomes true, so `KingFor` returns **`-1`**.
  5. `WaveOf` appends `{ -1, Count, 9, 1.f }` to `Now`, which `CloseWave` / `UsualCoins` (`:129`) / `Match::Spawn` (`TideDefense.cpp:226`) use to index **`Visitors[-1]`**.
- **Suggested fix:**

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
@@ -52,7 +52,7 @@ namespace Tide
 		std::vector<Group> Now;
 		for (Group G : S.Groups)
 		{
-			if (G.Type == Local) { if (bBoss) { G.Type = KingFor(D, (Every ? Number / Every : Number) - 1); Now.push_back(G); bHadBoss = true; } continue; }
+			if (G.Type == Local) { if (bBoss) { G.Type = KingFor(D, (Every && !Who.empty() ? Number / Every : Number) - 1); Now.push_back(G); bHadBoss = true; } continue; }
 			// Vans come along now and then without being the boss of the day.
 			if (G.Type >= Van) { if (Every && Who.size() && (D.Kings >> (G.Type - Van) & 1)) Now.push_back(G); continue; }
 			if (Who.empty()) continue;
@@ -68,7 +68,7 @@ namespace Tide
 		}
 		if (bBoss && !bHadBoss)
 		{
-			const int King_ = KingFor(D, (Every ? Number / Every : Number) - 1);
+			const int King_ = KingFor(D, (Every && !Who.empty() ? Number / Every : Number) - 1);
 			// With nobody else around there are more of them the longer it goes on.
 			Now.push_back({ King_, Who.empty() ? std::min(1 + Number / 12, 5) : 1, 9, Who.empty() ? 1.f : 6.f });
 			if (Who.empty()) { Now.back().Count = std::min(Now.back().Count, 5); bChanged = true; }
```

*(Using `Every && !Who.empty()` also makes `"Just bosses"` cycle through all chosen bosses from wave 1 onward instead of repeating the first boss for waves 1–9.)*

---

### 2. Unchecked `Sea` pointer dereference if `SpawnActorDeferred<ASea>` fails

- **Severity:** High — null pointer dereference crash on island load if `SpawnActorDeferred<ASea>` returns `nullptr`.
- **Where:** `Game/Source/WipeoutBuggy/TideLand.cpp:1198-1201` (`ATideLand::Fill`)
- **How to trigger:** Any world state where `World->SpawnActorDeferred<ASea>(ASea::StaticClass(), At)` fails (e.g. world teardown/GC transition or invalid spawn). `Fill()` immediately dereferences `Sea->Sheet` without checking `if (!Sea) return;`, even though `Wash()` (`:1182`) explicitly guards `if (!Sea) return;`.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TideLand.cpp
+++ b/Game/Source/WipeoutBuggy/TideLand.cpp
@@ -1196,6 +1196,7 @@ void ATideLand::Fill()
 	for (TActorIterator<ASea> It(World); It; ++It) It->Destroy();
 	const FTransform At(FVector(0, 0, Level));
 	Sea = World->SpawnActorDeferred<ASea>(ASea::StaticClass(), At);
+	if (!Sea) return;
 	Sea->Sheet->SetStaticMesh(Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Game/Art/Water/Sea.Sea")).TryLoad()));
 	Sea->AreaMin = FVector(South, West, 0); Sea->AreaMax = FVector(North, East, 0);
 	Sea->FinishSpawning(At); Wash();
```

---

### 3. `Mend()` lets crafted `ISLE` codes exceed `MostChiefs` (9 bosses instead of 6) and `MostInWave` (151 riders instead of 150) in a single hand-made wave

- **Severity:** High — adversarial/crafted `ISLE` code bypasses the documented wave population caps (`MostChiefs = 6`, `MostInWave = 150`), and can put 9 simultaneous bosses (or 151 riders) into every one of 40 hand-made waves.
- **Where:** `Game/Source/WipeoutBuggy/TideMaker.cpp:176-183` (`Mend`)
- **How to trigger:** Craft a valid `ISLE` code with a `HandWave` containing 4 boss troops: `{ Chief0, Many=6 }`, `{ Chief1, Many=1 }`, `{ Chief2, Many=1 }`, `{ Chief3, Many=1 }`.
  - Troop 0 takes `T.Many = 6`, leaving `Room = Bosses = 0`.
  - Troops 1, 2, 3 each execute `std::clamp(T.Many, 1, std::max(1, std::min(MostInTroop, Room)))`: because `std::max(1, 0)` is **`1`**, each extra troop is forced to `Many = 1` instead of being dropped or blocked, decrements `Room` to `-1, -2, -3`, and survives with **9 bosses** (exceeding `MostChiefs = 6`).
  - The same happens for regular riders: 3 troops totaling 150 + a 4th troop of 1 yields **151 riders** (and up to 153 with 148+1+1+... no, 150+1+1+1 = 153 if 1 troop is 150? `MostInTroop = 70`, so 70 + 70 + 10 + 1 = **151**).
- **Suggested fix:** Drop troops once `Room <= 0` instead of forcing `Many = 1`:

```diff
--- a/Game/Source/WipeoutBuggy/TideMaker.cpp
+++ b/Game/Source/WipeoutBuggy/TideMaker.cpp
@@ -174,13 +174,18 @@ namespace Tide
 		{
 			if (int(W.Troops.size()) > MostTroops) W.Troops.resize(MostTroops);
 			int Left = MostInWave, Bosses = MostChiefs;
+			std::vector<Troop> Kept;
 			for (Troop& T : W.Troops)
 			{
 				T.Who = T.Who >= 32 ? 32 + std::clamp(T.Who - 32, 0, ChiefKinds-1) : std::clamp(T.Who, 0, GuestKinds-1);
 				int& Room = T.Who >= 32 ? Bosses : Left;
-				T.Many = std::clamp(T.Many, 1, std::max(1, std::min(MostInTroop, Room))); Room -= T.Many;
+				if (Room <= 0) continue;
+				T.Many = std::clamp(T.Many, 1, std::min(MostInTroop, Room)); Room -= T.Many;
 				T.Gap = std::clamp(T.Gap, 0, 7); T.Start = std::clamp(T.Start, 0, 7);
+				Kept.push_back(T);
 			}
+			W.Troops = std::move(Kept);
 		}
+		D.ByHand.erase(std::remove_if(D.ByHand.begin(), D.ByHand.end(), [](const HandWave& W) { return W.Troops.empty(); }), D.ByHand.end());
 	}
```

---

### 4. Dragging a road corner across another corner (or across the tank) permanently welds them together and destroys the passed-over corner and nearby ponds

- **Severity:** High — easy to trigger accidentally while editing any island with the **Bend** tool; irreversibly collapses corners and deletes ponds around the tank mid-drag.
- **Where:** `Game/Source/WipeoutBuggy/TideMaker.cpp:405-415` (`MoveCorner`), `Game/Source/WipeoutBuggy/TideMakerShow.cpp:239, 289-290`
- **How to trigger:**
  1. In the Island Maker, select the **Bend** tool (`ETool::Bend`).
  2. Grab any interior corner (e.g. corner 3) and drag the mouse across another interior corner or across the tank (the last corner).
  3. On the tick where the snapped grid point `Now` lands on the other corner's coordinates, both corners share `(X, Y)`. On the very next mouse-move tick, `MoveCorner` runs:
     ```cpp
     for (auto& R : D.Roads) for (size_t I = 0; I < R.size(); ++I)
         if ((I == 0) == (Corner == 0) && R[I].X == Was.X && R[I].Y == Was.Y) R[I] = Now;
     ```
     Now `Was` matches **both** corners (even on the **same** road, or the tank!), so both are dragged together. If the tank was touched, `D.Water` deletes every pond the tank sweeps across (`:414`). When the mouse is released, `End()` runs `Mend()` which collapses duplicate adjacent corners, deleting the passed-over corner.
  4. The same happens if Road 1's sea entrance (`I == 0`) is dragged over Road 0's sea entrance.
- **Suggested fix:** Only sync shared endpoints across *other* roads (specifically the shared tank `I + 1 == R.size()` when dragging the tank, or shared branch junctions captured at `Begin()`), never arbitrarily matching another corner of the same road or colliding corners mid-drag:

```diff
--- a/Game/Source/WipeoutBuggy/TideMaker.cpp
+++ b/Game/Source/WipeoutBuggy/TideMaker.cpp
@@ -408,7 +408,15 @@ namespace Tide
 		const Point Was = D.Roads[size_t(Road)][size_t(Corner)], Now = Corner ? Inner(To) : Seaward(To);
 		if (Was.X == Now.X && Was.Y == Now.Y) return;
-		// Roads that run together stay together.
-		for (auto& R : D.Roads) for (size_t I = 0; I < R.size(); ++I) if ((I == 0) == (Corner == 0) && R[I].X == Was.X && R[I].Y == Was.Y) R[I] = Now;
+		const bool bTank = Corner + 1 == int(D.Roads[size_t(Road)].size());
+		// Avoid welding onto another corner of the same road or onto the tank while passing over it.
+		if (!bTank)
+		{
+			const auto& Own = D.Roads[size_t(Road)];
+			for (size_t I = 0; I < Own.size(); ++I) if (int(I) != Corner && Own[I].X == Now.X && Own[I].Y == Now.Y) return;
+		}
+		if (bTank) { for (auto& R : D.Roads) if (!R.empty()) R.back() = Now; }
+		else D.Roads[size_t(Road)][size_t(Corner)] = Now;
 		D.bProven = false;
 		const Point Tank = D.Roads[0].back();
 		D.Water.erase(std::remove_if(D.Water.begin(), D.Water.end(), [&](const Pool& W) { return Distance(W.At, Tank) < W.Radius + 84; }), D.Water.end());
```

---

### 5. Island validator (`Worries`) allows unplayable "Max Volume only" islands and rejects valid `Decoy`/`Signpost`/`Bank`-only islands; also misses `Urchin` for stealth detection

- **Severity:** High — `Playable()` (and `ReadCode()`) accepts custom islands where zero allowed towers can deal damage, while blocking valid tower-only challenges (e.g. Decoy-only or Signpost-only); also displays false stealth warnings when `Urchin` is allowed.
- **Where:** `Game/Source/WipeoutBuggy/TideMaker.cpp:297, 302` (`Worries`), `Game/Source/WipeoutBuggy/TideMakerCode.cpp:236`
- **How to trigger:**
  1. In the **Towers** tab (or via a shared code), disable every tower except **Max Volume** (`Tide::Volume`). `Worries()` checks:
     `Has({ Cannon, Ice, Fan, Zap, Whirlpool, Ramp, Light, Guard, Volume, Urchin, Crab, Shirt })`
     `Volume` is in the list, so `Worries()` reports no `NoTowers` error and accepts the island as playable, even though Max Volume only buffs neighbor towers (`Kits[Volume].Damage == 0` on both paths).
  2. Conversely, enabling only **Decoy**, **Signpost**, or **Bank** (each of which gains real damage/stopping upgrades on Path B) is hard-blocked with `Trouble::NoTowers`.
  3. Enabling **Urchin** (`Tide::Urchin`) against `Sneak` (box surfers) still emits `Trouble::NoSight` at `:302`, because `NoSight` only checks `{ Cannon, Fan, Whirlpool, Light }` and omits `Urchin` (whose road spikes pop/damage stealth units) — **Guess** on whether `Urchin` pops `Sneak` on contact without `Reveal`: verify against `TideAttack.cpp` before adding `Urchin` to `NoSight`, whereas removing `Volume` from `:297` is certain.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TideMaker.cpp
+++ b/Game/Source/WipeoutBuggy/TideMaker.cpp
@@ -294,7 +294,7 @@ namespace Tide
 			else if (Room < 9) All.push_back({ Trouble::LittleRoom, false, Tank, "Only a few towers fit here. That can be fun, or very short." });
 		}
 		const auto Has = [&D](std::initializer_list<int> Some) { for (const int K : Some) if (D.Towers >> K & 1) return true; return false; };
-		if (!Has({ Cannon, Ice, Fan, Zap, Whirlpool, Ramp, Light, Guard, Volume, Urchin, Crab, Shirt })) All.push_back({ Trouble::NoTowers, true, Tank, "No tower here can stop anybody. Allow at least one that hurts." });
+		if (!Has({ Cannon, Ice, Fan, Zap, Whirlpool, Ramp, Light, Guard, Urchin, Crab, Shirt, Decoy, Signpost, Bank })) All.push_back({ Trouble::NoTowers, true, Tank, "No tower here can stop anybody. Allow at least one that hurts." });
 		else
 		{
 			bool bAir = false; for (int K = 0; K < Kinds; ++K) bAir |= (D.Towers >> K & 1) && Kits[K].Air;
```

---

### 6. Winning a friend's island right after clicking "Keep it" never saves `bProven = true` to disk and keeps the end screen in guest mode

- **Severity:** High — player wins their newly kept island, loses the proven checkmark if they quit, and cannot share it from the end screen.
- **Where:** `Game/Source/WipeoutBuggy/TideMakerShow.cpp:486-492` (`Recognise`), `506-512` (`Won`), `1299-1304` (`ShowFriend` "Keep it"), `1332-1344` (`Ending`)
- **How to trigger:**
  1. Paste a friend's unproven island (`Page == EPage::Friend`).
  2. Click **Keep it** (`Mine.Add(Guest); Picked = Mine.Num() - 1; Here = -1; Keep();`). `Page` remains `EPage::Friend`.
  3. Click **Play it** and win the island.
  4. `FTideBoard::Save()` calls `Maker->Won()`:
     - `Recognise()` (`:489`) sees `Page == EPage::Friend && Guest == Now` and returns immediately, keeping `Page == EPage::Friend`.
     - `Won()` (`:509`) sets `One.bProven = true` on `Mine.Last()` in memory, does **not** set `Guest.bProven = true`, and skips `Keep()` because `if (Page != EPage::Friend) Keep();` (`:511`) is false!
  5. `Ending()` (`:1334-1344`) also stays on `Page == EPage::Friend` (`bGuest == true`), hiding `"Share it"` and returning to the `Friend` page where `Guest.bProven` still says `"Nobody says that this can be won."`. If the player exits the game without opening the Shelf and pressing Back, `bProven = true` is lost.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TideMakerShow.cpp
+++ b/Game/Source/WipeoutBuggy/TideMakerShow.cpp
@@ -506,9 +506,13 @@ int FTideMaker::Waits() const
 void FTideMaker::Won()
 {
 	Recognise();
-	for (Tide::Draft& One : Mine) if (One == Tide::Installed()) One.bProven = true;
+	bool bInMine = false;
+	for (Tide::Draft& One : Mine) if (One == Tide::Installed()) { One.bProven = true; bInMine = true; }
 	if (D == Tide::Installed()) D.bProven = true;
-	if (Page != EPage::Friend) Keep();
+	if (Guest == Tide::Installed()) Guest.bProven = true;
+	if (bInMine) Keep();
 }
```

*(Also consider switching `Page = EPage::Shelf` or checking `Mine` first in `Recognise()` once kept so the end screen treats a kept island as the player's own.)*

---

### 7. Editing a 41st hand-made wave directly via troop controls silently deletes the player's highest-numbered hand-made wave

- **Severity:** High — silent data loss in the Island Maker.
- **Where:** `Game/Source/WipeoutBuggy/TideMakerShow.cpp:1004-1012, 1041, 1054-1063` (`TabWave`), `Game/Source/WipeoutBuggy/TideMaker.cpp:170-172` (`Mend`)
- **How to trigger:**
  1. Create a 50-wave (or 100-wave) custom island and customize 40 waves (`D.ByHand.size() == MostByHand == 40`), e.g. waves 11–50.
  2. Navigate to wave 1 (which is still `"As usual"`).
  3. Clicking `"My way"` (`:1041`) correctly blocks with `"Forty waves by hand are enough for anybody."` — **but** clicking any troop face (`:1054`), `"Out"` (`:1055`), `"How many"`/`"One every"`/`"After"` arrows (`:1058-1060`), or `"Somebody else, too"` (`:1063`) goes straight through `Edit_()` (`:1004-1012`), which skips the `MostByHand` check and pushes a 41st `HandWave` (wave 1).
  4. `Change()` runs `Mend()`, which sorts `D.ByHand` by `Number` and calls `D.ByHand.resize(40)` (`TideMaker.cpp:172`), **silently deleting wave 50** without warning.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TideMakerShow.cpp
+++ b/Game/Source/WipeoutBuggy/TideMakerShow.cpp
@@ -1003,9 +1003,10 @@ void FTideMaker::TabWave(SMenuScreens& M, FPainter& P, FVector2f At)
 	const Tide::HandWave* Now = Find(D, HandNo);
 	const auto Edit_ = [this, Find](TFunction<void(Tide::HandWave&)> Do)
 	{
+		if (!Find(D, HandNo) && int(D.ByHand.size()) >= Tide::Draft::MostByHand) { Say(TEXT("Forty waves by hand are enough for anybody.")); return; }
 		Change([&](Tide::Draft& N)
 		{
 			Tide::HandWave* W = Find(N, HandNo);
```

---

### 8. On multi-road custom islands, `Flood`, `FleaMarket`, and `BlackIce` apply to all roads in gameplay but only draw warnings and effects on Road 0

- **Severity:** Medium-High — gameplay/visual mismatch on any 2-road or 3-road custom island using `Flood`, `FleaMarket`, or `BlackIce`.
- **Where:**
  - `Game/Source/WipeoutBuggy/TideIslandShow.cpp:290-292, 349-355` (`BigWave`, `Flood`, `Castle` only iterate `G.Road`)
  - `Game/Source/WipeoutBuggy/TideQuirkShow.cpp:505, 517-527, 533-534` (`HappyHour`, `FleaMarket`, `BlackIce` only iterate `G.Road`)
  - Compare with rules: `TideEvents.cpp:88` (`Flood` checks bridges on every road `Roads[Which]`), `TideQuirks.cpp:307-321` (`FleaMarket` stops surfers on `Roads[U.Way]` and `BlackIce` accelerates surfers on every road).
- **How to trigger:** Make a 2-road or 3-road custom island with `Happens::Flood` (and a pond under Road 1) or `Happens::FleaMarket` / `Happens::BlackIce`. During gameplay, surfers on Roads 1 and 2 are slowed by invisible floodwater, stop at invisible flea-market stalls, or slide on invisible ice while all warnings, parasols, stalls, discs, and ice puffs only appear on Road 0 (`G.Road`).
- **Suggested fix:** Loop over `for (const Tide::Trail& Lane : G.Roads)` in `TideIslandShow.cpp:291, 349-350` (`Flood`, using unique stream names per lane e.g. `FName("Flood", R)`) and in `TideQuirkShow.cpp:517-534` (`FleaMarket` with unique piece indices `R * 6 + K`, and `BlackIce` discs/puffs).

---

### 9. Resuming a saved custom island and leaving mid-game skips `Recognise()`, showing the wrong Shelf card or an empty Shelf behind the live 3D island

- **Severity:** Medium-High — broken UI state and missing "Continue" button after resuming a saved custom island.
- **Where:** `Game/Source/WipeoutBuggy/TideBoard.cpp:471, 835, 840`, `Game/Source/WipeoutBuggy/TidePaint.cpp:515`, `Game/Source/WipeoutBuggy/TideMakerShow.cpp:59-63, 486-492`
- **How to trigger:**
  1. Start a game on a friend's island (or on your own island #2 when `Picked == 0`), play past Wave 1 so `Keep()` saves `#island=ISLE-...`, and restart the game.
  2. From the main Islands page, click **Continue** (`Board.Resume()` -> `Tide::Install(Own)` -> `Begin(Tide::Homemade, ...)`). `Begin()` constructs `Maker` (`TideBoard.cpp:471`) with default `Page == EPage::Shelf`, `Guest` empty, and `WasIsland = 0, WasLevel = 1` (ignoring the user's previous island/level).
  3. Press Escape -> **Leave** (`TideBoard.cpp:840` sets `bSetup = true`). `TidePaint.cpp:515` switches `View = EView::Maker` and paints `Maker`, **without calling `Maker->Recognise()`**.
  4. Result: `Shelf` highlights `Mine[0]` (or is empty if the player has no islands of their own) while the resumed friend's island (or `Mine[2]`) stays rendered in 3D behind it, and `Waits()` checks `Mine[Picked]` so the Shelf's **Continue** button disappears until the user finds the matching card (impossible for a friend's island).
- **Suggested fix:** Capture `WasIsland`/`WasLevel` before overwriting `Island` in `Begin()`, and call `Maker->Recognise()` when returning from a custom island game (`TidePaint.cpp:515`):

```diff
--- a/Game/Source/WipeoutBuggy/TidePaint.cpp
+++ b/Game/Source/WipeoutBuggy/TidePaint.cpp
@@ -512,7 +512,7 @@ void FTideBoard::Card(const FPainter& P, int Which, FVector2f At, float Size)
 
 void FTideBoard::Choose(SMenuScreens& M, FPainter& P, float X)
 {
-	if (Drawn() && View == EView::Islands) View = EView::Maker; // back from a game there
+	if (Drawn() && View == EView::Islands) { View = EView::Maker; if (Maker) Maker->Recognise(); } // back from a game there
 	if (View == EView::Maker) { MakerPage(M,P,X); return; }
```

---

### 10. Crafted long-road `ISLE` codes cause a multi-hundred-millisecond O(N^2) stall in `Shape::Lay()` on paste and every terrain rebuild

- **Severity:** Medium — adversarial `ISLE` code (within all valid limits) causes a noticeable UI freeze on paste, preview, and play.
- **Where:** `Game/Source/WipeoutBuggy/TideShape.cpp:98-100` (`Shape::Lay`), `Game/Source/WipeoutBuggy/TideMaker.cpp:250` (`Sum` limit `17000`)
- **How to trigger:**
  1. `Worries()` allows a total road length up to `Sum = 17000` board units (e.g. 2 zigzag roads of 8,499 units each, or 3 roads of 5,666 units each, using 20 corners each — well inside `MostRoads = 3`, `MostCorners = 20`, `MostBytes = 800`).
  2. In `Shape::Lay()` (`TideShape.cpp:98-100`), `Climb[W].size()` is `int(Length * 0.12) + 1`, totaling **`~2,040` samples**.
  3. The nested loop at `:98-100` runs `~2,040 * 2,040 / 2 ≈ 2.08 million` iterations, and inside the **inner loop** calls `Roads[W].At(I / Metre)` and `Roads[V].At(J / Metre)` — each doing a linear scan over all road segments! That is **~4.16 million `Trail::At()` calls** on every `HeightsOf`, `ATideLand::Show`, and `Terrain::Feel` call (all of which run synchronously when pasting, previewing, or starting the island).
- **Suggested fix:** Precompute `std::vector<std::vector<Point>> Pos` once before the loop (turning ~4.16M `Trail::At()` calls into ~2,040) and/or compare squared distance (`dx*dx + dy*dy < (2.5f / Metre) * (2.5f / Metre)`):

```diff
--- a/Game/Source/WipeoutBuggy/TideShape.cpp
+++ b/Game/Source/WipeoutBuggy/TideShape.cpp
@@ -95,10 +95,16 @@ namespace Tide
 		// No kinks: every metre is the middle of the thirteen around it. Where roads meet or cross, both get the same height first, again and again until it holds.
 		struct Pair { size_t W, I, V, J; };
 		std::vector<Pair> Meet;
+		std::vector<std::vector<Point>> Samples(Roads.size());
+		for (size_t W = 0; W < Roads.size(); ++W)
+		{
+			Samples[W].reserve(Climb[W].size());
+			for (size_t I = 0; I < Climb[W].size(); ++I) Samples[W].push_back(Roads[W].At(float(I) / Metre));
+		}
+		const float Near2 = (2.5f / Metre) * (2.5f / Metre);
 		for (size_t W = 0; W < Roads.size(); ++W) for (size_t V = W; V < Roads.size(); ++V)
 			for (size_t I = 0; I < Climb[W].size(); ++I) for (size_t J = V == W ? I + 30 : 0; J < Climb[V].size(); ++J)
-				if (Distance(Roads[W].At(I / Metre), Roads[V].At(J / Metre)) * Metre < 2.5f) Meet.push_back({ W, I, V, J });
+				{ const Point D = Samples[W][I] - Samples[V][J]; if (D.X * D.X + D.Y * D.Y < Near2) Meet.push_back({ W, I, V, J }); }
```

---

### 11. Unbounded static caches in `TideCourses.cpp` grow forever across pasted/edited custom islands

- **Severity:** Medium — pasting many friend codes or playing/testing many edits in one session leaks ~120 KB+ per distinct custom island for the lifetime of the process.
- **Where:** `Game/Source/WipeoutBuggy/TideCourses.cpp:395-411` (`TerrainOn`, `CoursesOn`)
- **How to trigger:** Every time a custom island is played (or `CoursesOn(Homemade)` runs in `FTideBoard::Begin` at `TideBoard.cpp:499`), `Print(Map)` hashes its geometry and inserts a new `Terrain` (65×43 height/slope/water grids + `Shape`) and `std::vector<Course>` into two `static std::map`s that are never evicted or bounded.
- **Suggested fix:** Evict non-official entries (or cap the cache size, e.g. `if (Known.size() > 64) Known.clear();` — note callers hold `const Terrain&` / `const std::vector<Course>&`, so for `Homemade` store it in a single dedicated slot keyed by `LastPrint` instead of the shared map, or cap only when returning by value / separate `Homemade` slot refreshed only between matches).

---

### 12. Race course generator (`Terrain::Feel`) ignores island-quirk obstacles (corn hedges, junk heaps, power sockets)

- **Severity:** Medium — race courses on far islands with quirk obstacles (`Corn`, `Scrap`, `Power`) can route gates directly through solid obstacles or impassable zones.
- **Where:** `Game/Source/WipeoutBuggy/TideCourses.cpp:26-38, 62-97`, `Game/Source/WipeoutBuggy/TideFarIslands.cpp:53, 59, 82, 128-135`
- **How to trigger:** On far islands with `Custom::Where` obstacles (e.g. `Corn` hedges, `Scrap` heaps, `Power` sockets), `Terrain::Feel()` checks `I.Roads`, `I.Pools`, `I.Stands`, and `Inland()`, and `Print(Map)` hashes those fields — neither inspects `Customs[Map].Where`. Gates can therefore spawn inside or immediately behind quirk props.
- **Suggested fix:** Include `Customs[Map].Where` obstacles (for quirk kinds that place solid blockers) in `Print(Map)` and in `Terrain::Feel()`'s `Avoid` / blockage checks.

---

### 13. Custom islands with `First wave > 1` grant catch-up prizes on wave 1 and an extra free prize on save/resume before Wave 1

- **Severity:** Medium — players on custom islands that start at e.g. Wave 10 receive unrequested back-to-back prize picks and can farm an extra prize by saving/resuming.
- **Where:** `Game/Source/WipeoutBuggy/TideMakerPlay.cpp:191` (`OwnFirst`), `Game/Source/WipeoutBuggy/TideRules.cpp:77` (`Match::Begin` / prize milestones), `Game/Source/WipeoutBuggy/TideBoard.cpp:145, 247` (`Keep` / `Resume`)
- **How to trigger:**
  1. Create a custom island with `Dial::First = 10` (so `OwnFirst = 10`; `Match::Begin` sets `Wave = 9`).
  2. In `TideBoard::Keep()` (`:145`), `(!Game.Wave && Bare())` is false because `Wave == 9 != 0`, so leaving before sending the first wave saves the game immediately.
  3. On `Resume()` (and after the first wave), `TideRules.cpp`'s prize schedule compares `Wave` against milestone waves (waves 3, 6, 9, ...), triggering catch-up prize offers even though no waves were played yet.
- **Suggested fix:** Gate `Keep()`'s "nothing happened yet" check against `Game.Wave <= Tide::FirstWave(Game.Map) - 1`, and offset or skip prize milestones earlier than `OwnFirst` on `Homemade` islands.

---

### 14. `Begin()` with the Bend tool on a seaward road segment inserts an un-mended, un-undoable phantom corner

- **Severity:** Medium — leaves a surprise kink in the road that cannot be undone with `Z` and didn't trigger `Settle()` or `KeepIn`.
- **Where:** `Game/Source/WipeoutBuggy/TideMakerShow.cpp:214-220` (`Begin`), `Game/Source/WipeoutBuggy/TideMaker.cpp:416-426` (`AddCorner`)
- **How to trigger:**
  1. Select the **Bend** tool (`ETool::Bend`).
  2. Click near the seaward portion of a road (e.g. `Pen.X = 75`, between the sea entrance at `X = 48` and the first inland corner, within 46 px of the road but > 46 px from any existing corner).
  3. `Tide::AddCorner(D, R, Pen)` (`TideMaker.cpp:422`) clamps the new corner inland via `Inner(At)` (minimum `X = 128`), which is **53 px** away from `Pen` (> `Near = 46`).
  4. `AddCorner` mutates `D` in place and returns `true`, then `Tide::CornerAt(D, Pen, 46, ...)` fails to find the newly added corner (`53 > 46`), sets `HeldCorner = -1`, sets `bDown = false` (`:219`), and plays the error toast — **without restoring `D = Was`!** The corner stays in `D` without `Remember()`, `Settle()`, or `Mend()`.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TideMakerShow.cpp
+++ b/Game/Source/WipeoutBuggy/TideMakerShow.cpp
@@ -216,7 +216,7 @@ void FTideMaker::Begin(SMenuScreens& M)
 		if (!Tide::CornerAt(D, Pen, Near, HeldRoad, HeldCorner))
 			for (int R = 0; R < int(Laid.size()) && HeldCorner < 0; ++R)
 				if (Laid[size_t(R)].From(Pen) < Near && Tide::AddCorner(D, R, Pen) && !Tide::CornerAt(D, Pen, Near, HeldRoad, HeldCorner)) HeldCorner = -1;
-		if (HeldCorner < 0) { bDown = false; Say(TEXT("Take hold of the road. Pull anywhere, or at one of the dots.")); }
+		if (HeldCorner < 0) { D = Was; bDown = false; Say(TEXT("Take hold of the road. Pull anywhere, or at one of the dots.")); }
 		else M.Sound(TEXT("ui_click"), 3);
 	}
```

---

### 15. `ATideIslandShow::River()` hardcodes Lazy River's bridge coordinates (`{265, 490}`) even on custom islands with `Happens::Flood`

- **Severity:** Medium — visual bug on custom islands with `Happens::Flood`: river water height is sampled at an unrelated point on the custom island (potentially underwater or atop a cliff) instead of at the player's own ponds/bridges.
- **Where:** `Game/Source/WipeoutBuggy/TideIslandShow.cpp:227-238` (`River`)
- **How to trigger:** Create a custom island with `Happens::Flood` and draw a chain of ponds (`Pools` within 90 px of each other) on the right side of the island, while `{265, 490}` is open sea or a tall hill. `River()` sets `High = Land()->Height({ 265, 490 })`, floating the flood river in mid-air or burying it under the terrain.
- **Suggested fix:** Sample `High` along `Line` (e.g. average or midpoint of `Line` / bridge crossing height) instead of hardcoded `{ 265, 490 }`, at least when `Map == Tide::Homemade`.

---

### 16. `ByHand` waves with `1 <= Number < First` survive `Mend()` and silently consume slots of `MostByHand = 40`

- **Severity:** Low-Medium — raising `Dial::First` (or pasting a crafted code) leaves unreachable hand-made waves trapped in `D.ByHand`, wasting code bytes and blocking new hand-made waves once 40 are reached.
- **Where:** `Game/Source/WipeoutBuggy/TideMaker.cpp:168-169` (`Mend`), `Game/Source/WipeoutBuggy/TideMakerCode.cpp:145`
- **How to trigger:** Customize waves 1–10 on a custom island, then raise **First wave** (`Dial::First`) to `15`. `Mend()` only removes hand waves with `W.Number < 1 || W.Number > Last`, keeping waves 1–10 even though `WaveNo` in `TabWave` clamps `HandNo` to `[First, Last]` (`TideMakerShow.cpp:1001`) so the player can never see or delete them again, yet they still count toward `MostByHand = 40` and inflate the shared code.
- **Suggested fix:**

```diff
--- a/Game/Source/WipeoutBuggy/TideMaker.cpp
+++ b/Game/Source/WipeoutBuggy/TideMaker.cpp
@@ -165,8 +165,8 @@ namespace Tide
 		if (!D.bSquares) D.Squares.clear();
 		if (int(D.Squares.size()) > Draft::MostSquares) D.Squares.resize(Draft::MostSquares);
 		for (Square& Q : D.Squares) { Q.At = { Snapped(Q.At.X, 128, 1352), Snapped(Q.At.Y, 184, 912) }; Q.Kind = std::clamp(Q.Kind, 0, int(ForXp)); }
-		const int Last = D.Get(Dial::First) + D.Get(Dial::Waves) - 1;
-		D.ByHand.erase(std::remove_if(D.ByHand.begin(), D.ByHand.end(), [&](const HandWave& W) { return W.Troops.empty() || W.Number < 1 || W.Number > Last; }), D.ByHand.end());
+		const int First = D.Get(Dial::First), Last = First + D.Get(Dial::Waves) - 1;
+		D.ByHand.erase(std::remove_if(D.ByHand.begin(), D.ByHand.end(), [&](const HandWave& W) { return W.Troops.empty() || W.Number < First || W.Number > Last; }), D.ByHand.end());
```

---

### 17. Selling one of two nearby towers un-hides `Lows` grass/flowers directly through the remaining neighbor tower

- **Severity:** Low-Medium — visual clipping in 3D whenever two towers stand within `2 * (500 + L.Wide)` cm (~10 m) of each other and one is sold.
- **Where:** `Game/Source/WipeoutBuggy/TideLand.cpp:1171-1176` (`MakeRoom`), `Game/Source/WipeoutBuggy/TideWorld.cpp:398-399`
- **How to trigger:** Place Tower A and Tower B next to each other on a flower bed or low-prop scene, then sell Tower A. `ATideWorld::Tick` calls `L->MakeRoom(Was.Value, 500, false)` for Tower A, which restores every `Lows` instance within `500 + L.Wide` of Tower A to full scale without checking whether that instance is still inside Tower B's clearing radius (and Tower B's `MakeRoom(..., true)` is not re-run because Tower B was already in `Stood`).
- **Suggested fix:** Track cleared `Lows` with a refcount (or active cleared circles list in `ATideLand`) so a `Lows` instance only un-hides when no remaining `MakeRoom` circle covers it.

---

### 18. Per-frame full `ISLE` serialization in `FTideMaker::Little()` and `Waits()`, plus per-frame `UsualCoins()` in `TabRules`

- **Severity:** Low-Medium — unnecessary CPU churn and allocations every frame on the Maker Shelf and Rules tab (up to ~540 full `Mend()` + bit-pack + Base62 + UTF-8 conversions per second at 60 FPS with 9 cards visible).
- **Where:** `Game/Source/WipeoutBuggy/TideMakerShow.cpp:597` (`Little`), `499-500, 1269` (`Waits`), `1117` (`TabRules`)
- **How to trigger:** Open *Your islands* with 8+ saved islands on the Shelf. Every UI paint tick, `Little()` calls `Tide::WriteCode(What)` (which copies `Draft`, runs `Mend()`, packs all bits, runs Base62, and converts UTF-8 to `FString`) solely to look up a thumbnail in `Tiny`, and `Waits()` runs `WriteCode()` up to twice more per frame.
- **Suggested fix:** Key `Tiny` by a lightweight hash of the visual fields (`Roads`, `Water`, `Look`, `Hills`, `Squares`) or cache the code string per `Mine` slot when modified, and cache `Waits()` whenever `Picked` or `Board.Kept` changes.

---

### 19. `ATideWorld::Look()` does not reframe when switching between two `Homemade` islands without leaving `bSetup`

- **Severity:** Low — camera height/framing can stay fitted to the previous custom island's hills when browsing the Shelf or switching directly from one custom island to another.
- **Where:** `Game/Source/WipeoutBuggy/TideWorld.cpp:420` (`Look`)
- **How to trigger:** On the Maker Shelf (or via `-TideShapes` / F1 `"Play a surprise island"` while already in a custom island), `Shown` stays `Tide::Homemade` while `ShownGround` increments. Line `:420` checks `FramedFor != Shown` instead of also tracking `ShownGround`, so `Stand` is not recomputed for the new island's hills or tank position.
- **Suggested fix:** Track `int32 FramedGround = -1;` alongside `FramedFor` and include `FramedGround != ShownGround` in the condition at `TideWorld.cpp:420`.

---

### 20. Global mutable terrain state (`Capes`, `Dry`, `Form`) and raw `UBodySetup*` pointer in `ATideLand`

- **Severity:** Low — fragile lifecycle if more than one `ATideLand` ever exists (e.g. seamless travel or PIE overlap) or if `Clear()` frees a `UBodySetup` whose address is reused before an async physics cook callback fires.
- **Where:** `Game/Source/WipeoutBuggy/TideLand.cpp:91-96` (`TideGround::Capes`, `Dry`, `Form`), `593-601` (`Harden`)
- **How to trigger:**
  1. `Capes`, `Dry`, and `Form` live in namespace `TideGround` instead of as members of `ATideLand`. A second `ATideLand` (or an outgoing actor's `EndPlay`/`Clear`) overwrites or clears the live actor's heightfield `Form`.
  2. In `Harden()` (`:597-601`), the async physics cook callback captures raw `UBodySetup* Body` and looks it up in `Soon`. `Clear()` calls `Soon.Reset()` and does not call `AbortPhysicsMeshAsyncCreation()` on pending bodies; while `Soon.RemoveAndCopyValue` prevents dereferencing the old `Body`, a freshly allocated `UBodySetup` at the same address after `Clear()` + `Show()` could match the stale key early (**Guess:** rare allocator-reuse ABA race; aborting pending cooks in `Clear()` or keying `Soon` by a monotonic token eliminates it cleanly).
- **Suggested fix:** Move `Capes`, `Dry`, `Form` onto `ATideLand`, and in `ATideLand::Clear()` abort pending async cooks (or guard `Soon` with a generation counter incremented in `Clear()`).

---

### 21. Long `ISLE` codes are visually clipped in the Share screen box (clipboard still gets full code)

- **Severity:** Low — cosmetic; players reading or photographing the Share screen see only the first 504 characters (`7 * 72`) of a long custom island code.
- **Where:** `Game/Source/WipeoutBuggy/TideMakerShow.cpp:1324-1326` (`ShowShare`)
- **How to trigger:** Create an island with ~30–40 hand-made waves and share it (`Letters.Len()` can reach ~1,100–1,230 chars). The box renders at most 7 rows of 72 chars (`504` chars) and drops the rest silently (the clipboard copy at `:521` still contains the complete code).
- **Suggested fix:** Scale `Row`/`Px` further when `Letters.Len() > 504`, or append `"..."` with a note that the full code is on the clipboard.

---

## Adversarial Audit of Shared `ISLE` Codes (`TideMakerCode.cpp` & Consumers)

Every field and boundary of `ReadCode` / `WriteCode` was audited for crashes, infinite loops, integer overflows, and memory exhaustion:

| Area / Limit | Checked Code | Verdict |
|---|---|---|
| Input length / clipboard bomb | `TideMakerShow.cpp:528` (`.Left(20000)`), `TideMakerCode.cpp:15-16, 179` (`MostText = 16384`, `MostTries = 12`) | **Safe.** Oversized clipboard is truncated before UTF-8 conversion and rejected if `> 16384` bytes; scanning for `"ISLE"` stops after 12 candidates. |
| Base62 decode & byte limit | `TideMakerCode.cpp:17, 68-78, 173` (`MostBytes = 800`, `Unspell`) | **Safe.** `Unspell` rejects invalid digits, guards `V > (UINT64_MAX - D) / 62`, and stops if output exceeds `MostBytes = 800`. |
| Bit-reader underflow / OOB | `TideMakerCode.cpp:36-43` (`BitsIn::Get`, `bBad`) | **Safe.** `Get(N)` bounds-checks `At + N > Data.size() * 8` and latches `bBad = true`; `ReadCode` rejects `bBad` and non-zero trailing bits (`:154-155`). |
| Checksum / version gating | `TideMakerCode.cpp:10-12, 85-86, 173-174` (`Version = 1`, CRC-like `Sum`) | **Safe.** Unknown version > 1 returns `Reading::Newer`; any flipped bit fails checksum (`Reading::Broken`). |
| Strings (`Name`, `By`) | `TideMakerCode.cpp:124-125`, `TideMaker.cpp:144-149` (`CleanName`) | **Safe.** Length capped to `MostLetters = 28` / `16`; `CleanName` strips control chars, non-ASCII, `#`, `|` (no save-file delimiter injection into `Kept`). |
| Roads / Corners / Coordinates | `TideMakerCode.cpp:127-130`, `TideMaker.cpp:150-156` | **Safe for memory/bounds** (`MostRoads = 3`, `MostCorners = 20`, coords quantized to board grid). **Stall issue:** 17,000-unit zigzag roads trigger O(N^2) slowdown in `TideShape.cpp:98-100` (Finding #10). |
| Water / Squares | `TideMakerCode.cpp:131-133`, `TideMaker.cpp:157-167` | **Safe.** Capped to `MostWater = 24`, `MostSquares = 8`; radii clamped to `WaterSizes[0..2]`; square kinds clamped to `0..ForXp`. |
| Dials / Bitmasks (`Towers`, `Invited`, `Kings`) | `TideMakerCode.cpp:139-142`, `TideMakerPlay.cpp:29-75` | **CRASH BUG:** `Invited == 0 && Kings != 0 && Dial::Bosses != 1` passes `ReadCode`/`Mend`/`Playable` and crashes on `Visitors[-1]` (Finding #1). **Validator bypass:** `Towers == (1 << Volume)` passes `Playable` (Finding #5). |
| Hand-made waves (`ByHand`) | `TideMakerCode.cpp:144-152`, `TideMaker.cpp:168-184` | **Cap bypass:** 4-troop crafted wave bypasses `MostChiefs = 6` -> 9 bosses and `MostInWave = 150` -> 151 riders (Finding #3). Unreachable waves `< First` aren't pruned (Finding #16). `Troop.Gap` / `Start` are 3-bit (`0..7`), matching `Gaps[8]` / `Starts[8]`. |
| Custom happenings & habits | `TideMakerCode.cpp:134-138`, `TideMaker.cpp:49-85`, `TideMakerPlay.cpp:189-190` | **Safe against OOB** (`Happens` / `Law` checked via `HappeningFits` / `HabitFits`, excluding `FreeRide`/`FullBeam`/`Saucer` which expect non-empty `C.Where`). **Visual mismatches:** multi-road `Flood`/`FleaMarket`/`BlackIce` only render on Road 0 (Finding #8); `River()` uses hardcoded `{265, 490}` (Finding #15). |
| Persistent memory across codes | `TideCourses.cpp:399, 407`, `TideMakerShow.cpp:601` | `Tiny` thumbnail map resets at `> 120` (safe). `TideCourses.cpp`'s `TerrainOn`/`CoursesOn` maps are **unbounded** (Finding #11). |
