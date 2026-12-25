# Threading audit

**Findings by an agent, 25 December 2026.** Not decided by the owner. Full source audit of `Game/Source/WipeoutBuggy` and `harness/` against `next` (`d7909de9`), paired with ThreadSanitizer (`-fsanitize=thread`) runs on the headless C++ harness and targeted multi-threaded real-code proofs.

---

## Summary

- **The game in the C++ harness (`harness/engine/`) is single-threaded.** Every off-thread Unreal API is stubbed to run synchronously on the calling thread (`UE::Tasks::Launch`, `ParallelFor`, `FStreamableManager::RequestAsyncLoad` in `harness/engine/Engine.h:269-272`; `Async` in `harness/engine/Later.h:17`; `AsyncPhysicsTickActor` inside `UWorld::Step` in `harness/engine/Engine.cpp:315`), `FCriticalSection` and `FScopeLock` are no-ops (`harness/engine/Core.h:472`), and `USynthComponent::OnGenerateAudio` is never driven by an audio thread (`harness/engine/Engine.h:166`). Multi-seed C++ runs (`harness/Rounds.cpp:554`, `harness/Saves.cpp:1184`, `harness/RandomPlayer.cpp:1578`) use POSIX `fork()` (multi-process, not multi-threaded). Python harness runners (`harness/mixes.py`, `harness/race.py`, `harness/every_tower_alone.py`) use `concurrent.futures.ThreadPoolExecutor`.
- **Certain threading errors fixed (9 commits, 1 per finding):**
  1. `ThreadWork.cpp`: Render/RHI thread race registering/removing `FCoreDelegates::OnEndFrameRT` from the Game Thread and reading `Drawn`/`Sent` without flushing after removal.
  2. `FilmTape.cpp` (`#if PLATFORM_MAC`): Render-thread race initializing `TargetWindow`/`RenderPending`/pipe settings and registering `OnBackBufferReadyToPresent` without calling `FlushRenderingCommands()` first.
  3. `BuggyPawn.h/.cpp` & `RaceRival.h/.cpp`: AB-BA lock-ordering risk holding `Guard` across physics-scene teleport/velocity calls (`PlaceAt`, `Shift`, `DriveThis`) plus missing `EndPlay()` teardown clearing `bReady`, `Sim.World`, `Sim.Self`, and `Sim.Others` under `Guard`.
  4. `BuggySim.h/.cpp` & `BuggyPawn.cpp`: Data race on `FBuggySim::HighUp` (written on Chaos Async Physics Thread in `FBuggySim::Air`, read unguarded on Game Thread via `Sim.MetresUp()` in `WatchForTrouble`) — **reproduced with ThreadSanitizer before fix, 0 warnings after**.
  5. `DrainFlood.h/.cpp`: Data race on `FDrainFlood::Limit` (written on Game Thread by the F1 TunePanel, read on Chaos Async Physics Thread in `FDrainFlood::Push`) — **reproduced with ThreadSanitizer before fix, 0 warnings after**.
  6. `EngineSound.h/.cpp`: Data race on `UEngineSound::Rate` (written unguarded on Game Thread in `Render()` and `Init()`, read on Audio Thread inside `OnGenerateAudio()`) — **reproduced with ThreadSanitizer before fix, 0 warnings after**.
  7. `SoundBoard.cpp`: Stale `BindCompleteDelegate` async-load and delayed-timer callbacks can fire after round restart or onto a pending-kill `Place` actor.
  8. `FrameBlackBox.cpp`: `ShutdownBgGpu()` does not wait for a queued (not-yet-started) `Async(EAsyncExecution::ThreadPool, ...)` worker before shutdown/destruction of static `BgGpuPollLock`.
  9. `harness/harness.py`: Unsynchronized `done += 1` and `stderr` writes in `step()` when called concurrently from `harness/race.py`'s `ThreadPoolExecutor`.
- **Report-only / Unreal thread-affinity findings (4 items):** Documented in Section 2 without changing gameplay or engine architecture.

---

## Off-thread inventory

Every site in `Game/Source/WipeoutBuggy/` and `harness/` that executes off the Game Thread (or accepts callbacks from another thread):

