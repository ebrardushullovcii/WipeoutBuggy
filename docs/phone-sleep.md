# iPhone CPU sleep, frugal cores, and PGO (`ios/sleep`)

Everything here runs only on iOS (or with `-PhoneSleep` on PC / in the harness). On PC without `-PhoneSleep`, every code path stays step-for-step identical.

Every switch and rate can be changed live in **F1 → Phone sleep** (visible on iPhone, with `-faketouches`, or with `-PhoneSleep`).

## 1. Frugal E-cores, worker counts, and hidden power (`IOSEngine.ini`, `PhoneCores.cpp`, `PhoneDisplay.cpp`)

Verified directly against the installed UE 5.9 source:

- **Darwin QoS (`PhoneCores.cpp`):** `FRunnableThreadApple` only calls `pthread_setschedparam(SCHED_RR, 20..47)` and never sets a Darwin QoS class, leaving background workers on P-cores (~7–8× the energy per task of E-cores). `PhoneCores.cpp` switches background threads back to `SCHED_OTHER` and sets `QOS_CLASS_UTILITY` (never touching GameThread, RenderThread, or RHIThread).
- **Worker thread count & busy-wait (`IOSEngine.ini` `[ConsoleVariables]`):**
  - `TaskGraph.UseDynamicPrioritization=0` keeps background workers from being promoted back to `SCHED_RR` Normal on every task so E-core QoS sticks.
  - `TaskGraph.UseDynamicThreadCreation=1` and `TaskGraph.OversubscriptionRatio=1.25` stop UE from pre-spawning 10 idle TaskGraph threads at boot on a 6-core iPhone.
  - `TaskGraph.NumForegroundWorkers=1` (compare 1 vs 2 with `-PhoneFgWorkers=2` on slowest 1% frame time).
  - `TaskGraph.WorkStealingQueue.RetryLimit=1` cuts work-stealing spin retries.
  - **Engine limit:** `FWaitingQueue::Park` (`WaitingQueue.cpp:613`) has `WorkerSpinCycles = 53` hardcoded as `static constexpr` with no CVar in the installed engine, so cutting worker count and moving background workers onto E-cores is the full installed-engine lever.
- **Audio safety:** Verified in `AudioMixerSourceDecode.cpp:236` that `AudioThread.UseBackgroundThreadPool=1` only routes `FDecodeHandle` async decoding to `GBackgroundPriorityThreadPool` — CoreAudio's real-time mixing callback is untouched, and `AudioThread` stays at Normal priority by default (`bAudioThreadUtility=false`). Buffer size is `AudioCallbackBufferFrameSize=1536` (32 ms at 48 kHz, ≥ 23 ms; override with `-ForceIOSAudioMixerBufferSize=512|1024|1536|2048`), `AudioMaxChannels=24`, `AudioNumSourceWorkers=1`.
- **Hidden power (`15-hidden-power.md`):**
  - `PhoneDisplay.cpp` swizzles `CADisplayLink setPreferredFramesPerSecond:` to also set `preferredFrameRateRange = CAFrameRateRangeMake(fps, fps, fps)` (exact 60/60/60, 40/40/40, 30/30/30 so ProMotion does not ramp to 120 Hz).
  - `r.HDR.EnableHDROutput=0` guarantees `wantsExtendedDynamicRangeContent = false`.
  - `Phone.cpp:89` already sets `CHHapticEngine.autoShutdownEnabled = YES`.
  - `[HTTP] bEnableHttp=false`, `bUseNullHttp=true`, `HttpThreadIdleFrameTimeInSeconds=1.0`, and empty `[OnlineSubsystem]` stop Unreal's 33 Hz HTTP thread wake-ups on iOS without affecting PC, editor, or cooker.
  - `bDisableMotionData=True` turns off `CMMotionManager`; `bAllowControllers=True` + `[GCController stopWirelessControllerDiscovery]` stops legacy MFi Bluetooth scanning while keeping `GCControllerDidConnectNotification` so PS5 controllers connect automatically.
  - `AdditionalPlistData=<key>LSSupportsGameMode</key><true/>\n` enables iOS Game Mode in `Info.plist`.
  - `UPlayLog` skips writing `.jsonl` run logs in iOS Shipping builds unless `-PlayLog` is passed.

### Independent A/B startup flags (single build)

- Full baseline ("before"): `-NoPhoneSleep -NoPhoneDisplayRange -TaskGraphUseDynamicPrioritization=1 -TaskGraphUseDynamicThreadCreation=0 -PhoneFgWorkers=2 -ForceIOSAudioMixerBufferSize=512`
- Group A (cores & workers): `-PhoneCoresWorkers=0|1` and `-PhoneFgWorkers=1|2`
- Group B (audio decoding on bg pool): `-PhoneCoresSound=0|1` (and optional `-PhoneCoresAudioThread=0|1`)
- Group C (streaming & IO pool): `-PhoneCoresStreaming=0|1`

## 2. Complete audit of Ticks, timers, and per-step loops in `Game/Source/WipeoutBuggy`

Sorted by cost and required rate (camera/hearing-only work belongs to `ios/unseen-work`, crowd/physics/allocations belong to `ios/light-cpu`):

