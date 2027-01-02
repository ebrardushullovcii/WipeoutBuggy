# Review of PR 889 — Race with friends

**Reviewed:** `git diff origin/claude/project-thread-r9ai8x...origin/claude/project-thread-a7chn8` (`ecb3a2c9d`), all **58 of 58** changed files in full, plus surrounding callers in `RaceDirector.cpp`, `RaceClubDirector.cpp`, `RaceRival.cpp`, `RaceScreens.cpp`, `RaceSetup.cpp`, `RaceTrack.cpp`, and `RaceData.cpp`.
**Not done / not run:** Pure code-reading review — no harness build, no Unreal build, and no runtime tests were run (per instructions). Items that depend on external SDK/OS behaviour not in this tree (Windows Winsock/Unreal `FSocketBSD` error handling and real EOS SDK callback fields) are explicitly marked as **guess / verify**.

Findings are ordered **worst first**, with focus on dropouts, host migration, and untrusted input from another machine.

---

## Critical

### 1. 32-bit time wrap (> 4.97 days system uptime) breaks clock sync for guests on Windows — instant "OUT OF TIME"

- **Where:** `Game/Source/WipeoutBuggy/RaceNet.cpp:18, 366, 369, 553, 737` and `Game/Source/WipeoutBuggy/RaceNet.h:184`
- **How to trigger:** Run a race where either the host's or a guest's PC has been awake/hibernated for more than `2^32 / 10000 = 429,496.73` seconds (~4.97 days, routine on Windows with Fast Startup because `FPlatformTime::Seconds()` is QPC uptime since boot), or crosses the 4.97-day boundary during a race.
- **Why it breaks:**
  - `Tenths(Seconds)` wraps modulo `429,496.7296 s` (`RaceNet.cpp:18`).
  - `Hear()` (`RaceNet.cpp:366, 369`) computes `T->Ahead` from **wrapped** 32-bit timestamps: `Theirs2 + Trip * 0.5 - Mine2` where `Mine2 = Tenths(Time) * 0.0001`.
  - `ENews::Go` sends `Tenths(GoAt)` (wrapped, `RaceNet.cpp:737`) and decodes it raw as `GoAt = In.U32() * 0.0001` (`RaceNet.cpp:553`).
  - `Shared()` (`RaceNet.h:184`) adds `Ahead` to **unwrapped** `Link->Now()`.
  - Example: Host uptime `518,400 s` (6 days; wrapped `88,903.27 s`, `GoAt` sent as `88,907.27 s`), guest uptime `600,000 s` (wrapped `170,503.27 s`). Guest computes `Ahead = -81,600 s`, `Shared() = 600,000 - 81,600 = 518,400 s`, and `Shared() - GoAt = +429,492.73 s` (+5 days). Even if only the guest is > 5 days up (Host `3,600 s`, Guest `500,000 s`), `Shared() - GoAt = +429,492.73 s`.
  - In `Before()` (`RaceNet.cpp:741-742`), `Wrong` exceeds `0.25`, so `Race.Clock += float(Wrong)` immediately jumps past `ARaceDirector::MostSeconds` and ends the guest's race ("OUT OF TIME") on frame 1 (and rejects all car packets at `RaceNet.cpp:840`).
- **How bad:** Critical — guaranteed failure in real-world play whenever any player's Windows PC hasn't had a cold reboot in the last 5 days. (Hidden in tests because test clocks start near `0` or `1000`.)
- **Suggested fix:** Make `IRaceLink::Now()` relative to process start (or session start) AND unwrap `GoAt` relative to `Shared()` using `Since32` (or send `GoAt - Link->Now()` as a signed offset):
```diff
--- a/Game/Source/WipeoutBuggy/RaceLink.h
+++ b/Game/Source/WipeoutBuggy/RaceLink.h
@@ -20,7 +20,7 @@ public:
 	static TSharedRef<IRaceLink> Make();
 	virtual FString Name() const = 0;
 	/** Seconds, always going up, from any start. Every game has its own. */
-	virtual double Now() const { return Clock ? Clock() : FPlatformTime::Seconds(); }
+	virtual double Now() const { static const double Base = FPlatformTime::Seconds(); return Clock ? Clock() : FPlatformTime::Seconds() - Base; }
--- a/Game/Source/WipeoutBuggy/RaceNet.cpp
+++ b/Game/Source/WipeoutBuggy/RaceNet.cpp
@@ -363,7 +363,7 @@ void FRaceNet::Hear(const FString& From, const TArray<uint8>& Bytes)
 		{
 			// The quickest round trips of the last seconds say the most about the clocks, because nothing stood in their way.
 			const double Trip = FMath::Max(Since32(Tenths(Time), Echo) - Held, 0.);
-			const double Theirs2 = Sent * 0.0001, Mine2 = Tenths(Time) * 0.0001;
+			const double Offset = Since32(Sent, Tenths(Time)) + Trip * 0.5;
 			if (Trip < 5.)
 			{
-				T->Pings.Add({ Time, Trip, Theirs2 + Trip * 0.5 - Mine2 });
+				T->Pings.Add({ Time, Trip, Offset });
@@ -551,7 +551,7 @@ void FRaceNet::HearNews(int32 From, FRaceReader& In)
 	case ENews::Go:
 	{
-		const double At = In.U32() * 0.0001;
-		if (bFromHost && !In.bBad && State == EState::Racing) GoAt = At;
+		const uint32 Raw = In.U32();
+		if (bFromHost && !In.bBad && State == EState::Racing) GoAt = Shared() + Since32(Raw, Tenths(Shared()));
 		return;
 	}
```
*(Note: `Since32` handles up to ±2.48 days of clock skew; combining it with process-relative `Now()` keeps skew small even across machines booted weeks apart.)*

---

### 2. Mid-race joiner steals Host from racing players on host migration (and slot reuse collides with left racers)

- **Where:** `Game/Source/WipeoutBuggy/RaceNet.cpp:411-412, 438-446, 250, 888`
- **How to trigger:**
  1. Host (Slot 0), Player A (Slot 1), and Player B (Slot 2) start a race (`Roster = [0, 1, 2]`).
  2. Player A (Slot 1) leaves mid-race -> `People = [0, 2]`.
  3. Player C joins mid-race -> `HearHello` (`RaceNet.cpp:411-412`) assigns the lowest free slot, **Slot 1**, to C. C stays in `State == EState::Lobby` (`bOthersRace = true`, `Racing == nullptr`).
  4. Host (Slot 0) leaves or drops out -> `Lost()` (`RaceNet.cpp:438-439`) picks `FMath::Min(HostSlot, P.Slot)` over all `People`, electing **Slot 1 (Player C, sitting in the lobby!)** as the new host.
- **Why it breaks:**
  - Player C has `Racing == nullptr`, so nobody drives or broadcasts Tank Chasers or abandoned player cars anymore — on Player B's screen they keep `X.bAway = true` and drive blind forever.
  - Player C calls `TellPeople()`, which writes `bRace = (State == Loading || State == Racing)` = **`false`** (`RaceNet.cpp:250`).
  - `Last One Swims` stops eliminating (only the host runs `StepRules` eliminations).
  - Player C is now host in `Lobby` and can click **Start**, sending `ENews::Load` and yanking Player B out of the active race.
  - Independently, reusing Slot 1 while `Race.Racers` still holds Player A's racer with `X.Slot == 1` means if C leaves the lobby, `TakeOver(*Race, 1)` (`RaceNet.cpp:888`) shouts `"[Player A] left"` a second time.