| File and line | Mechanism / thread | Shared data touched | Guard | Verdict |
|---|---|---|---|---|
| `Game/Source/WipeoutBuggy/ThreadWork.cpp:96-110, 135, 157-169` | `FCoreDelegates::OnEndFrameRT` (RT) + `FRHICommandListImmediate::EnqueueLambda` (RHI) | `Handle`, `Drawn`, `Sent`, `DrawAt`, `DrawUsed`, `RhiUsed` | Previously GT `FlushRenderingCommands()` *before* `Remove()` only | **Fixed** (Section 1.1) |
| `Game/Source/WipeoutBuggy/FilmTape.cpp:50-62, 90-95, 121-130` (`#if PLATFORM_MAC`) | `OnBackBufferReadyToPresent` + `ENQUEUE_RENDER_COMMAND` (RT) | `TargetWindow`, `RenderPending`, `Rate`, `Crf`, `Colour`, `Still`, `Count`, `Pipe` | `Stop()` flushed before/after `Remove()`; `Frame()` did not flush before `AddRaw()` | **Fixed** (Section 1.2) |
| `Game/Source/WipeoutBuggy/BuggyPawn.cpp:177-187, 520-560, 700-715` | `AsyncPhysicsTickActor` (Chaos Async Physics Thread) | `Guard`, `bReady`, `Sim`, `SharedInput`, `Own`, `Hull`, `UBuggyTuning::Get()`, `FSpeedLab::bNoCarPhysics` | `FCriticalSection Guard` (previously held across `SetActorLocationAndRotation` / `SetPhysics*Velocity`; no `EndPlay()`) | **Fixed** (Section 1.3) + **Report-only** (Section 2.1, 2.2) |
| `Game/Source/WipeoutBuggy/RaceRival.cpp:135-153, 186-204` | `AsyncPhysicsTickActor` (Chaos Async Physics Thread) | `Guard`, `bReady`, `Sim`, `Shared`, `Tuning`, `Hull` | `FCriticalSection Guard` (previously held across `SetActorLocationAndRotation` / `SetPhysics*Velocity`; no `EndPlay()`) | **Fixed** (Section 1.3) + **Report-only** (Section 2.1) |
| `Game/Source/WipeoutBuggy/BuggySim.cpp:12, 108, 273, 378, 507, 514, 539` & `BuggyPawn.cpp:660` | Called from `AsyncPhysicsTickActor` (Chaos Async Physics Thread) | `HighUp`, `World`, `Self`, `Others`, `Hit.PhysMaterial`, `bOnlyWhatFits`, `BoostInFlips` | `HighUp` was read unguarded via `Sim.MetresUp()` on GT | **Fixed** `HighUp` (Section 1.4) + **Report-only** (Section 2.1, 2.2) |
| `Game/Source/WipeoutBuggy/DrainFlood.cpp:39-51, 182-193, 229` | `FDrainFlood::Push` called from `FBuggySim::Step` (Chaos Async Physics Thread) | `Currents`, `Limit` | `FCriticalSection Guard` covered `Currents`, NOT F1 writes to `Limit` | **Fixed** (Section 1.5) |
| `Game/Source/WipeoutBuggy/EngineSound.h:31-36` & `EngineSound.cpp:3-119` | `USynthComponent::OnGenerateAudio` (Audio Render Thread) | Atomics (`Rpm`..`Pitch`), `Voice`, `Cues` (`TSpscQueue`), `Playing`, `Rate`, synth state | `VoiceGuard` missed `Rate = SampleRate` in `Render()` and `Init()` | **Fixed** (Section 1.6) |
| `Game/Source/WipeoutBuggy/SoundBoard.cpp:360-366, 420-431` | `FStreamableHandle::BindCompleteDelegate` (async load completion -> GT) & `FTimerManager::SetTimer` | `Place`, `Round`, `Voices`, `VoicePool` | Weak `this` only; did not check `IsValid(Place)` or `Round->Serial` | **Fixed** (Section 1.7) |
| `Game/Source/WipeoutBuggy/FrameBlackBox.cpp:190-245` | `Async(EAsyncExecution::ThreadPool, ...)` | `bBgGpuRunning`, `bBgGpuShutdown`, `LatestBgGpuPct`, `BgGpuPollLock`, `BgGpuResultLock`, `LatestBgGpuApp`, `BlackBoxWinPdh::State` | `BgGpuPollLock` only waited if worker had already started, not if queued | **Fixed** (Section 1.8) |
| `harness/harness.py:74-81` & `harness/race.py:65-68` | `concurrent.futures.ThreadPoolExecutor` | `done` counter, `sys.stderr` | Previously unlocked | **Fixed** (Section 1.9) |
| `Game/Source/WipeoutBuggy/Sea.cpp:215-228` | `ParallelFor` (TaskGraph workers, GT blocked) | Disjoint `Ground[y*W+x]`; reads `World` via `LineTraceSingleByObjectType` + `Cast<UStaticMeshComponent>` | GT waits inside `ParallelFor` | **Report-only** (Section 2.3) |
| `Game/Source/WipeoutBuggy/SceneryCasters.cpp:64-78` | `ParallelFor` (TaskGraph workers, GT blocked) | Disjoint per-row `Marks`; calls `Piece->LineTraceComponent` | GT waits inside `ParallelFor` | **Report-only** (Section 2.3) |
| `Game/Source/WipeoutBuggy/CornTrick.cpp:35, 47-55, 104-110, 278` | `UE::Tasks::Launch` (worker task) | Captures `Lanes` by value; `~FCornTrick()` calls `Work.Wait()` | Value copy prevents UAF; `NewRound`/`EventBegins` clear `bWaits` | **Report-only** (Section 2.4) |
| `Game/Source/WipeoutBuggy/Sea.cpp:195-198, 274-305, 480, 531` | `UE::Tasks::Launch` (`Work` ripples, `FindWork` shoreline) | `Work`: `Doing`, `Now`, `Before`, `Foam`, `Corner`; `FindWork`: immutable `Ground`, `FeltAt`, `Currents`, `W`, `H` + shared `New` | `Tick()` waits `Work.Wait()` before touching buffers; `EndPlay()` waits both `Work.Wait()` and `FindWork.Wait()` | **Verified clean** |
| `Game/Source/WipeoutBuggy/WalkGrid.cpp:113, 169, 173` | `UE::Tasks::Launch` (BFS pathfinding) | Captures `Fine`, `Far`, `Tank` by value | `Wait()` called in `UseWave`, `Load`, and `~FWalkGrid` | **Verified clean** |
| `Game/Source/WipeoutBuggy/CrowdFast.cpp:90, 468` | `ParallelFor` (crowd step & spatial hash) | Read-only snapshots, disjoint per-`Idx` outputs | GT waits inside `ParallelFor` | **Verified clean** |
| `Game/Source/WipeoutBuggy/LighterTools.cpp:243` | `ParallelFor` (editor occlusion bake) | `FBlockers::Blocks` const/stack-only, disjoint `Hidden[Index]` | GT waits inside `ParallelFor` | **Verified clean** |
| `Game/Source/WipeoutBuggy/TowerSkinTools.cpp:333` | `ParallelFor` (editor mesh skinning) | Disjoint `Points[Idx]` | GT waits inside `ParallelFor` | **Verified clean** |
| `Game/Source/WipeoutBuggy/TowerTest.cpp:41-82, 130-140, 170` | `FOutputDevice` (`CanBeUsedOnAnyThread() == true`) registered with `GLog` | `Errors`, `ErrorLines`, `WarnLines` | `FCriticalSection Lock` on every method; unregistered in `EndPlay`, `FinishMerged`, and `Finish` | **Verified clean** |
| `Game/Source/WipeoutBuggy/SpeedSwitches.cpp:81` | `ENQUEUE_RENDER_COMMAND(WBSetDrawFirst)` | `thread_local` / RT-only state | Runs on RT | **Verified clean** |
| `RoundArt.cpp`, `PropArt.cpp`, `WildArt.cpp`, `RaceArt.cpp`, `SignKit.cpp` | `FStreamableManager::RequestAsyncLoad` | Handle polling on GT only (no off-thread callbacks) | GT-only reads of handle status | **Verified clean** |
| `harness/mixes.py:318, 368` & `harness/every_tower_alone.py:485` | `concurrent.futures.ThreadPoolExecutor` | `mixes.py`: `todo`, `out`, `count`, `broken`; `every_tower_alone.py`: `ex.map()` return values | `mixes.py` guards shared state with `threading.Lock()`; `every_tower_alone.py` shares none | **Verified clean** |

