# Speed Ranking — Path to 144 FPS 1% Lows and Beyond

Whole-engine performance audit for **Wipeout Buggy** (Unreal Engine 5.9, C++ only, DX12 SM6, 1920×1080 Ultra) targeting a **Ryzen 5 5500 (6 cores / 12 threads, 16 MB L3), 16 GB RAM, RTX 4060 (8 GB VRAM), 144 Hz display**.

**Goals (in order):**
1. **Slowest 1% never below 144 fps (6.9 ms)** in the worst combat scenes.
2. **Push average FPS as far toward 500 fps (2.0 ms) as possible.**
3. **Zero visible picture degradation side-by-side, zero gameplay changes.**

---

## Measured Baseline (Packaged `Development` Build, `next` @ `78a7b881`, 1920×1080 Ultra)

| Scene | Avg FPS | 1% Low FPS | Avg ms | 1% Low ms | Worst ms | Game (avg / 1% / max) | Draw (avg / 1% / max) | GPU (avg / 1% / max) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `redwater_wave` (400 surfers, 12 towers) | 123 | 74–84 | 8.1 | 13.5 | 20.3 | 6.2 / 9.9 / 19.3 | 8.1 / 13.0 / 19.7 | 7.4 / 8.3 / 8.8 |
| `crowd_400` (400 surfers, 45 towers) | 104–108 | 52–78 | 9.3 | 13.4 | 21.7 | 7.9 / 11.4 / 17.0 | 9.3 / 13.4 / 22.5 | 8.6 / 9.4 / 10.1 |
| `crowd_700` (700 surfers, 45 towers) | 100–107 | 53–75 | 9.6 | 16.7 | **63.0** | 8.9 / 14.9 / **64.6** | 9.6 / 16.2 / **51.1** | 8.6 / 9.5 / 9.9 |
| `merged_crowd` (6 merged weapons, 450 surfers, 8 towers) | **72–80** | **51–65** | **13.9** | **18.8** | 38.4 | 6.6 / 12.7 / 18.0 | **13.9 / 18.7 / 42.2** | **13.5 / 17.3 / 19.2** |

**Key observation:** All three threads (Game, Render/Draw, and GPU) are currently 8–14 ms on average and spike to 16–65 ms on 1% lows/worst frames. Reaching 144 fps 1% lows (≤ 6.9 ms) and pushing toward 300–500 fps requires cutting **all three** pipelines together.

---

## Top 10 Ranked Ideas

| Rank | Idea | Thread(s) & Est. Savings (ms) | Certainty | Work / Risk | Lead / Coordination |
|---:|---|---|---|---|---|
| **1** | **Switch packaged game to `Shipping` + Unity C++ build** *(+ later source-built LTO/PGO)* | **Game:** −2.0 to −3.5 ms (1% low −4 to −7 ms)<br>**Draw:** −1.5 to −2.5 ms<br>**GPU:** −0.2 to −0.5 ms<br>*(+0.6–1.2 ms CPU later with source LTO+PGO)* | **High (95%)** | **Small / Very Low** | **Lead 1** (`perf-free`) |
| **2** | **Replace VSM + WPO invalidation storms with tuned CSM** *(or VSM PCSS + WPO distance cutoff)* | **GPU:** −2.5 to −5.0 ms<br>**Draw:** −1.5 to −3.5 ms<br>**VRAM:** −550 MB | **High (90%)** | **Tiny / Low–Med** *(needs side-by-side shadow check)* | **Lead 5** (`perf-free`; coordinate with `perf-graphics` switches) |
| **3** | **Strip wasted UE 5.9 `Ultra` (`@3`) defaults & unused plugins** *(TSR 200%→100% history, `VolumetricFog=0`, `SceneColorFormat=3`, VRS/SSAO/Water SSR, disable ~100 unused engine plugins)* | **GPU:** −2.5 to −4.0 ms<br>**Draw:** −0.5 to −1.5 ms<br>**Game:** −0.5 to −1.5 ms<br>**VRAM:** −250+ MB | **High (90%)** | **Small / Low** | **Lead 5** (`perf-free`) |
| **4** | **Stop rebuilding every ISM render proxy every frame** (`bMarkRenderStateDirty = false` in `FInstancePool` & instanced tower art) | **Draw:** −2.0 to −4.0 ms<br>**Game:** −1.0 to −2.0 ms *(cut `unreal_and_unnamed`)* | **Very High (95%)** | **Small / Low** *(already prototyped on `perf-graphics` & `perf-towers`)* | Coordinate / merge from `perf-graphics` & `perf-towers` |
| **5** | **Decoupled 60 Hz world simulation with per-frame render interpolation** *(car, input, camera stay at native FPS)* | **Game (avg):** −1.5 to −2.5 ms @ 144 fps; −3.0 to −4.5 ms headroom @ 300–500 fps<br>**Game (1% low):** −1.5 to −2.5 ms *only if staggered or off-thread* | **High (85%)** *(avg)*;<br>**Med–High** *(1% low)* | **Med–Large / Medium** *(must preserve per-render-frame `Before` transforms for TSR/DLSS velocity)* | **Lead 2** *(assigned to cloud thread — do not build here)* |
| **6** | **Eliminate 1%-low / worst-frame stalls:** zero mid-combat `FlushAsyncLoading`, bundled DX12 PSO cache + disk cache, GC clustering & wave-break GC, cap `Fight()` substep spiral | **Game (1% low / max):** −4 to −10 ms / −30 to −50 ms<br>**Draw (1% low / max):** −3 to −8 ms / −20 to −35 ms | **High (90%)** | **Small / Very Low** | **Lead 5** (`perf-free`; builds on `perf-rest` preload fix) |
| **7** | **GPU Upscaling + Optional Frame Generation:** NVIDIA DLSS 4 / Streamline (DLAA / DLSS Quality / DLSS-G + Reflex) & AMD FSR 3.1 / FSR 4 (MIT) | **GPU:** −1.6 to −1.9 ms *(DLAA native)*; −3.5 to −6.0 ms *(DLSS/FSR Quality)*<br>**Displayed FPS:** ×1.7–1.9 *(optional FG)* | **High (90%)** | **Medium / Low** *(plugin install + Settings UI; public-repo license hygiene for NVIDIA)* | **Lead 4** (`perf-free` — report first, install only when approved) |
| **8** | **Parallelize `Crowd::Advance` (read-only phase), `Crowd::Draw` transform packing & 45× `Tower::Think` across 6 cores / 12 threads** + verify parallel RHI/RDG | **Game:** −1.2 to −2.5 ms avg *(−2.5 to −5.0 ms 1% low)*; scales cleanly to 1,000–1,500 surfers<br>**Draw:** −0.5 to −1.0 ms | **High (85%)** | **Medium / Medium** *(split compute vs GT commit cleanly; coordinate after Lead 2 / `perf-towers`)* | **Lead 3** *(wait for big-rebuild assignment)* |
| **9** | **Fix PR 210's `merged_crowd` overdraw & shadow storm** (`ViewShowLast 1.5→1.0`, opaque non-2S `M_Crowd`/`M_Prop`/`M_Merged`, cut distant/faded weapon shadows) | **GPU:** −2.5 to −4.5 ms *(`merged_crowd`)*; −1.0 to −2.0 ms *(`crowd_700`)*<br>**Draw:** −1.5 to −2.5 ms | **High (85%)** | **Small–Med / Low** | Coordinate with `perf-graphics` *(already testing PR 210 switches & material import fixes)* |
| **10** | **Wildcard: Forward Shading (`r.ForwardShading=1`) + 2×/4× MSAA** *(single-sun stylized game with zero Lumen GI/Reflections)* | **GPU:** −2.0 to −3.5 ms *(no GBuffer, no TSR)*<br>**Draw:** −0.5 to −1.0 ms | **Low–Med (45%)** | **Large / High** *(disables Nanite on all map meshes; alters SingleLayerWater & SSAO)* | Moonshot — only revisit if #1–#9 leave GPU above target |