- **How bad:** Critical — deterministic corruption of any 3+ player race with a dropout + late joiner + host dropout.
- **Suggested fix:** Don't reuse slots that belong to the active `Roster` while a race is running, and elect the lowest slot that is in `Roster` first when migrating during `Loading`/`Racing`:
```diff
--- a/Game/Source/WipeoutBuggy/RaceNet.cpp
+++ b/Game/Source/WipeoutBuggy/RaceNet.cpp
@@ -409,7 +409,7 @@ void FRaceNet::HearHello(const FString& From, FRaceReader& In)
 	const auto No = [&](const TCHAR* Why) { FRaceWriter W; W.U8(Magic); W.U8(Version); W.U8(KNo); W.Text(Why, 80); Link->Send(From, W.B); };
 	if (People.Num() >= Most) { No(TEXT("That race is full.")); return; }
 	P.Slot = 0;
-	while (Person(P.Slot)) ++P.Slot;
+	while (Person(P.Slot) || ((State == EState::Loading || State == EState::Racing) && Roster.Contains(P.Slot))) ++P.Slot;
+	if (P.Slot >= Most) { No(TEXT("That race is full.")); return; }
 	P.Address = From;
@@ -436,7 +436,11 @@ void FRaceNet::Lost(int32 Slot, bool bSaid)
 	{
 		// Whoever came first is the next host. Everybody knows who that is without asking.
 		HostSlot = 255;
-		for (const FRacePerson& P : People) HostSlot = FMath::Min(HostSlot, P.Slot);
+		const bool bInRace = State == EState::Loading || State == EState::Racing;
+		for (const FRacePerson& P : People)
+			if (!bInRace || Roster.Contains(P.Slot)) HostSlot = FMath::Min(HostSlot, P.Slot);
+		if (HostSlot == 255)
+			for (const FRacePerson& P : People) HostSlot = FMath::Min(HostSlot, P.Slot);
```
*(Also broadcast `Roster` in `WritePeople` when `bRace` is true so late joiners and racing peers agree on who is in the race.)*

---

### 3. Host migration corrupts `GoAt` and the race clock (unsettled `T->Ahead`, negative `GoAt <= 0.` sentinel collision, and un-rebroadcast `ENews::Go`)

- **Where:** `Game/Source/WipeoutBuggy/RaceNet.cpp:440-443, 485, 734-739, 741-742` and `Game/Source/WipeoutBuggy/RaceNet.h:101`
- **How to trigger:** Three distinct failure cases on host dropout during loading or racing:
  1. **Unsettled peer clock (`T->Trip < 0`):** Host (Slot 0) drops before Guest 2 has finished a ping round-trip with Guest 1 (new host), so `Talks[1].Ahead == 0.0`. `Lost()` (`RaceNet.cpp:441`) runs `GoAt += 0.0 - Ahead; Ahead = 0.0;`. Moments later Guest 1's first ping arrives -> `Tick()` (`RaceNet.cpp:485`) jumps `Ahead` to `Host1Clock - Guest2Clock` (hundreds/thousands of seconds) **without updating `GoAt`**. `Shared() - GoAt` explodes -> `Before()` (`RaceNet.cpp:742`) jumps `Race.Clock` by thousands of seconds, ending Guest 2's race immediately or rejecting all car packets.
  2. **`GoAt <= 0.` sentinel collision:** If the new host's local clock (`Link->Now()`) is smaller than the time elapsed since GO (possible on a freshly started process with process-relative clock, or `IRaceLink::Clock`), `GoAt -= Ahead` (`RaceNet.cpp:442`) produces **`GoAt <= 0.`**. Because `GoAt <= 0.` is used as the "not started yet" flag (`Waits()` at `RaceNet.h:101`, `Speak()` at `302`, `Before()` at `734, 739`, `After()` at `751`, `HearCars()` at `814`), `Before()` line 734 fires mid-race, overwrites `GoAt = Link->Now() + Count + 0.3`, and broadcasts a brand new `ENews::Go`, rewinding clocks and freezing car updates.
  3. **Host drops right after sending `ENews::Go` to Slot 1 but before Slot 2 received it:** Slot 1 already has `GoAt > 0.` so `Before()` (`734`) never sends `ENews::Go` again; Slot 2 stays stuck on `Waits() == true` (`GoAt == 0.`) forever.
- **How bad:** Critical — race-ending clock jump or permanent start-line freeze on host migration.
- **Suggested fix:** Track `bool bGo = false;` instead of `GoAt > 0.`, guard line 441 on `T->Trip >= 0.`, and have the new host rebroadcast `ENews::Go` upon takeover if `bGo` is already true:
```diff
--- a/Game/Source/WipeoutBuggy/RaceNet.h
+++ b/Game/Source/WipeoutBuggy/RaceNet.h
@@ -98,7 +98,7 @@ public:
 	void FillGrid(ARaceDirector& Race);
 	int32 RivalsNow() const { return RivalCount; }
 	/** True while somebody is still loading. The countdown waits. */
-	bool Waits() const { return GoAt <= 0.; }
+	bool Waits() const { return !bGo; }
@@ -200,7 +200,7 @@ private:
 	double HelloAt = 0., Since = 0.;
 	/** The moment of GO on the host's clock, and how far the host's clock is ahead of ours. */
 	double GoAt = 0., Ahead = 0.;
-	bool bClock = false, bOthersRace = false;
+	bool bGo = false, bClock = false, bOthersRace = false;
--- a/Game/Source/WipeoutBuggy/RaceNet.cpp
+++ b/Game/Source/WipeoutBuggy/RaceNet.cpp
@@ -439,10 +439,15 @@ void FRaceNet::Lost(int32 Slot, bool bSaid)
 		for (const FRacePerson& P : People) HostSlot = FMath::Min(HostSlot, P.Slot);
 		// From here on the clocks follow the new one, and GO moves along so that nothing jumps.
-		if (const FTalk* T = Talks.Find(HostSlot)) { GoAt += GoAt > 0. ? T->Ahead - Ahead : 0.; Ahead = T->Ahead; }
-		else if (IsHost()) { GoAt -= GoAt > 0. ? Ahead : 0.; Ahead = 0.; }
+		if (const FTalk* T = Talks.Find(HostSlot); T && T->Trip >= 0.) { if (bGo) GoAt += T->Ahead - Ahead; Ahead = T->Ahead; bClock = false; }
+		else if (IsHost()) { if (bGo) GoAt -= Ahead; Ahead = 0.; }
+		else { bClock = false; }
 		if (IsHost())
 		{
 			Link->TakeOver(Code);
 			for (FRacePerson& P : People) if (P.Slot == Me) P.bReady = false;
+			if (bGo && State == EState::Racing) { FRaceWriter W = News(ENews::Go); W.U32(Tenths(GoAt)); TellAll(W); }
 		}
 	}
```
*(Also replace all `GoAt > 0.` / `GoAt <= 0.` checks with `bGo` / `!bGo`, and reset `bGo = false` in `Reset()`, `LoadRace()`, and `BackToLobby()`.)*

---

### 4. Unacked `People`/`Setup` messages > 1,100 bytes starve `ENews::Load`, `ENews::Busy`, `ENews::Bye`, and `ENews::Out` right before blocking or disconnecting

- **Where:** `Game/Source/WipeoutBuggy/RaceNet.cpp:138-140, 174-175, 186-188, 206-207, 213-215, 285-291` and `Game/Source/WipeoutBuggy/RaceController.cpp:238-246`
- **How to trigger:**
  - In a 4–8 player lobby, the last guest clicks **I'm ready** (host queues `TellPeople()`, easily 900–1,400 bytes = 3–5 pieces of 300 bytes in `T.Out`) and the host clicks **Start the race** before that `TellPeople()` is ACKed; **or** the host clicks **Race again** (`AgainTogether()` queues `TellPeople()` + `ENews::Setup` + `ENews::Load` + `ENews::Busy` all at once into `T.Out`, then immediately calls `Open(level)`).
  - Same when calling `Leave()` (`ENews::Bye`) or `Remove()` (`ENews::Out`) while `T.Out` already holds > 1,100 bytes of unacked news.