---

## 1. Certain threading bugs fixed (worst first)

### 1.1 Render/RHI thread data race when starting and stopping `FThreadWork`
- **Where:** `Game/Source/WipeoutBuggy/ThreadWork.cpp:94, 130-139, 151-169`
- **Cause:** `FThreadWork::Sample()` registered `FCoreDelegates::OnEndFrameRT.AddStatic(&DrawingDone)` and `FThreadWork::End()` called `FCoreDelegates::OnEndFrameRT.Remove(Handle)` directly on the Game Thread while `OnEndFrameRT` is a non-thread-safe multicast delegate broadcast on the Render Thread. Worse, `End()` called `FlushRenderingCommands()` **before** `Remove(Handle)` and did not flush afterward, so an `OnEndFrameRT` broadcast or an RHI lambda enqueued via `FRHICommandListImmediate::Get().EnqueueLambda` (`Sent.Add(...)`) could still execute concurrently while the Game Thread iterated `Drawn` and `Sent`.
- **Failing case:** Running the game with `-ThreadWork` (under Unreal with RHI thread active) and calling `FThreadWork::End()` at the end of a speed-test scene.
- **Fix:** Track active state on GT with `bActive`, add/remove `FCoreDelegates::OnEndFrameRT` on the Render Thread via `ENQUEUE_RENDER_COMMAND(ThreadWork_Start)` / `ENQUEUE_RENDER_COMMAND(ThreadWork_Stop)`, and call `FlushRenderingCommands()` **after** enqueuing removal so both RT and RHI lambdas are completely drained before GT reads `Drawn` and `Sent`.
- **Verification:** Code inspection and `-Wshadow` check. Note: the body of `ThreadWork.cpp` is guarded by `#if WITH_ENGINE` and was not compiled against Unreal Engine in this environment.

