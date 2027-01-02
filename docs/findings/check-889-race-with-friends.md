# Verification of Review 889 — Race with Friends

**Checked:** `docs/findings/review-889-race-with-friends.md` (at `origin/vm/review-889-race-with-friends`, commit `5a9b4ef1a`) against `git diff origin/claude/project-thread-r9ai8x...origin/claude/project-thread-a7chn8` (also checked the small delta from `ecb3a2c9d` to `b8c48dce2` on `origin/claude/project-thread-a7chn8`, which adds 1 log line in `RaceNet.cpp:80` and `Barefoot`/`Trophies` lines in `RaceDirector.cpp`; none of the 25 findings were fixed there).
**Summary:** **25 CONFIRMED**, **0 WRONG**, **0 CAN'T TELL BY READING** (one sub-claim in #16.2 is wrong; two OS/SDK-dependent sub-details in #6 and #15.2 cannot be settled purely by reading; **5 suggested fixes contain real bugs or gaps** that would break gameplay or leave the bug unfixed: #1, #2, #3, #11.3, and #15.1, plus #5 option 2). Plus **6 real bugs missed by the review** listed below.

---

## Verdict Table

| # | Find | Verdict | Real Severity | Suggested Fix Check |
|---|---|---|---|---|
| 1 | 32-bit time wrap (> 4.97d uptime) breaks clock sync | **CONFIRMED** | Critical | **Has edge-case flaws** (`Now()` starts at `0.0`; `Tenths()` clamps negatives to `0`) |
| 2 | Mid-race joiner steals Host + slot reuse | **CONFIRMED** | Critical | **Broken without `Roster` sync** (causes split-brain dual-host on late joiner) |
| 3 | Host migration corrupts `GoAt` and race clock | **CONFIRMED** | Critical | **Incomplete / buggy** (`T->Trip < 0` still jumps clock; negative `GoAt` clamped by `Tenths()`) |
| 4 | Unacked `People`/`Setup` > 1,100 B starves `Load`/`Busy`/`Bye`/`Out` | **CONFIRMED** | Critical | Works |
| 5 | Kicked/disconnected leaves `ARaceDirector::Net` non-null | **CONFIRMED** | Critical | Option 1 works; **Option 2 fails** if `TakeOver` runs after `Reset()` (`IsHost() == false`) |
| 6 | `FRaceEpicLink` null `LobbyId` crash + self-join loop | **CONFIRMED** *(Part 1 SDK-dependent; Part 2 confirmed)* | High | Works (also check `!Id.IsEmpty() && FEpic::Get().IsIn()` before `LeaveLobby`) |
| 7 | Host/guest clicking "To the lobby" early breaks ongoing race | **CONFIRMED** | Critical | Works (needs #2 `Roster` fix for early-leaving guests) |
| 8 | "Last One Swims" eliminated player stays solid & drivable | **CONFIRMED** | Critical | Works (minor: guard `Sound->Finish` or set `bFinished` after `EndRace()`) |
| 9 | Guest returning to lobby drops `ENews::Load` -> 90 s stall | **CONFIRMED** | Critical | Works |
| 10 | Untrusted `ENews::Item` NaN/-Inf + nonexistent `Long` map | **CONFIRMED** | High | Works |
| 11 | Untrusted `Ram`/`Stomp`/`Finish`/`Hurt`/`Loot`/`Gone` | **CONFIRMED** | High | **BROKEN for `ENews::Loot`** (`T->Stage == 0` drops legitimate seagull loot!) |
| 12 | Shared plaintext `P.Key` + unconditional `Who->Address = From` | **CONFIRMED** | High | Works for same-socket spoof; separate socket can still spoof with shared key |
| 13 | UDP flood locks `Known`, fills lobby, leaks `FName` | **CONFIRMED** | High | Works |
| 14 | Phone finish renders `ResultTogether` and `Result` together | **CONFIRMED** | High | Fixes overlap, but `ResultTogether` needs phone centering/sizing in 1400×1000 sheet |
| 15 | LAN migration breaks join-by-IP + `Receive` breaks on `Got == 0` | **CONFIRMED** *(Part 2 Winsock detail untested)* | High | **BROKEN for Part 1** (reply comes from ephemeral port -> rejected by `HostAddress()` check) |
| 16 | `FRaceEpicLink` lifecycle & migration gaps (6 items) | **CONFIRMED** *(sub-item 2 partially **WRONG**)* | Medium | Works for the 5 real sub-items + P2P close / `IsIn()` check |
| 17 | Data race on `ARaceRival::bMirror` | **CONFIRMED** | Medium | Works |
| 18 | Lobby buttons active during `Loading`; missing `Lobby` guards | **CONFIRMED** | Medium | Works (`AgainTogether` stays intact because `ENews::Load` carries `Setup`) |
| 19 | Joining locks onto first `KData`'s `Session`/`Key` | **CONFIRMED** | Medium | Works |
| 20 | Host never sorts `People` by `Slot` | **CONFIRMED** | Low | Works |
| 21 | `CarLook` not destroyed in `ARaceRival::EndPlay` | **CONFIRMED** | Low | Works |
| 22 | `HearAsking` unclamped `People` + `Seen` poisoning | **CONFIRMED** | Low | Works |
| 23 | Oversized reliable reassembly (> 16,000 B) executes trailing piece | **CONFIRMED** | Low | Works |
| 24 | `TellLoot` ignores `Owner`; `HearHello` accepts `Key == 0` | **CONFIRMED** | Low | Works |
| 25 | Harness bugs (`RaceNetPlay.cpp:86`, `harness/epic/Service.cpp:141, 143`) | **CONFIRMED** | Low (harness) | Works |

---

## Detailed Verdicts on Every Find

### 1. 32-bit time wrap (> 4.97 days uptime) breaks clock sync — **CONFIRMED (Critical)**
- **Why confirmed:** `RaceNet.cpp:18` wraps `Tenths(Seconds)` modulo `2^32 / 10000 = 429,496.7296 s`. `RaceNet.cpp:366, 369` computes `T->Ahead` from wrapped `Sent * 0.0001 - Tenths(Time) * 0.0001`. `RaceNet.cpp:553, 737` sends wrapped `Tenths(GoAt)` and decodes it raw as `GoAt = In.U32() * 0.0001`. `RaceNet.h:184` adds `Ahead` to **unwrapped** `Link->Now()`.
- **Shortest trigger:** Host `Now() = 3,600 s`, Guest `Now() = 500,000 s` (5.8 days Windows uptime). Guest's `Mine2 = 70,503.27 s`, `Ahead = -66,903.27 s`, `Shared() = 433,096.73 s`, `GoAt = 3,604 s`, so `Shared() - GoAt = +429,492.73 s`. `Before()` (`RaceNet.cpp:741-742`) jumps `Race.Clock` past `MostSeconds` -> instant `"OUT OF TIME"`.
- **Suggested fix check:** Mostly works, **but has two edge-case flaws**:
  1. `static const double Base = FPlatformTime::Seconds();` in `RaceLink.h:33` yields **`0.0` on the first call**. Several sites use `> 0.` / `!= 0` as sentinels (`BusyAt > 0.` at `RaceNet.cpp:355, 480`, `Echo != 0` at `362`, `GoAt > 0.` at `734`). Initialize `Base = FPlatformTime::Seconds() - 10.0;` so `Now()` always starts at `>= 10.0`.
  2. In `RaceNet.cpp:552` (`GoAt = Shared() + Since32(Raw, Tenths(Shared()));`), `Tenths()` (`RaceNet.cpp:18`) does `FMath::Max(Seconds, 0.)`, which **clamps negative `Seconds` to `0`** instead of wrapping cleanly in modular arithmetic (`uint32(int64(FMath::RoundToDouble(Seconds * 10000.)))`). If `Shared()` or `GoAt` (see #3) is ever negative, `Tenths()` breaks. Sending `GoAt` as a signed offset from `Link->Now()` (or 64-bit) avoids wrap altogether.

### 2. Mid-race joiner steals Host + slot reuse collides with left racers — **CONFIRMED (Critical)**
- **Why confirmed:** `RaceNet.cpp:411-412` assigns the lowest slot not in `People` (`while (Person(P.Slot)) ++P.Slot;`) without checking `Roster`. `RaceNet.cpp:438-439` elects `FMath::Min(HostSlot, P.Slot)` across all `People`, including lobby joiners (`Racing == nullptr`). `RaceNet.cpp:250` broadcasts `bRace = false` from a lobby host, and `RaceNet.cpp:888` matches `O.Slot == Slot` against left racers.
- **Shortest trigger:** 3 players start (`Roster = [0, 1, 2]`). Slot 1 leaves. Player C joins mid-race (assigned Slot 1 in `Lobby`). Host (Slot 0) drops -> Slot 1 (Player C in `Lobby`) becomes `HostSlot`.
- **Suggested fix check:** **Broken as written — creates split-brain dual-host!**
  - Preventing `Roster` slot reuse in `HearHello` works, **but** in `Lost()` (`RaceNet.cpp:439`), the review's diff gates `Roster.Contains(P.Slot)` on `const bool bInRace = State == EState::Loading || State == EState::Racing;`.
  - On any player sitting in `State == EState::Lobby` (e.g. a late joiner who got Slot 0 after original Slot 0 left a previous race, while `Roster = [1, 2]`), `bInRace` is `false` and `Roster` is empty. When Slot 1 drops, racing Slot 2 elects **Slot 2** (`Roster.Contains(2)`), while lobby Slot 0 elects **Slot 0 (itself)** -> **split-brain two hosts**.
  - The review's parenthetical footnote (*broadcast `Roster` in `WritePeople` when `bRace` is true*) is **mandatory**, and `Lost()` must check `const bool bInRace = State == EState::Loading || State == EState::Racing || bOthersRace;` using that synced `Roster`.

### 3. Host migration corrupts `GoAt` and the race clock — **CONFIRMED (Critical)**
- **Why confirmed:** All three sub-cases are directly present in code:
  1. `RaceNet.cpp:441` reads `T->Ahead` without checking `T->Trip >= 0.`. If no ping to the new host has completed (`T->Ahead == 0.`), `GoAt` shifts by `-Ahead`, `Ahead` becomes `0.`, and when the first ping arrives, `Tick()` (`485`) overwrites `Ahead = T->Ahead` without shifting `GoAt` -> `Race.Clock` jumps by the clock skew at `741-742`.
  2. `RaceNet.cpp:442` (`GoAt -= Ahead`) can produce `GoAt <= 0.` whenever the new host's `Link->Now() < elapsed`, colliding with the `GoAt <= 0.` sentinel at `RaceNet.h:101` and `RaceNet.cpp:302, 478, 734, 739, 751, 814`.
  3. `RaceNet.cpp:734-737`: if Slot 0 drops after Slot 1 received `ENews::Go` (`GoAt > 0.`) but before Slot 2 received it, Slot 1 never rebroadcasts `ENews::Go`, leaving Slot 2 frozen at `Waits() == true`.
- **Shortest trigger:** 3 players start a race; Host (Slot 0) leaves immediately before Guest 2 receives a ping reply from Guest 1 (or right after sending `ENews::Go` to Slot 1 only).
- **Suggested fix check:** **Has two bugs:**
  1. In `RaceNet.cpp:441` (`else { bClock = false; }`), when `T->Trip < 0.`, `Ahead` and `GoAt` both remain on the **old** host's clock. When the new host's rebroadcast `ENews::Go` (line 140) arrives *before* the first ping completes (very likely, as it is in the first packet from the new host), `GoAt` switches to the new host's clock while `Ahead` is still on the old host's clock -> `Before()` (`741-742`) immediately jumps `Race.Clock` by the clock skew! Fix: track a `bClockReady` / `HostEpoch` flag after migration and skip `Before()`'s clock adjustment until BOTH `T->Trip >= 0.` and the new host's `GoAt` are aligned (or only snap `GoAt` once `T->Trip >= 0.`).
  2. Line 140 (`W.U32(Tenths(GoAt))`) breaks whenever `GoAt < 0.` (sub-case 2) because `Tenths()` (`RaceNet.cpp:18`) clamps negative values to `0`. Fix `Tenths()` to wrap signed offsets or send `GoAt - Link->Now()`.

### 4. Unacked `People`/`Setup` > 1,100 bytes starves `Load`, `Busy`, `Bye`, and `Out` — **CONFIRMED (Critical)**
- **Why confirmed:** `RaceNet.cpp:285-291` (`Post()`) always packs `T.Out` starting from index `0` and breaks at `MostBytes` (1,100). Each `FRacePerson` is ~112–130 bytes (with 32-byte EOS PUIDs, 8 players ≈ 1,040 bytes = 4 pieces of 300 bytes). `AgainTogether()` (`RaceController.cpp:238-246`) queues `TellPeople` + `Setup` + `Load` + `Busy` back-to-back (~1,180+ bytes with 8 Epic players, or >1,800 bytes whenever a prior `TellPeople` is unacked with 4+ players). `Busy()` (`RaceNet.cpp:214`) calls `Speak(false)` 3 times, re-sending the first 3 pieces of `People` 3 times and never transmitting `Load` or `Busy` before `OpenLevel` blocks the host thread. Same in `Leave()` (`139`) and `Remove()` (`175`).
- **Shortest trigger:** 5+ player lobby: last guest clicks Ready (`TellPeople` queued) and host immediately clicks Start (or 8-player Epic race clicks "Race again"); host blocks in `OpenLevel` for >6 s -> guests never get `Load`/`Busy` and time out host.
- **Suggested fix check:** Works cleanly (`Post` increments `SeqOut` per packet, and `Speak(false)` sends no `Cars` so extra packets carry only remaining `T.Out` chunks).

### 5. Kicked or disconnected during countdown/race leaves `ARaceDirector::Net` non-null — **CONFIRMED (Critical)**
- **Why confirmed:** `ARaceDirector::Net` (`RaceDirector.cpp:146`) keeps pointing at the `FRaceNet` singleton after `FRaceNet::Fail()` -> `Reset()` (`RaceNet.cpp:87-101`) sets `State = Off`, `GoAt = 0.`, `Me = -1`. During countdown, `RaceDirector.cpp:447-452` calls `Net->Before` (returns early at `RaceNet.cpp:730` since `State != Racing`) and then returns early forever because `Net->Waits()` (`GoAt <= 0.`) is `true`. Mid-race, `FRaceNet::Now()` is `nullptr` while `ARaceDirector::Net` is non-null: `Net->IsHost()` is `false` (stopping `Hunt.Step` at `631`), remote racers stay `bAway == true`, and `Net->GetProblem()` is never displayed.
- **Shortest trigger:** Host kicks a player during `Loading`/`Count` (possible via #18), or link fails (`ENews::Out` / host drops during `Joining`/countdown).
- **Suggested fix check:** Option 1 (returning to `EMenu::Together` when `Net->GetState() == EState::Off`) works cleanly and displays `Net->GetProblem()` at `MenuTogether.cpp:214-219`. **Option 2 has a pitfall:** calling `TakeOver` after `Reset()` will **not** release `X.bAway` because `Reset()` sets `Me = -1` so `IsHost()` is `false`, and `TakeOver` (`RaceNet.cpp:874`) sets `X.bAway = !IsHost()` = `true`! Detaching to offline AI requires explicitly clearing `X.bAway = X.Rival->bMirror = false` (not calling `TakeOver` after `Reset()`).

### 6. `FRaceEpicLink` null `LobbyId` crash + self-join infinite loop in `Enter()` — **CONFIRMED (High)**
- **Why confirmed:**
  - `RaceEpicLink.cpp:299` (**100% confirmed by reading**): `Enter()` adds `Owner` to `Members` without checking `Owner != Number(E.Me)` (unlike line 304). If everyone else leaves the lobby right as you join (making you owner), `Members` holds only your own PUID, line 307 (`Members.IsEmpty()`) does not fire, and `HostAddress()` returns your own PUID until the 12 s timeout.
  - `RaceEpicLink.cpp:198, 279` (**unguarded null deref confirmed in code; exact EOS null-on-error behavior is SDK-dependent**): `UTF8_TO_TCHAR(I.LobbyId)` runs unconditionally before checking `I.ResultCode == EOS_EResult::EOS_Success`. On failed `CreateLobby` (no lobby exists), EOS passes `LobbyId == nullptr`, crashing in `strlen`.
- **Shortest trigger:** Trigger any `CreateLobby` error (e.g. offline/network drop after login), or join a lobby whose last member leaves simultaneously.
- **Suggested fix check:** Works cleanly. Also guard lines `200` and `281` with `!Id.IsEmpty() && FEpic::Get().IsIn()` before calling `LeaveLobby(Id)` (ties into #16.2).

### 7. Host (or early-finishing guest) clicking "To the lobby" while others race breaks the ongoing race — **CONFIRMED (Critical)**
- **Why confirmed:** `RaceTogether.cpp:81` keeps `"To the lobby"` active even when `bHost && !bOver`, and `RaceScreens.cpp:896` binds Escape / Gamepad B to `Owner->LeaveTogether(true)`. `LeaveTogether(true)` (`RaceController.cpp:228-236`) calls `Net.BackToLobby()` (`RaceNet.cpp:218-224`: sets `State = Lobby`, `GoAt = 0.`, broadcasts `TellPeople()` with `bRace = false`, **keeps `HostSlot`**) and loads `/Game/Maps/Coast` (`Exit()` clears `Racing`). Because the host keeps sending 10 Hz `Speak(false)` heartbeats, host migration never fires: Tank Chasers and abandoned player cars freeze/drive blind for all remaining racers, `Last One Swims` stops eliminating, and the host can start a new race and yank everyone out. An early-leaving guest in `Lobby` can also be elected host if the host later drops (same as #2).
- **Shortest trigger:** 2+ player race: Host finishes 1st while Guest is still driving, and clicks `"To the lobby"` (or presses Escape).
- **Suggested fix check:** Disabling `"To the lobby"` and the Escape/B shortcut (`RaceScreens.cpp:896`) for the host while `!bOver` fixes the host path cleanly. For early-leaving guests, combine with #2's `Roster` fix (or remove them from `Roster` / broadcast their lobby status) so they cannot steal host mid-race.

### 8. In "Last One Swims", an eliminated player stays solid, drivable, and able to hit/finish — **CONFIRMED (Critical)**
- **Why confirmed:** `RaceClubDirector.cpp:65-70`: for `X.bPlayer`, `TakeOut()` sets `X.bGone = true`, calls `EndRace()`, and returns **without** setting `X.bFinished = true`, `Ghost(X, true)`, or `bHold = true`. Online, `ARaceDirector::Live()` (`RaceDirector.cpp:1660`) stays `true` while any other human drives (`AnyoneDriving`), so `Drive` (`644`), `Touch` (`996`), `MoveItems` (`1386, 1436`), `MoveBridges` (`1598`), and finish detection (`738` -> `Finish(X)` -> `TellFinish`) keep running for the eliminated player. `RaceNet.cpp:641` (`ENews::Finish`) also omits `|| X->bGone`.
- **Shortest trigger:** 2+ player online race with `Last One Swims`: be last at `t = 60 s` (`SPLASH!`), then keep steering/throttling while the other player finishes.
- **Suggested fix check:** Works and handles `ResultTogether` (`RaceTogether.cpp:56`) and `EndRace()` payout (`RaceDirector.cpp:880`) properly. Minor improvement: set `X.bFinished = true` right *after* `EndRace()` (or check `!Me.bGone` at `RaceDirector.cpp:873` `Sound->Finish`) so `EndRace()` never sees `Me.bFinished == true` on an eliminated player.

### 9. Guest transitioning back to the lobby silently drops `ENews::Load` -> 90 s stall — **CONFIRMED (Critical)**
- **Why confirmed:** `FTogether::OpensFor(Who)` (`MenuTogether.cpp:47-55`) binds `FRaceNet::Open` to a `TWeakObjectPtr<APlayerController>` of the outgoing `ARaceController`. While traveling from the race level back to `/Game/Maps/Coast` (`RaceController.cpp:235`), `ARaceController` is torn down before `SMenuScreens::Together` paints its first frame (`MenuTogether.cpp:134`). Because `FRaceNet::Ticker` runs on `FTSTicker::GetCoreTicker()`, if `ENews::Load` arrives during that window, `LoadRace()` (`RaceNet.cpp:204-207`) sets `State = EState::Loading` and calls `Open(level)`, which hits `if (!Weak.IsValid()) return;` and does nothing. The guest lands in the lobby showing `"Here we go!"` and stalls the next race for 90 seconds.
- **Shortest trigger:** After a race finishes, Guest clicks `"To the lobby"` right before Host clicks `"Race again"`.
- **Suggested fix check:** Storing `PendingLevel` on `FRaceNet` and opening it immediately inside `FTogether::OpensFor` when `State == EState::Loading` (and clearing it on `Enter`/`Reset`/`BackToLobby`) works cleanly.

### 10. Untrusted `ENews::Item` injects `NaN`/`-Inf` transforms and untrusted `ENews::Load` can open a nonexistent `Long` map — **CONFIRMED (High)**
- **Why confirmed:**
  1. `RaceNet.cpp:601` clamps `T.Life` to `[0.f, 200.f]` allowing `0.f`, and `RaceDirector.cpp:1417` / `1538` divide `Age / T.Life` -> `NaN` / `+Inf`.
  2. `RaceNet.cpp:601` leaves `T.S` and `T.U` unclamped; `RaceTrack.cpp:54` computes `FMath::Square(U / W)` -> `+Inf` -> `Out.Z = -Inf`.
  3. `RaceNet.cpp:207` calls `LevelOf(Setup.bLong)` without gating on `FRaceFeel::HasLong(Setup.Course)`; `FRaceSetup::FromText` (`RaceSetup.cpp:70-79`) does not validate `HasLong`, and `FRaceTrackRow::LevelOf(true)` (`RaceData.cpp:156`) returns `/Game/Maps/<Course>Long` unconditionally.
- **Shortest trigger:** Peer sends `ENews::Item` (`Balloon`, `Life = 0.f` or `Wave`, `U = 1e25f`), or host sends `ENews::Load` with `bLong = L` on a course without a `Long` map.
- **Suggested fix check:** Works cleanly.

### 11. Untrusted `Ram`, `Stomp`, `Finish`, `Hurt`, `Loot`, and `Gone` — **CONFIRMED (High)**
- **Why confirmed:**
  1. `RaceNet.cpp:573-587`: `Ram`/`Stomp` checks neither distance between `By->Pos` and `To->Pos` nor `Race->Bumped` cooldown.
  2. `RaceNet.cpp:643`: `FMath::Clamp(Time, 1.f, Race->Clock + 1.f)` has `Min > Max` during countdown (`Race->Clock < 0`), returning negative `Race->Clock + 1.f` and setting negative `FirstFinish` (triggering `GiveUpSeconds` early).
  3. `RaceNet.cpp:632-637` & `RaceDirector.cpp:1678-1687`: `ENews::Loot` omits `In.bBad`, and `Looted()` has no duplicate guard (`++Me.Hits` and `Award("Gull", ...)` repeat on every replayed packet).
  4. `RaceNet.cpp:588-596`: `ENews::Hurt` omits `By` validation and `Points` allow-list (though `Award()` at `RaceDirector.cpp:1135` ignores unknown keys in `Points` table, any valid `Points` key like `"Ram"` can be spammed to feed boost/StyleHits to any racer).
  5. `RaceNet.cpp:626-631`: `ENews::Gone` omits `if (In.bBad) return;`.
- **Suggested fix check — BREAKS GAMEPLAY ON `ENews::Loot`:**
  - **Bug in fix for #11.3 (`review-889:385`):** Adding `&& T->Stage == 0` to `ENews::Loot` **breaks legitimate seagull looting!** In `RaceDirector.cpp:1477-1484`, on the thrower's machine the local gull ALSO flies to `Goal.Pos`, sets **`T.Stage = 1`** and `T.Victims = 0`, and stops (`if (Goal.bAway) { T.Victims = 0; break; }`) — almost always BEFORE the victim's `ENews::Loot` packet arrives (`RTT/2` later). Checking `T->Stage == 0` makes the thrower drop nearly every legitimate `ENews::Loot`, losing both the stolen item and the `"Gull"` award. Fix instead with a dedicated `bool bLooted = false;` on `FRaceThing`, set to `true` inside `Looted()`, and check `!T->bLooted`.
  - Minor note on #11.1: `DistSquared > FMath::Square(1500.)` (15 m) is a bit tight at 25–30 m/s with 200+ ms RTT; `2000.` (20 m) reduces false rejections on high-latency friend games while still stopping cross-map griefing.

### 12. Shared plaintext `P.Key` + unconditional `Who->Address = From` — **CONFIRMED (High)**
- **Why confirmed:** `RaceNet.cpp:35` broadcasts every peer's `Key` in `People`, and `RaceNet.cpp:346-348` accepts any `KData` matching `(Session, Slot, Key)` and unconditionally overwrites `Who->Address = From`.
- **Shortest trigger:** Joined peer sends `KData` with `Slot = HostSlot`, `Key = Host.Key`, and `ENews::Out` / `ENews::Swim`.
- **Suggested fix check:** Works cleanly for stopping same-socket spoofing/hijacking without breaking localhost multi-instance play (each process has a distinct `IP:Port`). As noted by the review, a separate socket can still spoof while `Key` is shared.

### 13. Unauthenticated UDP flood locks `Known`, fills lobby, leaks `FName` — **CONFIRMED (High)**
- **Why confirmed:** `RaceHomeLink.cpp:203-205` caps `Known` at 64 entries with no eviction and caches `nullptr` for invalid strings; `RaceNet.cpp:408-416` deduplicates `HearHello` only by `O.Key == Which` (not `From`) and accepts `Which == 0`; `RaceNet.cpp:406, 45-49` parses up to 255 `FName`s before checking `IsHost() && Session != 0`, and `TakePeople` (`503`) loops `In.U8()` (up to 255) without capping at `Most`.
- **Shortest trigger:** Send 64 `KHello` packets from 64 source ports to port `47870` (locks out new peers permanently), or 7 `KHello` packets with distinct `Which` from one socket (fills lobby).
- **Suggested fix check:** Works cleanly.

### 14. Phone finish renders both `ResultTogether` and single-player `Result` — **CONFIRMED (High)**
- **Why confirmed:** `RaceScreens.cpp:128` runs `ResultTogether(P)` without `!Fingers::Used()`, and `RaceScreens.cpp:139-149` opens the `FPhoneSheet` whenever `bResult` is true and calls `Result(Q)` directly over `ResultTogether(P)`. Single-player `Result`'s `"Race again"` calls `C->Again()`, which returns immediately at `RaceController.cpp:207`.
- **Shortest trigger:** Finish any online race with `Fingers::Used() == true` (`-faketouches` or iPhone).
- **Suggested fix check:** Gating line 128 on `!Fingers::Used()` and dispatching line 149 to `FRaceNet::Now() ? ResultTogether(Q) : Result(Q)` fixes the double-render. Note that inside the phone sheet (`1400×1000`), `ResultTogether` (`RaceTogether.cpp:50-51`) uses `Wide = 940`, `Tall = 176 + 8*74 + 232 = 1000`, and right-aligns `Base.X = W - 60 - Wide`; centering `Base.X` on phone and trimming row height slightly for 8 racers is needed so it looks clean inside the phone sheet.

### 15. LAN migration breaks join-by-IP + `Receive` breaks on `Got == 0` / ICMP errors — **CONFIRMED (High)**
- **Why confirmed:**
  1. `RaceHomeLink.cpp:98-105, 216-224`: `TakeOver()` opens `Door` on `FirstPort` while keeping `Socket` on an ephemeral port. `Receive()` feeds `Door` packets only to `HearAsking()` (`0xB7`) and drops all `RaceNet` (`0xB6`) packets, so typing the migrated host's IP fails completely.
  2. `RaceHomeLink.cpp:231-235`: `Got` starts at `0`, so `|| Got == 0` breaks out of the loop on any 0-byte UDP packet AND on any `RecvFrom` error that leaves `Got == 0` (verified in `harness/engine/Network.h:41`; whether real Windows `FSocketBSD::RecvFrom` leaves `BytesRead == 0` on `WSAECONNRESET` cannot be settled purely by reading, though `if (!bOk)` should clearly not check `Got == 0`).
- **Shortest trigger:** Migrate host on LAN, then join by typing the new host's IP address.
- **Suggested fix check — PART 1 DIFF DOES NOT WORK:**
  - Returning `Door` packets from `Receive()` (`review-889:500-501`) **still fails join-by-IP**: `HearHello` sends `Welcome` via `Link->Send` -> `Socket->SendTo` (from the **ephemeral port**), while the joiner's `Link->HostAddress()` is `IP:47870`, so `RaceNet.cpp:341` (`if (From != Link->HostAddress()) return;`) **rejects the `Welcome` packet forever**!
  - As the review's own footnote suggests, the real fix is sending unicast `KAsk` probes to `IP:47870..47877` when joining by IP (which `Door` answers via `Socket`, returning `Socket`'s actual `IP:Port` in `S.At`).
  - Part 2 of the diff (separating `if (!bOk)` from `if (Got <= 0)`) works cleanly.

### 16. `FRaceEpicLink` lifecycle and migration gaps — **CONFIRMED, 1 sub-item partially WRONG (Medium)**
- **Sub-item verification:**
  1. **Auth refresh hiccup clears `Me = nullptr` (`RaceEpicLink.cpp:78, 112`)** — **CONFIRMED.** One failed refresh 10 minutes before token expiry sets `Me = nullptr` and kills `Send`/`Receive` immediately, disconnecting a live race.
  2. **Orphaned lobbies & unclosed P2P sessions (`139-145, 164-175, 200, 207, 221, 281, 297, 307`)** — **PARTIALLY WRONG:**
     - **WRONG:** The claim that `Fail()` leaks the lobby until `Stop()` misses `FRaceNet::Tick()` (`RaceNet.cpp:455`), which checks `if (Link->State() == IRaceLink::EState::Failed) { Fail(Link->Problem()); return; }` -> `Reset()` -> `Link->Stop()` -> `RaceEpicLink.cpp:167` calls `LeaveLobby(Lobby)` on the very next frame.
     - **CONFIRMED:** `Stop()` never calls `EOS_P2P_CloseConnections` (leaving old peers accepted across sessions), and `LeaveLobby()` (`139-145`), called directly by stale callbacks at lines `200` and `281`, does not check `FEpic::Get().IsIn()` before using `FEpic::Get().Me`.
  3. **`Search()` ignores `VersionKey` (`209, 253-256`)** — **CONFIRMED.**
  4. **Sticky `Found` on `Receive()` (`380`)** — **CONFIRMED.** First packet from any lobby member locks `Found` forever and stops round-robin discovery (`318-319`).
  5. **Offline LAN joiner sees Epic host in Nearby and hangs (`181, 348`)** — **CONFIRMED** (and see Missed Bug #4 below for the opposite direction!).
  6. **`State()` returns `EState::Off` while opening (`180, 188`) and `FRaceNet::Opening` has no timeout (`RaceNet.cpp:456-466`)** — **CONFIRMED.**
- **Suggested fix check:** All suggested fixes for the confirmed sub-items are sound.

### 17. Data race on `ARaceRival::bMirror` — **CONFIRMED (Medium)**
- **Why confirmed:** `RaceRival.h:73` declares `bool bMirror = false;` (non-atomic). `AsyncPhysicsTickActor` reads it on the Chaos physics thread (`RaceRival.cpp:175` under `Guard`), while `RaceNet.cpp:680, 713, 717, 875` write it on the game thread without `Guard`.
- **Shortest trigger:** Host migration or player dropout during a race (`TakeOver` at `RaceNet.cpp:875`).
- **Suggested fix check:** `std::atomic<bool> bMirror{ false };` (or `SetMirror(bool)` locking `Guard`) works cleanly.

### 18. Lobby buttons active during `EState::Loading`; `Ready`/`Setup`/`Remove` lack `Lobby` guards — **CONFIRMED (Medium)**
- **Why confirmed:** `MenuTogether.cpp:140` renders `Lobby(P)` for both `Lobby` and `Loading` without disabling buttons — clicking `Dress` (`317-324`) opens `EMenu::Ride` mid-load and clicking a player (`254-265`) invokes `Remove()` (`RaceNet.cpp:173`, which has no `State == EState::Lobby` guard). `ENews::Ready` (`540`) lacks `State == EState::Lobby` and `!In.bBad`, and `ENews::Setup` (`548`) lacks `State == EState::Lobby`.
- **Shortest trigger:** Host clicks Start (`State = Loading`), then clicks `"Driver and car"` or kicks a player before travel completes; or a peer sends `ENews::Ready` mid-race to trigger host `TellPeople()` amplification.
- **Suggested fix check:** Works cleanly — verified that guarding `ENews::Setup` with `State == EState::Lobby` does **not** break `AgainTogether()` (`RaceController.cpp:238-246`), because `ENews::Load` carries its own `Setup` (`RaceNet.cpp:183, 194`).

### 19. Joining locks onto first `KData`'s `Session`/`Key` — **CONFIRMED (Medium)**
- **Why confirmed:** `RaceNet.cpp:338-346` inserts `Talks[Slot]` and locks `Session`/`Key` on the first `KData` matching `HostAddress()`. Any subsequent `Welcome` with a new `Session` for the same `Slot` skips line `342` (`Talks.Contains(Slot)`) and is refused at line `346` (`Which != Session`) until the 12 s timeout.
- **Shortest trigger:** Host leaves Race 1 and immediately re-hosts Race 2 on port `47870` while a delayed packet from Race 1 arrives at a joiner first.
- **Suggested fix check:** Works cleanly.

### 20. Host never sorts `People` by `Slot` — **CONFIRMED (Low)**
- **Why confirmed:** `RaceNet.cpp:416` appends without sorting before `NameApart()` (`422`), whereas guests sort by `Slot` in `TakePeople()` (`521`).
- **Shortest trigger:** 3 players join, Slot 1 leaves, new player joins and gets Slot 1 -> Host lists `[0, 2, 1]`, guests list `[0, 1, 2]`.
- **Suggested fix check:** Works cleanly.

### 21. `ARaceRival::BeCar` leaks `CarLook` in `EndPlay` — **CONFIRMED (Low)**
- **Why confirmed:** `RaceNetCar.cpp:107` spawns `ABuggyPawn` (`CarLook`) and calls `Look->SetOwner(this)` (which does not auto-destroy in Unreal); `RaceRival.cpp:156-166` never destroys `CarLook`.
- **Suggested fix check:** Works cleanly (guard `if (ABuggyPawn* Look = CarLook.Get(); IsValid(Look)) Look->Destroy();`).

### 22. `FRaceHomeLink::HearAsking` unclamped `People` + `Seen` poisoning — **CONFIRMED (Low)**
- **Why confirmed:** `RaceHomeLink.cpp:186-191` stores raw `In.U8()` in `S.Race.People` (`MenuTogether.cpp:179` displays `"255 of 8"`), caps `Seen` at 20 with no per-source limit, and overwrites `Had->At` by `Code` without checking `From`.
- **Suggested fix check:** Clamping `People` to `[1, FRaceNet::Most]` works cleanly.

### 23. Oversized reliable reassembly (`> 16000` B) executes trailing fragment — **CONFIRMED (Low)**
- **Why confirmed:** `RaceNet.cpp:390` clears `T->Part` and returns without skipping the remaining chunks of the oversized message until `!(Packed & 0x8000)`, so the tail executes as a fresh `ENews` message.
- **Suggested fix check:** Adding `bool bDropPart = false;` on `FTalk` works cleanly.

### 24. `TellLoot` ignores `Owner`; `HearHello` accepts `Key == 0` — **CONFIRMED (Low)**
- **Why confirmed:** `RaceNet.cpp:930` leaves `Owner` unused; `RaceNet.cpp:404, 414` accepts `Which == 0`.
- **Suggested fix check:** Works cleanly.

### 25. Test harness bugs — **CONFIRMED (Low / Harness only)**
- **Why confirmed:** `harness/RaceNetPlay.cpp:86-87` returns `true` before `In.erase(In.begin() + long(Best))` whenever `Garbage` triggers; `harness/epic/Service.cpp:141, 143` leaks `new FLobby` on `Load` failure and indexes `L.Members[0]` without checking `L.Members.empty()`.
- **Suggested fix check:** Works cleanly.

---

## What the Review Missed (Worst First)

### M1. `GiveUpSeconds` timeout locks Host out of "Race again" for up to ~8+ minutes and leaves timed-out players solid & drivable
- **Where:** `Game/Source/WipeoutBuggy/RaceNet.cpp:772-775`; `Game/Source/WipeoutBuggy/RaceDirector.cpp:521, 868-895, 1660`; `Game/Source/WipeoutBuggy/RaceTogether.cpp:48, 80`
- **How bad:** Critical — happens naturally in any normal online race where one player fails to finish within 40 seconds (`GiveUpSeconds`) of the winner.
- **How to trigger:**
  1. 2-player online race: Host finishes at `Clock = 60 s` (`FirstFinish = 60 s`).
  2. Guest lags far behind or stops driving. At `Clock = 100 s` (`Clock - FirstFinish > GiveUpSeconds`), Guest's `StepRace()` (`RaceDirector.cpp:521`) calls `EndRace()`, switching Guest to `Phase == ERacePhase::Done` (`"OUT OF TIME"`) while leaving **`Me.bFinished == false`** and **`Me.bGone == false`**.
  3. On Host's machine, `FRaceNet::AnyoneDriving()` (`RaceNet.cpp:774`) checks `Race.Clock < MostSeconds (600 s)` and `!X.bFinished && !X.bGone` — **it never checks `GiveUpSeconds`!** So `bOver = !Net->AnyoneDriving(*Race)` (`RaceTogether.cpp:48`) stays `false` and the `"Race again"` button stays greyed out (`"You can start again once everybody is home."`) **for the next 8+ minutes** until `Clock` hits `600 s`!
  4. On Guest's machine, because `Live()` (`RaceDirector.cpp:1660`) stays `true` while `AnyoneDriving()` is `true`, and `EndRace()` did not hold or ghost `Me.Car` (and `Drive` at `644` checks `!X.bFinished`), **Guest's car remains solid and drivable behind the `"OUT OF TIME"` screen** and can still cross the finish line and send `ENews::Finish`!
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/RaceNet.cpp
+++ b/Game/Source/WipeoutBuggy/RaceNet.cpp
@@ -771,7 +771,9 @@ int32 FRaceNet::Focus(const ARaceDirector& Race) const
 
 bool FRaceNet::AnyoneDriving(const ARaceDirector& Race) const
 {
-	return Race.Clock < ARaceDirector::MostSeconds && Race.Racers.ContainsByPredicate([](const FRacer& X) { return X.IsHuman() && !X.bFinished && !X.bGone; });
+	if (Race.Clock >= ARaceDirector::MostSeconds) return false;
+	if (Race.FirstFinish >= 0.f && Race.Clock - Race.FirstFinish > R(TEXT("GiveUpSeconds"))) return false;
+	return Race.Racers.ContainsByPredicate([](const FRacer& X) { return X.IsHuman() && !X.bFinished && !X.bGone; });
 }
```
*(Also hold and ghost `Me.Car` in `EndRace()` when `Net && !Me.bFinished` so a timed-out player stops driving behind the `"OUT OF TIME"` overlay.)*

---

### M2. Online "Clean Hands" (`CleanRace`, `Items == "None"`) spawns all item boxes anyway
- **Where:** `Game/Source/WipeoutBuggy/RaceDirector.cpp:105, 146-147`; `data/race_modes.csv:3`
- **How bad:** High — one of the selectable online rule sets (`"No item boxes. Nobody can blame a seagull."`) is completely broken online.
- **How to trigger:** Host picks **Clean Hands** (`CleanRace`, `Items = None`, `Rivals = 7` -> included in `FRaceNet::Rules()` at `RaceNet.cpp:64`) in the online lobby and starts the race. In `ARaceDirector::BeginPlay()`, line `105` checks `if (!bSetup || Setup.Rules().Items != "None")` and spawns all item boxes **41 lines before** lines `146-147` run `Net = FRaceNet::Now(); if (Net) { Give(Net->GetSetup()); Net->Enter(*this); }` (nothing calls `Give()` before `BeginPlay` for online races).
- **Suggested fix:** Move `Net = FRaceNet::Now(); if (Net) { Give(Net->GetSetup()); Net->Enter(*this); }` above line `105` (before the `Boxes` loop in `ARaceDirector::BeginPlay()`).

---

### M3. Online races overwrite the player's official single-player track records even under `Bottomless Tank` or maxed-out `bFullCar`
- **Where:** `Game/Source/WipeoutBuggy/RaceDirector.cpp:877, 886-891`; `Game/Source/WipeoutBuggy/RaceNet.cpp:59`; `Game/Source/WipeoutBuggy/RaceClubDirector.cpp:36, 93`
- **How bad:** High — playing online with default `bFullCar = true` (giving a new player a maxed-out car) or **Bottomless Tank** (`Tank = 0.12` continuous boost) permanently pollutes the player's single-player `<Track>.txt` best time (and, once merged with achievements/leaderboards, could pollute leaderboard backfill).
- **How to trigger:** Play any online race with `Bottomless Tank` (or `bFullCar = true` with an unupgraded garage) and finish faster than your single-player `BestTime`. `EndRace()` (`RaceDirector.cpp:877`) skips `EndSetup()` (`if (bSetup && !Net)`) and computes `bNewBest` at line `886` without checking `Setup.IsPlain()` or `!Net`, then writes `FRaceFeel::RecordNow(Track->TrackName)` via `Mine->FinishRace(...)` at line `891`.
- **Suggested fix:**
```diff
--- a/Game/Source/WipeoutBuggy/RaceDirector.cpp
+++ b/Game/Source/WipeoutBuggy/RaceDirector.cpp
@@ -883,7 +883,7 @@ void ARaceDirector::EndRace()
 	if (bMissed) { ResultLines.Add({ TEXT("You weren't on it"), 0, TEXT("-") }); return; } // like running out of time: no finish, no points
 	else
 	{
-		bNewBest = !bOtherNumbers && FRaceFeel::Counts() && (BestTime <= 0.f || Me.Time < BestTime);
+		bNewBest = !Net && !bOtherNumbers && FRaceFeel::Counts() && (BestTime <= 0.f || Me.Time < BestTime);
 		ResultLines.Add({ bNewBest && BestTime > 0.f ? TEXT("Your time, a new record!") : BestTime > 0.f && !bNewBest ? FString::Printf(TEXT("Your time. Best: %s"), *Clock2(BestTime)) : FString(TEXT("Your time")), 0, Clock2(Me.Time) });
 		if (bNewBest) BestTime = Me.Time;
 	}
```

---

### M4. Online Epic guest clicking an offline LAN race in "Races at home" hangs 12 seconds and fails
- **Where:** `Game/Source/WipeoutBuggy/RaceEpicLink.cpp:229-245`; `Game/Source/WipeoutBuggy/RaceEpicLink.h:35`; `Game/Source/WipeoutBuggy/MenuTogether.cpp:171-180`
- **How bad:** High — the mirror image of Review #16.5: clicking a live race shown right in `"Races at home"` fails every time when the host is offline (LAN-only) and the joiner is signed into Epic.
- **How to trigger:**
  1. Player A (no internet / Epic unavailable) hosts a race on LAN (`Home.Host()`, code `BCFG`).
  2. Player B (signed into Epic, `FEpic::Get().IsIn() == true`) opens `"Race with friends"`. `FRaceEpicLink::Nearby()` returns `Home.Nearby()`, showing `BCFG` under `"Races at home"`.
  3. Player B clicks `BCFG` (`JoinTogether("BCFG")`). `FRaceEpicLink::Join("BCFG")` (`RaceEpicLink.cpp:232-245`) sees `!Code.Contains(".")` and `FEpic::Get().IsIn() == true`, calls `Stop()` (wiping `Home.Seen`), sets `bHome = false`, and searches **only Epic lobbies** for `"BCFG"`.
  4. Since Player A has no Epic lobby, Player B waits 12 seconds and fails `"Nobody answered"`.
- **Suggested fix:** Check if `Code.ToUpper()` is in `Home.Nearby()` before switching to Epic (or carry a flag/address in `FOpenRace` indicating whether it is LAN-only vs Epic, and join via `Home` when it is LAN-only).

---

### M5. `EMenu::Together` is missing from `SMenuScreens::PhoneSheetFor()`, shrinking the online UI to desktop 1920×1080 on iPhone
- **Where:** `Game/Source/WipeoutBuggy/MenuPhone.cpp:36-50`; `Game/Source/WipeoutBuggy/MenuRaceClubPhone.cpp:44`; `Game/Source/WipeoutBuggy/MenuTogether.cpp:148, 229`
- **How bad:** High on iOS — PR 889 adds the `"With friends"` button to the phone Race Club menu (`MenuRaceClubPhone.cpp:44`), but opening it enters `EMenu::Together`, which is missing from `PhoneSheetFor()` (`MenuPhone.cpp:36-50`). It hits `default: PhoneSheet(1080, 1920);`, shrinking the desktop 1920×1080 `Doors` and `Lobby` pages (with 800–840 px plates and 25–30 px fonts) down to unreadable/hard-to-tap size on a phone screen.
- **How to trigger:** Open Race Club -> `"With friends"` on iPhone or with `-faketouches`.
- **Suggested fix:** Add `case EMenu::Together:` to `SMenuScreens::PhoneSheetFor()` and ensure `Doors()` / `Lobby()` adapt to the phone sheet width/height (like `MenuRaceClubPhone.cpp`).

---

### M6. Static destructor of `FRaceNet::Get()` tears down `FRaceEpicLink` / `FRaceHomeLink` after Unreal's `EOSShared` and `ISocketSubsystem` shut down
- **Where:** `Game/Source/WipeoutBuggy/RaceNet.cpp:57, 89`; `Game/Source/WipeoutBuggy/RaceEpicLink.cpp:53, 162, 167`; `Game/Source/WipeoutBuggy/RaceHomeLink.cpp:22, 69-79`
- **How bad:** Medium (guess for exact crash stack on exit, verified static lifetime bug in code) — `RaceEpicLink.cpp:53` intentionally leaks `FEpic` (`*new FEpic`) with the comment *"never destroyed: at the very end Epic's part is gone before it"*, **yet `FRaceNet::Get()` (`RaceNet.cpp:57`) is a plain `static FRaceNet One;`**. If the user quits the game (Alt+F4 / close window) while in an online lobby or race (`Link` non-null), `~FRaceNet()` runs at C++ static teardown after `EOSShared` and `ISocketSubsystem` have already shut down, invoking `~FRaceEpicLink()` -> `Stop()` -> `LeaveLobby()` (`EOS_Lobby_LeaveLobby`) and `~FRaceHomeLink()` -> `Close()` -> `Sockets()->DestroySocket()`.
- **How to trigger:** Open an online lobby or enter an online race, then close the game window directly without clicking `"Leave"`.
- **Suggested fix:** Hook `FCoreDelegates::OnPreExit` (or `UGameInstance::Shutdown` / `UProfile::Deinitialize`) to call `FRaceNet::Get().Leave()` while Unreal subsystems and EOS are still alive (and/or construct `FRaceNet::Get()` via heap leak like `FEpic` after `OnPreExit` leaves cleanly).