- **Why it breaks:** `Post()` (`RaceNet.cpp:285-291`) stops appending messages as soon as a single packet hits `IRaceLink::MostBytes` (1,100 bytes) and always starts from `T.Out[0]`. So `Busy()`'s 3 calls to `Speak(false)` (`RaceNet.cpp:214`) send the **same** first 3 pieces of `People` three times and **never transmit `ENews::Load` or `ENews::Busy`** before `Open(level)` blocks the host's main thread. Guests stay in `State == Lobby` (6-second timeout), never receive `Busy` or `Load`, and time out the host after 6 seconds while the host is loading the map. In `Leave()` and `Remove()`, `Bye`/`Out` is never put on the wire before `Reset()`/`Lost()` tears down `Talks`.
- **How bad:** Critical — reliably breaks "Start the race" and "Race again" in larger lobbies (4–8 players) or whenever loading takes > 6 s.
- **Suggested fix:** Allow `Post` to send subsequent chunks across multiple packets when flushing (`Flush()`), or send a small window of consecutive packets covering all of `T.Out` (capped, e.g., up to 8 packets) in `Busy()`, `Leave()`, and `Remove()`:
```diff
--- a/Game/Source/WipeoutBuggy/RaceNet.cpp
+++ b/Game/Source/WipeoutBuggy/RaceNet.cpp
@@ -267,1 +267,1 @@
-void FRaceNet::Post(int32 Slot, FTalk& T, const TArray<uint8>& Cars)
+int32 FRaceNet::Post(int32 Slot, FTalk& T, const TArray<uint8>& Cars, int32 FromIndex)
@@ -285,5 +285,5 @@
-	for (const FTalk::FNews& M : T.Out)
+	for (int32 i = FromIndex; i < T.Out.Num(); ++i)
 	{
+		const FTalk::FNews& M = T.Out[i];
 		if (W.B.Num() + M.Bytes.Num() + 4 + Cars.Num() > IRaceLink::MostBytes || N >= 60) break;
 		W.U16(M.Id); W.U16(M.Bytes.Num() | (M.bMore ? 0x8000 : 0)); W.B.Append(M.Bytes);
 		++N;
 	}
...
+// In Flush() (used by Leave, Busy, Remove): loop FromIndex += Sent while FromIndex < T.Out.Num() (cap e.g. 8 packets per peer).
```

---

### 5. Kicked or disconnected during countdown or race leaves `ARaceDirector::Net` non-null — hard softlock on countdown and silent zombie race

- **Where:** `Game/Source/WipeoutBuggy/RaceDirector.cpp:146, 446-451, 631, 857, 877, 890` and `Game/Source/WipeoutBuggy/RaceNet.cpp:101, 434, 562`
- **How to trigger:**
  1. During countdown (`Phase == Count`, waiting for others to load) or mid-race, the host kicks the player (`ENews::Out` -> `Fail("The host has taken you out of the race.")`), or the host/link fails (`Fail(...)`).
  2. `Fail()` calls `Reset()`, which sets `FRaceNet::State = EState::Off`, `Me = -1`, `GoAt = 0.`, `Link.Reset()`, `People.Reset()`.
- **Why it breaks:**
  - `ARaceDirector::Net` still holds the raw pointer to the `FRaceNet` singleton (never cleared until `EndPlay`).
  - **During countdown:** `Net->Waits()` (`GoAt <= 0.`) is now `true` forever, while `Net->Before()` returns early because `State != EState::Racing`. `ARaceDirector::Tick()` (`RaceDirector.cpp:450`) returns early every frame — **permanent freeze on the starting grid** with no error message shown!
  - **During the race:** `FRaceNet::Now()` returns `nullptr` (so pause and result screens flip to single-player UI), while `ARaceDirector::Net` is still non-null -> `Net->IsHost()` is `false` (stopping `Hunt.Step`), all remote racers keep `X.bAway == true` (driving blindly forever), and `Net->GetProblem()` ("The host has taken you out of the race." / "The host is gone.") is never shown anywhere.
- **How bad:** Critical — permanent softlock on countdown or broken ghost race with no explanation when kicked/disconnected.
- **Suggested fix:** When `FRaceNet::Fail()` runs while `Racing.IsValid()`, either return the player to `EMenu::Together` (where `Net.GetProblem()` is already displayed on the red banner at `MenuTogether.cpp:214-219`), or detach `ARaceDirector::Net = nullptr`, hand all `bAway` cars to local AI (`TakeOver`), and display `Problem` as a callout/banner.

---

### 6. `FRaceEpicLink` null-pointer crash on failed `CreateLobby` / `JoinLobby` callbacks, plus self-join infinite loop in `Enter()`

- **Where:** `Game/Source/WipeoutBuggy/RaceEpicLink.cpp:198, 279, 299`
- **How to trigger:**
  1. **Crash (guess / verify against EOS SDK):** `EOS_Lobby_CreateLobby` or `EOS_Lobby_JoinLobby` returns a failure `ResultCode` (e.g. `EOS_NoConnection`, `EOS_Lobby_TooManyPlayers`, `EOS_NotFound`) with `I.LobbyId == nullptr`. Lines `198` and `279` unconditionally run `const FString Id = UTF8_TO_TCHAR(I.LobbyId);` **before** checking `I.ResultCode == EOS_EResult::EOS_Success` -> null pointer dereference in `strlen`.
  2. **Self-target hang (verified):** In `Enter()` (`RaceEpicLink.cpp:299`), `Owner` is added to `Members` **without** checking `Owner != Number(E.Me)` (unlike the member loop on line `304`). If the last remaining member leaves the lobby right as you join (making you the new lobby owner), `Members` contains only your own ProductUserId. Line `307` (`if (Members.IsEmpty())`) does not trigger, `Is` becomes `EState::Open`, and `HostAddress()` returns your own ProductUserId until the 12-second join timeout fails.