### 1.2 Render-thread race registering `FFilmTape::CaptureBackBuffer` on macOS
- **Where:** `Game/Source/WipeoutBuggy/FilmTape.cpp:76-94` (`#if PLATFORM_MAC`)
- **Cause:** `FFilmTape::Frame()` initialized `Rate`, `Crf`, `Colour`, `Still`, `Count`, `RenderPending`, and `TargetWindow` and called `Renderer->OnBackBufferReadyToPresent().AddRaw(this, &FFilmTape::CaptureBackBuffer)` on the Game Thread without calling `FlushRenderingCommands()` first. `Stop()` already flushed before and after `Remove()`, but `Frame()` raced with an in-flight `DrawWindow_RenderThread` broadcast on the Render Thread.
- **Failing case:** Starting `-Film=` capture on macOS Metal while Slate is rendering the previous frame on the Render Thread.
- **Fix:** Call `FlushRenderingCommands()` before initializing the RT-read fields and calling `AddRaw()` in `FFilmTape::Frame()`.
- **Verification:** Code inspection only (`FilmTape.cpp` is excluded from `harness/Makefile` and this block is `#if PLATFORM_MAC`; not compiled on macOS/Unreal).

### 1.3 AB-BA deadlock risk holding physics `Guard` across physics-scene calls + missing `EndPlay()` teardown
- **Where:** `Game/Source/WipeoutBuggy/BuggyPawn.h:38`, `BuggyPawn.cpp:165, 515-527, 539-545, 693-697`; `RaceRival.h:30`, `RaceRival.cpp:135, 194-200`
- **Cause:** Chaos `AsyncPhysicsTickActor` runs under Chaos's async physics step and acquires `Guard`. On the Game Thread, `ABuggyPawn::PlaceAt()`, `ABuggyPawn::Shift()`, `ABuggyPawn::DriveThis()`, and `ARaceRival::PlaceAt()` acquired `Guard` *before* calling `SetActorLocationAndRotation(..., ETeleportType::ResetPhysics)` / `Hull->SetPhysicsLinearVelocity(...)` / `Hull->GetPhysicsLinearVelocity(...)` / `Hull->SetPhysicsAngularVelocityInRadians(...)`, inverting lock order with Chaos's physics scene (and `Shift()`/`DriveThis()` did not even access `Sim`). Additionally, neither `ABuggyPawn` nor `ARaceRival` overrode `EndPlay()` to clear `bReady`, `Sim.World`, `Sim.Self`, and `Sim.Others` under `Guard` during mid-round or mid-race teardown.
- **Failing case:** Recovery/teleport (`PlaceAt`), Moon wrap (`Shift`), mid-air car swap (`DriveThis`), or quitting mid-round/mid-race while Chaos Async Physics is active.
- **Fix:** Narrow `Guard` in `ABuggyPawn::PlaceAt` and `ARaceRival::PlaceAt` strictly to `Sim.*` mutations, remove the unnecessary `Guard` locks from `Shift()` and `DriveThis()`, and add `EndPlay()` overrides on both actors clearing `bReady = false`, `Sim.World = nullptr`, `Sim.Self = nullptr`, and `Sim.Others.Reset()` under `Guard` before `Super::EndPlay(Reason)`.
- **Verification:** Harness build, `-Wshadow -Werror=shadow`, full-harness TSan suite (including Coast mid-round quit and DownTheDrain mid-race quit).

