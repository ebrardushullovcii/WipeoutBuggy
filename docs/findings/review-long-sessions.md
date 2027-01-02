# Long-Session Review (Memory Growth, Leaks, and Numeric Overflow/Precision Loss)

- **Reviewed commit:** `f417623b9` (`origin/claude/project-thread-4cjhg6`, unified four-mode build: main game, races, Tower Defense, Road Trip).
- **Method:** Code reading only (no builds, no long runs, no game-code or data edits).
- **What was read:**
  - **Tower Defense (Endless & shared):** `TideCurses.cpp`, `TideWaves.cpp`, `TideDefense.h/.cpp`, `TideMakerPlay.cpp`, `TideMarks.h/.cpp`, `TideCrew.h/.cpp`, `TideBoard.h/.cpp`, `TideCard.cpp`, `TidePaint.cpp`, `TideShelf.cpp`, `TidePages.cpp`, `TideSound.cpp`, `TideQuirkShow.cpp`, `TidePlays.h`, `TideWorld.cpp`, `TideIslandShow.h/.cpp`, `TideLife.h/.cpp`, `TideRaceWorld.h/.cpp`, `TideRiders.cpp`, `TideIslands.h`, `MenuTide.cpp`.
  - **Road Trip (full run & Endless Laps):** `RoadTrip.h/.cpp`, `TripGround.h/.cpp`, `EndlessLand.h`, `TripScenery.h`, `TripExits.cpp`, `TripLaps.cpp`, `TripChoices.cpp`, `TripHunt.cpp`, `TripBosses.cpp`, `TripRoute.cpp`, `TripStops.cpp`, `TripPowers.cpp`, `TripMoney.h/.cpp`, `TripFoes.h/.cpp`, `TripPacks.cpp`, `TripToys.h/.cpp`, `TripSound.cpp`, `TripMeta.h/.cpp`, `TripBook.h/.cpp`, `TripArms.h`, `TripCurios.cpp`, `TripCurios2.cpp`, `TripLadders.h/.cpp`, `TripRoutePage.cpp`, `TripHud.cpp`.
  - **Main game, Races & shared engine systems:** `Arsenal.h/.cpp`, `FloorUnder.cpp`, `ArsenalWeapons.cpp`, `CrowdLookups.h`, `Crowd.cpp`, `SoundBoard.h/.cpp`, `SignKit.cpp`, `FxField.h/.cpp`, `FxStrips.h/.cpp`, `InstancePool.cpp`, `TowerArt.cpp`, `RoundArt.cpp`, `RoundPreload.cpp`, `RoundClock.h`, `WaterClock.h`, `RoundGame.h/.cpp`, `Endless.cpp`, `GameData.cpp` (`EndlessWave`), `RoundController.cpp`, `RaceDirector.h/.cpp`, `RaceSpeed.cpp`, `TowerAct.cpp`, `Wildlife.h/.cpp`, `MenuVehicle.cpp`, `MenuScreens.cpp`, `MenuResults.cpp`, `WorldOff.cpp`, `DrainFlood.cpp`, `Profile.h`.
- **What was not read in full:** Individual main-game tower character files (`*Act.cpp`), individual main-game boss/surprise state machines, network/online replication (`RaceNet*`, `RaceEpic*`), and phone thermal/power helpers (`Phone*`).
- **Intentionally omitted (already reported in earlier reviews):** `TideCourses.cpp:399,407` unbounded static `Known` maps (`review-tide-islands.md`), `TideBoard.cpp:148` `int(T.Dealt)` overflow (`review-tide-rules-and-saves.md`), `TripShows::NewLand()` leaking Rigged Rita's `Drops` mesh components (`review-trip-bosses-and-lands.md`), `TripDares.cpp:80` static `Made` cache (`review-trip-garage-and-saves.md`), `UTrophyDesk::Tick` leaking `STrophySign` widgets and static `Told` cache (`review-886-achievements-cloud-saves.md`), `RaceNet` 32-bit uptime wrap (`review-online-multiplayer.md`), and signed `int32` RNG seed overflow (`memory-checks`).

---

## 1. [High] Road Trip ground-height caches (`AArsenal::Floors`, `AArsenal::FloorsUnder`, `ACrowd::Heights`) are never cleared on land transitions

- **Where:**
  - `Game/Source/WipeoutBuggy/TripRoute.cpp:196-209` (`ARoadTrip::LeaveLand`)
  - `Game/Source/WipeoutBuggy/TripPowers.cpp:10-25` (`ARoadTrip::Visit`)
  - `Game/Source/WipeoutBuggy/Arsenal.cpp:447-535` (`AArsenal::FloorAndSlope` -> `Floors`)
  - `Game/Source/WipeoutBuggy/FloorUnder.cpp:32, 63` (`AArsenal::FloorUnder` -> `FloorsUnder`)
  - `Game/Source/WipeoutBuggy/Crowd.cpp:730-764` (`ACrowd::Ground` -> `Heights` and `Heights.Holes`)
- **Where it grows & how fast:**
  - Every car weapon and ground effect that calls `AArsenal::Floor()` / `FloorAndSlope()` / `FloorUnder()` or `ACrowd::Ground()` caches raycast heights per `(X, Y)` metre cell into `AArsenal::Floors[Level]` (16 KB per `64×64 m` block in `FGroundHeights`, multiplied across every 4 m elevation band `Level`), `AArsenal::FloorsUnder` (`TMap<FIntVector, float>`), and `ACrowd::Heights` (`FGroundHeights` blocks + unbounded `TMap<FIntPoint, FHoles> Holes`).
  - `ARoadTrip::Visit()` resets the car to `Land->Start()` near `(0, 0)` on a brand-new procedurally generated terrain, but neither `LeaveLand()` nor `Visit()` clears `Weapons->Floors`, `Weapons->FloorsUnder`, `Weapons->LastFloorPtr`, or `Surfers->Heights` (unlike `ACrowd::Reset()` at `Crowd.cpp:586`, which only runs at round start).
  - Growth rate: driving across a land at ~25–35 m/s visits ~15–25 new `64×64 m` blocks per minute across 3–8 elevation bands (~0.8–2 MB/min of 16 KB blocks plus `FloorsUnder`/`Holes` map entries).