- **How bad:** Critical — crash on any failed Epic lobby call (when EOS passes null `LobbyId`) and broken empty-lobby handling.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/RaceEpicLink.cpp
+++ b/Game/Source/WipeoutBuggy/RaceEpicLink.cpp
@@ -195,7 +195,7 @@ void FRaceEpicLink::OpenLobby()
 	EOS_Lobby_CreateLobby(E.Lobbies(), &O, TAnswer<FInfo>::Make([Weak = AsWeak(), Mine = Try](const FInfo& I)
 	{
-		const FString Id = UTF8_TO_TCHAR(I.LobbyId);
+		const FString Id = I.LobbyId ? FString(UTF8_TO_TCHAR(I.LobbyId)) : FString();
 		const TSharedPtr<FRaceEpicLink> Link = Weak.Pin();
 		if (!Link || Link->Try != Mine) { if (I.ResultCode == EOS_EResult::EOS_Success) LeaveLobby(Id); return; }
@@ -276,7 +276,7 @@ void FRaceEpicLink::Search()
 			EOS_Lobby_JoinLobby(E.Lobbies(), &J, TAnswer<FIn>::Make([Weak, Mine](const FIn& In)
 			{
-				const FString Id = UTF8_TO_TCHAR(In.LobbyId);
+				const FString Id = In.LobbyId ? FString(UTF8_TO_TCHAR(In.LobbyId)) : FString();
 				const TSharedPtr<FRaceEpicLink> Link = Weak.Pin();
 				if (!Link || Link->Try != Mine) { if (In.ResultCode == EOS_EResult::EOS_Success) LeaveLobby(Id); return; }
@@ -296,7 +296,8 @@ void FRaceEpicLink::Enter(const FString& Id)
 	if (EOS_Lobby_CopyLobbyDetailsHandle(E.Lobbies(), &O, &Details) != EOS_EResult::EOS_Success) { Fail(TEXT("That race can't be joined right now.")); return; }
 	EOS_LobbyDetails_GetLobbyOwnerOptions Who = { EOS_LOBBYDETAILS_GETLOBBYOWNER_API_LATEST };
-	if (const FString Owner = Number(EOS_LobbyDetails_GetLobbyOwner(Details, &Who)); !Owner.IsEmpty()) Members.Add(Owner);
+	const FString Self = Number(E.Me);
+	if (const FString Owner = Number(EOS_LobbyDetails_GetLobbyOwner(Details, &Who)); !Owner.IsEmpty() && Owner != Self) Members.Add(Owner);
 	EOS_LobbyDetails_GetMemberCountOptions Many = { EOS_LOBBYDETAILS_GETMEMBERCOUNT_API_LATEST };
 	for (uint32 i = 0, N = EOS_LobbyDetails_GetMemberCount(Details, &Many); i < N; ++i)
 	{
 		EOS_LobbyDetails_GetMemberByIndexOptions At = { EOS_LOBBYDETAILS_GETMEMBERBYINDEX_API_LATEST, i };
-		if (const FString M = Number(EOS_LobbyDetails_GetMemberByIndex(Details, &At)); !M.IsEmpty() && M != Number(E.Me)) Members.AddUnique(M);
+		if (const FString M = Number(EOS_LobbyDetails_GetMemberByIndex(Details, &At)); !M.IsEmpty() && M != Self) Members.AddUnique(M);
 	}
```

---

### 7. Host (or early-finishing guest) clicking "To the lobby" while others are still racing breaks the ongoing race

- **Where:** `Game/Source/WipeoutBuggy/RaceTogether.cpp:81`, `Game/Source/WipeoutBuggy/RaceScreens.cpp:896`, `Game/Source/WipeoutBuggy/RaceController.cpp:228-236`, `Game/Source/WipeoutBuggy/RaceNet.cpp:218-224, 548`
- **How to trigger:** The host finishes 1st (or is eliminated in Last One Swims) while other players are still driving, and clicks **"To the lobby"** (or presses Escape / Gamepad B, which calls `LeaveTogether(true)`).
- **Why it breaks:**
  - `LeaveTogether(true)` calls `Net.BackToLobby()` and loads the menu level. The host sets `State = Lobby`, `Racing.Reset()`, `GoAt = 0.`, and calls `TellPeople()` (`bRace = false`) — **without giving up `HostSlot` or leaving the session**.
  - Because the host is still connected and sending 10 Hz `Speak(false)` heartbeats, **host migration never runs**.
  - Nobody simulates or broadcasts Tank Chasers or abandoned player cars anymore (they freeze / drive blindly on all remaining players' screens), `Last One Swims` stops eliminating, and the host can immediately change `Setup` mid-race (`RaceNet.cpp:548` accepts `ENews::Setup` even in `State == Racing`) or click **Start** to yank everyone out of their unfinished race.
  - Conversely, if a **guest** clicks `"To the lobby"` while others are still racing and the host then drops, that lobby guest can be elected host while `Racing == nullptr` (same failure as #2).
- **How bad:** Critical — very easy for a normal player (finishing first and hitting Escape or "To the lobby") to break the race for all friends still driving.
- **Suggested fix:** Disable `"To the lobby"` (and the Escape/B shortcut at `RaceScreens.cpp:896`) for the host while `!bOver` (just like `"Race again"` on line 80), OR transfer host / treat leaving to lobby early as dropping from the current race's `Roster` (and guard `ENews::Setup` at `RaceNet.cpp:548` with `State == EState::Lobby`).

---

### 8. In "Last One Swims", an eliminated player stays solid, drivable, and able to hit/finish while watching the result screen

- **Where:** `Game/Source/WipeoutBuggy/RaceClubDirector.cpp:59-77`, `Game/Source/WipeoutBuggy/RaceDirector.cpp:644, 738, 996, 1386, 1436, 1598`, `Game/Source/WipeoutBuggy/RaceNet.cpp:641`
- **How to trigger:** Play an online race with the **Last One Swims** rule. Be the first player eliminated (`ENews::Swim` -> `TakeOut(X)` where `X.bPlayer == true`) while at least one other human is still driving.
- **Why it breaks:**
  - `TakeOut()` (`RaceClubDirector.cpp:65-70`) sets `X.bGone = true`, calls `EndRace()`, and **`return`s early** without setting `X.bFinished = true`, `X.Car->bHold = true`, or `Net->Ghost(X, true)`. (On every other player's machine, `X` is a rival, so lines `72-75` set `bFinished = true`, ghost, hold, and hide it.)
  - Offline, `Phase == ERacePhase::Done` stops the world (`Live()` is false). **Online, `Live()` stays `true` while any human is driving (`RaceDirector.cpp:1660`).**
  - In `ARaceDirector::Drive` (`644`), `X.bFinished` is false -> the eliminated player keeps driving their solid car, picks up item boxes (`1386` checks `!X.bFinished`, not `!X.bGone`), triggers bridges (`1598`), slips on bananas (`1436`), rams other players (`996`), and if they reach the line (`738`), calls `Finish(X)` and broadcasts `ENews::Finish`!
  - And in `RaceNet.cpp:641`, `ENews::Finish` does not check `!X->bGone`, so receiving it sets `X->bFinished = true` and overwrites `X->Time` on an already-eliminated racer.
- **How bad:** Critical — eliminated players can keep interfering with the live race and corrupt results in Last One Swims.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/RaceClubDirector.cpp
+++ b/Game/Source/WipeoutBuggy/RaceClubDirector.cpp
@@ -64,6 +64,7 @@ void ARaceDirector::TakeOut(FRacer& X)
 	Noise("race_wave_hit", X.Pos);
 	if (X.bPlayer)
 	{
+		if (Net) { X.bFinished = true; Net->Ghost(X, true); if (X.Car) { X.Car->bHold = true; X.Car->ForgetKeys(); } }
 		Call = TEXT("SPLASH!"); CallSub = TEXT("You were last"); CallAge = 0.f;
 		EndRace();
 		return;
--- a/Game/Source/WipeoutBuggy/RaceNet.cpp
+++ b/Game/Source/WipeoutBuggy/RaceNet.cpp
@@ -638,7 +638,7 @@ void FRaceNet::HearNews(int32 From, FRaceReader& In)
 	case ENews::Finish:
 	{
 		FRacer* X = Racer(In.U8()); const float Time = In.F32();
-		if (In.bBad || !X || OwnerOf(*X) != From || X->bFinished) { ++Counts.Refused; return; }
+		if (In.bBad || !X || OwnerOf(*X) != From || X->bFinished || X->bGone) { ++Counts.Refused; return; }
```
*(Also verify `ResultTogether` at `RaceTogether.cpp:56`: it checks `Me->bGone` before `!Me->bFinished`, so setting `X.bFinished = true` when `X.bGone` keeps the `"SPLASH!"` banner intact, and check `EndRace()` line 880: `if (!Me.bFinished && !bMissed)` would otherwise pay finish points to a `bGone` player unless line 880 also checks `|| Me.bGone`!)*
```diff
--- a/Game/Source/WipeoutBuggy/RaceDirector.cpp
+++ b/Game/Source/WipeoutBuggy/RaceDirector.cpp
@@ -877,7 +877,7 @@ void ARaceDirector::EndRace()
 	if (bSetup && !Net) { EndSetup(); return; }
 	if (bFoundCart) ResultLines.Add({ TEXT("Shopping cart, beside your buggy"), 0, TEXT("Unlocked!") });
 	if (bTried) { ResultLines.Add({ TEXT("Started midway, so it doesn't count"), 0, TEXT("-") }); return; }
-	if (!Me.bFinished && !bMissed) return;
+	if ((!Me.bFinished || Me.bGone) && !bMissed) return;
```

---

### 9. Guest transitioning back to the lobby silently drops `ENews::Load` and stalls the next race for 90 seconds

- **Where:** `Game/Source/WipeoutBuggy/MenuTogether.cpp:47-55, 134`, `Game/Source/WipeoutBuggy/RaceController.cpp:228-236`, `Game/Source/WipeoutBuggy/RaceNet.cpp:192-208`
- **How to trigger:** After a race finishes, Guest clicks **"To the lobby"** (`OpenLevel("/Game/Maps/Coast")`) right before the Host clicks **"Race again"** (or starts from the lobby before the guest's `SMenuScreens::Together` paints its first frame).
- **Why it breaks:** `FTogether::OpensFor(Who)` binds `FRaceNet::Open` to a `TWeakObjectPtr<APlayerController>` of the outgoing `ARaceController`. Once that controller is torn down during travel to the menu (and before `SMenuScreens::Together` runs line 134), `Weak.IsValid()` is `false`. When `ENews::Load` arrives via the core ticker, `LoadRace()` sets `State = EState::Loading` and invokes `Open(level)`, which hits `if (!Weak.IsValid()) return;` and does nothing. The guest opens the menu lobby showing `"Here we go!"` (`State == EState::Loading`), never loads the race, never sends `ENews::Loaded`, and stalls all other players for 90 seconds.
- **How bad:** Critical — easy race condition between "To the lobby" and "Race again".
- **Suggested fix:** Store `PendingLevel` on `FRaceNet` when `Open` cannot fire yet (or make `FTogether::OpensFor` check `PendingLevel` and open immediately when a new `APlayerController` registers itself; clear `PendingLevel` once `OpenLevel` actually runs or in `Enter()`/`Reset()`).

---

## High

### 10. Untrusted `ENews::Item` injects `NaN`/`-Inf` transforms (`T.Life == 0`, unclamped `T.U`) and untrusted `ENews::Load` can open a nonexistent `Long` map

- **Where:** `Game/Source/WipeoutBuggy/RaceNet.cpp:207, 601-609`, `Game/Source/WipeoutBuggy/RaceDirector.cpp:1417, 1538`, `Game/Source/WipeoutBuggy/RaceTrack.cpp:54`, `Game/Source/WipeoutBuggy/RaceData.cpp:151-157`
- **How to trigger:**
  1. A peer sends `ENews::Item` with `Kind = Balloon` and `Life = 0.0f` (`RaceNet.cpp:601` clamps to `[0.f, 200.f]`). `MoveItems` (`1417`) and `DrawItems` (`1538`) divide `Age / T.Life` -> `0.f / 0.f = NaN` (when `Age == 0`) or `+Inf`, passing `NaN` to `T.Look->SetWorldLocationAndRotation` (triggers UE `ensure(!Transform.ContainsNaN())`).
  2. A peer sends `ENews::Item` with `Kind = Wave` and `T.U = 1e25f` (`RaceNet.cpp:601` does not clamp `T.S` or `T.U`). `ARaceTrack::At` (`RaceTrack.cpp:54`) computes `FMath::Square(U / W)` -> `+Inf`, setting `Out.Z = -Inf` on the wave actor transform.
  3. A host sends `ENews::Load` with `bLong = L` on a course where `!FRaceFeel::HasLong(Setup.Course)`. `LoadRace()` (`RaceNet.cpp:207`) calls `Track(Setup.Course).LevelOf(Setup.bLong)` instead of gating on `HasLong`, and `LevelOf(true)` (`RaceData.cpp:156`) returns `/Game/Maps/<Course>Long` unconditionally even if that map does not exist.
- **How bad:** High — crash/assert on Development builds, corrupted transforms/rendering, or failed level load from a single crafted packet.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/RaceNet.cpp
+++ b/Game/Source/WipeoutBuggy/RaceNet.cpp
@@ -204,7 +204,7 @@ void FRaceNet::LoadRace(FRaceReader& In)
 	State = EState::Loading;
 	Since = Link->Now();
 	Busy();
-	if (Open) Open(FRaceData::Get().Track(Setup.Course).LevelOf(Setup.bLong));
+	if (Open) Open(FRaceData::Get().Track(Setup.Course).LevelOf(Setup.bLong && FRaceFeel::HasLong(Setup.Course)));
 }
@@ -598,11 +598,14 @@ void FRaceNet::HearNews(int32 From, FRaceReader& In)
 		FRaceThing T;
 		T.Id = int32(In.U32()); T.Kind = ERaceItem(In.U8()); T.Owner = In.U8(); T.Target = In.I8(); T.Cut = In.I8();
-		T.From = In.Place(); T.To = In.Place(); T.Pos = In.Place(); T.S = In.F32(); T.U = In.F32(); T.Life = FMath::Clamp(In.F32(), 0.f, 200.f);
+		T.From = In.Place(); T.To = In.Place(); T.Pos = In.Place();
+		T.S = FMath::Clamp(In.F32(), -1000.f, 100000.f);
+		T.U = FMath::Clamp(In.F32(), -200.f, 200.f);
+		T.Life = FMath::Clamp(In.F32(), 0.05f, 200.f);
 		const float When = In.F32();
 		FRacer* By = Racer(T.Owner);
-		if (In.bBad || !By || OwnerOf(*By) != From || T.Kind <= ERaceItem::None || T.Kind > ERaceItem::Gull || (T.Target >= 0 && !Racer(T.Target)) || Race->Things.Num() > 200) { ++Counts.Refused; return; }
+		if (T.Target < 0) T.Target = -1;
+		if (T.Cut < 0 || !Race->Track->Cuts.IsValidIndex(T.Cut)) T.Cut = -1;
+		if (In.bBad || !By || OwnerOf(*By) != From || T.Kind <= ERaceItem::None || T.Kind > ERaceItem::Gull || (T.Target >= 0 && !Racer(T.Target)) || Race->Things.Num() > 200) { ++Counts.Refused; return; }
 		if (T.Kind == ERaceItem::Gull && T.Target < 0) return;
-		if (T.Cut >= 0 && !Race->Track->Cuts.IsValidIndex(T.Cut)) T.Cut = -1;
```

---

### 11. Untrusted `ENews::Ram`, `Stomp`, `Finish`, `Hurt`, `Loot`, and `Gone` allow remote wipeouts from anywhere, negative finish times, and duplicate score/boost awards

- **Where:** `Game/Source/WipeoutBuggy/RaceNet.cpp:573-596, 626-647`, `Game/Source/WipeoutBuggy/RaceDirector.cpp:1678-1687`
- **How to trigger & why it breaks:**
  1. **`ENews::Ram` / `ENews::Stomp` (`573-587`):** Neither checks the distance between `By->Pos` and `To->Pos` nor checks `Race->Bumped` cooldown before calling `Race->Hit(...)` (line 584 writes `Bumped` without checking it). Any peer can wipe out any player or host-owned Tank Chaser from across the map every time `Mercy` expires by sending `Damage = 200`, `Push = 2000`, `Spin = 2.0`.
  2. **`ENews::Finish` (`638-647`):** Line 643 does `FMath::Clamp(Time, 1.f, Race->Clock + 1.f)`. If sent during countdown (`Race->Clock < 0.f`, e.g., `-3.f`), `Min (1.f) > Max (-2.f)`: UE's `FMath::Clamp` returns **`-2.f`** (negative finish time!) for any `Time >= 1.f`, and sets `Race->FirstFinish = -3.f`, triggering the `GiveUpSeconds` race timeout prematurely! Also lacks `!X->bGone` (see #8).
  3. **`ENews::Loot` (`632-637`) & `ARaceDirector::Looted` (`RaceDirector.cpp:1678-1687`):** Missing `if (In.bBad) return;`, and `Looted()` does not guard against being called repeatedly on the same gull (`T.Stage != 0`), so replaying `ENews::Loot` spams `++Me.Hits` and `Award("Gull", ...)` (StyleHits, garage score, and HUD feed).
  4. **`ENews::Hurt` (`588-596`):** `By` (`In.I8()`) is not validated (`By == -1 || Racer(By)`), and `Points` is not allow-listed (unlike `Ram` at line 582), letting a peer spam fake `Hurt` packets to feed arbitrary `StyleHits` and `HitBoost`/`RamBoost` to a target racer.
  5. **`ENews::Gone` (`626-631`):** Missing `if (In.bBad) return;` — a truncated packet decodes `Id = 0`.
- **How bad:** High — a single hostile peer can remotely wipe out other players, end the race early during countdown, or farm unlimited points/boost.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/RaceNet.cpp
+++ b/Game/Source/WipeoutBuggy/RaceNet.cpp
@@ -575,7 +575,10 @@ void FRaceNet::HearNews(int32 From, FRaceReader& In)
 		FRacer* By = Racer(In.U8()); FRacer* To = Racer(In.U8());
 		float Damage = 20.f, Spin = 1.1f; FVector Push(0, 0, 50), Point; FName Points = "Stomp";
 		if (What == ENews::Ram) { Damage = FMath::Clamp(In.F32(), 0.f, 200.f); Spin = FMath::Clamp(In.F32(), 0.f, 2.f); Push = In.Vector(10.).GetClampedToMaxSize(2000.); Points = In.Name(); Point = In.Place(); }
-		if (In.bBad || !By || !To || OwnerOf(*By) != From || OwnerOf(*To) != Me) { ++Counts.Refused; return; }
+		const uint32 Pair = By && To ? FMath::Min(By->Id, To->Id) * 16 + FMath::Max(By->Id, To->Id) : 0;
+		const float* Last = By && To ? Race->Bumped.Find(Pair) : nullptr;
+		if (In.bBad || !By || !To || OwnerOf(*By) != From || OwnerOf(*To) != Me || FVector::DistSquared(By->Pos, To->Pos) > FMath::Square(1500.) || (Last && Race->Clock - *Last < 0.35f)) { ++Counts.Refused; return; }
@@ -590,7 +593,8 @@ void FRaceNet::HearNews(int32 From, FRaceReader& In)
 		FRacer* V = Racer(In.U8()); const int32 By = In.I8(); const FName Points = In.Name(); const bool bOut = In.U8() != 0; const float When = In.F32();
-		if (In.bBad || !V || OwnerOf(*V) != From) { ++Counts.Refused; return; }
+		const bool bKnownPoints = Points.IsNone() || Points == "Ram" || Points == "Stomp" || Points == "Balloon" || Points == "Banana" || Points == "Wave" || Points == "Bridge";
+		if (In.bBad || !V || OwnerOf(*V) != From || (By != -1 && !Racer(By)) || !bKnownPoints) { ++Counts.Refused; return; }
@@ -627,13 +631,15 @@ void FRaceNet::HearNews(int32 From, FRaceReader& In)
 	case ENews::Gone:
 	{
 		const int32 Id = int32(In.U32());
+		if (In.bBad || Id == 0) return;
 		if (FRaceThing* T = Race->Things.FindByPredicate([Id](const FRaceThing& X) { return X.Id == Id; }); T && T->Kind == ERaceItem::Banana) Race->Slipped(*T);
 		return;
 	}
 	case ENews::Loot:
 	{
 		const int32 Id = int32(In.U32()); const int32 Loot = FMath::Clamp(int32(In.U8()), 0, 4);
-		if (FRaceThing* T = Race->Things.FindByPredicate([Id](const FRaceThing& X) { return X.Id == Id; }); T && T->Kind == ERaceItem::Gull && Racer(T->Target) && OwnerOf(*Racer(T->Target)) == From) Race->Looted(*T, Loot);
+		if (In.bBad || Id == 0) return;
+		if (FRaceThing* T = Race->Things.FindByPredicate([Id](const FRaceThing& X) { return X.Id == Id; }); T && T->Kind == ERaceItem::Gull && T->Stage == 0 && Racer(T->Target) && OwnerOf(*Racer(T->Target)) == From) Race->Looted(*T, Loot);
 		return;
 	}
 	case ENews::Finish:
 	{
 		FRacer* X = Racer(In.U8()); const float Time = In.F32();
-		if (In.bBad || !X || OwnerOf(*X) != From || X->bFinished) { ++Counts.Refused; return; }
+		if (In.bBad || !X || OwnerOf(*X) != From || X->bFinished || X->bGone || Race->Clock < 1.f) { ++Counts.Refused; return; }
 		X->bFinished = true;
-		X->Time = FMath::Clamp(Time, 1.f, Race->Clock + 1.f);
+		X->Time = FMath::Clamp(Time, 1.f, FMath::Max(Race->Clock + 1.f, 1.f));
```

---

### 12. Shared plaintext `P.Key` + unconditional `Who->Address = From` lets any participant impersonate the host or any other player

- **Where:** `Game/Source/WipeoutBuggy/RaceNet.cpp:35, 346-348`
- **How to trigger:** Join a race (receiving every participant's `Slot`, `Key`, and `Session` in `ENews::Welcome`/`People`), then send a `KData` packet with `Slot = HostSlot` and `Key = Host.Key`.
- **Why it breaks:**
  - `RaceNet.h:22` describes `Key` as *"A number only the people in this race know, so nobody else can speak for them."* It stops outsiders who never joined, **but because every participant receives everyone else's `Key`**, any joined player can spoof `HostSlot` (or any other slot).
  - Worse, line `348` (`Who->Address = From;`) immediately overwrites the real host's (or victim's) address with the attacker's address, hijacking return traffic and allowing the attacker to send `ENews::Out` (kick everyone), `ENews::Swim` (eliminate everyone), `ENews::Load` (force a map change), or `ENews::Bye` (fake-disconnect any player).
- **How bad:** High — any single malicious player in a lobby has full host powers and can impersonate/hijack any other slot. (Even for honest friend games, preventing `From` from hijacking another slot's address is cheap.)
- **Suggested fix (minimal hardening without a server):** Never overwrite `Who->Address = From` if `From` already belongs to a different active `FRacePerson` in `People` (and reject the packet when `From` matches a different slot's confirmed address):
```diff
--- a/Game/Source/WipeoutBuggy/RaceNet.cpp
+++ b/Game/Source/WipeoutBuggy/RaceNet.cpp
@@ -345,7 +345,8 @@ void FRaceNet::Hear(const FString& From, const TArray<uint8>& Bytes)
 	FTalk* T = Talks.Find(Slot);
 	if (Which != Session || !Who || !T || Who->Key != Key) { ++Counts.Refused; return; }
+	if (People.ContainsByPredicate([&](const FRacePerson& O) { return O.Slot != Slot && O.Address == From; })) { ++Counts.Refused; return; }
 	// People's addresses can look different from here than from the host.
 	Who->Address = From;
```
*(Full cryptographic prevention of insider spoofing would require asymmetric signing or per-pair keys; the check above at least prevents trivial address-hijacking/spoofing from another member's address.)*

---

### 13. Unauthenticated UDP flood permanently breaks `FRaceHomeLink::Send`, fills all lobby slots from one IP, and leaks global `FName` entries

- **Where:** `Game/Source/WipeoutBuggy/RaceHomeLink.cpp:201-206` and `Game/Source/WipeoutBuggy/RaceNet.cpp:45-52, 402-426, 503`
- **How to trigger:**
  1. **`Known` cache permanent lockup (`RaceHomeLink.cpp:203-204`):** A stranger sends 64 `KHello` packets (from 64 source ports, or with wrong versions) to the host. Each triggers `Link->Send(From, ...)` (`RaceNet.cpp:328` or `409`), which calls `Known.Add(To, Address(To, FirstPort))` up to 64 entries and **never evicts** (and even caches `nullptr` for invalid `To`). Entry 65 onward is **silently dropped forever** until `Close()` — locking out any real player whose address isn't already in `Known`.
  2. **Single-IP lobby fill (`RaceNet.cpp:408-416`):** `HearHello` deduplicates only by `O.Key == Which`, not by `From` address (and accepts `Which == 0`). One sender sending 7 `KHello` packets with distinct `Which` fills all 8 slots immediately.
  3. **Unauthenticated `FName` table exhaustion (`RaceNet.cpp:406, 47, 503`):** `HearHello` calls `Read(In, P)` — which loops up to 255 times calling `In.Name()` -> `FName(*S)` — **before** checking `IsHost() && Session != 0`! In Unreal, `FName` entries live permanently for the lifetime of the process. Similarly, `TakePeople()` (`503`) does not cap `N = In.U8()` at `FRaceNet::Most` (8), allowing 255 × 255 `FName` allocations per 16 KB message.
- **How bad:** High — trivial single-host DoS on LAN or exposed port, and permanent memory leak in Unreal's global `FName` table.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/RaceHomeLink.cpp
+++ b/Game/Source/WipeoutBuggy/RaceHomeLink.cpp
@@ -201,8 +201,10 @@ void FRaceHomeLink::SendTo(const FInternetAddr& To, const TArray<uint8>& Bytes)
 void FRaceHomeLink::Send(const FString& To, const TArray<uint8>& Bytes)
 {
-	const TSharedPtr<FInternetAddr>* A = Known.Find(To);
-	if (!A && Known.Num() < 64) A = &Known.Add(To, Address(To, FirstPort));
-	if (A && A->IsValid()) SendTo(**A, Bytes);
+	if (const TSharedPtr<FInternetAddr>* A = Known.Find(To)) { if (A->IsValid()) SendTo(**A, Bytes); return; }
+	const TSharedPtr<FInternetAddr> Fresh = Address(To, FirstPort);
+	if (!Fresh.IsValid()) return;
+	if (Known.Num() >= 64) Known.Reset();
+	Known.Add(To, Fresh);
+	SendTo(*Fresh, Bytes);
 }
--- a/Game/Source/WipeoutBuggy/RaceNet.cpp
+++ b/Game/Source/WipeoutBuggy/RaceNet.cpp
@@ -404,10 +404,12 @@ void FRaceNet::HearHello(const FString& From, FRaceReader& In)
+	if (!IsHost() || Session == 0) return;
 	const uint32 Which = In.U32();
 	FRacePerson P;
 	Read(In, P);
-	if (In.bBad || !IsHost() || Session == 0) return;
-	if (People.ContainsByPredicate([&](const FRacePerson& O) { return O.Key == Which; })) return; // knows already, the answer is on its way
+	if (In.bBad || Which == 0) return;
+	if (People.ContainsByPredicate([&](const FRacePerson& O) { return O.Key == Which || O.Address == From; })) return;
@@ -45,7 +45,8 @@
-		for (int32 i = int32(In.U8()); i > 0 && !In.bBad; --i)
+		const int32 Count = int32(In.U8());
+		if (Count > 24) { In.bBad = true; return; }
+		for (int32 i = Count; i > 0 && !In.bBad; --i)
@@ -503,1 +504,2 @@
-		for (int32 N = In.U8(); N > 0 && !In.bBad; --N) { FRacePerson P; Read(In, P); Now.Add(P); }
+		const int32 Count = In.U8();
+		if (Count > FRaceNet::Most) { In.bBad = true; return; }
+		for (int32 N = Count; N > 0 && !In.bBad; --N) { FRacePerson P; Read(In, P); Now.Add(P); }
```
*(Note: for two games on the same PC, `From` includes the unique source port `IP:Port`, so deduplicating by `O.Address == From` still allows multiple processes on localhost while stopping a single socket from claiming multiple slots. In `Read()`, also consider `FName(*S, FNAME_Find)` when checking known cars/drivers/parts so unknown strings never allocate `FName` entries.)*

---

### 14. On phone (`Fingers::Used()`), online finish renders both `ResultTogether` and the single-player `Result` sheet on top of each other

- **Where:** `Game/Source/WipeoutBuggy/RaceScreens.cpp:128, 139-154`
- **How to trigger:** Finish an online race on touch / phone (`Fingers::Used() == true`).
- **Why it breaks:** Line `128` calls `ResultTogether(P)` with no `!Fingers::Used()` check. Then line `141` (`if (Fingers::Used() && (Settings.IsOpen() || bStopped || bResult))`) opens the phone sheet and line `149` calls `Result(Q)` (the single-player result screen) right on top of `ResultTogether(P)`. The single-player `"Race again"` button calls `C->Again()`, which is a no-op online (`RaceController.cpp:207`).
- **How bad:** High — broken end-of-race UI on iPhone/touch.
- **Suggested fix:** Gate line `128` with `!Fingers::Used()`, and inside the phone sheet at line `149` dispatch to `FRaceNet::Now() ? ResultTogether(Q) : Result(Q)` (checking that `ResultTogether` fits the phone sheet's `W`/`H`).

---

### 15. LAN host migration breaks joining by IP address (`Door` drops `RaceNet` packets), and `Receive` breaks early on `Got == 0` / ICMP errors

- **Where:** `Game/Source/WipeoutBuggy/RaceHomeLink.cpp:98-105, 216-240`
- **How to trigger:**
  1. **Join-by-IP after host migration:** Host leaves a LAN race; a guest calls `TakeOver(Code)`, which keeps `Socket` on an ephemeral port and binds `Door` to `FirstPort` (`47870`). A new player now joins by typing the new host's IP address (`192.168.1.20`, defaulting to `FirstPort`). `Receive()` (`216-224`) reads `Door` **only** into `HearAsking()` and throws away every `RaceNet` (`0xB6`) packet — so every `KHello` sent to `FirstPort` is silently dropped.
  2. **Early exit in `Receive()` (`229-235`):** `Got` is initialized to `0`. When a stranger sends a 0-byte UDP datagram (`RecvFrom` returns `true`, `Got == 0`), `|| Got == 0` breaks out of the loop and delays all queued player packets behind it until the next tick. **Guess / verify on Windows:** When `FSocketBSD::RecvFrom` fails with `WSAECONNRESET` (peer closed its port — the exact case the comment on line 225 aims to ignore), if `FSocketBSD::RecvFrom` leaves `BytesRead == 0` (note `harness/engine/Network.h:41` also sets `Got = 0` on error!), `|| Got == 0` breaks out of the loop instead of `continue`ing.
- **How bad:** High — joining a migrated LAN host by IP fails completely; 0-byte datagrams or closed-peer ICMP errors can stall socket draining.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/RaceHomeLink.cpp
+++ b/Game/Source/WipeoutBuggy/RaceHomeLink.cpp
@@ -220,7 +220,8 @@ bool FRaceHomeLink::Receive(FString& From, TArray<uint8>& Bytes)
 		Bytes.SetNumUninitialized(2048);
 		if (!Door->RecvFrom(Bytes.GetData(), Bytes.Num(), Got, *Who) || Got <= 0) break;
 		Bytes.SetNum(Got);
-		HearAsking(Who, Bytes);
+		if (HearAsking(Who, Bytes)) continue;
+		From = Text(*Who); return true;
 	}
 	// A socket that gives an error once goes on afterwards: Windows reports that somebody's port has closed this way.
 	for (int32 Tries = 0; Socket && Tries < 200; ++Tries)
 	{
 		const TSharedRef<FInternetAddr> Who = Sockets()->CreateInternetAddr();
 		int32 Got = 0;
 		Bytes.SetNumUninitialized(2048);
-		if (!Socket->RecvFrom(Bytes.GetData(), Bytes.Num(), Got, *Who) || Got <= 0)
+		const bool bOk = Socket->RecvFrom(Bytes.GetData(), Bytes.Num(), Got, *Who);
+		if (!bOk)
 		{
-			if (Sockets()->GetLastErrorCode() == SE_EWOULDBLOCK || Got == 0) break;
+			if (Sockets()->GetLastErrorCode() == SE_EWOULDBLOCK) break;
 			continue;
 		}
+		if (Got <= 0) continue;
```
*(Note: if `Door` returns a `KHello` packet, the host's `Welcome` reply still goes out from `Socket` — the joiner's `From != Link->HostAddress()` check at `RaceNet.cpp:341` would reject a reply from a different port unless `HearAsking` redirects or `Door` sends the reply on `Door`, so check whether `SendTo` should use `Door` or whether joiners should discover via `KAsk` sent unicast to the typed IP! Sending a unicast `KAsk` to the typed IP when joining by IP cleanly solves port discovery after migration.)*

---

## Medium

### 16. `FRaceEpicLink` lifecycle and migration gaps (auth-refresh drop, leaked lobbies, unclosed P2P connections, `VersionKey` ignored in search, sticky `Found`, offline LAN trap)

- **Where:** `Game/Source/WipeoutBuggy/RaceEpicLink.cpp:112, 139-145, 164-175, 180, 188, 207, 221, 253-256, 297, 307, 348, 380`
- **Issues found (all verified in `RaceEpicLink.cpp`):**
  1. **Auth refresh hiccup kills live race (`112`):** `EOS_Connect_AddNotifyAuthExpiration` (`78`) fires ~10 minutes before token expiry and calls `SignIn()`. If that refresh fails once, line `112` sets **`Me = nullptr`** and waits 20 s — immediately making `E.IsIn()` false, silently dropping all `Send`/`Receive`, and disconnecting the player from a live race 10 minutes before their token actually expired. Fix: don't clear `Me` on a transient refresh failure while the old token is still valid (retry sooner instead).
  2. **Orphaned lobbies & unclosed P2P sessions (`164-175, 207, 221, 297, 307`):** `Fail()` never calls `LeaveLobby(Lobby)`, leaving the player stuck in a broken EOS lobby until `Stop()`. `Stop()` sets `FEpic::bOpen = false` but never calls `EOS_P2P_CloseConnections`, so previously accepted peers can continue queuing P2P packets into the next session. `LeaveLobby()` (`139-145`) also doesn't check `FEpic::Get().IsIn()` before using `FEpic::Get().Me`.
  3. **`Search()` ignores `VersionKey` (`253-256`):** `OpenLobby()` (`209`) tags the lobby with `VersionKey`, but `Search()` never filters on `VersionKey` and requests `MaxResults = 1`, so an older-version lobby sharing a 4-letter code can shadow a same-version lobby.
  4. **Sticky `Found` on `Receive()` (`380`):** `if (Found.IsEmpty() && Members.Contains(From)) Found = From;` locks `HostAddress()` to the first lobby member that sends any packet and never clears it if that peer drops mid-handshake before `Welcome` finishes.
  5. **Offline LAN joiner sees Epic host in Nearby and hangs (`181, 348`):** `Host()` calls `Home.Host()` even when opening on Epic, so offline LAN peers see the race in `"Races at home"` and click it — then `FRaceEpicLink::Tick()` line `348` reads and discards every non-discovery packet on `Home`, leaving the LAN joiner hanging for 12 seconds.
  6. **`State()` returns `EState::Off` while opening (`180, 188`), and `FRaceNet::Opening` has no timeout (`RaceNet.cpp:456-466`):** `Host()` sets `bHome = false` without setting `Is = EState::Looking`. If `CreateLobby`/`UpdateLobby` never fires back, `FRaceNet` stays in `EState::Opening` indefinitely (until the user clicks Back).
- **How bad:** Medium — breaks real-world Epic edge cases (1-hour sessions, lobby collisions, LAN/offline mix).

---

### 17. Data race on `ARaceRival::bMirror` between game thread and Chaos async physics thread

- **Where:** `Game/Source/WipeoutBuggy/RaceRival.h:73`, `Game/Source/WipeoutBuggy/RaceRival.cpp:175`, `Game/Source/WipeoutBuggy/RaceNet.cpp:680, 713, 717, 875`
- **How to trigger:** Any host migration or player dropout during a race (`TakeOver` writes `X.Rival->bMirror = X.bAway;` on the game thread while `AsyncPhysicsTickActor` reads `bMirror` on the Chaos physics thread).
- **Why it breaks:** `bMirror` is a plain `bool` written without holding `Guard` (or atomic synchronization), while `AsyncPhysicsTickActor` reads it on the physics thread -> C++ data race (undefined behaviour).
- **How bad:** Medium — UB / race on host migration and race start.
- **Suggested fix:** Change `bool bMirror = false;` to `std::atomic<bool> bMirror{ false };` (or add a setter `SetMirror(bool)` that acquires `Guard`).

---

### 18. Lobby buttons remain active during `EState::Loading`, and `ENews::Ready` / `ENews::Setup` / `Remove` lack `State == EState::Lobby` guards

- **Where:** `Game/Source/WipeoutBuggy/MenuTogether.cpp:140, 223-336`, `Game/Source/WipeoutBuggy/RaceNet.cpp:173, 540, 548`
- **How to trigger:**
  1. Right after the host clicks **Start the race** (`State == EState::Loading`), any player can still click **"Driver and car"** (switches to `EMenu::Ride` mid-load), and the host can click a player to kick them (`Remove()` has no `State == EState::Lobby` guard) or click **Course / Rules / Start**.
  2. A peer can send `ENews::Ready` during `Racing`/`Loading` (`RaceNet.cpp:540` has no `State == EState::Lobby` check), forcing the host to broadcast `TellPeople()` (~1 KB × 7 peers amplification) on every packet.
  3. `ENews::Setup` (`RaceNet.cpp:548`) mutates `Setup` even during `Loading`/`Racing` (and if invalid, `HearSetup` kicks the player out of the race).
- **How bad:** Medium — UI/state desync during load and easy amplification/mutation mid-race.
- **Suggested fix:** Guard `ENews::Ready` (`540`) and `ENews::Setup` (`548`) with `State == EState::Lobby` (and check `!In.bBad` on `Ready`), and disable interactive lobby buttons in `SMenuScreens::Lobby` when `Net.GetState() == EState::Loading`.

---

### 19. Joining permanently locks onto the first `KData` packet's `Session`/`Key`, breaking quick re-hosting on the same port

- **Where:** `Game/Source/WipeoutBuggy/RaceNet.cpp:338-346`
- **How to trigger:** Host leaves Race 1 and immediately opens Race 2 on the same LAN port (`47870`). A guest joining Race 2 receives a single delayed `KData` packet from Race 1 before Race 2's `Welcome` arrives.
- **Why it breaks:** Line `342` locks `Session`, `HostSlot`, `People`, and `Talks[Slot]` from the first `KData` packet matching `HostAddress()`. When Race 2's real `Welcome` arrives with the new `Session` (same `Slot = 0`), `Talks.Contains(0)` is already true, so line `342` skips updating `Session`/`Key`, and line `346` (`Which != Session`) refuses every packet from Race 2 until the 12-second join timeout fails.
- **How bad:** Medium — annoying 12-second join failure when restarting a LAN lobby quickly, or easy single-packet join disruption by a LAN spoof.
- **Suggested fix:** Include the joiner's `Hello` nonce inside `ENews::Welcome` (or allow updating `Session`/`Key` while `State == EState::Joining` if `NextIn == 1` and the incoming packet actually contains `ENews::Welcome` with matching `Hello`).

---

### 20. Host never sorts `People` by `Slot`, diverging lobby order and `NameApart()` numbering from guests

- **Where:** `Game/Source/WipeoutBuggy/RaceNet.cpp:416, 422, 521`
- **How to trigger:** 3 players with the same driver join (`[0, 1, 2]`), Slot 1 leaves, a new player with the same driver joins and receives Slot 1.
- **Why it breaks:** `TakePeople()` on guests sorts `People` by `Slot` (`521`), while `HearHello()` on the host only appends (`416`) and never sorts `People`. Host displays `[0, 2, 1]` while guests display `[0, 1, 2]`, and `NameApart()` (`422`) runs on the host's unsorted list.
- **How bad:** Medium/Low — confusing lobby UI discrepancy between host and guests.
- **Suggested fix:** Add `People.Sort([](const FRacePerson& A, const FRacePerson& B) { return A.Slot < B.Slot; });` right after `People.Add(P);` at `RaceNet.cpp:416`.

---

## Low / Minor & Harness Notes

### 21. `ARaceRival::BeCar` spawns an `ABuggyPawn` (`CarLook`) that is not destroyed in `ARaceRival::EndPlay`

- **Where:** `Game/Source/WipeoutBuggy/RaceNetCar.cpp:107`, `Game/Source/WipeoutBuggy/RaceRival.cpp:156-166`
- **Detail:** `Look->SetOwner(this)` does not destroy `CarLook` when `ARaceRival` is destroyed. Harmless on full level unload, but leaks an orphan actor if a rival is ever destroyed mid-level. Fix: `if (ABuggyPawn* Look = CarLook.Get()) Look->Destroy();` in `ARaceRival::EndPlay`.

### 22. `FRaceHomeLink::HearAsking` does not clamp `People` and allows LAN `Seen` table poisoning

- **Where:** `Game/Source/WipeoutBuggy/RaceHomeLink.cpp:186-191`
- **Detail:** `S.Race.People = In.U8();` is not clamped to `[1, FRaceNet::Most]`, so a spoofed `KHere` displays e.g. `"255 of 8"` in `MenuTogether.cpp:179`. A single LAN sender can also fill all 20 `Seen` slots or overwrite a real race's `S.At` by forging `KHere` with its code.

### 23. Oversized reliable reassembly (`> 16000` bytes) executes the trailing fragment as a new message

- **Where:** `Game/Source/WipeoutBuggy/RaceNet.cpp:388-393`
- **Detail:** When `T->Part.Num() > 16000`, line `390` clears `T->Part` and `return`s without marking the oversized message as discarded until its final (`!(Packed & 0x8000)`) piece arrives. The next piece (`bMore == 0`) is then parsed as a fresh `ENews` message. Add a `bool bDropPart` flag on `FTalk` cleared on the first piece with `!(Packed & 0x8000)`.

### 24. `TellLoot` ignores its `Owner` parameter and `HearHello` accepts `Key == 0`

- **Where:** `Game/Source/WipeoutBuggy/RaceNet.cpp:404, 414, 930`
- **Detail:** `TellLoot(int32 Thing, int32 Owner, int32 Loot)` takes `Owner` unused (`930`). `HearHello` accepts `Which == 0` (`404, 414`), whereas `Secret()` guarantees non-zero keys.

### 25. Test harness bugs (non-shipping)

- **`harness/RaceNetPlay.cpp:86`:** In `FTestLink::Receive`, when `Garbage > 0. && Roll() < Garbage`, it `return true;` **before** `In.erase(In.begin() + long(Best))` on line `87`. That leaves the packet in `In` so it is re-delivered on every subsequent `Receive()` call (infinite loop if `Garbage == 1.0`, duplicated corrupt packets whenever `Garbage > 0`).
- **`harness/epic/Service.cpp:141, 143`:** `EOS_Lobby_CopyLobbyDetailsHandle` leaks `new FLobby` when `L->Load(O->LobbyId)` returns `false`; `EOS_LobbyDetails_GetLobbyOwner` indexes `L.Members[0]` without checking `L.Members.empty()`.