### 1.4 Data race on `FBuggySim::HighUp` between Chaos Async Physics Thread and `ABuggyPawn::WatchForTrouble`
- **Where:** `Game/Source/WipeoutBuggy/BuggySim.h:58, 119, 129`, `BuggySim.cpp:507`, `BuggyPawn.cpp:646` (pre-fix)
- **Cause:** `FBuggySim::Air()` writes `HighUp` on the Chaos Async Physics Thread while holding `Guard`. `ABuggyPawn::WatchForTrouble()` runs on the Game Thread outside `Guard` and read `Sim.MetresUp()` (which returned `HighUp` directly) whenever `State.AirTime > 0.3f`.
- **Failing case / TSan proof:** Two threads running real `BuggySim.cpp` with a `std::recursive_mutex`-backed `FCriticalSection`: PhysicsThread calling `Sim.Air(...)` under `Guard` while GameThread snapshots `State = Sim.State` under `Guard` and checks `Sim.MetresUp() > 2.5f` outside `Guard`:
  - **Before (`d7909de9`):** `WARNING: ThreadSanitizer: data race` — `Write of size 4` in `FBuggySim::Air` (`BuggySim.cpp:507`, holding `M0`) vs unguarded `Previous read of size 4` on GameThread (`Sim.MetresUp()`).
  - **After:** `PASS (0 TSan warnings)`.
- **Fix:** Mirror `HighUp` into `FBuggyState::HighUp` in `FBuggySim::Air()` (snapshotted into `ABuggyPawn::State` under `Guard` in `Tick()`) and read `State.HighUp` in `ABuggyPawn::WatchForTrouble()`.

### 1.5 Data race on `FDrainFlood::Limit` between Chaos Async Physics Thread and F1 TunePanel
- **Where:** `Game/Source/WipeoutBuggy/DrainFlood.h:21, 44`, `DrainFlood.cpp:43, 182-184, 229` (pre-fix)
- **Cause:** `FDrainFlood::Push()` runs on the Chaos Async Physics Thread inside `FBuggySim::Step()` (`BuggySim.cpp:273`) and reads `FDrainFlood::Limit` while holding `FDrainFlood::Guard`. The F1 TunePanel (`DrainLimit`) mutated `FDrainFlood::Limit` directly on the Game Thread without acquiring `Guard`.
- **Failing case / TSan proof:** Two threads running real `DrainFlood.cpp` with a `std::recursive_mutex`-backed `FCriticalSection`: PhysicsThread calling `FDrainFlood::Push(...)` while GameThread adjusts `DrainLimit`:
  - **Before (`d7909de9`):** `WARNING: ThreadSanitizer: data race` — `Read of size 8` in `FDrainFlood::Push` (`DrainFlood.cpp:43`, holding `M0`) vs unguarded `Previous write of size 8` on GameThread (`FDrainFlood::Limit`).
  - **After:** `PASS (0 TSan warnings)`.
- **Fix:** Add `Guard`-protected `FDrainFlood::PushLimit` (read by `Push()` under `Guard`, updated by `FDrainFlood::SetLimit()` from the F1 `DrainLimit` control and synced from `Limit` under `Guard` inside `FDrainFlood::Tick()`).