- **What the player notices:**
  - **Immediately after Exit #1 (~3–4 minutes) and every exit thereafter:** Weapons, puddles, craters, and ground effects near `(0, 0)` or any revisited `(X, Y)` coordinate in Land #2+ read **Land #1's stale terrain elevation**, causing weapon visuals and hit discs to float meters in the air or sink underground whenever the new land's height differs from an earlier land's.
  - **After 1 hour:** ~30–60 MB of stale height-block memory across elevation bands and widespread floating/buried weapon effects around every spawn area.
  - **After 3 hours:** ~80–150+ MB retained in `Floors`, `FloorsUnder`, and `Heights.Holes`; cache lookup locality degrades as `Floors` holds dozens of elevation-band maps.
  - **After 10 hours:** Hundreds of MB of dead terrain height caches (especially dangerous on iOS / lower-RAM devices where Road Trip stays in one `UWorld` across all Endless Laps).
- **How to trigger:** Start any Road Trip, drive through one land firing any ground-hugging weapon (e.g. Water/Fire/Mortar/Tsunami/Foam), take any exit into a different land (e.g. Coast -> Ski or Mountain -> Corn), and fire weapons near the new start area.
- **Severity:** High (immediate visible terrain-height corruption after every land transition, plus unbounded memory growth over multi-hour Road Trips).
- **Suggested fix:** Clear `Weapons->Floors`, `Weapons->FloorsUnder`, `Weapons->LastFloorLevel/LastFloorPtr`, and `Surfers->Heights` inside `ARoadTrip::LeaveLand()` (or `ARoadTrip::Visit()`). Add a small `ClearFloors()` helper on `AArsenal` and call `Surfers->Heights.Reset()` in `LeaveLand()`:
```diff
--- a/Game/Source/WipeoutBuggy/Arsenal.h
+++ b/Game/Source/WipeoutBuggy/Arsenal.h
@@ -160,6 +160,7 @@ public:
 	void Refresh();
+	void ClearFloors() { Floors.Reset(); FloorsUnder.Reset(); LastFloorLevel = INT32_MIN; LastFloorPtr = nullptr; }
--- a/Game/Source/WipeoutBuggy/TripRoute.cpp
+++ b/Game/Source/WipeoutBuggy/TripRoute.cpp
@@ -204,6 +204,8 @@ void ARoadTrip::LeaveLand(int32& Left, int32& LeftGold)
 	C.Surfers.Reset(); C.Bosses.Reset(); C.IdIndex.Reset(); C.Births.Reset(); C.Waves.Reset(); C.Pieces.Reset();
 	C.AliveCount = C.Swinging = 0; C.bHasDyingBoss = false;
+	C.Heights.Reset();
 	C.FillCells();
+	if (Weapons) Weapons->ClearFloors();
 	HuntId = 0; RushLeft = 0.f;
 	Effects->Clear();
```

---

## 2. [High] Road Trip Endless exponential `float` overflows to `+inf` / `NaN` (instant-kill `+inf` hits and unkillable `+inf` bosses and surfers)

- **Where:**
  - `Game/Source/WipeoutBuggy/TripLaps.cpp:857-864` (`TripLaps::HitScale`)
  - `Game/Source/WipeoutBuggy/TripBosses.cpp:31-32` (`FTripFoes::SendBoss`)
  - `Game/Source/WipeoutBuggy/TripHunt.cpp:32-36, 50-55, 68-73` (`ARoadTrip::Send`, `ARoadTrip::ToughNow`, `ARoadTrip::Heat`)
- **Where it grows & how fast:**
  - Unlike main-game Endless (`GameData.cpp:331-336`), which explicitly computes in `double` and clamps `HealthScale`/`DamageScale` to `1e24`, Road Trip Endless computes three unbounded `float` exponentials of `LateMin` / `Heat()`:
    1. **`TripLaps::HitScale(LateMin)` (`TripLaps.cpp:863`):**
       `Pow(1 + 0.24 * LapBite, LapF) * Pow(1 + 0.08 * LapBite, 0.35 * (LapF - 3)^2)` where `LapF = LateMin / LapMinutes` (default `LapMinutes = 5`, `LapBite = 1`).
       Exceeds `FLT_MAX` (`3.40e38`) at **`LateMin = 282 min` (~5.0 h total trip time)** at default `LapBite = 1`, or **`LateMin = 149 min` (~2.8 h total)** if F1 `LapBite = 4`.
    2. **`FTripFoes::SendBoss()` (`TripBosses.cpp:31`):**
       `Wants = 400000.f * Pow(1.43f, Max(0.f, Heat - 2.4f)) * ...` where `Heat = 12.55 + 0.6 * LateMin`.
       Exceeds `FLT_MAX` at `Heat = 214.75` -> **`LateMin = 337 min` (~5.95 h total)** (earlier on Hard where `Level.Boss > 1`).
    3. **`ARoadTrip::ToughNow()` (`TripHunt.cpp:54`) × `Info.Health` (`Crowd.cpp:673`):**
       `4.5 * (1 + 0.2*M + 0.13*M^2) * Pow(1.32, M - 3.5) * Info.Health`.
       For a `100 HP` enemy, `RawHealth` exceeds `FLT_MAX` at `Heat = 268.15` -> **`LateMin = 426 min` (~7.43 h total)** (earlier for heavy enemies or `Tough > 1`).
- **What the player notices:**
  - **After 1 hour:** Normal steep scaling (`HitScale ≈ 14.9`, boss HP `~1.8e10`).
  - **After 3 hours:** With default `LapBite = 1`, damage/HP are still finite (`HitScale ≈ 2.2e14`), **but** with higher `LapBite` (or shorter `LapMinutes` in F1), `HitScale` has already overflowed to `+inf`: any single surfer touch deals `+inf` damage (or turns car `Health` to `NaN` via `inf - inf` in shield/heal math).
  - **After 10 hours (passing ~5.0 h, ~6.0 h, ~7.4 h):**
    - Past **~5.0 h**: every newly spawned enemy has `S.Damage = +inf` (instant one-shot regardless of shields/armour/HP).
    - Past **~6.0 h**: every newly spawned boss has `S.MaxHealth = +inf` and `S.Health = +inf`. Because `+inf - finiteDamage == +inf`, **bosses become completely unkillable**, and `Health / MaxHealth` produces **`NaN`** on the boss health bar.
    - Past **~7.4 h**: regular surfers also spawn with `Health = +inf` and cannot be killed by any weapon.