---

## Detailed Breakdown of All 10 Ideas

### 1. Packaged `Shipping` Build + Unity Build (Lead 1) — *and Source-Built LTO + PGO*
- **What's wrong today:** `Game/Tools/Build.ps1` compiles and packages `Development` (`DefaultGame.ini` also has `BuildConfiguration=PPBC_Development`), and `Game/Source/WipeoutBuggy/WipeoutBuggy.Build.cs` sets `bUseUnity = false`.
  - In `Development`, the packaged binary is **367 MB** (vs **186 MB** for `UnrealGame-Win64-Shipping.exe` — literally half the code size, which matters enormously on the Ryzen 5 5500's **16 MB L3 cache**).
  - Startup logs confirm `Development` runs live `StatsThread` (`STATS=1`), `DO_CHECK=1`, `DO_ENSURE=1`, `WinPixEventRuntime.dll` (`Emitting draw events for PIX profiling` on every draw call), `NVIDIA Aftermath` GPU breadcrumbs on 3 queues, `ChaosDD` (Chaos Debug Draw), `NiagaraDebuggerClient`, `StudioTelemetry`, `CSV_PROFILER`, and 21,301 tracked `RHIResources`.
  - `bUseUnity = false` compiles all ~140 `.cpp` files separately, preventing MSVC from inlining across translation units (`ACrowd`, `ATowerActor`, `FInstancePool`, `AArsenal`, `FGameData`).
- **Installed Engine vs Source Engine (verified against UE 5.9):**
  - The local UE 5.9 installation is an **Installed Build** (`Engine/Build/InstalledBuild.txt` is present) that ships prebuilt `UnrealGame-Win64-Shipping` libs (`TargetBuildEnvironment.Shared`, compiled without LTO/PGO and with `USE_LOGGING_IN_SHIPPING=0`, `ALLOW_CONSOLE_IN_SHIPPING=0`).
  - **Available TODAY (zero engine rebuild):** Package **`Shipping`** + set **`bUseUnity = true` for Shipping** in `WipeoutBuggy.Build.cs` (and test per-module `/GL` + `/LTCG` compatibility with Shared libs). This alone delivers the bulk of the win (**−2.0 to −3.5 ms Game, −1.5 to −2.5 ms Draw, −0.2 to −0.5 ms GPU**).
  - **Engine-wide LTO (`bAllowLTCG=true` / `bPreferThinLTO=true`) + PGO (`bPGOProfile` → `bPGOOptimize`) + `bUseLoggingInShipping=true`:** Requires `TargetBuildEnvironment.Unique`, which UBT rejects on an Installed Build — so full engine-wide LTO + PGO requires building UE 5.9 from GitHub source (~300 GB disk, one-time build). Expected extra gain on top of plain Shipping: **+8–15% CPU (−0.6 to −1.2 ms Game + Draw)**.
- **Compatibility audit for Shipping (every requirement verified in UE 5.9 engine source):**
  - **F1 test menu (`UTunePanel`)**: Pure C++ Slate + `IConsoleManager::FindConsoleVariable()->Set()`. **Works unchanged in Shipping.**
  - **F3 problem reports (`FProblems`)**: Pure C++ Slate + JSON + `FScreenshotRequest::RequestScreenshot()`. Verified `UGameViewportClient::ProcessScreenShots()` is **not** guarded by `!UE_BUILD_SHIPPING`. **Works unchanged in Shipping.**
  - **Saved files in `%LOCALAPPDATA%\WipeoutBuggy`**: `UTunePanel::File()` and `FSafeFile::Folder()` use `FPlatformProcess::UserSettingsDir()`. **Works unchanged in Shipping.**
  - **`-SpeedTest=`, `-DriveTest=`, `-RoundTest=`, `-MenuTest=`, `-TowerTest=`, `-WeaponTest=`**: `FCommandLine::Get()` + `FParse::Value()` + `FFileHelper::SaveStringToFile()` JSON reports + `PlayLog` (`Runs/*.jsonl`). **All work unchanged in Shipping.**
  - **`GGameThreadTime`, `GRenderThreadTime`, `RHIGetGPUFrameCycles()`**: Verified all three remain active in `UE_BUILD_SHIPPING`. **`SpeedTest` JSON timings work in Shipping.**
  - **Three tiny gaps to fix (~25 lines of C++):**
    1. `-ExecCmds="t.MaxFPS 0, r.VSync 0"` is skipped in `UnrealEngine.cpp` under `#if !(UE_BUILD_SHIPPING)`. **Fix:** In `ADriveGameMode::StartPlay()` under `#if UE_BUILD_SHIPPING`, parse `-ExecCmds=` and apply each `cvar value` directly via `IConsoleManager::Get().FindConsoleVariable()->Set(..., ECVF_SetByConsole)`.
    2. `RoundScreens.cpp` calls `Owner->ConsoleCommand(TEXT("quit"))`, which is disabled when `ALLOW_CONSOLE=0`. **Fix:** Call `FPlatformMisc::RequestExit(false)` directly.
    3. `UE_LOG` / `-abslog=` is compiled out (`NO_LOGGING=1`). **Fix:** Add a `-Shipping` flag to `Build.ps1` (shipping build for the player + optional companion `Development` build for automated log-error checking in `Version.ps1`), and optionally write `SpeedTest`/crash summaries to `-abslog=` via `FFileHelper` in Shipping so automated harnesses still see pass/fail/crash reasons.
- **Certainty:** High (95%).
- **Work & Risk:** Small (~1–2 hours code + ~30 min cook/package). Very low risk.
- **How to measure:** Package `Development` and `Shipping` from the exact same commit, run the 3-repeat packaged yardstick across `redwater_wave+crowd_400+crowd_700+merged_crowd`, and smoke-test F1, F3 screenshot, `%LOCALAPPDATA%` persistence, `-DriveTest`, `-RoundTest`, and `-SpeedTest`.

---

### 2. Replace VSM + WPO Invalidation Storms with Tuned CSM (Lead 5)
- **What's wrong today:** `DefaultEngine.ini` enables `r.Shadow.Virtual.Enable=1`, and UE 5.9's `ShadowQuality@3` pushes `ResolutionLodBiasDirectional=-1.5`, `SMRT.RayCountDirectional=8 × SamplesPerRayDirectional=4` (32 rays/px), and `MaxPhysicalPages=4096` (**623 MB VRAM** across physical page pool + HZB + tables).
  - Virtual Shadow Maps rely on static Nanite geometry keeping cached pages warm across frames. Here, **700 surfers + 45 towers + hundreds of weapon props + thousands of wind-swaying plants are non-Nanite meshes with World Position Offset (WPO)** (and `Crowd.cpp` explicitly sets `SetWorldPositionOffsetDisableDistance(0)`).
  - Every frame, WPO invalidates cached VSM pages across the entire combat arena. In `merged_crowd`, UE 5.9 logs:
    `LogRenderer: Warning: [VSM] Non-Nanite Marking Job Queue overflow. Performance may be affected.`
  - Every map has **one** shadow-casting directional sun and **zero** local dynamic shadow-casting lights — the textbook case where classic **3- or 4-cascade CSM** (`r.Shadow.Virtual.Enable=0`) outperforms VSM dramatically.
- **Fix to test (both options side-by-side):**
  - **Option A — Tuned CSM:** `r.Shadow.Virtual.Enable=0`, `r.Shadow.CSM.MaxCascades=3` (or `4`), `r.Shadow.MaxCSMResolution=2048` (or `4096`), `r.Shadow.DistanceScale=0.85`, `r.Shadow.CSM.TransitionScale=0.8`, `r.Shadow.RadiusThreshold=0.025`.
  - **Option B — Tuned VSM (fallback if side-by-side prefers VSM far shadows):** `r.Shadow.Virtual.ProjectionMethodDirectional=1` (PCSS 8 samples instead of 32-ray SMRT), `ResolutionLodBiasDirectional=0`, `NonNanite.IncludeInCoarsePages=0`, `Clipmap.WPODisableDistance.LodBias=1`, and finite WPO disable distances on plants/far props.
- **Estimated savings:** **−2.5 to −5.0 ms GPU**, **−1.5 to −3.5 ms Draw Thread**, **−550 MB VRAM** (Option A); **−1.5 to −3.0 ms GPU** (Option B).
- **Certainty:** High (90%) on speed; visual parity must be checked side-by-side.
- **Work & Risk:** Tiny (CVar/INI + F1 toggle, zero rebuild). Low–medium visual risk (check cascade seam & shimmer on Coast/Redwater/Dam).
- **How to measure:** `perf.sh CVARS=...` sweep across `crowd_700+merged_crowd+redwater_wave` + side-by-side 1080p screenshots.

---

### 3. Strip Wasted UE 5.9 `Ultra` (`@3`) Defaults & ~100 Unused Engine Plugins (Lead 5)
- **What's wrong today:** Because `Game/Config/DefaultScalability.ini` does not exist yet, selecting "Ultra" (`@3`) inherits Epic's photorealistic AAA defaults, and `WipeoutBuggy.uproject` leaves ~150 default-enabled engine plugins mounted in packaged builds:
  1. **TSR 200% (4K!) history at 1080p native:** `AntiAliasingQuality@3` forces `r.TSR.History.ScreenPercentage=200` + `UpdateQuality=3` + `RejectionAntiAliasingQuality=2`, consuming **179 MB VRAM** (`TSR.History.Color` 127.5 MB + `Metadata` 31.9 MB + `Guide` 19.3 MB) and **~2.8 ms GPU**. At native 1080p (`r.ScreenPercentage=100`), setting `r.TSR.History.ScreenPercentage=100` + `UpdateQuality=2` (or `1`) saves **~1.4–1.8 ms GPU** and ~120 MB VRAM with virtually indistinguishable side-by-side image quality.
  2. **64-bit FP16 scene color:** `EffectsQuality@3` sets `r.SceneColorFormat=4` (`PF_FloatRGBA`), doubling framebuffer bandwidth over 32-bit `r.SceneColorFormat=3` (`PF_FloatR11G11B10`) with zero visible difference in SDR. Saves **~0.4–0.8 ms GPU**.
  3. **Unused rendering subsystems left enabled at `@3`:**
     - `r.VolumetricFog=1` (`GridPixelSize=8`, `GridSizeZ=128`) — maps only use flat `ExponentialHeightFog` (`Sea haze`).
     - `r.DistanceFieldShadowing=1`, `r.DistanceFieldAO=1` (while `r.GenerateMeshDistanceFields=False`), `r.Lumen.DiffuseIndirect.Allow=1`, `r.Lumen.Reflections.Allow=1` (while GI=0 / Refl=0), `r.CapsuleShadows=1`, `r.VolumetricCloud=1`, `r.HeterogeneousVolumes.Allowed=1`, `r.AnisotropicMaterials=1`, `r.Refraction.Blur=1`, `r.TranslucencyLightingVolume.Dim=64`, `r.MotionBlurQuality=4`, `r.DepthOfFieldQuality=2`, `r.LensFlareQuality=2`, `r.SceneColorFringeQuality=1`.
     - `r.VRS.EnableSoftware=1` + `r.VRS.ContrastAdaptiveShading=1` (runs a full-screen compute pass every frame — measure off vs hardware VRS on RTX 4060).
     - `r.AmbientOcclusionMaxQuality=100` / `Levels=-1` (test `Levels=2`, `MipLevelFactor=0.5`, `r.AmbientOcclusion.Compute=1` — saves ~0.3–0.5 ms GPU while keeping contact shading).
     - `r.Water.SingleLayer.Reflection=3` runs full-res SSR (`r.SSR.Quality=3`, `DownsampleFactor=1`) across the entire sea; test `r.SSR.Quality=2` / `HalfResSceneColor=1` or `DownsampleFactor=2` side-by-side on Coast.
     - `r.Streaming.PoolSize=1000` (too tight for 8 GB RTX 4060 when non-transient resources already hit 2,080 MB — raise to 2500–3000 MB to prevent texture streaming thrash).
  4. **~100+ unused engine plugins mounted in packaged builds:** Startup logs show `Niagara`, `Cascade` (allocates **56 MB** `FParticleState*` GPU buffers even though zero Cascade/Niagara particles exist!), `HairStrands`, `PCG`, `Metasound`, `ChaosCloth`, `ChaosVD`, `OnlineSubsystemNull` (spins up `libcurl` + `WinSock` + `FCurlMultiPollEventLoopHttpThread`!), `NNEDenoiser`, `NNERuntimeORT` (`DirectML.dll`), `ControlRig`, `IKRig`, `Water`, `Landmass`, `MediaPlate`, `WmfMedia`, `WebMMedia`, `CommonUI`, `AndroidFileServer`, `RenderDocPlugin`, `PixWinPlugin`, `StudioTelemetry` all mounting at boot. Explicitly setting `"Enabled": false` for unused plugins in `WipeoutBuggy.uproject` cuts background threads, UObject count (faster GC), startup time, and ~70+ MB VRAM.
- **Estimated savings:** **−2.5 to −4.0 ms GPU**, **−0.5 to −1.5 ms Draw**, **−0.5 to −1.5 ms Game**, **−250+ MB VRAM**.
- **Certainty:** High (90%).
- **Work & Risk:** Small (`DefaultScalability.ini`, `DefaultEngine.ini`, `WipeoutBuggy.uproject`, plus F1 controls). Low risk.
- **How to measure:** Individual and combined `perf.sh CVARS=...` runs + side-by-side screenshots + startup log resource audit.

---

### 4. Stop Per-Frame ISM Render Proxy Rebuilds (`bMarkRenderStateDirty = false`) & Instance Standing Tower Art
- **What's wrong today (on `next`):** `FInstancePool::End()` (`Game/Source/WipeoutBuggy/InstancePool.cpp:53`) calls `Mesh->BatchUpdateInstancesTransforms(0, Now, Before, true, true, true)`. Passing `bMarkRenderStateDirty = true` destroys and recreates the entire `FStaticMeshSceneProxy` + GPUScene registration + VSM cache for every active `UInstancedStaticMeshComponent` (surfers, weapon props, shots, puffs, birds, floaters) **every single frame**. Meanwhile, standard towers spawn up to 51 separate `Movable` `UStaticMeshComponent`s per tower (~2,000–4,000 draw calls at 35–45 towers).
- **Status:** `perf-graphics` (`7d91f875`) already implements `FInstancePool::bRebuild = false` (measured −1.3 to −1.5 ms in `unreal_and_unnamed` immediately on the bench!), and `perf-towers` (`fa9ca0f4`, `e93ad18b`, `e23a55dc`) already instances standing tower pieces in `FTowerArt` and eliminates `FMergedArt` proxy rebuilds.
- **Estimated savings (when merged into `next`):** **−2.0 to −4.0 ms Draw Thread**, **−1.0 to −2.0 ms Game Thread**.
- **Certainty:** Very High (95%).
- **Work & Risk:** Already built on sibling branches — coordinate, do not duplicate; verify `SetCustomData` dirty upload stays in sync when `bMarkRenderStateDirty = false`.
- **How to measure:** ABBA toggle (`Rebuild`) + `perf.sh` on `crowd_700+towers_35+merged_crowd`.

---

### 5. Decoupled 60 Hz World Simulation with Smooth Interpolation (Lead 2 — *Cloud Thread's*)
- **What's wrong today:** `ARoundGame::Tick` executes the entire combat simulation (`Crowd::Advance`, 45× `Tower::Think`, `Arsenal::Advance`, `FMax`, `FShore`, `Handbags`, `Chests`, `Finds`, `Surprises`, `Waters`, `Tornadoes`, `Endless`, `Effects`) on **every rendered frame**, while Chaos car physics already runs decoupled at a fixed 120 Hz (`bTickPhysicsAsync=True`, `AsyncFixedTimeStepSize=0.008333`). At 300–500 fps, running full round simulation every frame is impossible on a single core.
- **How 60 Hz (16.67 ms fixed step) behaves and where players would notice:**
  - **60 Hz + per-render-frame interpolation:** Imperceptible for surfers (3–8 m/s = 5–13 cm/step), towers, and weapons, while car driving, camera, and input remain at full 144–500 Hz. **30 Hz is not recommended** because ~33 ms quantization becomes noticeable on car-ram hits, knockbacks, and fast bounces.
  - **Three critical implementation details:**
    1. **1% low trap:** If all 700 surfers + 45 towers + 6 weapons still run in a single burst on the sim frame, non-sim frames drop to ~1 ms while sim frames stay ~4–6 ms — so **1% low does NOT improve** unless the 60 Hz sim is either staggered across render frames or run on a worker thread (Idea #8).
    2. **Motion vectors (`Before` transform):** `FInstancePool::Add(Now, Before)` must pass the **previous rendered** interpolated transform (not the previous 60 Hz sim step), otherwise TSR/DLSS sees alternating zero/jump velocities and ghosts or blurs.
    3. **Fast projectiles & car ramming:** Bouncing projectiles (`Pinball`, `Boomerang`) need interpolated draw positions; ramming stays crisp at 60 Hz.
- **Estimated savings:** **−1.5 to −2.5 ms Game Thread avg at 144 fps** (and **−3.0 to −4.5 ms headroom at 300–500 fps**); **−1.5 to −2.5 ms on 1% lows** only when paired with staggering or off-thread execution.
- **Certainty:** High (85%) for avg FPS; Medium–High for 1% lows.
- **Work & Risk:** Medium–Large / Medium risk. *(Assigned to the cloud thread — kept here for ranking & stacking math only; not built on `perf-free`.)*
- **How to measure:** `perf.sh` on `crowd_700+merged_crowd` checking both `avg_ms` and `low_1_ms`, plus high-FPS capture verifying zero TSR ghosting and identical ram/weapon feel.

---

### 6. Eliminate 1%-Low & Worst-Frame Stalls (Preload, PSO Cache, GC, Substep Spiral) (Lead 5)
- **What's wrong today:** In packaged `Crowd_700`, the GPU worst frame is **9.9 ms** (101 fps), yet total frame worst spikes to **63.0 ms** (`game_worst_ms: 64.6 ms`, `draw_worst_ms: 51.1 ms`) and 1% low plunges from 104 fps to 60 fps. Logs expose four direct causes:
  1. **Mid-combat synchronous `FlushAsyncLoading`:** Packaged yardstick logs show `FlushAsyncLoading` firing **6 times during `redwater_wave`** and again during `Crowd_400`, `Crowd_700`, and `merged_crowd` (plus ~40 missing-LOD `SkipPackage` lookups like `Hunter_3`, `Kite_3`, `Van*_1..3`, `King*_1..3`, `RT_Tilt_X`). Each flush stalls the Game Thread for 5–40 ms. (`perf-rest` fixed `RoundPreload` via `AssetRegistry`; we should audit all remaining runtime `LoadObject` / `TryLoad` calls so zero `FlushAsyncLoading` occur mid-wave.)
  2. **PSO compilation hitches:** Packaged startup logs report `r.D3D12.PSO.DiskCache=0`, `Could not open FPipelineCacheFile: .../WipeoutBuggy_PCD3D_SM6.stable.upipelinecache`, and **40+ `PSOPrecacheState: Missed`** hitches on first draw. Enabling `r.D3D12.PSO.DiskCache=1`, `r.D3D12.PSO.DriverOptimizedDiskCache=1`, and capturing/bundling a `.stable.upipelinecache` removes first-use Draw Thread hitches.
  3. **Periodic Garbage Collection spikes:** `gc.TimeBetweenPurgingPendingKillObjects=61.1` with `gc.ActorClusteringEnabled=0` and `gc.AssetClustreringEnabled=0` triggers multi-ten-ms stalls mid-wave. Enabling clustering, extending the timer during combat (e.g. `180` s), and running clean GC during wave breaks/pauses/map loads removes mid-wave GC hitches.
  4. **Substep spiral of death (`RoundGame.cpp:298`):** `Steps = Clamp(CeilToInt(Dt / 0.034f), 1, 4)` turns any single >34 ms hitch into a 2×–4× `Fight()` cascade on the next frame (visible in `game_parts_slowest_1_ms` where every combat bucket jumps 2.5×–3×).
- **Estimated savings:** **−4.0 to −10.0 ms on 1% low**, **−30 to −50 ms on worst-frame spikes** (Game + Draw).
- **Certainty:** High (90%).
- **Work & Risk:** Small / Very Low risk.
- **How to measure:** Yardstick `low_1_fps` and `worst_ms`, plus verifying zero `FlushAsyncLoading` and zero `PSOPrecacheState: Missed` during measured scenes, plus `.utrace` inspection of worst frames.

---

### 7. GPU Upscaling + Optional Frame Generation: NVIDIA DLSS 4 / Streamline & AMD FSR 3.1 / FSR 4 (Lead 4)
- **What UE 5.9 brings out of the box (verified in the local UE 5.9 install):**
  - **Built-in:** **TSR**, **TAA / FXAA / MSAA**, and **`Engine/Plugins/Runtime/Nvidia/Reflex` (v1.6)** (currently disabled; enabling gives low-latency frame pacing on NVIDIA GPUs with zero external downloads).
  - **Not built-in (require external vendor plugins — nothing downloaded or installed yet):**
    1. **NVIDIA DLSS 4 / Streamline UE 5.9 Plugin** (from NVIDIA Developer Portal): provides **DLSS Super Resolution** (Quality 67% / Balanced 58% / Performance 50%), **DLAA** (native 100% Tensor Core AA), **DLSS Frame Generation (RTX 40-series, ~1.8× FPS)**, **Multi-Frame Generation (RTX 50-series)**, and **Reflex**.
    2. **AMD FidelityFX FSR 4 / FSR 3.1 UE 5.9 Plugin** (from GPUOpen): unified plugin providing ML **FSR 4** (on supported AMD GPUs) with automatic analytical **FSR 3.1** fallback on **all GPUs** (NVIDIA RTX/GTX, AMD, Intel) + **FSR 3.1 Frame Generation** + **Anti-Lag 2**.
- **Licensing & Public-Repo Requirements (critical because this repo is public):**
  - **AMD FSR 3.1 / FSR 4 Plugin:** **MIT License.** Source and integration can live openly in a public GitHub repo (keep AMD's MIT license & copyright notice) and ship royalty-free in any build.
  - **NVIDIA DLSS / Streamline Plugin:** **Split license — CANNOT commit raw plugin/DLLs to a public GitHub repo.** While the `NVIDIA-RTX/Streamline` framework glue is MIT, the official NVIDIA DLSS UE plugin and signed NGX/DLSS/DLSS-G binaries are under NVIDIA's proprietary DLSS/GameWorks EULA: **redistribution inside packaged game builds is permitted**, but **re-hosting raw SDK/plugin files in a public repo is not**.
    - **Clean architecture:** Add `Game/Plugins/DLSS` and `Game/Plugins/Streamline` to `.gitignore`, download locally on release machines, and wrap C++ integration in `#if WITH_DLSS` / runtime `FModuleManager::IsModuleLoaded()` checks so public clones build cleanly without it.
- **Technical notes:**
  - Only one native Frame Generation plugin (DLSS-G or FSR-FG) can claim the DX12 swapchain at a time; switching requires a clean restart (or boot-time CVar selection).
  - Slate HUD must render on the UIless/post-FG path (handled by both plugins' UE5 integrations) to avoid HUD ghosting.
  - Frame Generation multiplies smooth base FPS (e.g. 160–250 real fps → **280–450+ displayed fps**) with Reflex/Anti-Lag keeping latency low, but does **not** mask real CPU 1%-low stalls — so Ideas #1–#6 come first.
- **Estimated savings:**
  - **DLAA (native 1080p):** replaces 2.8 ms TSR with ~1.0 ms Tensor Core AA (**−1.6 to −1.9 ms GPU**, better clarity).
  - **DLSS Quality (67% internal res) on RTX 4060:** replaces TSR and cuts base-pass/water/shadow/overdraw pixel shading by ~55% (**−3.5 to −6.0 ms GPU**, typically sharper than 1080p TSR).
  - **FSR 3.1 Quality (67%, MIT, all GPUs):** **−2.5 to −4.5 ms GPU**.
  - **Optional DLSS-G / FSR-FG in Settings > Picture:** **×1.7–1.9 displayed FPS**.
- **Certainty:** High (90%).
- **Work & Risk:** Medium (plugin setup + Settings & F1 options + swapchain/UI check). Low risk as an optional setting.
- **How to measure:** Yardstick GPU ms (`gpu_avg_ms`, `gpu_low_1_ms`), side-by-side 1080p PNG comparison (TSR vs DLAA vs DLSS Quality vs FSR 3.1 Quality), and PresentMon for Frame Gen presented FPS and frame pacing.

---

### 8. Parallelize Combat Simulation & Transform Packing Across 6 Cores / 12 Threads (Lead 3)
- **What's wrong today:** Only `ASea::Step()` uses a worker task. All 700 surfers' `Advance()` (0.84–1.54 ms avg, 2.2–4.9 ms 1% low), 700 surfers' `Draw()` transform/custom-data math (0.63–1.28 ms avg), 45 towers' `Think()` targeting (0.88 ms avg, 2.8–3.0 ms 1% low), and 45 towers' `Animate()` (1.41 ms avg, 2.7–3.9 ms 1% low) run serially on 1 of 12 hardware threads.
- **Safe parallel architecture (zero UObject touches on worker threads):**
  1. **Parallel `ACrowd::Draw`:** Split `Surfers` into chunks with `ParallelFor` to compute `FTransform`, `Was`, LOD index, and 9 custom floats into flat pre-sized output slots (pure math, zero UE API calls), then append into `FInstancePool` arrays on Game Thread.
  2. **Two-phase parallel `ACrowd::Advance`:** Worker threads read `Surfers`, `FCrowdCells`, `WalkGrid`, and pre-cached `Heights` to compute separation (`Away`), steering, next position, and clip progress into a per-surfer `FMoveOut` buffer (flagging any uncached ground cell for GT trace). Game Thread commits positions, damage, deaths, spawns, and sounds deterministically in order (< 0.15 ms).
  3. **Two-phase parallel `ATowerActor::Think` & `FTowerArt` transforms:** Worker threads run the 45 independent spatial `Near()` target searches + priority scoring and compute moving-part matrices; Game Thread fires shots, applies damage, and uploads pools.
  4. **Renderer thread parallelism:** Audit `r.ParallelBasePass=1`, `r.ParallelShadows=1`, `r.ParallelVelocity=1`, `r.ParallelTranslucency=1`, `r.RDG.ParallelExecute=1`, `r.OneFrameThreadLag=1`.
- **Estimated savings:** **−1.2 to −2.5 ms Game Thread avg**, **−2.5 to −5.0 ms 1% low** in `crowd_700` (even larger at `crowd_1000`/`crowd_1500`); **−0.5 to −1.0 ms Draw** if any parallel RDG/pass flags are suboptimal.
- **Certainty:** High (85%).
- **Work & Risk:** Medium / Medium risk (wait for Lead 2 and `perf-towers`/`perf-rest` to land first to avoid merge churn; verify bit-for-bit determinism).
- **How to measure:** `perf.sh` on `crowd_700+crowd_1000+crowd_1500` + Unreal Insights CPU core utilization + deterministic replay diff.

---

### 9. Fix PR 210's `merged_crowd` Overdraw & Shadow Storm
- **What's wrong today:** `merged_crowd` is the slowest scene (**72–80 fps**, **13.5 ms GPU**, **13.9 ms Draw**), having regressed by **+3.4 ms GPU** and **+2.8 ms Draw** in PR 210 (`9187968a`).
  - `data/rules.csv` sets `ViewShowLast = 1.5`, making `FWeaponShow::Part()` return **1.25×** for merged weapons: every `AFxStrips` quad and `AFxField` puff scales to **1.56× screen area** (overdraw!), burst counts rise +25%, and dithered `BLEND_MASKED` + `two_sided` weapon props cover up to 55–60% of the screen (`ViewMostLate=0.55`, `ViewPictureLate=0.6`) while casting non-Nanite WPO shadows (causing the VSM job-queue overflow).
  - Separately, `M_Crowd`, `M_Prop`, and `M_Merged` all use `BLEND_MASKED` (disabling Hardware Early-Z across 1M–3M triangles) and `M_Prop`/`M_Merged` force `two_sided=True`.
- **Status:** `perf-graphics` is already profiling PR 210 (`CalmGrow`, `ShowCap`, `SkipLowFade`, `WeaponShadows`) and has updated material import scripts (`2a810b14`). Coordinate rather than duplicate.
- **Estimated savings:** **−2.5 to −4.5 ms GPU** and **−1.5 to −2.5 ms Draw** in `merged_crowd`; **−1.0 to −2.0 ms GPU** in `crowd_700`.
- **Certainty:** High (85%).
- **Work & Risk:** Small–Medium / Low risk.
- **How to measure:** `perf.sh` on `merged_crowd+crowd_700` + side-by-side screenshots.

---

### 10. Wildcard: Forward Shading (`r.ForwardShading=1`) + Hardware MSAA
- **Why consider it:** Wipeout Buggy uses zero Lumen GI, zero Lumen Reflections, zero static lightmaps, zero distance fields, and exactly **one** DirectionalLight + one SkyLight. Deferred Shading pays full GBuffer write/read bandwidth plus TSR (2.8 ms) every frame largely for features the game turned off.
- **Why it is ranked #10 (do NOT build unless #1–#9 fall short):**
  - `r.ForwardShading=1` **disables Nanite** across all map geometry (Coast 2.34M tris, Redwater 1.16M tris, Dam 2.80M tris, Salt Rush 3.56M tris), requiring LOD chains for all map meshes.
  - Alters `SingleLayerWater` and `PostProcessVolume` SSAO behavior and requires a full shader recompile.
- **Estimated savings:** **−2.0 to −3.5 ms GPU**, **−0.5 to −1.0 ms Draw** (net of losing Nanite must be measured carefully).
- **Certainty:** Low–Medium (45%).
- **Work & Risk:** Large / High risk.
- **How to measure:** Isolated experimental branch comparing GPU ms and side-by-side visuals on Coast/Redwater/Dam only if needed after #1–#9.

---

## Combined Stacking Math — Where This Takes Us

Estimates are conservative and non-linear (some GPU/CPU gains overlap, so combined totals are discounted):

| Stage | `crowd_700` (Game / Draw / GPU ms → FPS) | `merged_crowd` (Game / Draw / GPU ms → FPS) | Worst 1% Low FPS |
|---|---|---|---|
| **Today (Packed `Development`, Ultra)** | 8.9 / 9.6 / 8.6 → **~104 fps** | 6.6 / 13.9 / 13.5 → **~72 fps** | **51–60 fps** |
| **After #1 (Shipping + Unity) + #2 (CSM/VSM) + #3 (UE 5.9 defaults) + #6 (stalls)** | ~4.8 / ~4.8 / ~4.2 → **~200 fps** | ~4.2 / ~6.5 / ~6.8 → **~145 fps** | **~120–150 fps** |
| **+ #4 (ISM/Tower art from `perf-towers`/`perf-graphics`) + #9 (PR 210 fix)** | ~3.0 / ~3.2 / ~3.6 → **~275 fps** | ~3.0 / ~4.0 / ~4.2 → **~235 fps** | **~165–200 fps** |
| **+ #5 (Cloud's 60 Hz sim) + #8 (6-core parallelism)** | **~1.8 / ~2.8 / ~3.6 → ~275–330 fps** | **~1.8 / ~3.5 / ~4.2 → ~235–280 fps** | **~190–240 fps** |
| **+ #7 (DLSS Quality / FSR 3.1 Quality + optional Frame Gen)** | **~1.8 / ~2.6 / ~2.2 → ~380+ real fps** *(500+ with FG)* | **~1.8 / ~3.0 / ~2.5 → ~330+ real fps** *(500+ with FG)* | **> 220 real fps** |

---

## Immediate Action Plan (Zero Big Rebuilds, No Collisions)

1. **Settings & CVar Bench Sweep (`perf-free`, as soon as the desktop release finishes):** Test #2 (CSM vs VSM PCSS) and #3 (TSR 200%→100%, `SceneColorFormat=3`, `VolumetricFog=0`, VRS, SSAO, Water SSR, `Streaming.PoolSize`, PSO disk cache) via `perf.sh CVARS=...`, commit verified wins to `DefaultEngine.ini` / `DefaultScalability.ini` + F1 toggles, and disable unused engine plugins in `WipeoutBuggy.uproject`.
2. **Shipping Build (`perf-free`, waiting on go-ahead so it doesn't collide with the desktop release):** Add the ~25-line Shipping compatibility patch (`-ExecCmds=` CVar parser, `RequestExit` quit, `-Shipping` flag in `Build.ps1`, `bUseUnity=true` for Shipping), pack a Shipping build in the perf folder, verify F1 / F3 / saves / tests, and measure `Development` vs `Shipping` on the 3-repeat yardstick.
3. **Wait for coordination before any big C++ refactor** on #8 (multithreading) or #7 (installing NVIDIA/AMD plugins).

---

# Round 2 Progress & Round 3 Master Ranking — Breaking Through 300–500 FPS (24 December)

All six agents (`perf-free` R1+R2, `perf-graphics` R1+R2, `perf-towers`, `perf-lab`, `perf-rest`, and the cloud's 60 Hz `FightBeat`) are now unified on **`perf-all`**.

## First Measured Jump on Unified `perf-all` (Editor `Development` Bench — *Before* `FightBeat` 60 Hz & *Before* `Shipping`)

Measured on `perf-all` @ `6df94971` (1920×1080 Ultra, Editor `-game` + `-SpeedCsv` X-ray):

| Scene (Editor Dev bench) | `next` Baseline | `perf-all` (`6df94971`) | Delta (Before `FightBeat` & `Shipping`) | Draw Calls / Tris |
|---|---:|---:|---:|---:|
| **`merged_crowd`** (6 merged weapons, 450 surfers, 8 towers) | 73.5 fps (G 9.1 / D 12.5 / GPU 12.8 ms) | **130.4 fps** (1% **90.4**) — G 6.1 / D 7.7 / GPU 6.8 ms | **+77% FPS** (G −3.0, D −4.8, **GPU −6.0 ms**) | 605 DC / 464k tris |
| **`crowd_700`** (700 surfers, 45 towers) | 62.6 fps (G 16.0 / D 9.4 / GPU 8.8 ms) | **123.5 fps** (1% **65.5**) — G 7.7 / D 7.6 / GPU 7.0 ms | **+97% FPS** (**G −8.3**, D −1.8, GPU −1.8 ms) | 1,812 DC / 470k tris |
| **`towers_35`** (35 finished towers, 247 surfers) | 85.9 fps (G 11.6 / D 8.4 / GPU 9.3 ms) | **110.8 fps** (1% **58.3**) — G 6.2 / D 8.9 / GPU 7.5 ms | **+29% FPS** (G −5.4, D +0.5, GPU −1.8 ms) | **2,190 DC** / 689k tris |

### What the X-Ray Just Proved (Where Every Remaining Millisecond Lives)

Our own game C++ is already fast (`TickActors = 2.19–3.15 ms`; `surfers_draw = 0.22–0.26 ms`, `towers_move_parts = 0.19–0.24 ms`, `splashes_and_dust = 0.08 ms`, `minimap = 0.06–0.11 ms`). The remaining bottleneck to 300–500 fps is **no longer gameplay loops** — it is **Render Thread submission/occlusion overhead, draw-call multiplication, VSM shadows, and Development/Editor build overhead**:

- **Render Thread (`7.6–8.9 ms` in Editor Dev):**
  - `RenderOther` + `RenderThreadOther` + `RDG*` = **`3.79–4.39 ms`** (largely Development `STATS`/`CSV`/`RDG_ENABLE_DEBUG`/`DO_CHECK`/Editor overhead — stripped by `Shipping`).
  - **`EventWait/Visibility` = `1.27–1.79 ms`** + `InitViews_Scene` = `0.16–0.25 ms` (hardware occlusion query readbacks & primitive visibility!).
  - **`RenderShadows` = `0.67–0.75 ms`** (still running VSM!).
- **Draw Calls per Frame (`2,190` in `towers_35`, `1,812` in `crowd_700` vs only `605` in `merged_crowd`):**
  - **`BeginOcclusionTests` = `818.5 DC` (max 1,679!)** in `towers_35` and **`446.0 DC`** in `crowd_700` — the single largest draw-call pass!
  - **`Basepass` = `460.6 DC`**, **`Prepass` = `385.4 DC`**, **`ShadowDepths` = `332.2 DC`** in `towers_35` — caused by `FTowerArt` splitting ~250 unique tower piece meshes across 100 m × 100 m cells (`(Mesh, Lod, CellX, CellY)`), producing 400–600 1-to-2-instance ISMCs, plus `ATankActor` (51 movable components) and `ABuggyPawn` (29 materials = 69 DC).
  - **`RenderVelocities` = `207.5 DC`** (`crowd_700`) / **`158.8 DC`** (`merged_crowd`) — separate depth-velocity pass because `r.VelocityOutputPass=0` (default).
- **Game Thread (`6.1–7.7 ms` in Editor Dev):**
  - **`EndOfFrameUpdates` = `1.61 ms` avg (`7.88 ms` max)** in `crowd_700` and **`1.17 ms` (`10.08 ms` max)** in `towers_35`.
  - **`UI` = `0.58–0.74 ms` avg (`19.86 ms` max spike in `towers_35` Frame 998)**.
  - **`Physics` + `SyncBodies` = `0.52 ms` GT + `0.39–0.70 ms` Workers (spiking `12–25 ms` on workers!)**.
  - Stray `FlushAsyncLoading` (`2.98 ms` in `merged_crowd` Frame 228).
- **GPU (`6.8–7.5 ms` on RTX 4060 at 1080p Ultra):**
  - `BasePass + Prepass + Nanite` = **`2.18–2.99 ms`** (`Basepass` 0.81–1.04, `Prepass` 0.38–0.68, `NaniteVisBuffer` 0.38–0.39, `NaniteBasePass` 0.31–0.58).
  - `Shadows` = **`1.27–1.62 ms`** (`ShadowDepths` 0.90–1.10, `ShadowProjection` 0.35–0.52 — still VSM!).
  - `TSR` = **`0.96–1.00 ms`** (down from 2.8 ms after our Round 1 `100%` history!).
  - `RenderVelocities` = **`0.16–0.35 ms`**, `BeginOcclusionTests` = **`0.16–0.36 ms`**, `SSAO` = **`0.21 ms`**, `SingleLayerWater` = **`0.32–0.40 ms`**.

---

## Round 3 Master Ranking — Directing All Five Agents Toward 300–500 FPS

*Decided OUT by owner/coordinator (not ranked): NVIDIA DLSS (no official UE 5.9 plugin), Frame Generation (adds latency), Forward Shading (loses Nanite/look), flat far surfer billboards (LOD 3 is already 352 tris).*

| Rank | Idea & X-Ray Proof | Target Thread(s) & Est. Savings | Certainty | Work / Risk | Owner |
|---:|---|---|---|---|---|
| **1** | **Packaged `Shipping` build of unified `perf-all`** *(packaging `61c1de96` now — strips the `3.8–4.4 ms` `RenderOther`/RDG/stats/checks/Editor wall + cuts binary 367→186 MB for 16 MB L3)* | **Draw:** −2.5 to −4.0 ms<br>**Game:** −2.0 to −3.5 ms (1% low −4 to −8 ms)<br>**GPU:** −0.3 to −0.5 ms | **Very High (95%)** | **In progress / Very Low** | **`perf-free`** (building now) |
| **2** | **Eliminate the 818-DC Hardware Occlusion Query storm & `1.78 ms` `EventWait/Visibility` stall** *(test `r.AllowOcclusionQueries=0` vs `r.HZBOcclusion=1` + `r.InstanceCulling.OcclusionCull=1` in ABBA; commit winner to `DefaultEngine.ini`)* | **Draw:** −1.0 to −1.8 ms<br>**GPU:** −0.25 to −0.36 ms<br>**Draw Calls:** −446 to −818 DC | **Very High (92%)** | **Tiny / Low** *(verify occluded buildings/hills don't raise BasePass)* | **`perf-lab`** (ABBA) + **`perf-free`** (INI default) |
| **3** | **Stop `FTowerArt` 100 m cell-splitting & merge non-moving tower/tank pieces** *(1 ISMC per `(Mesh, Lod)` instead of per `(Mesh, Lod, CellX, CellY)`, hide empty pools, mark non-moving pools `Static`/`bReceivesDecals=false`; then merge non-moving pieces per tower in `export_round.py` & `ATankActor`)* | **Draw:** −1.5 to −2.8 ms (`towers_35`, `crowd_700`)<br>**Game (`EndOfFrameUpdates`):** −0.8 to −1.3 ms<br>**Draw Calls:** `2,190` → `< 450` (−80%!) | **Very High (92%)** | **Small** *(drop cell split + hide empty)* → **Med** *(merge static pieces at export)* / **Low** | **`perf-towers`** *(drop cell split now; export merge next)* |
| **4** | **Switch default shadows from VSM to Tuned CSM (or VSM PCSS + tighter `CrowdShadows`)** *(X-ray shows VSM still costs `1.27–1.62 ms` GPU + `0.75–0.84 ms` RT + `350` DC; also cap 3-LOD enemies so they don't cast infinite-distance shadows)* | **GPU:** −0.7 to −1.2 ms<br>**Draw:** −0.4 to −0.6 ms<br>**Draw Calls:** −150 to −250 DC<br>**VRAM:** −550 MB | **High (90%)** | **Tiny / Low–Med** *(side-by-side shadow check)* | **`perf-graphics`** + **`perf-lab`** (ABBA) |
| **5** | **Not worth it, see [speed-light-and-shadows.md](speed-light-and-shadows.md), "Recording movement in the main step".** The idea was: **Fold separate 207-DC `RenderVelocities` pass into BasePass (`r.VelocityOutputPass=1`) & tune `r.EarlyZPass=1`** *(X-ray shows `Prepass` 285–385 DC / 0.38–0.68 ms + `RenderVelocities` 159–208 DC / 0.29–0.35 ms; requires boot-time `DefaultEngine.ini` + shader check with `M_Crowd`/`SingleLayerWater`)* | **GPU:** −0.5 to −0.9 ms<br>**Draw:** −0.3 to −0.6 ms<br>**Draw Calls:** −400 to −550 DC | **High (85%)** | **Small / Low–Med** *(check TSR velocity & overdraw with `EarlyZPass=1`)* | **`perf-free`** + **`perf-graphics`** |
| **6** | **Re-import opaque non-2S `M_Crowd`/`M_Prop`/`M_Merged` & water reflection downsample** *(re-import `perf-graphics`'s `ShadowReplace` / opaque shaders + test `r.Water.SingleLayer.Reflection.DownsampleFactor=2` + `RefractionDownsampleFactor=2`)* | **GPU:** −0.6 to −1.2 ms *(BasePass + Prepass + Water)* | **High (85%)** | **Small / Low** *(needs art/shader re-import)* | **`perf-graphics`** (flag when ready for import) |
| **7** | **Kill remaining 1%-low spikes & new-map regressions** *(find & preload `merged_crowd` Frame 228 `FlushAsyncLoading 2.98 ms`; fix `UI 19.86 ms` spike & 0.7 ms/frame Slate repaint via 60 Hz HUD/text caching; fix `CornTrick.cpp:313` O(N) `FindByPredicate` -> `Crowd().Find(Id)` and `SkiTrick.cpp:313` `bMarkRenderStateDirty=true` -> `FInstancePool::bRebuild`; sleep idle knock physics bodies)* | **Game (1% low / worst):** −3 to −15 ms<br>**Game (avg):** −0.4 to −0.7 ms (`UI` + `Physics`) | **High (88%)** | **Small / Very Low** | **`perf-rest`** *(preload, `CornTrick`, `SkiTrick`, physics)* + **`perf-free`** *(UI repaint cache)* |
| **8** | **Optional smaller inner picture (`r.ScreenPercentage` 67–77% TSR) in Settings > Picture** *(already wired live in F1 as `EngScreenPct`; cuts BasePass + Prepass + Nanite + SSAO + Water + PostProcess by ~40% on GPU, slightly softer)* | **GPU:** −1.6 to −2.4 ms *(pushes RTX 4060 from ~4.5 ms → ~2.3–2.8 ms = **350–430 fps**!)* | **Very High (95%)** | **Tiny / Very Low** *(optional player setting)* | **`perf-free`** |
| **9** | **6-Core Parallelism for `CrowdFast::StepCrowd`, `Crowd::Draw`, and `Tower::Think`** *(eliminates the 60 Hz `FightBeat` sim-frame sawtooth on 1% lows once frame time drops below 4 ms, and keeps 1,000–1,500 surfers above 144 fps 1% low)* | **Game (1% low):** −1.5 to −3.0 ms<br>**Game (avg):** −0.5 to −1.0 ms | **High (85%)** | **Medium / Medium** | **`perf-rest`** (crowd) + **`perf-towers`** (towers) |
| **10** | **Engine-wide LTO + PGO (Source-built UE 5.9 Shipping) & Hero Buggy 29-material atlas** *(final CPU/RT +8–15% multiplier + cuts Buggy 69→12 DC every frame)* | **Game + Draw:** −0.5 to −1.0 ms<br>**Draw Calls:** −55 DC/frame | **High (85%)** | **Large (UE source build) / Low** | **`perf-free`** (LTO/PGO) + art (Buggy) |

### Note on Far-Enemy Logic LOD (Checked Against Gameplay Invariance)
- **Camera-based enemy AI throttling is ruled out** because who gets hit, who dies, and wave outcomes must never depend on where the player looks.
- **Distance-from-(car, towers, tank) logic LOD** (purely gameplay-state driven, zero camera dependency) is safe in principle, *but* after `FightBeat` (60 Hz) + `CrowdFast`, `surfers_walk` is already down to **0.52–0.72 ms** avg (and 1 in 4–6 frames at 250–350 fps!). Parallelizing `CrowdFast` (#9) gives bigger 1%-low protection with zero determinism risk.

### Cross-Agent Findings Logged for `perf-rest` / `perf-towers`
- **`Game/Source/WipeoutBuggy/CornTrick.cpp:313`:** Linear O(N) `Surfers.FindByPredicate` inside loop — replace with O(1) `Crowd().Find(Id)`.
- **`Game/Source/WipeoutBuggy/SkiTrick.cpp:313`:** `Chairs->BatchUpdateInstancesTransforms(0, Hang, true, true)` hardcodes `bMarkRenderStateDirty = true` every frame — wire to `FInstancePool::bRebuild` (`!bRebuild` fast-path) so Ski map doesn't rebuild chairlift render proxy every frame.
- **`Game/Source/WipeoutBuggy/TowerArt.cpp`:** Removing the 100 m `(CellX, CellY)` split (relying on UE 5.9 GPUScene per-instance frustum & HZB culling) and hiding empty pools is the single highest-ROI code change left for `towers_35` & `crowd_700` Render Thread draw calls (`2,190` → `< 800` immediately, `< 450` once static tower pieces merge).
- **`merged_crowd` Frame 228 (`FlushAsyncLoading 2.98 ms`):** One asset still loads synchronously ~1.8 s into `merged_crowd` — check `RoundPreload` coverage for merged weapon hit/evolution effects.