### 1.6 Data race on `UEngineSound::Rate` between Audio Thread and `Render()` / `Init()`
- **Where:** `Game/Source/WipeoutBuggy/EngineSound.h:36, 54`, `EngineSound.cpp:3-8, 45-118` (pre-fix)
- **Cause:** `UEngineSound::Render()` (used by `DriveTest.cpp:131` and `RaceTest.cpp:100` on the Game Thread) assigned `Rate = SampleRate;` outside `VoiceGuard` before calling `OnGenerateAudio()`, racing with the Audio Render Thread reading `Rate` inside `OnGenerateAudio()` (13 times per sample buffer). `Init()` also assigned `Rate` outside `VoiceGuard`.
- **Failing case / TSan proof:** Two threads running real `EngineSound.cpp` with a `std::recursive_mutex`-backed `FCriticalSection`: AudioThread calling `OnGenerateAudio(...)` while GameThread calls `Render(...)`:
  - **Before (`d7909de9`):** `WARNING: ThreadSanitizer: data race` — `Write of size 4` at `EngineSound.h:36` (`UEngineSound::Render`) vs `Previous read of size 4` at `EngineSound.cpp:66` (`UEngineSound::OnGenerateAudio`, holding `M0`).
  - **After:** `PASS (0 TSan warnings)`.
- **Fix:** Extract private `GenerateLocked(float* Out, int32 Num)`, lock `VoiceGuard` in `Init()` and `Render()` around writing `Rate` and calling `GenerateLocked()`, and delegate `OnGenerateAudio()` to `GenerateLocked()` under `VoiceGuard`.

### 1.7 Stale `USoundBoard` async-load and delayed-timer callbacks across round restarts / teardown
- **Where:** `Game/Source/WipeoutBuggy/SoundBoard.cpp:356-363, 420-430` (pre-fix)
- **Cause:** Both the delayed-sound timer (`SetTimer`) and the `FStreamableHandle::BindCompleteDelegate` callback checked only raw `Place` (not `IsValid(Place)`) and never checked `Round->Serial`. A sound queued right before `Restart()` or level teardown (music callbacks remain eligible for up to 2.0 s; delayed cues like `CoachScore` / `FlowGone` up to 1.0 s) could fire into the next round or onto a pending-kill `Place` actor.
- **Failing case:** Triggering a delayed cue or an in-flight async-loaded sound/music track immediately before restarting a round or leaving the level.
- **Fix:** Capture `const int32 RoundSerial = Round ? Round->Serial : -1;` and check `IsValid(Place) && (!Round || Round->Serial == RoundSerial)` in both callbacks (and `IsValid(Place)` at the top of `Start()`).

### 1.8 Queued `Async(EAsyncExecution::ThreadPool)` task can outlive `FFrameBlackBox` shutdown
- **Where:** `Game/Source/WipeoutBuggy/FrameBlackBox.cpp:190-238` (pre-fix)
- **Cause:** `KickBgGpuSampleIfIdle()` discarded the `TFuture<void>` returned by `Async(EAsyncExecution::ThreadPool, ...)`. `ShutdownBgGpu()` set `bBgGpuShutdown = true` and locked/unlocked `BgGpuPollLock`, which only waits if the worker has *already entered* `SampleBgGpuWorker()`. If the task is still queued on the thread pool (`bBgGpuRunning == true`), `ShutdownBgGpu()` returns immediately and the queued task can execute after shutdown/module unload while static `BgGpuPollLock` is being destroyed.
- **Failing case:** Closing the game or ending a PIE session immediately after `KickBgGpuSampleIfIdle()` queues a worker while the thread pool is busy.
- **Fix:** Store the `TFuture<void>` in `BlackBoxLocal::BgGpuFuture` and call `BgGpuFuture.Wait()` (then reset it) inside `ShutdownBgGpu()` before acquiring `BgGpuPollLock` and closing PDH.

### 1.9 Unsynchronized `step()` progress counter in `harness/harness.py`
- **Where:** `harness/harness.py:76-81`, called from `harness/race.py:65-68`
- **Cause:** `race.play()` invokes `step()` from multiple `ThreadPoolExecutor` worker threads concurrently, mutating `nonlocal done` (`done += 1`) and writing progress to `sys.stderr` without a lock.
- **Failing case:** Running multi-seed race scenarios with `workers > 1` (`harness/scenarios/races.txt`), which can interleave `stderr` output or lose increments under free-threaded Python.
- **Fix:** Guard `step()` with a `threading.Lock()`.