- **How to trigger:** Play Road Trip Endless Laps (or jump ahead with `TripLaps::JumpToLap` / F1 lap settings) past ~5–7.5 hours of `News.RoundSeconds`.
- **Severity:** High (hard gameplay breakdown in deep Endless Laps: `+inf` one-shots, immortal bosses/surfers, `NaN` HUD ratios).
- **Suggested fix:** Compute in `double` and clamp all three scaling multipliers to a finite ceiling (matching `GameData.cpp:331`'s `1e24` cap, well below `FLT_MAX / 1e6` so subsequent multiplications by `Info.Health`, `BossTough`, and damage multipliers cannot overflow `float`):
```diff
--- a/Game/Source/WipeoutBuggy/TripLaps.cpp
+++ b/Game/Source/WipeoutBuggy/TripLaps.cpp
@@ -857,10 +857,13 @@ float TripLaps::HitScale(float LateMin)
 {
 	if (LateMin <= 0.f) return 1.f;
-	if (!bEnabled) return FMath::Pow(1.15f, LateMin);
-	const float LapF = LateMin / FMath::Max(LapMinutes, .5f);
-	const float LateF = FMath::Max(0.f, LapF - 3.f);
-	return FMath::Pow(1.f + .24f * LapBite, LapF) * FMath::Pow(1.f + .08f * LapBite, LateF * LateF * .35f);
+	constexpr double MaxScale = 1e24;
+	if (!bEnabled) return float(FMath::Min(FMath::Pow(1.15, double(LateMin)), MaxScale));
+	const double LapF = double(LateMin) / double(FMath::Max(LapMinutes, .5f));
+	const double LateF = FMath::Max(0.0, LapF - 3.0);
+	const double Raw = FMath::Pow(1.0 + 0.24 * double(LapBite), LapF) * FMath::Pow(1.0 + 0.08 * double(LapBite), LateF * LateF * 0.35);
+	return float(FMath::IsFinite(Raw) ? FMath::Min(Raw, MaxScale) : MaxScale);
 }
--- a/Game/Source/WipeoutBuggy/TripBosses.cpp
+++ b/Game/Source/WipeoutBuggy/TripBosses.cpp
@@ -28,7 +28,9 @@ FSurfer& FTripFoes::SendBoss(ARoadTrip& Trip, float Metres, FName Want)
 	const FName Name = Who ? Who->Name : FName("SurfVan");
 	Met.Add(Name);
-	const float Minute = Trip.Heat(), Wants = 400000.f * FMath::Pow(1.43f, FMath::Max(0.f, Minute - 2.4f)) * (Who ? Who->Health : 1.f) * TripSettings::BossTough * Trip.Journey.Level.Boss;
+	constexpr double MaxBossHp = 1e30;
+	const double Minute = Trip.Heat();
+	const double RawWants = 400000.0 * FMath::Pow(1.43, FMath::Max(0.0, Minute - 2.4)) * double(Who ? Who->Health : 1.f) * double(TripSettings::BossTough) * double(Trip.Journey.Level.Boss);
+	const float Wants = float(FMath::IsFinite(RawWants) ? FMath::Min(RawWants, MaxBossHp) : MaxBossHp);
--- a/Game/Source/WipeoutBuggy/TripHunt.cpp
+++ b/Game/Source/WipeoutBuggy/TripHunt.cpp
@@ -51,6 +51,8 @@ float ARoadTrip::ToughNow() const
 {
-	const float Minutes = Heat();
-	return 1.f + 4.5f * TripSettings::Tough * Journey.ToughNow() * ((1.f + .2f * Minutes + .13f * Minutes * Minutes) * FMath::Pow(1.32f, FMath::Max(0.f, Minutes - 3.5f)) - 1.f);
+	constexpr double MaxTough = 1e24;
+	const double Minutes = Heat();
+	const double Raw = 1.0 + 4.5 * double(TripSettings::Tough) * double(Journey.ToughNow()) * ((1.0 + 0.2 * Minutes + 0.13 * Minutes * Minutes) * FMath::Pow(1.32, FMath::Max(0.0, Minutes - 3.5)) - 1.0);
+	return float(FMath::IsFinite(Raw) ? FMath::Min(Raw, MaxTough) : MaxTough);
 }
```

---

## 3. [High] Tower Defense Endless `Match::Steep()` overflows `float` to `+inf` / `NaN`, and `WaveAt` scales boss count linearly without cap

- **Where:**
  - `Game/Source/WipeoutBuggy/TideCurses.cpp:27, 55-60` (`Match::Steep`)
  - `Game/Source/WipeoutBuggy/TideDefense.cpp:226` (`Match::Spawn`)
  - `Game/Source/WipeoutBuggy/TideWaves.cpp:271-278` (`WaveAt`)
  - `Game/Source/WipeoutBuggy/TideWorld.cpp:151` (`U.Health / U.Max`)
- **Where it grows & how fast:**
  - `Match::Steep()` returns `std::exp(Slopes[Level].First * N + Slopes[Level].Then * N * N)` where `N = Wave - Last()` and `Then` is `0.0011` (Easy), `0.0015` (Medium), `0.0012` (Hard/Storm).
  - Because of the quadratic exponent `Then * N^2`, `U.Max` for a Surfer King (`Visitors[King].Health = 2200` × `Growth(Wave, true)`) overflows `FLT_MAX` (`3.40e38`) at:
    - **Medium (`Last = 30`):** `N = 244` (**Wave 274**); `Steep()` itself overflows at `N = 265` (**Wave 295**).
    - **Easy (`Last = 20`):** `N = 279` (**Wave 299**); `Steep()` overflows at `N = 303` (**Wave 323**).
    - **Hard (`Last = 40`):** `N = 262` (**Wave 302**); `Steep()` overflows at `N = 285` (**Wave 325**).
    - **Storm (`Last = 50`):** `N = 257` (**Wave 307**); `Steep()` overflows at `N = 281` (**Wave 331**).
    - *(Earlier if `More.Health` / `More.Bosses` / `Islands[Map].Health` > 1.)*
  - Separately, in `TideWaves.cpp:271-276`, `Times = (Number - Full - 1) / 20 + 1` has **no upper cap** (unlike `PlainWave` at `TideWaves.cpp:212`, which caps `Times <= 40`), and boss groups compute `G.Count = G.Count + Times` without any cap (while regular surfers are capped at `80`). Every 20 Endless waves adds another boss to every boss group — e.g. Wave 300 spawns `14` Kings + `14` Captains + `14` Sharks (**42 bosses in one wave**); Wave 1000 spawns **~150 bosses in one wave**.
- **What the player notices:**
  - **After 1 hour (~100–150 waves at 3× speed, or in Free Play / F1 wave jump):** 6–8 stacked bosses per boss wave already cause heavy frame drops in 3D crew rendering and collision (`Elbow()`).
  - **After 3 hours (~270–350 waves at 3× speed, or Free Play):** Bosses and then all surfers spawn with **`Health = +inf`**, making them **completely unkillable** (`+inf - damage == +inf`), health bars compute `inf / inf = NaN`, and `Structure::Dealt += finiteDamage` vs. `+inf` breaks boss damage/shield ratios.
  - **After 10 hours (e.g. Free Play / high-life endless):** Uncapped boss group counts (`50–150+` simultaneous bosses) and `+inf` units completely stall gameplay and tank FPS.
- **How to trigger:** Play Tower Defense Endless (or Free Play, where `StartFree()` sets `Game.Endless = true`) to Wave 275+ on Medium (or jump with F1 wave skip).
- **Severity:** High (unkillable `+inf` enemies, `NaN` health bars, and uncapped boss-wave spawning in deep Endless / Free Play).
- **Suggested fix:** Cap `Match::Steep()` (and `U.Max`) below `FLT_MAX` and cap `Times` / boss `G.Count` in `WaveAt()` just like `PlainWave()` does:
```diff
--- a/Game/Source/WipeoutBuggy/TideCurses.cpp
+++ b/Game/Source/WipeoutBuggy/TideCurses.cpp
@@ -56,5 +56,6 @@ namespace Tide
 	{
 		if (!Endless || Wave <= Last() || Special.Count) return 1;
-		const float N = float(Wave-Last());
-		return std::exp(Slopes[Level].First*N + Slopes[Level].Then*N*N);
+		const double N = double(Wave - Last());
+		const double Expo = std::min(double(Slopes[Level].First) * N + double(Slopes[Level].Then) * N * N, 55.0); // <= ~7.7e23, safe below FLT_MAX after all multipliers
+		return float(std::exp(Expo));
 	}
--- a/Game/Source/WipeoutBuggy/TideWaves.cpp
+++ b/Game/Source/WipeoutBuggy/TideWaves.cpp
@@ -271,9 +271,9 @@ namespace Tide
-			const int Past = Number - Full - 1, Times = Past / 20 + 1;
+			const int Past = Number - Full - 1, Times = std::min(Past / 20 + 1, 40);
 			Set S = Table[size_t(Full - 20 + Past % 20)];
 			for (Group& G : S.Groups)
 			{
 				const bool bBoss = G.Type >= Van;
-				G.Count = bBoss ? G.Count + Times : std::min(80, int(G.Count * (1 + .25f * Times)));
+				G.Count = bBoss ? std::min(12, G.Count + Times) : std::min(80, int(G.Count * (1 + .25f * Times)));
 				G.Gap = bBoss ? G.Gap : std::max(.28f, G.Gap / (1 + .25f * Times));
 			}
```

---

## 4. [High] Road Trip `ARoadTrip::Need()` overflows `int32` at Rank 260 (`XpRate = 1.0`) or Rank 247 (`XpRate = 0.5`), clamping XP cost to `1` and triggering a continuous level-up popup storm

- **Where:** `Game/Source/WipeoutBuggy/TripChoices.cpp:11-17, 21-29` (`ARoadTrip::Need`, `ARoadTrip::OfferLevel`)
- **Where it grows & how fast:**
  - `Need()` computes `Cost = 120.f * Pow(1.2f, 24) * Pow(1.055f, Rank - 29)` and returns `FMath::Max(1, FMath::RoundToInt(Cost / TripSettings::XpRate))`.
  - At **`Rank = 260`** (with default `XpRate = 1.0`), `Cost = 2.243e9 > INT32_MAX (2,147,483,647)`. With `XpRate = 0.5`, it overflows at **`Rank = 247`** (`2.237e9`).
  - `FMath::RoundToInt()` on a `float` >= `2^31` invokes undefined behavior and returns `INT32_MIN` (`-2,147,483,648`) on x86-64 / ARM64; `FMath::Max(1, INT32_MIN)` then silently clamps the XP required for Rank 260 (and every rank above it forever!) to **`1` XP**.
- **What the player notices:**
  - **After 1 hour / 3 hours:** Unaffected in normal runs until Rank approaches ~247–260 (reachable in deep Endless Laps with XP-magnet builds, `Stars` exit perks, or high-XP F1/curio multipliers).
  - **After 3–10 hours (crossing Rank 260, or Rank 247 with `XpRate = 0.5`):** Every single rank from 260 onward costs **1 XP**. Any banked XP or single star pickup (`Xp` in the millions) causes `OfferLevel()` to open level-up card screens back-to-back on every frame until `Xp` drains by 1 per screen (effectively soft-locking the run in an endless loop of level-up popups and full-car heals).
- **How to trigger:** Reach Rank 260 in Road Trip Endless Laps (or Rank 247 with `XpRate = 0.5`, or via F1 `GiveLevel` / `Stars` perk).
- **Severity:** High (UB + effective soft-lock into infinite 1-XP level-up popups).
- **Suggested fix:** Compute in `double` and clamp to `MAX_int32 / 2` before converting to `int32`:
```diff
--- a/Game/Source/WipeoutBuggy/TripChoices.cpp
+++ b/Game/Source/WipeoutBuggy/TripChoices.cpp
@@ -11,8 +11,10 @@
 int32 ARoadTrip::Need() const
 {
 	// Four picks in the first minute. Until level 29 each costs a fifth more than the last, while the crowd grows. From there on it slows, so a car is full around minute 15 of 20.
-	const float Cost = Rank <= 4 ? 18.f + (Rank - 1) * 24.f : 120.f * FMath::Pow(1.2f, float(FMath::Min(Rank, 29) - 5)) * FMath::Pow(1.055f, float(FMath::Max(Rank - 29, 0)));
 	if (TripSettings::XpRate <= 0.f) return MAX_int32 / 2; // no more levels, where dividing would have made every one of them free
-	return FMath::Max(1, FMath::RoundToInt(Cost / TripSettings::XpRate));
+	const double Cost = Rank <= 4 ? 18.0 + double(Rank - 1) * 24.0 : 120.0 * FMath::Pow(1.2, double(FMath::Min(Rank, 29) - 5)) * FMath::Pow(1.055, double(FMath::Max(Rank - 29, 0)));
+	const double Scaled = Cost / double(TripSettings::XpRate);
+	if (!FMath::IsFinite(Scaled) || Scaled >= double(MAX_int32 / 2)) return MAX_int32 / 2;
+	return FMath::Max(1, int32(FMath::RoundToDouble(Scaled)));
 }
```

---

## 5. [High] `FTripGround::FStream::Spare` permanently accumulates thousands of registered `UInstancedStaticMeshComponent`s across Road Trip land transitions

- **Where:** `Game/Source/WipeoutBuggy/TripGround.cpp:154, 285-316, 834-854` (`FStream::Take`, `FStream::Clear`, `FStream::Store`, `FStream::Change`)
- **Where it grows & how fast:**
  - Each streamed terrain tile (`FPiece`, up to ~81 live tiles around the buggy) owns one `FGroup` per scenery model present on that tile, and each `FGroup` creates registered `UInstancedStaticMeshComponent`s attached to `ARoadTrip` (`Take()` at lines 285–305).
  - When a tile streams out — and when `Change()` switches to a new land (`TripGround.cpp:841`) — `Store()` calls `Clear()`, which clears instances and pushes every `FGroup` into `TMap<int32, TArray<FGroup>> Spare`, leaving all its `UInstancedStaticMeshComponent`s **registered on `ARoadTrip` forever** and never destroying or unregistering them.
  - Because each of the 9 Road Trip lands uses a mostly disjoint subset of scenery `Model` indices (Coast palms/umbrellas, Corn stalks/barns, Ski pines/chalets, Moon rocks/dishes, Desert cacti, etc.), every distinct land visited creates its own full tile-grid peak of ~1,000–2,000 `UInstancedStaticMeshComponent`s (all of which stay permanently parked in `Spare[Model]` even after leaving that land).
  - Even within a single land, `Spare` grows to the sum of the per-model peak tile counts across the entire session (never trimmed back to the active 81-tile working set).
- **What the player notices:**
  - **After 1 hour (visiting 6–9 distinct lands on World Tour / Endless Laps):** `ARoadTrip` accumulates ~6,000–12,000+ idle registered `UInstancedStaticMeshComponent`s (plus their scene proxies / transform registrations). Actor component iteration, `UpdateComponentToWorld`, and GC mark times noticeably lengthen.
  - **After 3 hours:** Plateaus only after every scenery model across all 9 lands has hit its simultaneous peak tile count across the 81-tile grid (~10,000–15,000+ registered components permanently attached to `ARoadTrip`), keeping steady frame-time overhead and elevated GC pause times for hours 3–10.
  - **After 10 hours:** Same high plateau (~10,000–15,000+ dead registered ISM components), compounding with any component sweeps or periodic GC stalls.
- **How to trigger:** Play a World Tour or Endless Laps Road Trip across multiple distinct lands (taking 5–9 exits into different biomes) and inspect `ARoadTrip->GetComponents().Num()`.
- **Severity:** High (thousands of idle registered scene components permanently retained on `ARoadTrip` across land transitions).
- **Suggested fix:** Destroy `Spare`'s `UInstancedStaticMeshComponent`s inside `Change()` when switching to a different biome (or destroy excess components above a small per-model cap in `Clear()`), and unregister/hide pooled ones while idle:
```diff
--- a/Game/Source/WipeoutBuggy/TripGround.cpp
+++ b/Game/Source/WipeoutBuggy/TripGround.cpp
@@ -840,6 +840,12 @@
 			Shy.Reset();
 			for (auto& Pair : Live) Store(Pair.Value);
 			Live.Reset();
+			for (auto& Pair : Spare)
+				for (FGroup& G : Pair.Value)
+					for (UInstancedStaticMeshComponent* C : G.Parts)
+						if (C) C->DestroyComponent();
+			Spare.Reset();
 			for (auto* Of : { &Sights, &Giants }) { for (auto& Pair : *Of) Raze(Pair.Value); Of->Reset(); }
```

---

## 6. [Medium] Tower Defense `Match::Time`, `Book.Clock`, and `ATideIslandShow::Clock` (`float`) lose sub-frame precision after 1–3 hours at 3× speed, causing clock drift, 3D crew jitter, and eventual freeze

- **Where:**
  - `Game/Source/WipeoutBuggy/TideDefense.h:299` (`float Time = 0;`)
  - `Game/Source/WipeoutBuggy/TideDefense.cpp:327, 333, 335` (`Time += Dt;`, `Book.Clock += Dt;` with `Dt = 1/60.f`)
  - `Game/Source/WipeoutBuggy/TideWorld.cpp:375, 385-386` (`C->Show(B->Game.Time - ShownTime); ShownTime = B->Game.Time;`)
  - `Game/Source/WipeoutBuggy/TideCrew.cpp:1208` (`if (Match->Time != Heard)`)
  - `Game/Source/WipeoutBuggy/TideIslandShow.h:76`, `TideIslandShow.cpp:204` (`float Clock = 0.f; Clock += Dt * Pace;`, never reset across waves or matches)
- **Where it grows & how fast:**
  - Unlike main-game `ARoundGame` (which fixed this exact issue with `double ExactSeconds` in `RoundGame.h:88`), `Tide::Match::Time`, `Book.Clock`, and `ATideIslandShow::Clock` are single-precision `float` incremented by `1/60.f` (`0.0166667f`) every tick. At Tower Defense's 3× fast-forward speed, game time advances 3 hours per real hour.
  - Exact IEEE-754 `float` rounding behavior for `Time += 1/60.f`:
    - **1 hour real time at 3× (`10,800 s` game time):** ULP = `0.98 ms` (~6% per-step rounding jitter).
    - **3 hours real time at 3× (`32,400–36,000 s` game time):** Crosses `32,768 s` where ULP = `3.91 ms` (**23.4% per-step error**). `1/60 = 0.01667` rounds down to `0.015625`, so `Match::Time` and `Book.Clock` **permanently run 6.25% slow**, and `B->Game.Time - ShownTime` fed to `ATideCrew::Show()` jitters by ±3.9 ms every frame.
    - **10 hours real time at 3× (`108,000 s` game time):** ULP = `7.81 ms` (**47% jitter** per step). `ATideIslandShow::Clock` (which is never reset even between matches!) visibly quantizes wave ripples, drifting boats, seagulls, and spotlights (`Sin(Clock * 3.1f)`, `Frac(Clock * 0.5f)`).
    - **Extended / overnight 3× session (~24.3 h -> `262,144 s`):** `1/60` rounds UP to `0.03125` (clock jumps to 1.875× speed). At **~48.5 h (`524,288 s`)**: `1/60` rounds to `0.0` — **`Match::Time` freezes forever**, causing `B->Game.Time - ShownTime == 0` and `Match->Time != Heard` to stay false, freezing all 3D crew animations and FX.
- **How to trigger:** Run Tower Defense Endless or Free Play at 3× speed for 3+ real hours (or leave the island scene open across multiple matches for `ATideIslandShow::Clock`).
- **Severity:** Medium (measurable clock drift and animation jitter by 3 hours at 3×; total 3D animation freeze in ultra-long sessions).
- **Suggested fix:** Change `Tide::Match::Time`, `Stats::Clock`, `ATideWorld::ShownTime`, `ATideCrew::Heard`, and `ATideIslandShow::Clock` to `double` (wrapping `ATideIslandShow::Clock` modulo a large period or converting via `FMath::Fmod(Clock, ...)` before `float` trig):
```diff
--- a/Game/Source/WipeoutBuggy/TideDefense.h
+++ b/Game/Source/WipeoutBuggy/TideDefense.h
@@ -296,7 +296,8 @@ namespace Tide
 		int Map = 0, Level = 1, Wave = 0, Life = TankLife, Coins = 240, Popped = 0, Saved = 0, Charge = 0, Sent = 0;
-		float Time = 0, Wait = 0, Surge = -1, WaveAge = 0;
+		double Time = 0;
+		float Wait = 0, Surge = -1, WaveAge = 0;
```
*(And match `double ShownTime` in `TideWorld.h`, `double Heard` in `TideCrew.h`, `double Clock` in `TideDefense.h` (`Stats`) and `TideIslandShow.h`.)*

---

## 7. [Medium] `USoundBoard::Wanted` and `Loops` pin every visited land's multi-layer music stems and idle `UAudioComponent`s for the entire Road Trip

- **Where:**
  - `Game/Source/WipeoutBuggy/SoundBoard.h:122, 137` (`Loops`, `Wanted`)
  - `Game/Source/WipeoutBuggy/SoundBoard.cpp:356-362, 434-446, 731-788, 891-923` (`FileIfHere`, `Bring`, `Loop`, `Music`)
- **Where it grows & how fast:**
  - A Road Trip stays inside one `ARoadTrip` actor and one `USoundBoard` across all land transitions and Endless Laps.
  - Each land transition changes `SoundPlace()` and `Song()` (`SoundBoard.cpp:891-915`). `Music()` calls `Bring()` for the new land's 5-layer battle song and `Surroundings()` calls `Bring()` for the land's ambient loop.
  - `FileIfHere()` (`SoundBoard.cpp:360`) stores every async load handle in `TMap<FSoftObjectPath, TSharedPtr<FStreamableHandle>> Wanted` and **never releases** handles for previous lands once their layers finish fading out (`FadingLayers.RemoveAtSwap` at line 922 does not touch `Loops` or `Wanted`).
  - `Loop()` (`SoundBoard.cpp:755, 773`) creates a permanent `UAudioComponent` per music layer / ambient track in `Loops`, only calling `Stop()` when `Level <= 0.f` and never destroying/removing inactive music-layer components.
  - Growth rate: ~6–11 full-length audio assets + `UAudioComponent`s per newly visited land/song, plateauing once all 9 lands' songs (~18 songs × 5 layers + 9 ambient loops ≈ 100 streaming handles & `UAudioComponent`s) have been visited (~30–60 minutes into a World Tour / Endless Laps run).
- **What the player notices:**
  - **After 1 hour:** All visited lands' music stems remain hard-referenced via `FStreamableHandle` in `Wanted` (~50–100 `USoundWave` objects pinned in memory) and ~50–100 stopped `UAudioComponent`s remain attached to `ARoadTrip`. On PC this is modest (~50–150 MB), but on memory-constrained iOS devices it contributes directly to jetsam / OOM pressure alongside terrain caches.
  - **After 3 and 10 hours:** Remains pinned at the all-lands plateau (~100 stems + `UAudioComponent`s) for the rest of the trip.
- **How to trigger:** Play a Road Trip World Tour / Endless Laps visiting all 9 lands; inspect `SoundBoard->Wanted.Num()` and `SoundBoard->Loops.Num()`.
- **Severity:** Medium (bounded by total catalog of ~100 music/ambient stems, but retains every visited land's music assets and components for the entire trip — notable on mobile).
- **Suggested fix:** When a faded-out music layer finishes at `SoundBoard.cpp:922` (`!S || S->Level <= 0.f`) during a travelling trip (`bTravels`), destroy & remove its `UAudioComponent` from `Loops` and release its `FStreamableHandle` from `Wanted` (so GC can reclaim unused land music stems):
```diff
--- a/Game/Source/WipeoutBuggy/SoundBoard.cpp
+++ b/Game/Source/WipeoutBuggy/SoundBoard.cpp
@@ -919,7 +919,16 @@ void USoundBoard::Music(float Dt)
 	{
 		const FName Layer = FadingLayers[i];
 		Loop(Layer, 0.f, Dt, bTravels ? .5f : 8.f);
-		if (const FSound* S = Find(Layer); !S || S->Level <= 0.f) FadingLayers.RemoveAtSwap(i, 1, EAllowShrinking::No);
+		if (const FSound* S = Find(Layer); !S || S->Level <= 0.f)
+		{
+			if (bTravels)
+			{
+				if (TObjectPtr<UAudioComponent> Comp; Loops.RemoveAndCopyValue(Layer, Comp) && Comp) Comp->DestroyComponent();
+				if (S) for (const FSoftObjectPath& Path : S->Files) Wanted.Remove(Path);
+			}
+			FadingLayers.RemoveAtSwap(i, 1, EAllowShrinking::No);
+		}
 	}
```

---

## 8. [Medium] Tower Defense `FTideBoard::Acts` is never cleared in `Begin()` and never prunes sold legends — leaks across matches and leaks cooldown state across games

- **Where:**
  - `Game/Source/WipeoutBuggy/TideBoard.h:111` (`TMap<unsigned, FVector2f> Acts;`)
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:435-441` (`FTideBoard::Listen`)
  - `Game/Source/WipeoutBuggy/TideBoard.cpp:473-514` (`FTideBoard::Begin`)
- **Where it grows & how fast:**
  - `FTideBoard::Listen()` inserts `Acts.FindOrAdd(T.Id, FVector2f::ZeroVector)` for every Legend tower (`T.bLegend`), storing `{ lastSpecial, quietSecondsLeft }`.
  - `FTideBoard::Begin()` resets `Lost`, `Undone`, `Began`, `Leaks`, `Plants`, `Brought`, etc., **but forgets `Acts.Reset()`**. Sold legends are never removed from `Acts` either.
  - Because `Match::Begin()` resets `Match::Ids = 0` (`TideDefense.cpp`), tower IDs (`1, 2, 3, ...`) are reused in the next match.
- **What the player notices:**
  - **Immediate cross-match bug (even after 1 match):** Starting a new match and building a Legend whose `Id` matches a Legend from the previous match inherits the stale `{ Had.X, Had.Y }` from the old match — silently suppressing its first legend trick sound (`Had.Y > 0` or `T.Special <= Had.X + 1.f`)!
  - **After 1, 3, and 10 hours:** `Acts` grows monotonically with every Legend sold/rebuilt in Endless or across repeated matches (16 bytes + map overhead per distinct `Id`; memory impact is small, ~few KB over 10 hours, while the stale-cooldown bug triggers immediately on match #2).
- **How to trigger:** Play a Tower Defense match with a Legend tower, trigger its trick, start a new match, and promote a tower with the same `Id` to Legend.
- **Severity:** Medium (functional cross-match state bug + slow unbounded `TMap` growth).
- **Suggested fix:** Reset `Acts` in `FTideBoard::Begin()` (and optionally prune dead IDs in `Listen()` or on sell):
```diff
--- a/Game/Source/WipeoutBuggy/TideBoard.cpp
+++ b/Game/Source/WipeoutBuggy/TideBoard.cpp
@@ -490,7 +490,7 @@ void FTideBoard::Begin(int Which, int Difficulty, int Rule, unsigned Luck, int C
 	Game.Hire(Event.Driver >= 0 ? Event.Driver : Known(Driver) ? Driver : 0,Game.Door());
 	Fetch();
 	Bowled = 0; BowledFor = Spoke = 0; Greets = Game.Towers.empty() ? -1 : Game.Towers[0].Star;
-	Lost.Reset(); bHelped = bPretend = bPlayful = false; Undone.Reset(); Began.Reset(); Tally = FreshFor = 0; Fresh = -1; CardOf = 0;
+	Lost.Reset(); Acts.Reset(); bHelped = bPretend = bPlayful = false; Undone.Reset(); Began.Reset(); Tally = FreshFor = 0; Fresh = -1; CardOf = 0;
 	FMemory::Memzero(Leaks);
```

---

## 9. [Medium] Road Trip `FVector2f` (`float`) world coordinates lose centimetre precision if the player drives in one direction without taking an exit

- **Where:**
  - `Game/Source/WipeoutBuggy/TripHunt.cpp:22-27, 37` (`ARoadTrip::Ahead` returns `FVector2f`, passed to `FloorAt` and `S.Pos`)
  - `Game/Source/WipeoutBuggy/TripGround.h:49` (`FloorAt(FVector2f)`)
  - `Game/Source/WipeoutBuggy/TripExits.cpp:134, 154` (exit placement via `FVector2f`)
  - `Game/Source/WipeoutBuggy/TripFoes.cpp:17, 170` (`FVector2f` hazard/danger zones & boss paths)
- **Where it grows & how fast:**
  - Taking an exit calls `ARoadTrip::Visit()`, which teleports the buggy back to `Land->Start()` near `(0, 0)` and resets world coordinates.
  - **However**, if a player ignores exits (driving straight in one direction through Endless Laps, or disables exits in F1) at ~30 m/s (`3,000 cm/s`):
    - **After 1 hour:** `10.8M cm` (`108 km`) -> `float` ULP = **`1.0 cm`**.
    - **After 3 hours:** `32.4M cm` (`324 km`) -> `float` ULP = **`2.0–4.0 cm`** (above `33.55M cm`, ULP = `4 cm`).
    - **After 10 hours:** `108M cm` (`1,080 km`) -> `float` ULP = **`8.0–16.0 cm`** (above `67.1M cm`, ULP = `8 cm`; above `134.2M cm`, ULP = `16 cm`).
- **What the player notices:**
  - **After 1 hour:** Barely noticeable (`1 cm` quantization on spawns/danger rings).
  - **After 3 hours:** Spawned enemies, danger circles, and ground-height queries (`FloorAt`) visibly step on a 4 cm grid relative to Unreal 5's `double`-precision `FVector` buggy position; exit arches/stops jitter slightly against the terrain mesh.
  - **After 10 hours:** 8–16 cm stepping on all `FVector2f` positions, boss danger circles, and `FSurfer::Flat()` queries, causing noticeable micro-stutter on enemies/hazards relative to the smooth `double` car camera.
- **How to trigger:** Start a Road Trip and drive continuously in one direction without entering any exit (e.g. straight along one heading in Endless Laps).
- **Severity:** Medium (only affects players who stay in one land for hours without taking an exit; taking any exit resets coordinates near `0, 0`).
- **Suggested fix:** Use `FVector2D` (UE5 `double`) instead of `FVector2f` for world-space coordinates in `ARoadTrip::Ahead`, `FloorAt`, `TripFoes`, and `TripExits` (keeping `FVector2f` only for local/screen offsets).

---

## 10. [Low-Medium] Tower Defense `TideWaves.cpp:265` (`Made`) and `TideMakerPlay.cpp:85` (`MadeWaves()`) cache every generated Endless wave forever in process memory

- **Where:**
  - `Game/Source/WipeoutBuggy/TideWaves.cpp:264-282` (`static std::map<int, Set> Made;`)
  - `Game/Source/WipeoutBuggy/TideMakerPlay.cpp:85-100` (`static std::map<int, Set> All;` in `MadeWaves()`)
- **Where it grows & how fast:**
  - Every Endless wave past `Full` (Wave 41+) on any built-in island inserts a permanent entry `Made[Number * Maps + Map]` (~200–400 B each, including `Groups` and `Coming` vectors) that is **never cleared or evicted** for the entire process lifetime.
  - `MadeWaves()` for custom islands only clears when a new custom island is installed (`TideMakerPlay.cpp:178`), so an Endless run on a custom island accumulates entries for every wave reached (up to `9999` waves).
  - Growth rate: ~100–150 waves/hour at 3× speed (~40 KB/hour per island).
- **What the player notices:**
  - **After 1 hour:** ~40–60 KB (unnoticeable).
  - **After 3 hours:** ~120–200 KB (unnoticeable).
  - **After 10 hours (across several islands or deep Free Play):** ~0.5–2 MB permanently retained in static process memory; trivial on PC, minor permanent overhead on mobile.
- **How to trigger:** Play deep Tower Defense Endless across multiple islands in one session.
- **Severity:** Low-Medium (bounded growth rate ~40 KB/h, but genuinely unbounded for process lifetime; easy to fix with a small LRU or ring cache of e.g. 64 entries since only the current wave and the next 1–3 preview waves are ever read).
- **Suggested fix:** Cap `Made` / `MadeWaves()` (e.g. evict oldest or keep a small fixed-size rolling window of recent waves, or return by value / small cache of 64 entries — note callers hold `const Set&` across a single wave, so clear only entries with `Wave < Number - 16` or on `Match::Begin()`).

---

## 11. [Low-Medium] Tower Defense `FTideMarks::Seen` never prunes destroyed/sold towers during an Endless match

- **Where:**
  - `Game/Source/WipeoutBuggy/TideMarks.h:86` (`TSet<TWeakObjectPtr<UMeshComponent>> Seen;`)
  - `Game/Source/WipeoutBuggy/TideMarks.cpp:73, 305, 376-385, 412`
- **Where it grows & how fast:**
  - Every tower/merged-tower mesh component painted by `FTideMarks` is added to `Seen`, which is only reset in `FTideMarks::Clear()` (on match change / teardown), never when a tower is sold or merged mid-match.
  - Selling and rebuilding towers in Endless (e.g. cycling towers around curses, Ice Floes, or testing builds in Free Play) adds ~3–10 `TWeakObjectPtr<UMeshComponent>` entries per tower that remain as stale weak-pointer slots in `Seen` for the entire match.
- **What the player notices:**
  - **After 1 hour:** Negligible (~few hundred stale entries, < 20 KB).
  - **After 3–10 hours (heavy sell/rebuild in Endless / Free Play):** A few thousand stale slots in `Seen` (< 200 KB); minor hash-table bloat until the match ends.
- **How to trigger:** Repeatedly build, merge, and sell towers during a single long Tower Defense Endless or Free Play match.
- **Severity:** Low-Medium (small per-entry cost, cleared when leaving the match, never cleared during an Endless session).
- **Suggested fix:** Periodically prune invalid weak pointers from `Seen` (e.g. in `FTideMarks::Step()` or whenever `Seen.Num()` grows past a threshold like 512):
```diff
--- a/Game/Source/WipeoutBuggy/TideMarks.cpp
+++ b/Game/Source/WipeoutBuggy/TideMarks.cpp
@@ -302,6 +302,7 @@
 void FTideMarks::Mark(UMeshComponent& C, ...)
 {
+	if (Seen.Num() > 512) for (auto It = Seen.CreateIterator(); It; ++It) if (!It->IsValid()) It.RemoveCurrent();
 	bool bKnown = false;
 	Seen.Add(&C, &bKnown);
```

---

## 12. [Low] Road Trip `FTripBook::Totals` (`float`) and `FTripMeta::Counted` (`float`) lose precision on small per-tick increments once career totals cross `2^23`

- **Where:**
  - `Game/Source/WipeoutBuggy/TripBook.h:206` (`TMap<FName, float> Totals;`)
  - `Game/Source/WipeoutBuggy/TripMeta.h:157` (`TMap<FName, float> Counted;`)
  - `Game/Source/WipeoutBuggy/TripMeta.cpp:234-240` (`FTripMeta::Count`)
- **Where it grows & how fast:**
  - `ARoadTrip` records per-frame distance driven (`Count("Metres", Way)` where `Way ≈ 0.4–0.5 m` per 60 Hz frame) and per-frame low-health time (`Count("LowSeconds", Dt)` where `Dt ≈ 0.0167 s`) into `float` maps, and merges them into persistent career `Totals` (`float`).
  - Within a single trip, `Counted["Metres"]` reaches ~108,000 m/h (ULP = `0.008 m` at 1 h, `0.031 m` at 3 h, `0.125 m` at 10 h — ~10–25% rounding drift per tick at 10 h).
  - Across a long career (or ~80 hours of Road Trip driving), once `Totals["Metres"]` reaches `8,388,608 m` (`2^23`, ULP = `0.5 m`), any trip/tick addition below `0.25 m` rounds to `0` and is silently dropped; `Counted["LowSeconds"]` loses accuracy past `16,384 s` (~4.5 h).
- **What the player notices:**
  - **After 1 hour / 3 hours:** Small rounding drift on `Metres` and `LowSeconds` (~1–6%).
  - **After 10 hours (and long careers):** `Metres` per-tick accumulation drifts noticeably (~10–25% error at 10 h single-trip) and career `Totals["Metres"]` eventually stops advancing on short trips once `>= 2^23`.
- **How to trigger:** Drive a single Road Trip for 10+ hours, or accumulate `>= 8.39M` total metres in `FTripBook::Totals`.
- **Severity:** Low (affects career stats/challenges only, never crashes or breaks gameplay).
- **Suggested fix:** Change `FTripBook::Totals` and `FTripMeta::Counted` value types from `float` to `double` (JSON already stores numbers as IEEE-754 `double`).

---

## Checked & Clean / Bounded (Not True Unbounded Leaks)

For completeness, the following areas were audited specifically for long-session growth or overflow and confirmed clean or safely bounded:

- **Main Game Endless scaling (`GameData.cpp:331-348`):** Already computes `HealthScale`/`DamageScale` in `double` capped at `1e24` and clamps `G.Count` to `1,000,000`. `ARoundGame` uses `double ExactSeconds` (`RoundGame.h:88`).
- **Road Trip `TripGround.cpp:597-650` (`WearThin`):** Creates fresh `UMaterialInstanceDynamic`s on recycled `FreeTwins` components every time a prop enters the camera line, then drops them via `EmptyOverrideMaterials()`. Because `OverrideMaterials` releases the references, UE GC collects them (periodic GC churn, **not** an unbounded leak).
- **UI brush/text caches (`SignKit.cpp:298, 338-345`):** `MeasureCache` is capped at 2048. `Rounded()` is only called from `FillSame()` (`SignKit.cpp:361`) with fixed `Line = 0.f` and `Ink`, so keys depend solely on `RoundToInt(Round * 2)` — bounded to ~1,000–2,000 half-pixel screen radii (~0.5 MB). `MenuResults.cpp:425` (`Shots`) and `TripRoutePage.cpp:27` (`Cut`) are bounded by the fixed finite catalog of card/route pictures.
- **VFX & instance pools (`FxField.cpp`, `FxStrips.cpp`, `InstancePool.cpp`, `TowerArt.cpp`):** `AFxField::Clock` is `double` with `Fmod(Clock, 10000.0)` (`FxField.cpp:258`), `AFxStrips::Live` is capped at `Most = 160` (`FxStrips.cpp:179`), `FTowerArt::Setup()` resets `PoolMap`/`Pools` on owner change, and `ThinPaints` is bounded by distinct tower materials.
- **Other audited systems:** `TowerAct.cpp:298` (`Known` capped at 8000), `RaceSpeed.cpp:120-152` (prunes dead weak ptrs), `RaceDirector.cpp:378` (`Bumped` reset on `Restart()`), `ArsenalWeapons.cpp:886, 1297` (`BurnRest`/`B.Rest` pruned), `TripExits.cpp:234` (`Close()` destroys components), `TripMoney.cpp:55` (coins expire at 45 s), `TripFoes` (`Minds`/`Mates`/`Lines`/`Dangers`/`Played` pruned), `MenuVehicle.cpp:229` (`MaxKept = 6` LRU), `RoundController.cpp:170-180` (delegates & widgets cleanly removed on `EndPlay`), `MenuTide.cpp:86-91` (`~FTideBoard()` cleans up `Heard`), `TideQuirkShow.cpp:96` (resets `Known` on island/version change).