| Cost tier | System / File | Old rate | `ios/sleep` rate / rule | Notes |
|---|---|---:|---|---|
| **High** | `ATowerActor::Think` (`TowerActor.cpp`) | 60 Hz × N towers | Idle towers sleep; 10 Hz staggered `AnyNear` wake + 10 Hz staggered `Gather` with cached IDs | Zero-enemy fast exit between waves; wakes immediately on upgrade/repair/Drop |
| **High** | `ARoundGame::Tick` (`RoundGame.cpp`) | 60 Hz even paused/menu | Full menus skip all world draws; pause freezes after frame 0; building freezes crowd/weapons/water/thrower after frame 0 | Keeps tower animations & build range disc live in building |
| **High** | `ACrowd` / `WalkGrid` / Chaos | 60 Hz | *Owned by `ios/light-cpu`* | Not touched here |
| **Med** | `USoundBoard::Follow`, `URaceSound::FollowRace` | 60 Hz | **20 Hz** (5 Hz in menus/pause/building) | One-shot `Play()`, countdown & final-300m cues stay immediate |
| **Med** | `SRoundScreens::Watch` (`RoundCalm.cpp`) | 60 Hz | **10 Hz** (immediate on phase/round change) | Smooth sign fades (`Signs.Step`) stay 60 Hz |
| **Med** | `UInTheWay::Look` (`InTheWay.cpp`) | 20 Hz | **10 Hz** when slow/clear; **20 Hz** fast/occluded; instant on camera cut; `Follow` fades every frame; off in full menus | Camera-to-car tower occlusion checks |
| **Med** | `USunShadowsSubsystem`, `USoftSpots` | 60 Hz even paused | **5 Hz** for static sun/tower/tag scans; moving shadows (`PutMoving`, `UpdateProxyPools`) stay every frame; off in full menus | `SceneryCasters` left to `ios/light-cpu` |
| **Med** | `ABirds`, `AWildlife`, `AFxStrips`, `ALootField::Draw` | 60 Hz | *Handed off to `ios/unseen-work`* | Camera/visibility-dependent work |
| **Low-Med** | `ALootField::Advance` (`LootField.cpp`) | 60 Hz | Empty chest field fast-exit; skip yaw turns > 90 m | Wakes immediately when chests spawn |
| **Low-Med** | `ASea::Tick` (`Sea.cpp`) | 60 Hz | Off when world quiet; dirty-check sheet XY; 5 Hz far waterfalls; `Shoreline`/`Ripples` on `BackgroundNormal` | |
| **Low** | `ALeaves::Tick` (`Leaves.cpp`) | 60 Hz | **15 Hz** pawn-plant grid checks; off when world quiet | |
| **Low** | `AGeyser::Tick` (`MapActors.cpp`) | 60 Hz | **5 Hz** when car > 40 m away & off-screen; off when world quiet | Wakes immediately to 60 Hz inside 40 m |
| **Low** | `UDriverVoice::Tick` (`DriverVoice.cpp`) | 60 Hz | **10 Hz**; off when world quiet | |
| **Low** | `UMapGate::Tick` (`MapGate.cpp`) | 60 Hz | **2 Hz** until round is won or opened by hand | Wakes immediately to 60 Hz when animating/offering |
| **Low** | `ADamFinale::Tick` (`DamFinale.cpp`) | 60 Hz even paused | Off in full menus while idle | |
| **Low** | `LookOne`, `QualityShadows` tickers | 60 Hz (`0.f`) | **1 Hz** | Rare quality-change checks |
| **Low** | `UTunePanel::Tick`, `UPlayLog::Tick` | 60 Hz (`0.f`) | **4 Hz** when closed/idle; `PlayLog` off on iOS Shipping | |
| **Task** | `CornTrick.cpp` (`Lanes in the corn`) | Normal worker | `BackgroundNormal` (E-core) | |
| **Task** | `FrameBlackBox.cpp` (`KickBgGpuSampleIfIdle`) | ThreadPool (empty on iOS) | `#if PLATFORM_WINDOWS` only | |

## 3. Profile-Guided Optimization (PGO) on iOS with the installed UE 5.9 engine

Verified in `UEBuildIOS.cs:1192`, `ClangToolChain.cs:843`, and `TargetRules.cs:2467`:

- **What works on the installed engine:** UBT accepts `-PGOProfile` and `-PGOOptimize` for `WipeoutBuggy` (neither flag requires a Unique build environment). Clang compiles and links our entire `WipeoutBuggy` game module with `-fprofile-generate` / `-fprofile-use=<Project>/Platforms/IOS/Build/PGO/WipeoutBuggy-IOS.profdata`.
- **Installed-engine limitation:** Precompiled Engine static libraries (`Core`, `Engine`, `Renderer`, `Chaos`) are not recompiled by an installed engine, so PGO optimizes our own game C++ (`Crowd`, `TowerActor`, `Arsenal`, `BuggyPawn`, `RaceDirector`, HUD) — expect ~3–6% CPU savings rather than the full 6–10% of a source-built engine. Do **not** enable ThinLTO (1–2 hour iOS link times).
- **Why `PhonePgo.cpp` is required:** Because precompiled `Core` has `ENABLE_PGO_PROFILE=0`, Unreal's `IOSPlatformPGO.cpp` is compiled out. `PhonePgo.cpp` (compiled only when `PLATFORM_IOS && ENABLE_PGO_PROFILE`) writes `.profraw` files into `Documents/WipeoutBuggy/Saved/PGO/` on app background/exit and via `wb.pgo.dump`.
- **Mac workflow:** `Game/Tools/pgo-ios.sh profile` → play representative late waves & race on iPhone → `Game/Tools/pgo-ios.sh pull <udid> <bundle-id>` (or `merge <dir>`) → `Game/Tools/pgo-ios.sh optimize`.