---

## 2. Report-only and Unreal thread-affinity findings

These require Unreal Engine runtime verification or larger architectural decisions and are reported rather than changed here:

### 2.1 Chaos Async Physics Thread calling `UWorld` scene queries, `Hit.PhysMaterial.Get()`, and raw `const AActor*` ignore list
- **Where:** `Game/Source/WipeoutBuggy/BuggySim.cpp:12, 108, 507, 514` (`FBuggySim::Step`, `FBuggySim::Air`, `FromHit`), `BuggySim.h:75-78`, `BuggyPawn.cpp:574-579`, `RaceRival.cpp:179-184`
- **Risk:**
  1. `UWorld::SweepSingleByChannel` and `UWorld::LineTraceSingleByChannel` query the game-thread external Chaos acceleration structure (`FPhysicsInterface_Chaos`) concurrently with Game Thread actor/component transform updates. Under Unreal's async physics rules, physics-thread callbacks should query Chaos's internal solver acceleration structure (`PT` API) rather than `UWorld` GT traces.
  2. `FromHit()` (`BuggySim.cpp:12`) dereferences `Hit.PhysMaterial.Get()` (`TWeakObjectPtr<UPhysicalMaterial>`) on the physics thread, which can race with UObject GC / weak-pointer resolution on the Game Thread.
  3. `Sim.Others` stores raw `const AActor*` pointers passed to `FCollisionQueryParams::AddIgnoredActors(Others)`. If a rival actor is destroyed before `SetOthers()` refreshes `Sim.Others`, `AddIgnoredActors` reads the actor's unique ID from a destroyed `AActor*`.
- **How to repeat:** Run a race (`DownTheDrain`, `SaltRush`, or `PipeDream`) in Unreal with Chaos Async Physics enabled while spawning/destroying rivals or triggering GC (`obj gc`).

### 2.2 Unsynchronized F1 TunePanel / CDO reads on Chaos Async Physics Thread
- **Where:** `Game/Source/WipeoutBuggy/BuggyPawn.cpp:180, 185, 431` (`FSpeedLab::bNoCarPhysics`, `UBuggyTuning::Get()`), `BuggySim.h:96-98`, `BuggySim.cpp:378, 539` (`FBuggySim::bOnlyWhatFits`, `FBuggySim::BoostInFlips`)
- **Risk:** When `ABuggyPawn::Own == nullptr` (free drive or tuning tests), `AsyncPhysicsTickActor` passes `UBuggyTuning::Get()` (the mutable CDO) into `FBuggySim::Step()` while the F1 menu edits its fields on the Game Thread without locking `Guard`. Likewise, the static F1 switches `FSpeedLab::bNoCarPhysics`, `FBuggySim::bOnlyWhatFits`, and `FBuggySim::BoostInFlips` are plain non-atomic statics read on the physics thread and written on the Game Thread.
- **How to repeat:** Open the F1 menu in free drive (or during a jump) in Unreal and drag Driving / Flip tuning sliders while Chaos Async Physics ticks.

### 2.3 `ParallelFor` calling `UWorld` / component traces and `UObject` reflection on worker threads
- **Where:** `Game/Source/WipeoutBuggy/Sea.cpp:215-228` (`ASea::FeelGround`, calling `World->LineTraceSingleByObjectType` and `IsOpenBelow` -> `Cast<UStaticMeshComponent>(Hit.GetComponent())` + `GetStaticMesh()->GetName()`); `Game/Source/WipeoutBuggy/SceneryCasters.cpp:64-78` (`Piece->LineTraceComponent`)
- **Risk:** Both run during map initialization / editor tooling while the Game Thread is blocked inside `ParallelFor` (so no GC or actor mutation runs concurrently, making them safe in practice today), but `IsOpenBelow` invokes `UObject` `Cast<>` and `GetName()` from TaskGraph worker threads, which violates Unreal's strict GT-only `UObject` access rule if ever run alongside async loading or incremental GC.

### 2.4 `FCornTrick` clears `bWaits` without joining an in-flight worker task on round reset
- **Where:** `Game/Source/WipeoutBuggy/CornTrick.cpp:35, 47-55, 104-110, 278`
- **Assessment:** `~FCornTrick()` safely calls `if (Work.IsValid()) Work.Wait();` and the worker lambda captures `Lanes` by value, so there is no use-after-free. `NewRound()` and `EventBegins()` set `bWaits = false` without calling `Work.Wait()`, which safely prevents stale results from overwriting `Lanes.Way` in the new round, though the superseded worker keeps running in the background until it finishes (or until the next `Work = UE::Tasks::Launch(...)` overwrites the handle).

---

## 3. What was tested and what was not

### Tested
1. **Real-code 2-thread ThreadSanitizer before/after proofs** (`clang++ -fsanitize=thread -O1 -g` with `FCriticalSection` backed by `std::recursive_mutex` in a temporary `/tmp` copy of `harness/engine/Core.h`, linking the actual game `.cpp` files from `d7909de9` vs this branch):
   - `UEngineSound::Rate` (`EngineSound.h:36` vs `EngineSound.cpp:66`): **FAIL (TSan data race)** on `d7909de9` -> **PASS (0 warnings)** after fix.
   - `FBuggySim::HighUp` (`BuggySim.cpp:507` vs `Sim.MetresUp()`): **FAIL (TSan data race)** on `d7909de9` -> **PASS (0 warnings)** after fix.
   - `FDrainFlood::Limit` (`DrainFlood.cpp:43` vs F1 write): **FAIL (TSan data race)** on `d7909de9` -> **PASS (0 warnings)** after fix.
2. **Full headless C++ harness built with ThreadSanitizer** (`make -C harness OUT=/tmp/wb-tsan CXX="clang++ -fsanitize=thread -fno-omit-frame-pointer"`):
   - `play saves`: **37 passed, 0 failed**, 0 TSan warnings.
   - Full `Coast` defense round (seed 1, Medium, average, won wave 5, 395.4 s, 784 kills): **PASS**, 0 TSan warnings.
   - Mid-round quit (`Coast`, `HARNESS_SECONDS=25`, `-RoundTest=mixed -Seed=1`): **PASS**, 0 TSan warnings.
   - Full `DownTheDrain` race (seed 1, average, 1st place, 135.58 s): **PASS**, 0 TSan warnings.
   - Mid-race quit (`DownTheDrain`, `HARNESS_SECONDS=20`, `-RaceTest=1 -RacePlayer=average -RaceSeed=1`): **PASS**, 0 TSan warnings.
   - `harness/race.py` `ThreadPoolExecutor` (2 seeds, 2 workers): **PASS**, 0 TSan warnings.
   - *(Caveat: because `harness/engine/` is single-threaded, these full-harness runs verify zero races in the harness runtime/stand-ins and clean mid-round/mid-race teardown, not Unreal's live RT/RHI/Chaos/Audio threads.)*
3. **Standard repo checks:**
   - `python3 harness/harness.py build`: **PASS**
   - `python3 harness/harness.py saves`: **37 passed, 0 failed**
   - `node sim/check-data.mjs`: **PASS**
   - `python3 Game/Tools/speed_check.py lint`: **PASS** (116 scenes)
   - `clang++ -fsyntax-only -Wshadow -Werror=shadow` on every modified C++ file compiled in the harness (`BuggyPawn.cpp`, `BuggySim.cpp`, `RaceRival.cpp`, `EngineSound.cpp`, `DrainFlood.cpp`, `SoundBoard.cpp`, `FrameBlackBox.cpp`, `ThreadWork.cpp`): **0 warnings, 0 errors**.

### Not tested
- **Unreal Engine 5.9 build (Windows MSVC / macOS Xcode / Linux Editor):** not run in this job (harness-only job).
- **Platform/engine-gated paths:** `ThreadWork.cpp` (`#if WITH_ENGINE`), `FilmTape.cpp` (`#if PLATFORM_MAC`, excluded from `harness/Makefile`), and `FrameBlackBox.cpp` Windows PDH calls (`#if PLATFORM_WINDOWS`) were verified by code inspection only.
- **Live Unreal multi-threading:** real Chaos Async Physics Thread, Render/RHI threads, Audio Render Thread, and Unreal ThreadPool shutdown were not executed inside Unreal Editor/packaged build.
- **`python Game/Tools/speed_check.py count`:** requires Unreal Engine and could not run here.
