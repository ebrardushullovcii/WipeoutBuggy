# Wipeout Buggy — Live Speed Map

*Generated automatically by `Game/Tools/speed_map.py` on **2026-12-24 19:33** from commit `3a8b291a` (`perf-lab`: Hook the speed count into the speed test).*

> **Goal:** slowest 1% never below **144 fps (6.94 ms)** at **100% internal resolution (`r.ScreenPercentage 100`, 1920×1080)**, then push toward 500 fps without hurting visuals or gameplay.
> **Measurement rule:** Always verify internal render scale (`r.ScreenPercentage 100` -> `TSR.History.Guide` **33.75 MB**, vs. UE default auto ~75% -> 19.25 MB). Do **not** mix pre-16:25 75%-auto averages or quiet-PC averages with runs taken while browser video is playing; within-run ABBA switch deltas stay valid.

Re-generate anytime:
```sh
python Game/Tools/speed_map.py --results <results-dir> --traces <traces-dir> --out docs/speed-map.md
```

## 0. Where to Cut First — Biggest Verified Costs (100% 1080p)

Synthesized from 100%-resolution `perf-all` CSV X-rays (`perf-all-162814-1`, before `VsmTune`/`OccBuf2`/`LightShapes`/`PoolSleep`/`BuggyClean`), headless Unreal Insights `.utrace`, and lab-audited 100%-resolution A/B sweeps:

| Pipeline Stage | Hotspot | Measured Cost (100% 1080p) | Source & Verified Laws |
|---|---|---:|---|
| **GPU** | `BasePass` + `PrePass` + `NaniteBasePass` + `NaniteVisBuffer` | **2.52–3.56 ms** (`perf-all`) | `towers_35` 3.56 ms, `merged_crowd` 3.28 ms, `crowd_700` 2.52 ms (before `LightShapes` 12× puff tri cut!) |
| **GPU** | `ShadowDepths` + `ShadowProjection` | **1.75–2.48 ms** (`perf-all`) | Already down from **12.45 ms** (`next` `merged_crowd`) via soft weapon shadows; `VsmTune` + `ShadowTurns` (`L2`) attack the rest; only **9–38 of 700** surfers cast shadows |
| **GPU** | `TemporalSuperResolution` + `RenderVelocities` + `PostProcess` | **1.95–2.23 ms** (`perf-all`) | TSR 100% history = 1.53–1.63 ms (`perf-all`), TSR 200% adds +0.88–1.04 ms; **keep Software VRS + CAS ON** (turning off *hurts* GPU by +0.17 to +1.54 ms across 3 tests!) |
| **GPU** | `SSAO` + `ReflectionEnvironment` + `Lights` | **0.99–1.12 ms** (`perf-all`) | `SSAO` 0.50–0.51 ms, `ReflectionEnvironment` 0.17–0.19 ms, `Lights` 0.14–0.16 ms |
| **GPU** | `SingleLayerWater` + `SingleLayerWaterDepthPrepass` | **0.53–0.65 ms** (Coast) | Active whenever ocean is visible (`merged_crowd` 0.53 ms, `towers_35` 0.65 ms) |
| **GPU + RenderThread** | `BeginOcclusionTests` (hardware occlusion queries) | **823 DC (`towers_35`), 453 DC (`crowd_700`)** + **0.52–0.61 ms GPU** | **38% of all 2,189 draw calls** in `towers_35`; `O1_never_ask` cuts **-779 DC / -6.40 ms Frame** (`towers_35` 50 → 76 fps); `OccBuf2` cuts **-3.25 ms Draw** (`crowd_700`) |
| **RenderThread** | `EventWait/Visibility` + `InitViews_Scene` | **3.50–3.96 ms** (max **39.5 ms**) | **#1 RenderThread bottleneck** on 100% `perf-all` (`merged_crowd` 3.76 ms, `towers_35` 3.36 ms, `crowd_700` 3.25 ms) |
| **RenderThread** | `RenderOther` + `RDG_CollectResources` + `RDG` + `RDG_Execute` | **4.83–5.62 ms** (`perf-all`) | Scales directly with draw calls (`2,189` `towers_35`, `1,831` `crowd_700`, `519` `merged_crowd`) — `TowerSkins` + `OneCar`/`OneTank` attack this |
| **RenderThread** | `RenderShadows` + `ShadowInitDynamic` (RT + Workers) | **0.84–1.01 ms RT** + **0.45–0.55 ms workers** | Cuts cleanly with `ShadowTurns` / `TowerSkins` |
| **GameThread** | `EndOfFrameUpdates` (`DeferredRenderUpdates` / transforms) | **0.90–1.54 ms** (max **18.9 ms**) | Largest non-gameplay chunk inside `unreal_and_unnamed` (`crowd_700` 1.54 ms, `towers_35` 1.23 ms); `PoolSleep` + `AsyncEof` attack this |
| **GameThread** | `UI` / Slate (`WB_SRoundScreens_OnPaint` + layout) | **0.69–0.72 ms** (max **15.5 ms**) | Steady ~0.70 ms plus 1% low spikes; `HudCache` (`SInvalidationPanel`) attacks this |
| **GameThread** | `surfers_walk` + `surfers_draw` (`WB_ACrowd_Advance/Draw`) | **0.74–1.23 ms** (`perf-all`) | Surfers are CPU-bound: +1,100 surfers (400→1,500) add only **+0.31 ms GPU** |
| **GameThread** | `weapons_draw` + `weapons` (`WB_AArsenal_Draw/Advance`) | **0.95–1.43 ms** (`perf-all`) | `merged_crowd` 1.43 ms, `crowd_700` 0.95 ms |
| **GameThread** | `towers_aim` + `towers_move_parts` | **0.59–0.64 ms** (`perf-all`) | 35–45 towers (`towers_35` 0.59 ms, `crowd_700` 0.64 ms) |
| **GameThread + Workers** | `Physics` + `SyncBodies` + `EventWait/EndPhysics` | **0.51–0.70 ms GT** + **0.68–1.21 ms workers** | **Severe 1% low killer:** `EventWait/EndPhysics` spikes to **43.6 ms (`crowd_700`) / 91.6 ms (`merged_crowd`)**; `BuggyClean` disables buggy overlaps |
| **Renderer Choice** | **Desktop Lean SM6 (`ren-ed-lean`) vs. Mobile Forward (`ren-mobfwd`)** | **97 / 109 fps** vs. **84 / 103 fps** | **Desktop Lean SM6 beats Mobile Forward in real FPS** (`4.1–6.7 ms` GPU, `2.8–3.4 ms` RHI, `2.4–2.9M` tris vs Mobile's `5.5–12.9 ms` RHI & `5.8–7.3M` tris without Nanite); **keep Nanite ON** (`r.Nanite 0` saves only 0.39 ms GPU & adds +129 DC) |

## 1. Optimizations: Everything On vs. Off & Each Switch by Itself (ABBA)

*Queued now at `r.ScreenPercentage 100` (`perf-lab-switches2` on `crowd_700+towers_35+merged_crowd` covering `AllOpts`, `AllCodeOpts`, `EngineFree`, and all 24 individual optimization switches). Will be filled automatically on completion.*

## 2. Render Resolution × TSR History Matrix (ABBA vs. 100% / TSR 100%)

*Queued now (`perf-lab-res` on `towers_35+crowd_700+merged_crowd`: 100% vs. 77%, 75%, 67% × TSR history 100%/200%, with standing-still and driving-fast 1920×1080 PNG picture pairs). Will be filled automatically on completion.*

## 3. Cost Map — What Still Costs Speed (ABBA)

*Queued now at `r.ScreenPercentage 100` (`perf-lab-costmap2` on `endgame`: 650 surfers, 45 towers w/ merges, 6 super weapons, final boss, Dustin — every subsystem, HUD sign, world layer, render pass, physics, offscreen culling, and 8 big groups). Will be filled automatically on completion.*

## 4. Fullscreen (1920×1080, 144 Hz, sound) vs. Offscreen (`-RenderOffscreen -nosound`)

ABBA comparison on packaged yardstick-big (1920x1080): crowd_700: fullscreen+sound 12.64ms (79.1fps) vs offscreen 12.68ms (78.9fps, -0.04ms / -0.3%), 1% low 17.72ms vs 32.83ms (-15.11ms), VSync 144Hz 12.76ms (1% 19.60ms); merged_crowd: fullscreen+sound 20.48ms (48.8fps) vs offscreen 19.85ms (50.4fps, +0.63ms / +3.2%), 1% low 25.63ms vs 27.88ms (-2.25ms), VSync 144Hz 20.97ms (1% 29.03ms). SoundBoard adds ~0.12 ms on GameThread; real swapchain present adds ~0.65 ms on GPU; visible fullscreen avoids the 155-163 ms background-priority hitches seen offscreen.

| Scene | Mode | Avg FPS | 1% Low FPS | Avg ms | 1% Low ms | Worst ms | Game ms | Draw ms | GPU ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Crowd_700` | Offscreen -nosound (#1) | 75.3 | 21.7 | 13.27 | 46.18 | 163.36 | 10.73 | 12.90 | 11.58 |
| `merged_crowd` | Offscreen -nosound (#1) | 48.5 | 32.2 | 20.61 | 31.10 | 32.89 | 6.81 | 20.61 | 20.31 |
| `Crowd_700` | Offscreen -nosound (#2) | 82.7 | 51.4 | 12.09 | 19.47 | 27.74 | 9.06 | 12.06 | 11.52 |
| `merged_crowd` | Offscreen -nosound (#2) | 52.4 | 40.6 | 19.09 | 24.66 | 155.17 | 6.62 | 18.94 | 18.66 |
| `Crowd_700` | Fullscreen 1080p + Sound (VSync OFF) | 79.1 | 56.4 | 12.64 | 17.72 | 21.76 | 8.97 | 12.60 | 12.21 |
| `merged_crowd` | Fullscreen 1080p + Sound (VSync OFF) | 48.8 | 39.0 | 20.48 | 25.63 | 48.99 | 6.61 | 20.47 | 20.13 |
| `Crowd_700` | Fullscreen 1080p + Sound (VSync ON, 144Hz) | 78.4 | 51.0 | 12.76 | 19.60 | 38.45 | 8.98 | 12.70 | 12.18 |
| `merged_crowd` | Fullscreen 1080p + Sound (VSync ON, 144Hz) | 47.7 | 34.5 | 20.97 | 29.03 | 54.73 | 6.71 | 20.92 | 20.58 |

## 6. Newest Scene Baselines

| Scene | Map | Res | Surfers | Towers | Avg FPS | 1% Low FPS | Game ms | Draw ms | GPU ms | RHI ms | Worst ms | Draw calls | Tris | Unnamed Game ms | Tag |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `crowd_400` | Redwater | auto | 400 | 45 | 58.6 | 15.7 | 17.00 | 10.15 | 8.75 | - | 220.4 | - | - | 9.03 | `next-041611-2` |
| `crowd_700` | Redwater | 100% | 700 | 45 | 91.4 | 37.1 | 8.79 | 10.63 | 9.70 | 2.78 | 70.5 | 1831 | 488k | 4.59 | `perf-all-162814-1` |
| `merged_crowd` | Coast | 100% | 452 | 8 | 86.6 | 30.3 | 7.74 | 11.43 | 10.11 | 3.04 | 123.1 | 519 | 313k | 3.96 | `perf-all-162814-1` |
| `redwater_wave` | Redwater | auto | 400 | 12 | 126.4 | 93.7 | 7.06 | 7.89 | 7.41 | - | 26.2 | - | - | 3.96 | `perf-rest-042839-2` |
| `towers_35` | Coast | 100% | 240 | 35 | 78.9 | 26.9 | 7.45 | 12.57 | 10.13 | 3.40 | 89.8 | 2189 | 690k | 4.40 | `perf-all-162814-1` |

## 7. X-Ray Breakdown (Unreal Insights & CSV Profiler)

### Trace: `perf-all-162814-1-crowd_700.csv`
Avg **91.4 fps** (10.95 ms), 1% low **37.1 fps** (26.97 ms), worst **70.47 ms**.

**GameThread top exclusive timers (ms/frame):** `TickActors` 3.84, `EventWait` 2.11, `EndOfFrameUpdates` 1.54, `UI` 0.72, `SyncBodies` 0.39, `Physics` 0.31, `ViewportMisc` 0.22, `WorldTickMisc` 0.19

**RenderThread top exclusive timers (ms/frame):** `EventWait/Visibility` 3.25, `RenderOther` 2.35, `RenderThreadOther` 0.88, `RenderShadows` 0.75, `RDG_CollectResources` 0.62, `EventWait` 0.52, `RDG` 0.50, `RDG_Execute` 0.29

**GPU top exclusive timers (ms/frame):** `TemporalSuperResolution` 1.58, `ShadowDepths` 1.55, `Basepass` 0.93, `ShadowProjection` 0.92, `BeginOcclusionTests` 0.61, `NaniteBasePass` 0.55, `Unaccounted` 0.50, `SSAO` 0.50

**RenderThread by category (exclusive ms/frame):** Other 4.83, Visibility & Culling 3.50, Shadows (VSM/CSM) 0.84, Wait & Sync 0.55, ISM / Scene Proxy Updates 0.36, PostProcess, TSR & Velocities 0.28, Lighting & Reflections 0.25, BasePass & PrePass 0.15, Water & Translucency 0.08, Slate & HUD 0.08

**GPU by category (exclusive ms/frame):** BasePass & PrePass 2.52, Shadows (VSM/CSM) 2.48, PostProcess, TSR & Velocities 2.15, Lighting & Reflections 0.99, Visibility & Culling 0.61, Other 0.56, Water & Translucency 0.22, Slate & HUD 0.10

**Draw calls by pass (avg/max):** `BeginOcclusionTests` 453 (max 923), `Basepass` 438 (max 941), `ShadowDepths` 350 (max 726), `Prepass` 290 (max 606), `RenderVelocities` 215 (max 484), `SlateUI` 30 (max 94), `Translucency` 6 (max 14), `Fog` 1 (max 2)

### Trace: `perf-all-162814-1-towers_35.csv`
Avg **78.9 fps** (12.67 ms), 1% low **26.9 fps** (37.12 ms), worst **89.81 ms**.

**GameThread top exclusive timers (ms/frame):** `EventWait` 5.19, `TickActors` 2.67, `EndOfFrameUpdates` 1.23, `UI` 0.70, `Physics` 0.44, `ViewportMisc` 0.26, `DeferredTickTime` 0.24, `WorldTickMisc` 0.17

**RenderThread top exclusive timers (ms/frame):** `EventWait/Visibility` 3.36, `RenderOther` 2.77, `RenderShadows` 0.87, `EventWait` 0.84, `RenderThreadOther` 0.83, `RDG_CollectResources` 0.70, `RDG` 0.66, `RDG_Execute` 0.40

**GPU top exclusive timers (ms/frame):** `TemporalSuperResolution` 1.53, `Basepass` 1.14, `ShadowDepths` 1.01, `NaniteBasePass` 0.86, `ShadowProjection` 0.74, `Prepass` 0.67, `BeginOcclusionTests` 0.52, `SSAO` 0.50

**RenderThread by category (exclusive ms/frame):** Other 5.62, Visibility & Culling 3.73, Shadows (VSM/CSM) 1.01, Wait & Sync 0.87, ISM / Scene Proxy Updates 0.38, PostProcess, TSR & Velocities 0.31, Lighting & Reflections 0.28, BasePass & PrePass 0.18, Water & Translucency 0.16, Slate & HUD 0.09

**GPU by category (exclusive ms/frame):** BasePass & PrePass 3.56, PostProcess, TSR & Velocities 1.95, Shadows (VSM/CSM) 1.75, Lighting & Reflections 1.00, Water & Translucency 0.65, Other 0.57, Visibility & Culling 0.52, Slate & HUD 0.08

**Draw calls by pass (avg/max):** `BeginOcclusionTests` 823 (max 2507), `Basepass` 464 (max 1415), `Prepass` 389 (max 1166), `ShadowDepths` 329 (max 984), `RenderVelocities` 74 (max 243), `SlateUI` 24 (max 74), `Translucency` 10 (max 30), `SingleLayerWaterDepthPrepass` 4 (max 12)

### Trace: `perf-all-162814-1-merged_crowd.csv`
Avg **86.7 fps** (11.54 ms), 1% low **30.3 fps** (32.97 ms), worst **123.12 ms**.

**GameThread top exclusive timers (ms/frame):** `EventWait` 3.76, `TickActors` 3.32, `EndOfFrameUpdates` 0.90, `UI` 0.69, `WorldTickMisc` 0.28, `Physics` 0.28, `SyncBodies` 0.23, `ViewportMisc` 0.23

**RenderThread top exclusive timers (ms/frame):** `EventWait/Visibility` 3.76, `RenderOther` 2.49, `RenderShadows` 0.84, `RenderThreadOther` 0.69, `RDG_CollectResources` 0.66, `RDG` 0.55, `EventWait` 0.40, `RDG_Execute` 0.29

**GPU top exclusive timers (ms/frame):** `TemporalSuperResolution` 1.63, `ShadowDepths` 1.32, `Basepass` 1.13, `Prepass` 0.76, `ShadowProjection` 0.68, `SSAO` 0.51, `NaniteBasePass` 0.49, `Unaccounted` 0.48

**RenderThread by category (exclusive ms/frame):** Other 4.88, Visibility & Culling 3.96, Shadows (VSM/CSM) 0.93, Wait & Sync 0.43, PostProcess, TSR & Velocities 0.30, Lighting & Reflections 0.27, ISM / Scene Proxy Updates 0.27, BasePass & PrePass 0.18, Water & Translucency 0.16, Slate & HUD 0.09

**GPU by category (exclusive ms/frame):** BasePass & PrePass 3.28, PostProcess, TSR & Velocities 2.23, Shadows (VSM/CSM) 1.99, Lighting & Reflections 1.12, Water & Translucency 0.55, Other 0.54, Visibility & Culling 0.28, Slate & HUD 0.09

**Draw calls by pass (avg/max):** `Basepass` 137 (max 405), `RenderVelocities` 122 (max 379), `ShadowDepths` 117 (max 270), `BeginOcclusionTests` 49 (max 148), `SlateUI` 32 (max 106), `Prepass` 10 (max 76), `Translucency` 3 (max 10), `SingleLayerWaterDepthPrepass` 3 (max 6)

### Trace: `yardstick-merged.utrace`
Avg **54.0 fps** (18.51 ms), 1% low **40.5 fps** (24.67 ms), worst **40.15 ms**.

**GameThread top exclusive timers (ms/frame):** `GameThreadWaitForTask` 11.58, `WB_ACrowd_Advance` 0.74, `WB_AArsenal_Draw` 0.70, `WB_ARoundGame_Tick` 0.47, `WB_AArsenal_Advance` 0.43, `WB_ACrowd_Draw` 0.36, `WB_ASea_Tick` 0.31, `ProcessUntilTasksComplete` 0.30

**RenderThread top exclusive timers (ms/frame):** `WaitForTasks` 11.85, `UpdateAllPrimitiveSceneInfos` 0.93, `SendAllEndOfFrameUpdates` 0.55, `FTaskBase::WaitImpl_StateChangeEvent_WaitFor` 0.32, `FRDGBuilder::AllocateTransientResources` 0.28, `Scene` 0.26, `Frame` 0.25, `Rasterize` 0.22

**GPU top exclusive timers (ms/frame):** `FXSystemPreRender` 11.14, `Batched` 6.52, `TemporalSuperResolution(sg.AntiAliasingQuality=%d%s) %dx%d -> %dx%d` 4.69, `SceneRender` 2.91, `ParallelDraw` 2.50, `ContrastAdaptiveShading` 2.31, `ShadowProjectionOnOpaque` 0.69, `ScreenSpace` 0.52

**RenderThread by category (exclusive ms/frame):** Wait & Sync 12.35, Other 2.29, ISM / Scene Proxy Updates 1.35, Visibility & Culling 0.83, Slate & HUD 0.56, Shadows (VSM/CSM) 0.34, BasePass & PrePass 0.32, PostProcess, TSR & Velocities 0.21, Lighting & Reflections 0.14, Water & Translucency 0.13

**GPU by category (exclusive ms/frame):** Other 28.02, PostProcess, TSR & Velocities 5.09, BasePass & PrePass 1.65, Shadows (VSM/CSM) 1.01, Visibility & Culling 0.41, Lighting & Reflections 0.36, Water & Translucency 0.34, Slate & HUD 0.14

### Trace: `perf-all-153117-1-crowd_700.csv`
Avg **123.4 fps** (8.1 ms), 1% low **65.5 fps** (15.26 ms), worst **30.25 ms**.

**GameThread top exclusive timers (ms/frame):** `TickActors` 3.15, `EndOfFrameUpdates` 1.61, `UI` 0.74, `EventWait` 0.35, `SyncBodies` 0.30, `Physics` 0.22, `ViewportMisc` 0.21, `WorldTickMisc` 0.17

**RenderThread top exclusive timers (ms/frame):** `RenderOther` 2.07, `EventWait/Visibility` 1.27, `RenderThreadOther` 0.80, `RenderShadows` 0.67, `EventWait` 0.55, `RDG_CollectResources` 0.55, `RDG` 0.40, `RDG_Execute` 0.23

**GPU top exclusive timers (ms/frame):** `ShadowDepths` 1.10, `TemporalSuperResolution` 0.99, `Basepass` 0.89, `ShadowProjection` 0.52, `Unaccounted` 0.49, `Prepass` 0.38, `NaniteVisBuffer` 0.38, `BeginOcclusionTests` 0.36

**RenderThread by category (exclusive ms/frame):** Other 4.19, Visibility & Culling 1.46, Shadows (VSM/CSM) 0.75, Wait & Sync 0.58, ISM / Scene Proxy Updates 0.33, PostProcess, TSR & Velocities 0.26, Lighting & Reflections 0.23, BasePass & PrePass 0.14, Water & Translucency 0.07, Slate & HUD 0.07

**GPU by category (exclusive ms/frame):** BasePass & PrePass 2.18, Shadows (VSM/CSM) 1.62, PostProcess, TSR & Velocities 1.53, Other 0.56, Lighting & Reflections 0.48, Visibility & Culling 0.36, Water & Translucency 0.16, Slate & HUD 0.09

**Draw calls by pass (avg/max):** `BeginOcclusionTests` 446 (max 922), `Basepass` 424 (max 917), `ShadowDepths` 350 (max 728), `Prepass` 285 (max 627), `RenderVelocities` 207 (max 473), `SlateUI` 30 (max 100), `Translucency` 6 (max 14), `Fog` 1 (max 2)

## 8. Researcher Script Results (Opus & Big-Cuts)

### Lab-Audited Research CSVs: `research-audited.md`

# Lab-Audited Research CSV Results (100% Internal Resolution, `yardstick-big`)

> **CRITICAL LAB AUDIT WARNING:** Both `perf/research/results/ren-ab-merged_crowd.txt` and `perf/research/crowds/results/cr-shadow-700.txt` had a post-processor frame-alignment bug that mixed adjacent `-csvExecCmds` blocks (falsely claiming `L7_no_nanite` saved `-6.72 ms GPU` and `no_shadows` / `occl_2_pics` made performance *worse*). **Do NOT use those two `.txt` summaries.** The tables below were re-computed directly from the exact `-csvExecCmds` frame ranges in the raw `.csv` files (skipping 14 settle frames per switch, paired against immediately adjacent base blocks). `coast1.txt` was also audited against `coast1.csv` and verified **accurate**.

### Audited `ren-ab-merged_crowd.csv` (`merged_crowd`, 6 merged weapons, 450 surfers, 100% 1080p)

| Test | Pairs | Base → New GPU | GPU Saved | Frame Saved | Draw Saved | Draw Calls | ShadowDepths | ShadowProj | Nanite | BasePass | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`C1_res25`** (25% pixel ceiling) | 2 | 21.35 → **6.22 ms** | **-15.13 ms** | -6.69 ms | -6.74 ms | +46 | -8.92 | -0.66 | -0.73 | -0.89 | 71% of GPU is pixel/shadow fill |
| **`C2_all_cheap`** (CSM2+reuse+TAA+HZB+noAO+noBloom) | 3 | 20.51 → **7.64 ms** | **-12.87 ms** | **-11.29 ms** | **-13.13 ms** | +65 | -8.76 | -0.50 | -0.08 | -0.14 | ~130 fps GPU |
| **`X_no_shadows`** (`ShadowQuality 0`) | 3 | 21.51 → **9.71 ms** | **-11.80 ms** | **-10.95 ms** | **-11.72 ms** | **-235** | -10.95 | -0.72 | +0.01 | +0.11 | 55% of GPU on `next` (re-testing on `perf-all` w/ soft weapon shadows) |
| **`L2_csm4_reuse`** (CSM 4×2048 + reuse interval 3) | 3 | 21.61 → **12.41 ms** | **-9.20 ms** | -2.47 ms* | -5.30 ms | +127 | -8.58 | -0.46 | -0.01 | -0.07 | Huge GPU win (*check steady-state CPU after shader warmup) |
| **`L5_vsm_normal`** (VSM bias 0 + no coarse non-Nanite) | 3 | 20.76 → **13.15 ms** | **-7.61 ms** | **-7.82 ms** | **-7.74 ms** | -3 | -7.38 | -0.14 | -0.06 | -0.02 | **Massive zero-rewrite win** (keeps VSM, nearly invisible in PNG pair) |
| **`L3_csm4_cached`** (CSM 4×2048 + caching) | 3 | 20.60 → **13.26 ms** | **-7.34 ms** | -12.38 ms | -11.70 ms | +285 | -6.63 | -0.57 | -0.02 | -0.05 | Big GPU win |
| **`L1_csm4`** (plain CSM 4×2048) | 3 | 21.83 → **14.76 ms** | **-7.07 ms** | -6.40 ms | -6.45 ms | +367 | -6.55 | -0.57 | -0.01 | +0.03 | Big win in `merged_crowd`, 0 ms on Coast (+367 DC) |
| **`L4_half_lookup`** (`ProjectionResolutionScale 0.5`) | 3 | 20.55 → **20.11 ms** | **-0.43 ms** | +0.16 ms | +0.09 ms | +21 | -0.02 | -0.37 | -0.02 | +0.02 | Modest (NOT -3.98 ms) |
| **`L7_no_nanite`** (`r.Nanite 0`) | 3 | 21.07 → **20.68 ms** | **-0.39 ms** | -0.89 ms | -0.83 ms | **+129** | -0.30 | +0.03 | -1.14 | +0.54 | **Tiny GPU win (NOT -6.72 ms!), adds +129 DC** |
| **`L6_tsr_async`** (`r.TSR.AsyncCompute 3`) | 3 | 19.98 → **19.74 ms** | **-0.24 ms** | +1.44 ms | -0.20 ms | -4 | -0.27 | +0.02 | -0.01 | +0.01 | Negligible |

### Audited `cr-shadow-700.csv` (`crowd_700`, 700 surfers, 45 towers, 100% 1080p)

| Test | Pairs | Base → New GPU | GPU Saved | Draw Saved | Draw Calls | ShadowDepths | ShadowProj | BasePass | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`no_shadows`** (`ShadowQuality 0`) | 3 | 11.65 → **8.60 ms** | **-3.05 ms** | **-10.36 ms** | **-281** | -2.01 | -0.84 | +0.06 | 26% of GPU in `crowd_700` |
| **`no_groups`** (`ShowFlag.InstancedStaticMeshes 0`) | 3 | 11.16 → **9.04 ms** | **-2.12 ms** | -0.82 ms | **-392** | -1.01 | -0.04 | -0.30 | Total GPU ceiling of all ISMs (surfers+weapons+plants) |
| **`bias_1`** (VSM LOD bias +1) | 3 | 11.84 → **10.50 ms** | **-1.34 ms** | -2.56 ms | -11 | -0.97 | -0.08 | -0.07 | Strong VSM shadow cut |
| **`bias_0_coarse_off`** (VSM bias 0 + no coarse) | 3 | 11.79 → **10.57 ms** | **-1.22 ms** | noisy* | -8 | -0.93 | -0.05 | -0.07 | Strong VSM shadow cut |
| **`bias_0`** (VSM LOD bias 0) | 3 | 11.67 → **10.75 ms** | **-0.92 ms** | noisy* | +16 | -0.90 | -0.08 | -0.00 | Clean VSM win (matches `coast1` -0.79 ms) |
| **`occl_2_pics`** (`NumBufferedOcclusionQueries 2`) | 3 | 11.27 → **11.26 ms** | **0.00 ms** | **-3.25 ms** | -6 | -0.12 | -0.02 | +0.09 | **Huge RenderThread wait win (-3.25 ms Draw, -3.19 ms Frame!)** |
| **`occl_hzb`** (`r.HZBOcclusion 1`) | 3 | 11.28 → **11.11 ms** | **-0.17 ms** | **-1.86 ms** | **-452** | -0.13 | -0.08 | +0.14 | **Cuts 452 occlusion draw calls + -1.86 ms Draw** |
| **`occl_off`** (`AllowOcclusionQueries 0`) | 3 | 11.36 → **11.37 ms** | **+0.01 ms** | **-1.53 ms** | **-420** | -0.00 | -0.03 | +0.17 | Cuts 420 occlusion DC + -1.53 ms Draw |
| **`mask_off`** (`UseReceiverMaskDirectional 0`) | 2 | 11.53 → **11.71 ms** | **+0.18 ms** | 0.00 ms | -10 | +0.05 | +0.02 | -0.10 | Slightly slower |
| **`coarse_off` / `first_level_8`** | 3 | ~11.8 ms | -0.01 / -0.13 ms | noisy | -19 / +22 | -0.01 / -0.07 | +0.02 / +0.01 | -0.06 / -0.02 | Negligible GPU effect |

### Crowd Scaling (`cr-scale.json`, 100% 1080p, `yardstick-big`)

| Scene | Surfers | FPS (1% Low) | Game ms | Draw ms | GPU ms | Conclusion |
|---|---:|---:|---:|---:|---:|---|
| `Crowd_400` | 400 | 72 (31) | 10.71 | 13.77 | **12.17** | Baseline |
| `Crowd_700` | 700 | 63 (20) | 12.99 | 15.14 | **12.33** (+0.16) | +300 surfers = +0.16 ms GPU |
| `Crowd_1500` | 1,500 | 44 (7) | **21.50** | 18.06 | **12.48** (+0.31) | **+1,100 surfers = only +0.31 ms GPU!** Surfers are a CPU problem (`surfers_walk 3.42`, `towers_aim 3.38`, `surfers_draw 1.63`), not GPU triangles. |

### Audited `ren-more-merged_crowd.csv` (`merged_crowd`, 100% 1080p, `yardstick-big`)

| Test | Pairs | Base → New GPU | GPU Saved | Frame Saved | Draw Saved | Draw Calls | Verdict |
|---|---:|---:|---:|---:|---:|---:|---|
| **`P1_no_soft_vrs`** (`VRS.EnableSoftware 0 + CAS 0 + Nanite.SoftwareVRS 0`) | 2 | 19.00 → **20.54 ms** | **+1.54 ms (SLOWER!)** | +1.28 ms | +1.27 ms | +3 | **Keep Software VRS + CAS ON!** Turning it off *hurts* GPU by +1.54 ms in `merged_crowd` (and +0.17 ms on Coast). |
| **`O1_never_ask`** (`AllowOcclusionQueries 0 + InstanceCulling.OcclusionCull 1`) | 3 | 20.51 → **19.84 ms** | -0.67 ms | +2.39 ms | **-11.72 ms** | -22 | Massive RenderThread wait drop (-11.72 ms Draw); check frame pacing at lower GPU load. |
| **`O2_older_answers`** (`NumBufferedOcclusionQueries 3`) | 3 | 21.63 → **22.11 ms** | +0.47 ms | -0.51 ms | -0.21 ms | +7 | Marginal when GPU-bound. |
| **`O3_no_helpers`** (`Visibility.TaskSchedule 0`) | 3 | 22.01 → **22.55 ms** | +0.54 ms | +0.46 ms | +0.34 ms | +5 | No win. |
| **`X_no_shadows`** (`ShadowQuality 0`) | 3 | 21.30 → **9.65 ms** | **-11.65 ms** | **-10.55 ms** | **-12.10 ms** | **-200** | Matches `ren-ab-merged_crowd` (-11.80 ms) cleanly. |

### Mobile Forward Renderer (`ren-mobfwd-warm`, `-es31 -d3d12`, 100% 1080p on `ren-project`)

| Scene | Avg FPS | 1% Low FPS | Game ms | Draw ms | GPU ms | Notes |
|---|---:|---:|---:|---:|---:|---|
| `merged_crowd` | **109.6** | 29.0 | 8.6 | 7.4 | **5.5** | **4× faster GPU** than desktop (21.4 ms → 5.5 ms) and 2.4× higher FPS (46 → 110 fps)! |
| `crowd_700` | 50.8* | 7.0* | 18.0* | 11.5 | **4.3** | **2.7× faster GPU** than desktop (11.6 ms → 4.3 ms); *warm-up run had shader-compile CPU spikes — steady-state run pending. |

### Surfer Shadow Casting Reality Check (Cloud Count Across 13 Moments of `crowd_700`)

- **With 700 surfers, only 9 to 38 drawn surfers are close enough to cast a shadow at all** (199–387 further ones already use the shadowless far LOD).
- **Takeaway for every agent:** painted discs / stand-in shadows under the crowd bring almost nothing. What remains in `ShadowDepths` comes from **towers, weapons, the map, and surfer gear/hats/carried props**.

### Put-Back Ladder (`cut-ab-merged.txt`, `merged_crowd`, 100% 1080p, `yardstick-big`)

Empty → full game (proves exactly where the 19.17 ms GPU comes from):
- `01_bare` → `07_plus_trans` (sky + Nanite map + all ISMs + lighting + SingleLayerWater + translucency): **GPU = 3.12 ms total** (map +1.51, ISMs +2.14, lighting +0.61, water +0.56, trans +0.43).
- **`08_plus_shad` (+ VSM dynamic shadows):** GPU jumps **3.12 → 15.57 ms (+12.45 ms)**!
- **`09_plus_post` (+ TSR 200% + post-processing + AO):** GPU jumps **15.57 → 19.03 ms (+3.46 ms)**!
- Single-block cuts confirm: `cut_ism` **-12.89 ms GPU** (`ShadowDepths -10.14`), `cut_shadows` **-11.89 ms GPU**, `res_50` **-12.45 ms GPU**, `cut_aa` **-3.03 ms GPU** (`TSR -2.64`), `cut_lighting` **-2.39 ms GPU**, `cut_vrs` **+0.90 ms GPU SLOWER** (3rd independent confirmation to keep Software VRS ON!).

### Bare Render Ceiling (`cut-bare.json`, `yardstick-big` `next`)

- `redwater_wave`: **145 fps** (Game 6.73, Draw 4.99, GPU 0.61)
- `merged_crowd`: **143 fps** (Game 6.83, Draw 4.53, GPU 0.65)
- `crowd_700`: **102 fps** (Game 9.59, Draw 6.79, GPU 0.80)
- *Note:* `ren-noshadow` logged `TSR.History.Guide 19.25 MB` (75% internal scale), whereas `ren-ab-merged_crowd`, `ren-more-merged_crowd`, `cut-ab-merged`, `coast1`, and `cr-shadow-700` all enforced `r.ScreenPercentage 100`.

### Newly Landed 100% Benchmarks (`crowd_700`, `towers_35`, `merged_crowd`, & Steady-State Mobile Forward)

- **Steady-state Desktop Default SM6 (`ren-ed-sm6.json`) vs. Desktop Lean SM6 (`ren-ed-lean.json`) vs. Mobile Forward (`ren-mobfwd.json`, `-es31 -d3d12`), all 100% 1080p Editor `-game`:**
  | Scene | Desktop SM6 Default (FPS / GPU / Draw / RHI / Tris) | Desktop Lean SM6 (FPS / GPU / Draw / RHI / Tris) | Mobile Forward ES31 (FPS / GPU / Draw / RHI / Tris) | Winner |
  |---|---:|---:|---:|---|
  | `redwater_wave` | 71.2 fps / 8.80 ms GPU / 13.57 D / 4.31 RHI / 479k tris | 73* fps / **4.09 ms GPU** (-54%) / 8.26 D / **3.38 RHI** / 2.37M tris | 28* fps / **3.42 ms GPU** / 17.89 D / 12.91 RHI / 5.91M tris | **Desktop Lean SM6** (-54% GPU vs SM6 default, RHI 3.8× faster than Mobile!) |
  | `crowd_700` | 70.0 fps / 10.32 ms GPU / 13.82 D / 3.52 RHI / 482k tris | **97.3 fps** (+39%) / **5.22 ms GPU** (-49%) / **7.30 D** / **2.75 RHI** / 2.42M tris | 84.3 fps / **4.28 ms GPU** / 9.95 D / 7.70 RHI / 5.84M tris | **Desktop Lean SM6** (+27 fps vs SM6 default, +13 fps vs Mobile!) |
  | `merged_crowd` | 37.6* fps / 11.78 ms GPU / 23.64 D / 6.20 RHI / 360k tris | **109.0 fps** / **6.65 ms GPU** (-44%) / **8.10 D** / **3.17 RHI** / 2.86M tris | 102.8 fps / **5.06 ms GPU** / 8.11 D / 5.45 RHI / 7.29M tris | **Desktop Lean SM6** (+6.2 fps vs Mobile, RHI 1.7× faster, 2.5× fewer tris!) |
  - *Verdict:* **Desktop Lean SM6 cuts GPU time roughly in half (-44% to -54%) vs. Desktop SM6 default AND beats Mobile Forward in real FPS across all three scenes** (`97 vs 84`, `109 vs 103`) because it keeps Nanite/fewer triangles (2.4–2.9M vs 5.8–7.3M) and cuts RHI thread time by **2×–3×** (`2.75–3.38 ms` vs `5.45–12.91 ms`) while coming within 0.7–1.6 ms of Mobile GPU — with zero mobile shader/water/material rewrites! (*`redwater_wave` and `merged_crowd` default had cold-run spikes.)
- **Fast Mode Ingredient A/B (`fast-bun-merged_crowd.txt`, 100% `merged_crowd`, 3,470 frames on `yardstick-big`):**
  - `ultra_perfall` **11.76 ms GPU** → Fast Mode base (`fast_tsr0_100`, 100% res, CSM3 reuse + Low TSR + no AO/SSR/VolFog + half-res water/translucency) **7.95 ms GPU** (**-3.25 ms GPU** vs Ultra!).
  - Further cuts on top of Fast base: `fast_csm2_1536` **-1.19 ms GPU** (`7.03 ms`, -118 DC), `fast_fxaa_100` **-1.01 ms GPU**, `fast_taa_100` **-0.94 ms GPU**, `fast_res_85` **-0.91 ms GPU** (`6.92 ms`), `fast_res_75` **-2.13 ms GPU** (`5.85 ms`, -10.26 ms Frame!), `fast_no_shadow` **-1.84 ms GPU** (`5.59 ms`, -295 DC). Adding `fast_ao_1` costs **+0.51 ms GPU**; `fast_csm4_2048` costs **+0.80 ms GPU**.
- **First 100%-res `perf-all` (`666b6891`, BEFORE `VsmTune`/`OccBuf2`/`LightShapes`/`PoolSleep`/`BuggyClean`!) baseline + CSV X-ray (`perf-all-162814-1`):**
  - `merged_crowd`: **86.6 fps** (1% 30.3), Game 7.74, Draw 11.43, **GPU 10.11 ms** (down **2.1×** from `next`'s 21.4 ms even before `VsmTune`/`LightShapes`!), RHI 3.04, **519 DC, 313k tris**, 0 proxy rebuilds. Top X-ray passes: GPU TSR 1.63, ShadowDepths 1.32, Basepass 1.13, Prepass 0.76, ShadowProj 0.68, SSAO 0.51; RT `EventWait/Visibility` **3.76 ms**; GT `TickActors` 3.32, `EventWait` 3.76, `EndOfFrameUpdates` 0.90, `UI` 0.69.
  - `towers_35`: **78.9 fps** (1% 26.9), Game 7.45, Draw 12.57, **GPU 10.13 ms**, RHI 3.40, **2,189 DC** (`BeginOcclusionTests` 823, `Basepass` 464, `Prepass` 389, `ShadowDepths` 329), **690k tris**. Top X-ray: RT `EventWait/Visibility` **3.36 ms**; GPU TSR 1.53, Basepass 1.14, ShadowDepths 1.01, NaniteBasePass 0.86, ShadowProj 0.74, `BeginOcclusionTests` 0.52.
  - `crowd_700`: **91.4 fps** (1% 37.1), Game 8.79, Draw 10.63, **GPU 9.70 ms**, RHI 2.78, **1,831 DC** (`BeginOcclusionTests` 453, `Basepass` 438, `ShadowDepths` 350, `Prepass` 290, `RenderVelocities` 215), **488k tris**. Top X-ray: RT `EventWait/Visibility` **3.25 ms**; GT `TickActors` 3.84, `EndOfFrameUpdates` 1.54, `UI` 0.72, `EventWait/EndPhysics` max **43.6 ms** (91.6 ms in `merged_crowd`!); GPU TSR 1.58, ShadowDepths 1.55, Basepass 0.93, ShadowProj 0.92, `BeginOcclusionTests` 0.61. *(Measured during browser video + `MsMpEng` 118% CPU; newest `perf-all` adds `VsmTune` + `OccBuf2` + `LightShapes` + `LightTornado` + `PoolSleep` + `BuggyClean` on top!)*
- **`L2_csm4_reuse` (`ShadowTurns`, CSM 4×2048 + depth reuse interval 3) wins across ALL THREE scenes:**
  - `merged_crowd`: **-9.20 to -9.74 ms GPU** | `crowd_700`: **-2.62 ms GPU** | `towers_35`: **-1.66 ms GPU, -3.55 ms Draw, -3.52 ± 1.52 ms Frame (60 → 82 fps), -138 DC**!
- **Occlusion & Visibility (`ren-ab-towers_35` & `ren-half-towers_35`):**
  - `O1_never_ask` (`AllowOcclusionQueries 0 + InstanceCulling.OcclusionCull 1`): in `towers_35` at 100%, **50 → 76 fps (+6.40 ± 1.36 ms Frame, +5.76 ms Draw, -779 DC!)**; at 50%, **1% low jumps 24 → 65 fps (-775 DC!)**; in `crowd_700`, **-404 DC**.
  - `O3_no_helpers` (`r.Visibility.TaskSchedule 0`) at 50% `towers_35`: **104 → 117 fps, 1% low jumps 29 → 79 fps (+1.46 ± 0.52 ms Frame, +1.50 ms Draw!)**.
- **`cut-ab-crowd700` put-back ladder (100%):** `01_bare` 1.29 ms → `07_plus_trans` 4.37 ms → **`08_plus_shad` 7.78 ms (+3.41 ms)** → **`09_plus_post` 11.22 ms (+3.44 ms)** → `10_full_base` 11.89 ms. Single-block cuts: `cut_static` **-5.26 ms GPU (-1,012 DC, 74 → 124 fps)**, `res_50` **-4.71 ms GPU**, `cut_shadows` **-3.48 ms GPU (-430 DC)**, `cut_post` **-3.15 ms GPU**, `cut_aa` **-2.93 ms GPU**.
- **`cut-ab-redwater` put-back ladder (100%, 4,392 frames):** `01_bare` 1.06 ms → `07_plus_trans` **3.75 ms GPU** (`140 fps`) → **`08_plus_shad` 6.52 ms (+2.77 ms)** → **`09_plus_post` 10.27 ms (+3.75 ms)** → `10_full_base` 10.33 ms (`88.1 fps`). Single-block cuts: `00_norender` **88 → 230 fps**, `cut_static` **88 → 166 fps (+88%, -5.31 ± 1.83 ms frame, -5.59 ms Draw, -3.78 ms GPU, -838 DC!)**, `res_50` **-4.17 ms GPU**, `cut_post` **-3.26 ms GPU**, `cut_shadows` **-2.80 ms GPU (-409 DC)**, `cut_aa` **-2.75 ms GPU**, `cut_vrs` **+0.32 ms GPU SLOWER** (4th independent confirmation to keep Software VRS ON!).
- **`merged1.txt` (tight A/B at 100% `merged_crowd`, 4,118 frames):** `no_shadows` **-10.79 ± 0.16 ms GPU**, `inside67` **-6.83 ± 0.40 ms GPU**, `inside75` **-5.54 ± 0.52 ms GPU**, `shadow_soft` (VSM bias 0) **-5.30 ± 0.68 ms GPU**, `shadow_csm` **-4.92 ± 1.00 ms GPU (+313 DC)**, `tsr100` **-1.04 ms GPU**, `no_volfog` **-0.73 ± 0.20 ms GPU**.
- **Joined Tower Skins (`TowerSkins`, PR 241 on isolated test branch `perf-tower-skins`, 100% & 20% res, audited by `perf-towers`):**
  - **Draw calls cut -52% to -72%:** `towers_35` `2,185 → 606` (**-1,579 DC**), `crowd_700` `1,801 → 766` (**-1,035 DC**), `merged_14` `2,609 → 1,188` (**-1,421 DC**).
  - **Frame & GPU impact:** `towers_35` 100% **56.5 → 80.6 fps** (GPU **-1.21 to -1.40 ms**, Draw -5.21 ms, Game -3.77 ms; **90.8 fps** with `TowerThrottle`); `crowd_700` 20% **97.6 → 121.9 fps** (GPU **-0.30 to -0.66 ms**); `merged_14` 100% had +0.48 ms GPU from VSM WPO invalidation (coexists cleanly with `TowerGroups` on 14 merged towers).
  - **10 m visual audit (45 ON/OFF pairs across 15 normal towers):** 11/15 look pixel-identical (`<0.1%` diff); 3 fixable skin bugs found before merge: (1) `M_TowerSkinGlass` `two_sided=True` + merged translucent sort (`LightningTower`, `Decoy`, `ShirtCannon`), (2) delayed mip streaming (`RampTower_aim`, `Lighthouse_aim`, `Freezer_idle`), (3) `HermitCrab` foreground edge shadow diff.

### Big Cuts (whole-block removals): `big-cuts.md`

# Big Cuts: Take It Away Completely, Then Replace It Cheaply

*Updated 24 December 2026 (19:22) — **v1.0**: **THREE complete 100%-res put-back ladders (`cut-ab-merged` + `cut-ab-crowd700` + `cut-ab-redwater`) + `MeshDrawCommandStats` + screenshots** (proving the ENTIRE lit game without shadows/post is ONLY `3.75 / 4.37 / 5.71 ms` GPU = `267 / 229 / 175 fps` GPU, AND catching the 45-pixel background Hero Buggy burning `57` BasePass DCs / `157k` tris = `12.1%` of Redwater BasePass!), **`TowerSkins` real-card Q2 stand-in result (`-52% to -72%` DCs, `towers_35` `56.5→80.6/90.8 fps`, `crowd_700` CPU ceiling `97.6→121.9 fps`, 11/15 pixel-identical at 10 m!)**, **first 100%-res `perf-all` X-ray (`perf-all-162814-1`, `666b6891`)**, **Desktop SM6 Lean (`ren-ed-lean.json`)**, **steady-state Mobile Forward (`ren-mobfwd.json`)**, **`ren-ab-towers_35` / `ren-half-towers_35` / `ren-ab-crowd_700` / `ren-half-crowd_700`**, **`painted/merged1`**, **`cut-bare`**, **`cut-norender`**, **audited `ren-ab-merged_crowd` / `ren-more-merged_crowd` / `cr-shadow-700`**, `cr-scale`, `coast1`, and full sub-0.2 ms forensic dissection of `perf-all` `unreal_and_unnamed`. All numbers at **1920×1080, 100% internal resolution** on RTX 4060.*

## The Most Important Line (Plain Words)

**The entire lit, textured, animated game — at full 100% 1080p — only takes `3.75 ms` GPU (`267 fps` GPU!) in `redwater_wave`, `4.37 ms` GPU (`229 fps` GPU!) in `crowd_700` (700 surfers + 45 towers), and `5.71 ms` GPU (`175 fps` GPU!) in `merged_crowd` (6 merged weapons + 450 surfers + Coast map + water + lighting + translucency).**

**We are missing 150–250+ fps because of JUST TWO MASSIVE WALLS — and fixing only one hits the other:**

1. **Wall #1 — Everything behind the picture (CPU + Unreal's own component/UI churn + Draw Calls):**
   - Even with 3D rendering completely OFF (`ShowFlag.Rendering 0`, GPU = `0.3–0.5 ms`), the finished game caps at **`94–117 fps` (`crowd_700`)**, **`108.5` avg / `147.6` med fps (`merged_crowd`)**, and **`162` avg / `230` med fps (`redwater_wave`)**.
   - Even with **Mobile Forward (`ren-mobfwd.json`, steady-state 100% 1080p)** cutting GPU time **3×–4×** (`redwater_wave` **3.42 ms = 292 fps GPU**, `crowd_700` **4.28 ms = 233 fps GPU**, `merged_crowd` **5.06 ms = 198 fps GPU**!), real FPS STILL caps at **`84.3 fps` (`crowd_700`, G 11.2 / D 9.9 / RHI 7.7)** and **`102.8 fps` (`merged_crowd`, G 8.8 / D 8.1 / RHI 5.5)** because of CPU/RT/RHI!
   - Turning off just `StaticMeshes` (ungrouped towers + tank + buggy) jumped **`74 → 124 fps` (+68%, `-5.50 ms` frame, `-1,012` DC)** in `crowd_700` AND **`88 → 166 fps` (+88%, `-5.31 ms` frame, `-838` DC)** in `redwater_wave`!
   - Even in **`perf-all`**, where tower groups, in-place pools, 60 Hz gliding, and parallel crowds already cut game tick time in half, **`unreal_and_unnamed` is STILL `4.17 ms` on `crowd_700` (54% of the whole GameThread!)**:
     1. **`EndOfFrameUpdates` (`1.61 ms` `crowd_700`, `1.16 ms` `towers_35`, `0.76 ms` `merged_crowd`):** Unreal's `SceneCulling` still updates **6,278–6,925 dynamic instances/frame** (and UE 5.9 defaults `AllowAsyncRenderThreadUpdatesEditorGameWorld=0` single-threaded on `-game` bench and `AllowAsyncRenderThreadUpdates=1` blocking GT instead of `2` Async!).
     2. **`UI` / Slate (`0.75 ms` `crowd_700`, `0.58 ms` `merged_crowd`):** `0.21 ms` `screens` + **`0.54 ms` hidden unnamed Slate** repainting 100+ widgets every frame (`120–250 Hz`). *(Built & pushed `HudCache` using `SInvalidationPanel` in `06384a66`!)*
     3. **`SyncBodies` + `Physics` (`0.52 ms` `crowd_700` vs `0.03 ms` `SyncBodies` parked — 10.7× driving jump!):** `ABuggyPawn`'s 12 components left `GenerateOverlapEvents=true` + `Driver` 19.6k-tri skeletal anim ticking every frame (`0.11 ms`). *(Built & pushed `BuggyClean` in `06384a66`!)*
     4. **`WorldTickMisc` + `DeferredTickTime` (`0.29–0.37 ms`):** 37 ticks across 7 tick groups, including **7 `FNiagaraWorldManager` ticks in `-game`** (`TargetDenyList: ["Game"]` already strips them from packaged Shipping/Game builds!), 7 separate `UPuffField` ticks, and 4 `LineBatchComponent` ticks.
   - **Live `perf-all` 100%-res Ceiling ABBA (`307049`: `CeilNoRender`, `CeilNoHud`, `CeilOneMeshNoHud`, `CeilNoTowerHud`, `CeilWall1`, `CeilNoGame`, `HudCache`, `AsyncEof`, `BuggyClean`, `PoolSleep`) + `.utrace` X-rays (`307131`/`307230`) are queued on the bench right now.**
2. **Wall #2 — Just TWO Graphics Passes Triple the GPU (`5.71 → 21.31 ms` in `merged_crowd`, `4.37 → 11.22 ms` in `crowd_700`, `3.75 → 10.27 ms` in `redwater_wave`):**
   - **Cliff #1 — Dynamic VSM Shadows (`+12.29 ms` GPU in `merged_crowd` = 65% of the card; `+3.41 ms` GPU + `-5.07 ms` Draw in `crowd_700`; `+2.77 ms` GPU in `redwater_wave`):** `cut_ism` proved **`10.14 ms` of `10.82 ms` `ShadowDepths` in `merged_crowd` is purely instanced weapons/surfers**!
     - **Stand-in A (keeps real dynamic VSM shadows!):** VSM Bias `0` + No Coarse Non-Nanite (`L5_vsm_normal` -> now `VsmTune` on `perf-all`) cuts **`-7.61 ms` GPU (`45 → 72 fps`, +60%)** on `merged_crowd` and `-1.22 ms` on `crowd_700` with almost no visible change!
     - **Stand-in B:** `WeaponShadows` soft ground ovals (`perf-all`) + `L2_csm4_reuse` (`-9.20 ms` GPU) / `L3_csm4_cached` (`38 → 70 fps`) attacks the entire **~10–12 ms** shadow cliff!
   - **Cliff #2 — TSR 200% History + Post-Processing (`+3.31 ms` GPU in `merged_crowd`, `+3.44 ms` GPU in `crowd_700`, `+3.75 ms` GPU in `redwater_wave` — BIGGER than shadows on Redwater!):** `cut_aa` alone saves **`-2.75 to -3.03 ms` GPU** (`TSR -2.36 to -2.64 ms`). `TSR 100%` (`tsr100`) saves **`-1.04 ms` GPU / `-1.69 ms` Frame** almost invisibly (`merged1`); `C2_all_cheap` hits **`45 → 98 fps` (`7.64 ms` GPU!)**; **Desktop SM6 Lean (`ren-ed-lean.json`, pure CVars — CSM4+Cache + FXAA + no AO/Nanite!) ALREADY hits `4.09 / 5.22 / 6.65 ms` GPU (`150–244 fps` GPU!) with HALF the RHI cost (`2.75–3.38 ms`) of Mobile Forward (`5.45–12.91 ms`)!** And **Mobile Forward (`ren-mobfwd.json`) hits `3.4–5.1 ms` GPU (`198–292 fps` GPU!)**.
   - **Cliff #3 — Hardware Occlusion Query Stall on RenderThread:** In `towers_35` (`ren-ab-towers_35`), `OccNone` (`AllowOcclusionQueries 0 + InstanceCulling.OcclusionCull 1`) jumped **`76 → 111 fps` (+46%, `-4.09 ms` Frame, `-3.76 ms` Draw, `-826` DC!)** — BIGGER than turning ALL shadows off (`76 → 91 fps`)! And `r.NumBufferedOcclusionQueries 2` (`OccBuf2`, now ON in `perf-all`) saved **`-3.25 ms` Draw / `-3.19 ms` Frame** on `crowd_700` invisibly!
   - **Object Bombshells (`mesh-cut-ab-merged_560.csv`, `mesh-cut-ab-crowd700_710.csv`, `mesh-cut-ab-redwater_710.csv`):**
     1. **`Sphere.Sphere` (960 tris) + `M_Puff` is the #1 mesh in ALL THREE scenes (`984,000 tris` × 2 = `1.97M tris/f` in `merged_crowd`, `346,560 tris` × 2 = `693k tris/f` in `crowd_700`, `144,960 tris` × 2 = `290k tris/f` in `redwater_wave`)!** *(Caught & fixed UE5 non-HISM `ISMC` LOD0 trap in `LightShapes.cpp` `db930641`: `Ball(3)` 1,280 tris -> `Ball(1)` 80 tris = **12× fewer tris than stock Sphere, -1.80M tris/frame**!)*
     2. **Hero Buggy (`Body` 27 mats + 4× `Wheel` 9 mats + `Driver`) = `57–63` BasePass DCs (`~230–252` total DCs!) AND 100% of the `157k–168k`-tri `AnisotropyPass` — EVEN WHEN ONLY ~45 PIXELS WIDE IN `redwater_wave` (`cut-ab-redwater_cut_ism.png`), where that tiny speck burns `157,316 tris` (`12.1%` of the entire BasePass!) and MORE DCs (`57`) than ALL 261 visible plants (`36` DCs) AND the giant centerpiece Water Tank (`42` DCs) because it has ZERO LODs!**
   - **Do NOT turn off Software VRS:** **5 independent 100%-res measurements** (`ren-more` `+1.54 ms`, `cut-ab-merged` `+0.90 ms`, `ren-half-towers_35` `+1.04 ms` frame, `cut-ab-redwater` `+0.32 ms`, `cut-ab-crowd700` `+0.20 ms`, `coast1` `+0.17 ms`) prove Software VRS + CAS **SAVES** GPU time — keep it ON!

---

## 1. Complete Put-Back-One-By-One Ladders (Empty → Full Game, 100% 1080p, Real RTX 4060)

### 1a. `merged_crowd` (6 merged weapons, 450 surfers — `cut-ab-merged`, 4,242 frames, raw block medians, log-aligned)

| Rung (empty → full game) | FPS | Frame (ms) | Game (ms) | Draw (ms) | **GPU (ms)** | **GPU Step** | Draw Calls | What Ate the Drop from the Ceiling |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **`00_norender`** (`ShowFlag.Rendering 0`) | **147.6** *(108.5 avg)* | 6.77 | 6.57 | 4.99 | **0.41** | *0-GPU ceil* | 112 | Pure finished-game CPU/RT floor |
| **`01_bare`** (all meshes/light/shad/post/water/sky OFF) | **116.0** *(143.3 full)* | 8.62 | 8.55 | 6.21 | **1.18** | **+0.77** | 124 | Bare UE5 Deferred renderer fixed GPU overhead |
| **`02_plus_sky`** (+ atmosphere, fog, sky) | **138.4** | 7.22 | 7.21 | 5.32 | **1.23** | **+0.05** | 129 | Sky & fog = **practically free (`+0.05 ms` GPU)** |
| **`03_plus_map`** (+ Nanite Coast map, Buggy, Water Tank — unlit) | **130.4** | 7.67 | 7.64 | 5.82 | **2.58** | **+1.35** | 284 | Whole map + car + tank unlit = `+1.35 ms` GPU (+155 DC) |
| **`04_plus_ism`** (+ 450 surfers, 6 merged weapons, plants, 1,025 spheres — unlit) | **63.3** | 15.81 | 13.86 | 14.81 | **4.57** | **+1.99** | 590 | ALL instanced gameplay geometry unlit = `+1.99 ms` GPU (+306 DC) |
| **`05_plus_light`** (+ deferred sun & sky lighting) | **115.8** | 8.64 | 8.46 | 6.19 | **5.02** | **+0.45** | 660 | Deferred lighting pass = `+0.45 ms` GPU |
| **`06_plus_water`** (+ SingleLayerWater sea) | **116.7** | 8.57 | 8.68 | 6.96 | **5.43** | **+0.41** | 674 | SingleLayerWater pass = `+0.41 ms` GPU |
| **`07_plus_trans`** (+ translucency / see-through effects) | **77.6** | 12.88 | 12.49 | 9.39 | **5.71** | **+0.28** | 670 | **ENTIRE LIT GAME (no shadows/post) = ONLY `5.71 ms` GPU (`175 fps` GPU!)** |
| **`08_plus_shad`** (+ VSM dynamic shadows) | **37.7** | 26.53 | 18.01 | 20.56 | **18.00** | **`+12.29`** | 878 | **CLIFF #1: VSM dynamic shadows alone add `+12.29 ms` GPU (`10.18 ms` ShadowDepths)!** |
| **`09_plus_post`** (+ TSR 200% + post-processing) | **45.5** | 21.99 | 14.46 | 16.63 | **21.31** | **`+3.31`** | 886 | **CLIFF #2: TSR 200% + post-processing add `+3.31 ms` GPU!** |
| **`10_full_base`** (+ SSAO, SSR, software VRS, occlusion queries) | **50.2** | 19.94 | 8.12 | 19.87 | **19.17** | **-2.14*** | 728 | *Turning Occlusion & software VRS back ON **SAVES** `-2.14 ms` GPU & `-158` DC!* |

### 1b. `crowd_700` (700 surfers, 45 towers — `cut-ab-crowd700`, 4,392 frames, raw block medians, log-aligned)

| Rung (empty → full game) | FPS | Frame (ms) | Game (ms) | Draw (ms) | **GPU (ms)** | **GPU Step** | Draw Calls | What Ate the Drop from the Ceiling |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **`00_norender`** (`ShowFlag.Rendering 0`) | **117.0** *(94.0 avg)* | 8.54 | 9.00 | 7.20 | **0.53** | *0-GPU ceil* | 242 | Finished-game CPU/RT floor with 700 surfers + 45 towers |
| **`01_bare`** (all meshes/light/shad/post/water/sky OFF) | **122.5** *(101.6 full)* | 8.16 | 8.20 | 6.41 | **1.29** | **+0.76** | 233 | Bare UE5 Deferred fixed GPU overhead |
| **`02_plus_sky`** (+ atmosphere, fog, sky) | **119.7** | 8.35 | 8.21 | 6.25 | **1.35** | **+0.06** | 232 | Sky & fog = **free (`+0.06 ms` GPU)** |
| **`03_plus_map`** (+ **45 ungrouped Towers**, Redwater map, Buggy, Tank — unlit) | **81.0** | 12.34 | 9.01 | **12.01** | **3.22** | **+1.87** | **2,052** | **TOWER DRAW-CALL WALL: `+1,820` Draw Calls, Draw `+5.76 ms` (`6.25→12.01`)!** |
| **`04_plus_ism`** (+ **ALL 700 surfers**, 6 weapons, puffs, plants — unlit) | **65.8** | 15.19 | 12.39 | 15.10 | **3.95** | **+0.73** | 2,326 | **ALL 700 surfers + weapons + plants unlit = ONLY `+0.73 ms` GPU!** |
| **`05_plus_light`** (+ deferred sun & sky lighting) | **91.0** | 10.99 | 10.78 | 9.22 | **4.34** | **+0.39** | 1,372 | Deferred lighting = `+0.39 ms` GPU |
| **`06_plus_water`** (+ SingleLayerWater) | **116.7** | 8.57 | 8.47 | 7.04 | **4.25** | **-0.08** | 1,356 | Redwater has minimal sea visible |
| **`07_plus_trans`** (+ translucency) | **104.1** | 9.61 | 9.61 | 8.52 | **4.37** | **+0.11** | 1,351 | **ENTIRE LIT 700-SURFER + 45-TOWER GAME (no shadows/post) = ONLY `4.37 ms` GPU (`229 fps` GPU!)** |
| **`08_plus_shad`** (+ VSM dynamic shadows) | **70.1** | 14.26 | 12.25 | 13.74 | **7.78** | **`+3.41`** | 1,784 | **CLIFF #1: VSM shadows add `+3.41 ms` GPU, `+433` DC, `+5.22 ms` Draw!** |
| **`09_plus_post`** (+ TSR 200% + post-processing) | **94.3** | 10.60 | 10.12 | 10.31 | **11.22** | **`+3.44`** | 1,822 | **CLIFF #2: TSR 200% + post add `+3.44 ms` GPU!** |
| **`10_full_base`** (+ SSAO, SSR, software VRS, occlusion queries) | **73.9** | 13.54 | 11.93 | 13.83 | **11.89** | **+0.68** | 2,235 | Full game baseline (Draw-bound at 13.83 ms!) |

### 1c. `redwater_wave` (Redwater full wave — `cut-ab-redwater`, 4,392 frames, raw block medians, log-aligned)

| Rung (empty → full game) | FPS | Frame (ms) | Game (ms) | Draw (ms) | **GPU (ms)** | **GPU Step** | Draw Calls | What Ate the Drop from the Ceiling |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **`00_norender`** (`ShowFlag.Rendering 0`) | **230.0** *(162.4 full)* | 4.35 | 5.10 | 3.65 | **0.00–0.32** | *0-GPU ceil* | 173 | Finished-game CPU/RT floor on Redwater wave (`+161%`!) |
| **`01_bare`** (all meshes/light/shad/post/water/sky OFF) | **159.8** *(145.3 full)* | 6.26 | 6.22 | 5.64 | **1.06** | **+0.74** | 148 | Bare UE5 Deferred fixed GPU overhead |
| **`02_plus_sky`** (+ atmosphere, fog, sky) | **179.2** | 5.58 | 5.50 | 4.88 | **1.12** | **+0.06** | 142 | Sky & fog = **free (`+0.06 ms` GPU)** |
| **`03_plus_map`** (+ Redwater map, standing towers, Tank, Buggy — unlit) | **139.5** | 7.17 | 6.94 | 7.09 | **2.44** | **+1.32** | 834 | Map + towers + tank + 45-px buggy = `+1.32 ms` GPU (**+692 DC!**) |
| **`04_plus_ism`** (+ wave surfers, weapons, 151 spheres, 261 plants — unlit) | **102.7** | 9.74 | 7.61 | 9.42 | **3.10** | **+0.66** | 1,104 | ALL wave surfers, weapons, puffs & plants unlit = ONLY `+0.66 ms` GPU! |
| **`05_plus_light`** (+ deferred sun & sky lighting) | **123.9** | 8.07 | 7.78 | 7.08 | **3.54** | **+0.44** | 1,081 | Deferred lighting = `+0.44 ms` GPU |
| **`06_plus_water`** (+ SingleLayerWater) | **148.6** | 6.73 | 6.64 | 6.27 | **3.58** | **+0.04** | 1,083 | Canyon water = `+0.04 ms` GPU |
| **`07_plus_trans`** (+ translucency) | **139.7** | 7.16 | 7.20 | 6.80 | **3.75** | **+0.17** | 1,090 | **ENTIRE LIT REDWATER WAVE (no shadows/post) = ONLY `3.75 ms` GPU (`267 fps` GPU!)** |
| **`08_plus_shad`** (+ VSM dynamic shadows) | **109.9** | 9.10 | 7.33 | 9.06 | **6.52** | **`+2.77`** | 1,452 | **CLIFF #1: VSM shadows add `+2.77 ms` GPU & `+362` DC (`cut-ab-redwater_base.png` vs `cut_shadows.png`)** |
| **`09_plus_post`** (+ TSR 200% + post-processing) | **100.7** | 9.93 | 7.97 | 10.44 | **10.27** | **`+3.75`** | 1,466 | **CLIFF #2 (BIGGEST ON REDWATER!): TSR 200% + post add `+3.75 ms` GPU!** |
| **`10_full_base`** (+ SSAO, SSR, software VRS, occlusion queries) | **88.1** | 11.35 | 8.75 | 11.31 | **10.33** | **+0.06** | 1,617 | Full game baseline (Draw-bound at 11.31 ms, GPU 10.33 ms) |

*`cut-ab-towers35` and `cut-ab-dam` follow next in `cut-ab-batch`.*

---

## 2. Deep Forensic Breakdown: `perf-all` Ceiling & Every Sub-0.2 ms Piece of `unreal_and_unnamed`

*Sources: `perf-all-153117-1-{crowd_700,merged_crowd,towers_35}.{json,csv}` + Unreal Insights call-trees (`gt_crowd_700.csv`, `rt_crowd_700.csv`) + UE 5.9 source (`LevelTick.cpp`, `InstancedStaticMesh.cpp`, `SceneRenderBuilder.cpp`, `SceneCulling.cpp`). Live 100%-res ON/OFF `perf-all` Ceiling ABBA (`CeilNoRender`..`CeilWall1`..`CeilNoGame`, commit `06384a66`) and `.utrace` X-rays under `ShowFlag.Rendering 0` are queued on `perf/queue` (`159681`, `159727`, `159775`).*

### 2a. Where the Milliseconds Go on `perf-all` GameThread (Sorted, Down to 0.1 ms)

| GameThread Component (and whether inside `unreal_and_unnamed`) | `crowd_700` (45 towers, 700 surfers) | `merged_crowd` (6 merged wpns, 8 towers) | `towers_35` (35 towers, parked) | Who Causes It & How to Make It Disappear Completely |
|---|---:|---:|---:|---|
| **GameThread Total (`perf-all-153117-1`)** | **7.72 ms** (non-wait: **7.37 ms** ≈ **136 fps** GT ceil) | **6.09 ms** (non-wait: **4.53 ms** ≈ **221 fps** GT ceil) | **6.19 ms** (non-wait: **3.38 ms** ≈ **296 fps** GT ceil) | **In `crowd_700`, `GameThread` (7.37 ms work) ALREADY caps FPS at ~136 even at 0 GPU; in `merged_crowd`, `RenderThread` (7.65 ms) + `GPU` cap it!** |
| 1. **`EndOfFrameUpdates`** *(unnamed — #1 of `unreal_and_unnamed`!)* | **1.61 ms** | **0.76 ms** | **1.16 ms** | **WHO:** `UWorld::SendAllEndOfFrameUpdates` -> `DeferredRenderUpdates` on every dirty ISMC/SMC. `SceneCulling` STILL updates **6,278 (`crowd_700`) / 6,925 (`towers_35`) / 5,358 (`merged_crowd`) dynamic instances/frame** (84–91% of all dynamic instances!) because `FTowerArt` updates moving-part ISMCs + `Settling` prev-transforms every frame, and `FInstancePool` only skips static upload for `Used <= 8` (and re-uploads stationary `bReplayedKept` pools on non-step frames!). **UE 5.9 catch:** `AllowAsyncRenderThreadUpdatesEditorGameWorld` defaults to **`0` (single-threaded on `-game` bench!)** and `AllowAsyncRenderThreadUpdates` defaults to **`1` (blocking GT ParallelFor, NOT `2` Async!)**. **FIX:** (a) 1 single static/VAT mesh per tower -> 0 `FTowerArt` updates; (b) `AsyncEof` = `2` (pushed in `06384a66`); (c) skip `FInstancePool::End()` uploads when stationary. |
| 2. **`UI` / Slate total** (`0.54 ms` unnamed + `0.21 ms` `screens`) | **0.75 ms** | **0.58 ms** | **0.63 ms** | **WHO:** `SRoundScreens::OnPaint` (`0.16–0.21 ms`) + **hidden unnamed Slate (`0.42–0.54 ms`)**: `Slate_PaintSlowPath`, `DrawWindows_Private` (0.14 ms), `GatherWindowElements` (0.15 ms), `Slate::AddElements` (0.14 ms), plus `0.07 ms` RT. `RoundScreens.cpp:221` called `Invalidate(Paint)` every single frame at 120–250 Hz! **FIX:** **`HudCache` (`SInvalidationPanel` at 30/60 Hz while driving, full-rate in modal/aim/countdown — pushed in `06384a66`!)** cuts ~75–85% of Slate CPU with zero blur/VRAM! |
| 3. **`surfers_walk`** *(named `TickActors`)* | **0.72 ms** | **0.52 ms** | **0.33 ms** | **WHO:** `ACrowd::Advance` (`CrowdFast` parallel). **CUT:** 30 Hz step for far surfers > 40 m. |
| 4. **`towers_aim` + `towers_move_parts`** *(named `TickActors`)* | **0.70 ms** (`0.46`+`0.24`) | **0.14 ms** (`0.11`+`0.03`) | **0.59 ms** (`0.40`+`0.19`) | **WHO:** 45 towers scanning surfers & computing part transforms. **CUT:** 1-mesh/VAT tower eliminates `towers_move_parts` (`0.24 ms`) AND `~0.6–0.9 ms` of `EndOfFrameUpdates`! |
| 5. **`weapons_draw`** *(named `TickActors`)* | **0.63 ms** | **0.76 ms** | **0.30 ms** | **WHO:** `AArsenal::Draw` + `DrawWater` + `Thrower::Draw` uploading weapon prop matrices every frame. |
| 6. **`SyncBodies` + `Physics`** *(unnamed — #3 of `unreal_and_unnamed`!)* | **0.52 ms** (`0.30`+`0.22`) | **0.42 ms** (`0.20`+`0.22`) | **0.30 ms** (`0.03`+`0.27`) | **WHO:** `SyncBodies` jumped **10.7×** driving (`0.301 ms`) vs parked (`0.028 ms`)! `ABuggyPawn`'s 12 components left default `GenerateOverlapEvents=true` despite **ZERO overlap bindings anywhere in the codebase**! **FIX:** **`BuggyClean` (pushed ON by default in `06384a66`!)** disables overlaps on all 12 buggy components. |
| 7. **`EventWait` (`Sync_RenderingThread`)** *(unnamed)* | **0.35 ms** | **1.56 ms** | **2.81 ms** | **WHO:** GameThread stalling on RenderThread 1 frame behind. Disappears once RenderThread < GameThread. |
| 8. **`rest_of_round`** *(named `TickActors`)* | **0.33 ms** | **0.18 ms** | **0.31 ms** | **WHO:** `ARoundGame::Tick` (wave logic, `TankActor::Animate` moving Wave/Goggles/Eyes every frame, `Finds`, `Surprises`). |
| 9. **`WorldTickMisc` + `DeferredTickTime`** *(unnamed)* | **0.29 ms** (`0.17`+`0.12`) | **0.37 ms** (`0.23`+`0.15`) | **0.31 ms** (`0.15`+`0.16`) | **WHO:** 37 registered ticks across 7 tick groups — including **7 `FNiagaraWorldManagerTickFunction`s in `-game`** (`TargetDenyList: ["Game"]` already strips Niagara from packaged Shipping/Game builds!), plus 7 separate `UPuffField` ticks and 4 `LineBatchComponent` ticks. |
| 10. **`surfers_draw`** *(named `TickActors`)* | **0.26 ms** | **0.22 ms** | **0.23 ms** | **WHO:** `ACrowd::Draw` (`CrowdFast`). |
| 11. **`ViewportMisc`** *(unnamed)* | **0.21 ms** | **0.18 ms** | **0.23 ms** | **WHO:** `UGameViewportClient::Draw` (`CalcSceneView`, `BeginRenderingViewFamily`). |
| 12. **`EngineTickMisc` + `PlayerControllerTick`** *(unnamed)* | **0.19 ms** | **0.21 ms** | **0.21 ms** | **WHO:** `UEngine::Tick` + `ARoundController::PlayerTick`. |
| 13. **`Animation`** *(unnamed)* | **0.11 ms** | **0.12 ms** | **0.12 ms** | **WHO:** Single `ABuggyPawn::Driver` `USkeletalMeshComponent` (19.6k tris, running `AnimationParallelEvaluation` every frame). **FIX:** **`BuggyClean` (pushed in `06384a66`!)** enables URO + 30 Hz tick on the tiny 40 px driver! |
| 14. **`buggy` + `minimap` + `animals` + `weapons` + `BatchUpdate` + `RenderAssetStreaming`** | **0.61 ms** | **0.61 ms** | **0.61 ms** | Small individual items (0.08–0.13 ms each); `RenderAssetStreaming` already cut 6× (0.52 → 0.08 ms) by `perf-all`. |

### 2b. Where the Milliseconds Go on `perf-all` RenderThread (`Draw` — NOW THE #1 BOTTLENECK AT 100% RES!)

**First 100%-res `perf-all` X-ray (`perf-all-162814-1`, `666b6891` — BEFORE `OccBuf2`, `VsmTune`, `LightBall` 80-tri, `TankStatic`, `BuggyClean`, `PoolSleep`):**
- `merged_crowd`: ALREADY jumped **`46 → 86.6 fps`** (1% low `30.3`), GPU **`21.4 → 10.11 ms` (-53%, `ShadowDepths 1.32 ms`!)**, **RenderThread `11.43 ms` is NOW THE BOTTLENECK** (`EventWait/Visibility = 3.76 ms` [33%!], `RenderOther = 2.49 ms`, `Game = 7.74 ms`, `unreal_and_unnamed = 3.96 ms`)!
- `towers_35`: **`78.9 fps`** (1% low `26.9`), GPU `10.13 ms`, **RenderThread `12.57 ms` is THE BOTTLENECK** (`EventWait/Visibility = 3.36 ms`, **`BeginOcclusionTests = 823.2` DCs [38% of all 2,189 DCs!]**, `RenderOther = 2.77 ms`, `Game = 7.45 ms`, `unreal_and_unnamed = 4.40 ms`)!
- `crowd_700`: **`91.4 fps`** (1% low `37.1`), GPU `9.70 ms`, **RenderThread `10.63 ms` is THE BOTTLENECK** (`EventWait/Visibility = 3.25 ms`, `BeginOcclusionTests = 453.2` DCs, `RenderOther = 2.35 ms`, `Game = 8.79 ms` [non-wait `6.68 ms`: `EndOfFrameUpdates 1.54`, `UI 0.72`, `SyncBodies 0.39`, `Physics 0.31`, `WorldTickMisc+Deferred 0.34`, `Animation 0.12`])!

*Why `Draw` stayed `5.0–8.6 ms` even under `ShowFlag.Rendering 0`:* `SceneRenderBuilder.cpp:891` skips `RenderNode.Function`, **but `SendAllEndOfFrameUpdates` RT commands (`UpdatePrimitiveTransforms`, `UpdateInstances`, `GPUScene`), `FRDGBuilder` setup/flush, and `Slate::DrawWindow_RenderThread` still run!**
- `EventWait/Visibility` + `InitViews_Scene`: **3.50–3.96 ms** on `666b6891` (**`OccBuf2` & `OccNone` directly target this 3.25–3.76 ms stall!**)
- `RenderOther` + `RenderThreadOther`: **3.18–3.60 ms** (scene primitive/instance ingestion for updated instances/f — `PoolSleep` + `TowerSkins` directly target this!)
- `RDG_CollectResources` + `RDG` + `RDG_Execute`: **1.41–1.76 ms** (338 RDG passes, 310 buffers, 140 textures in UE5 Deferred!)
- `RenderShadows` + `ShadowInitDynamic`: **0.84–1.01 ms** | `UpdatePrimitiveInstances` + `UpdateGPUScene`: **0.27–0.38 ms** | Pass recording + Slate: **0.65–0.75 ms**.

---

## 3. Big Cuts Table (> 10% Impact Only — Q1 Gone Completely vs Q2 Cheapest Stand-In, 100% Res)

*Sorted by measured real-card FPS / GPU gain. All `cut-ab-*`, `ren-ab-*`, `cr-shadow-700`, `merged1`, and `ren-mobfwd` numbers below are **100% ground-truth log/event-aligned at 100% internal resolution**.*

| Thing (Whole Approach or Block) | FPS now (`merged` / `700` / `towers` / `red`) | FPS without it (Q1, real card) | Cheapest Stand-In (Q2) | FPS with Stand-In | What You'd Notice | Notes / Stacking |
|---|---|---|---|---|---|---|
| **1. Whole 3D Renderer OFF (`ShowFlag.Rendering 0` — Ceiling)** | 46–50 / 74–83 / 76 / 88–95 | **`merged`: `50 → 148` med (`108.5` avg), GPU `0.41 ms`**; **`700`: `74 → 117` med (`94.0` avg), GPU `0.53 ms`**; **`red`: `88 → 230` med (`+161%`!, `162.4` avg), GPU `0.00–0.32 ms`** (`cut-norender`, `cut-ab-*`); **`cut-bare`**: `143.3 / 101.6 / — / 145.3 fps` | `perf-all` + `BuggyClean` + `HudCache` + `AsyncEof` + `PoolSleep` + 1-mesh towers | *queued* (`307049` `res-perf-ceil-abba2`) | Blank 3D viewport (diagnostic ceiling) | **Proves Wall #1:** GPU cuts alone hit this CPU/RT ceiling unless paired with `perf-all` + `unreal_and_unnamed` fixes! |
| **2. Whole Renderer Approach: Desktop SM6 Lean (`ren-ed-lean` / `fast_tsr0_100`) vs Mobile Forward (`ren-mobfwd`)** | 46 / 83 / — / 88–95 | **Mobile Forward (`ren-mobfwd`):** GPU **`5.06 ms` (`merged`, -76%) / `4.28 ms` (`700`, -63%) / `3.42 ms` (`red`, -66%)**, but RHI **`5.5–12.9 ms`** (no Nanite, 5.8–7.3M tris) AND **`PCD3D_ES3_1` has NO TSR (`bSupportsGen5TemporalAA=false`), breaking all `DitherTemporalAA` weapon clouds!** **Desktop SM6 Lean (`ren-ed-lean` vs `ren-ed-sm6` baseline `8.80 / 10.32 / 11.78 ms`):** GPU **`6.65 ms` (`merged`) / `5.22 ms` (`700`) / `4.09 ms` (`red`)** with RHI **`2.75–3.38 ms` (2×–4× lower RHI!)** | **Desktop SM6 Fast (`fast_tsr0_100`)**: CSM3/CSM2 1536 reuse + **Low TSR 100% (`0.95 ms`)** + SSAO 0 + sky-only half-res water + VRS ON + `WeaponShadows` + `LightBall` 80-tri | **`ren-ed-lean`: `109.0 fps` (`merged`, 1% low `31.2`) / `97.3 fps` (`700`, 1% low `23.3`)**; **`fast_tsr0_100` (`merged` on yardstick): `7.95 ms` GPU (`7.03 ms` w/ CSM2 1536, `-3.25 ms` vs `perf-all` Ultra, 1% GPU `9.39 ms = 106 fps`!)** | **`fast_tsr0_100` keeps crisp edges, tropical water, AND clean see-through weapon clouds (`diff>32 = 1.82%`); live PNGs prove TAA/FXAA & Mobile Forward wreck `DitherTemporalAA` weapon clouds into gray static/balloons!** | **GAME-CHANGING PROOF:** Desktop SM6 CVars (`fast_tsr0_100` / `ren-ed-lean`) ALREADY reach **4–7 ms GPU at 100% 1080p** with **2×–4× lower RHI** AND working TSR dithered clouds — **zero Mobile Forward rewrite needed!** **Wall #1 (CPU/RT) is the true gate to 200+ fps!** |
| **3. Instanced Static Meshes All Off (`ShowFlag.InstancedStaticMeshes 0`)** | 50 / 74–78 / — / 88 | **`merged`: `50 → 142 fps` (+184%, `-12.89 ms` GPU, `SD -10.14 ms`, `-347` DC!)** (`cut-ab-merged`); **`700`: `74 → 96 fps` (+30%, `-1.88 to -2.12 ms` GPU, `-363` DC)** (`cut-ab-crowd700`, `cr-shadow-700`); **`red`: `88 → 105 fps` (+19%, `-1.26 ms` GPU, `-294` DC)** (`cut-ab-redwater`) | Keep all models; cut only their **VSM shadows** (#5) & **960-tri Puff/Ball spheres -> 80-tri `LightBall`** (`db930641`) | See #5 & Objects #1 | All surfers, weapons, puffs & plants vanish (`cut-ab-merged_cut_ism.png`, `cut-ab-crowd700_cut_ism.png`, `cut-ab-redwater_cut_ism.png`) | Proves **`10.14 ms` of `10.82 ms` `ShadowDepths` in `merged_crowd` comes purely from ISMs**, while in `crowd_700`/`redwater_wave` all surfers+weapons+plants are only `1.26–1.88 ms` GPU! |
| **4. Render Resolution / Fill Rate (`100% → 75% / 67% / 50% / 25%`)** | 46–50 / 74–83 / — / 88–95 | **`merged` 50%:** `50 → 140 fps` (+179%, `-12.45 ms` GPU); **`merged` 25%:** GPU `21.35 → 6.22 ms` (`-15.13 ms` / -71%!); **`700` 50%:** `74 → 96 fps` (+31%, `-4.71 ms` GPU); **`red` 50%:** `88 → 121 fps` (+37%, `-4.17 ms` GPU); **`merged` 67%:** `-6.83 ms` GPU (`merged1`) | **75% internal scale + TSR 100% (`inside75`)**: `merged` **`-5.54 ms` GPU / `-5.68 ms` Frame** (`merged1`), Coast **`-2.67 ms` GPU** (`coast1`) | **75%: 80 / 101 / — / 114 fps** (`TOGETHER.md`) | 75% slightly softens thin edges & fine ground paint while driving; 50% visibly softer | Proves **71% of `merged_crowd` GPU (`15.1 ms`) is pixel/VSM-page fill**. |
| **5. Dynamic Shadows (VSM on Non-Nanite Weapons/Towers/Surfers)** | 45–50 / 74–78 / 76–77 / 88–95 | **`merged`: `50 → 112 fps` (+124%, `-10.79 to -11.89 ms` GPU, `-204` to `-235` DC)**; **`700`: `74 → 98 fps` (+33%, `-3.05 to -3.48 ms` GPU, `-5.07 to -10.36 ms` Draw, `-430` DC)**; **`towers`: `77 → 132 fps` (+71%, `-3.51 ms` frame, `-304` DC)** (`ren-half-towers_35`); **`red`: `-2.80 ms` GPU, `-409` DC** (Draw-capped at 88→93); **`coast`: `-2.50 ms` GPU** | **A (keeps real VSM!):** `VsmTune` / `L5_vsm_normal` (VSM bias `0` + no coarse non-Nanite, ON in `perf-all`). **B:** `WeaponShadows` soft ground ovals (`perf-all`) + `L2_csm4_reuse` / `L3_csm4_cached` | **`L5_vsm_normal` (`merged`): `45 → 72 fps` (+60%, `-7.61 ms` GPU, `-7.82 ms` frame)**; **`shadow_soft`: `-5.30 ms` GPU** (`merged1`); **`L2_csm4_reuse`: `-9.20 ms` GPU**; **`L3_csm4_cached`: `38 → 70 fps`**; **`towers` CSM4+reuse: `76 → 88 fps` (`-1.54 ms` GPU)** | `VsmTune` keeps real VSM shadows (nearly invisible); `WeaponShadows` gives soft ovals under flying weapons; `cut-ab-redwater_cut_shadows.png` confirms static Tank+Tower ground shadows carry 90% of visual grounding (perfect for cached CSM!) | **#1 single graphics cut!** Adds **`+12.29 ms` GPU** in `merged_crowd`, **`+3.41 ms` GPU + `+5.22 ms` Draw** in `crowd_700`, and **`+2.77 ms` GPU** in `redwater_wave`. |
| **6. Static Meshes All Off (`ShowFlag.StaticMeshes 0` — Standing Towers + Tank + Buggy)** | 50 / 74 / — / 88 | **`red`: `88 → 166 fps` (+88%, `-5.31 ms` frame, `-3.78 ms` GPU, `-838` DC!!)** (`cut-ab-redwater`); **`700`: `74 → 124 fps` (+68%, `-5.50 ms` frame, `-5.26 ms` GPU, `-1,012` DC!!)** (`cut-ab-crowd700`); **`merged`: `50 → 100 fps` (+100%, `-10.10 ms` GPU, `-367` DC)** (`cut-ab-merged`) | 1 joined mesh per tower (`TowerSkins` PR 241), merge Water Tank 44 static parts (73→1), add LODs + merge Hero Buggy 68 mats (→4) | `TowerSkins` already hits **`56.5 → 80.6/90.8 fps`** (`towers_35`) & **`97.6 → 121.9 fps`** (`crowd_700` CPU ceil); Tank/Buggy queued (`307315`) | Invisible if properly baked | **#1 draw-call & static-shadow wall in EVERY non-merged scene (`+1,820` DC in `crowd_700`, `+692` DC in `redwater_wave`)!** |
| **7. Occlusion Query Sync Wait (RenderThread Stall)** | 50 / 74–78 / 76 / 88 | **`towers_35` `OccNone` (`AllowOcclusionQueries 0 + InstanceCulling.OcclusionCull 1`):** **`76 → 111 fps` (+46%, `-4.09 ms` frame, `-3.76 ms` Draw, `-0.32 ms` GPU, `-826` DC!!)** (`ren-ab-towers_35` audited); **`merged` `cut_occ`:** Draw **`-12.27 ms` (`50 → 110 fps`, GPU still 21.5 ms)**; **`red` `cut_occ`:** `88 → 97 fps` (+10%, `-115` DC); **`700` `occl_hzb`:** Draw `-1.86 ms`, `-452` DC | **`OccBuf2` (`r.NumBufferedOcclusionQueries 2`, ON in `perf-all`)** or `OccNone` + GPU InstanceCulling occlusion | **`700` `OccBuf2`: `-3.25 ms` Draw, `-3.19 ms` Frame (0.00 ms GPU!)** (`cr-shadow-700` audited); **`towers_35` `OccBuf3`: `76 → 83 fps` (`-1.37 ms` Draw)** | **Completely invisible** (at worst 1-frame pop-in on fast whip-pan) | **Bigger than turning ALL shadows off in `towers_35` (`111` vs `91 fps`)!** Essential whenever RenderThread is near the cap! |
| **8. TSR 200% History + Post-Processing + Cheap Stack (`fast_tsr0_100` / `C2_all_cheap`)** | 45–50 / 74 / — / 88–95 | **`red`:** `cut_post` **`88 → 108 fps` (+22%, `-3.26 ms` GPU, `TSR -2.35`)**, `cut_aa` **`-2.75 ms` GPU** (ladder `+3.75 ms`!); **`merged`:** `cut_aa` `50 → 59 fps` (+17%, **`-3.03 ms` GPU**, `TSR -2.64`), `cut_post` `50 → 58 fps` (`-2.71 ms` GPU); **`700`:** `cut_post` `74 → 84 fps` (+14%, **`-3.15 ms` GPU**), `cut_aa` **`-2.93 ms` GPU** (`TSR -2.61`) | **Low TSR 100% (`fast_tsr0_100` — mandatory for `DitherTemporalAA` clouds!):** drops TSR from `2.35–2.64 ms` down to **`0.95 ms` GPU** (`-1.4 to -1.7 ms` GPU! `tsr100` alone saves `-1.04 ms` GPU / `-1.69 ms` Frame on `merged1`, `-0.88 ms` on Coast) | **`fast_tsr0_100` (`merged`): `7.95 ms` GPU (`-3.25 ms` vs `perf-all` Ultra, `7.03 ms` w/ CSM2 1536, `5.85 ms` at 75% scale)**; **`C2_all_cheap` (`merged`): `45 → 98 fps` (`7.64 ms` GPU)** | **Low TSR 100% is near-invisible & keeps clean see-through weapon clouds!** *(Live unpaused PNGs prove TAA causes salt-and-pepper static and FXAA turns faded clouds into solid gray balloons — do NOT swap TSR for TAA/FXAA!)* | **CLIFF #2 (`+3.31 / +3.44 / +3.75 ms` GPU across ALL THREE ladders — BIGGER than shadows on Redwater!)** Low TSR 100% harvests `~1.5 ms` GPU cleanly without breaking clouds! |
| **9. Nanite Map (`ShowFlag.NaniteMeshes 0`)** | 50 / 74 / 76 / 88 | **`700`: `74 → 105 fps` (+42%, `-3.99 ms` frame, `-3.21 ms` Draw, `-1.83 ms` GPU)** (`cut-ab-crowd700`); **`red`: `88 → 105 fps` (+19%, `-1.82 ms` frame, `-2.23 ms` GPU)** (`cut-ab-redwater`); **`merged`: `50 → 56 fps` (+11%, `-1.08 ms` GPU)** (`cut-ab-merged`) | `r.Nanite 0` (render as ordinary static meshes) | **`merged` `L7_no_nanite`: only `-0.39 ms` GPU (+129 DC)**; **`towers_35`: `-0.80 ms` GPU (+156 DC)** | Almost invisible (slight silhouette pop); hiding Nanite removes whole map | Turning Nanite OFF to ordinary meshes only saves `0.4–0.8 ms` GPU (and adds +129–156 DC), whereas map geometry itself is `1.1–2.2 ms` GPU. |
| **10. Deferred Lighting (`ShowFlag.Lighting 0`)** | 50 / 74 / — / 88 | **`merged`: `50 → 58 fps` (+15%, `-2.39 ms` GPU)**; **`700`: `-2.34 ms` GPU**; **`red`: `88 → 98 fps` (+11%, `-2.16 ms` GPU)** (`cut-ab-*`) | Mobile Forward / simpler shading model (see #2 above) | See Mobile Forward (`3.4–5.1 ms` GPU) | Flat unlit colors without shading | Shows deferred lighting + SSAO + reflection env = ~2.16–2.39 ms GPU consistently across all 3 scenes. |
| **11. Standing Towers (33–129 parts × 35–45 towers)** | `towers_35` / `crowd_700` | `cut_static`: **`74 → 124 fps` (+68%, `-1,012` DC)** on `crowd_700`; `CeilNoTowersMesh` queued | **1 joined baked skin mesh per tower (`TowerSkins` PR 241 — MEASURED!)** | **`towers_35` (100%): `56.5 → 80.6 fps` (+43%, `90.8` w/ `TowerThrottle`), DC `2,185 → 606` (-72%!), GPU `-1.21 to -1.40 ms`!** **`crowd_700` (20% CPU ceil): `97.6 → 121.9 fps` (+25%), DC `1,801 → 766` (-57%!), Game `-1.73 to -3.77 ms`, Draw `-1.78 to -5.21 ms`!** | **11/15 towers `<0.1%` pixel diff at 10 m** (3 small fixable glass/mip/shadow issues found) | **PROVEN MASSIVE Q2 STAND-IN WIN!** Collapses tower DCs by 52–72% and lifts CPU ceiling +25% on `crowd_700`! |
| **12. HUD / Screens (`SRoundScreens` Slate Paint every frame)** | `perf-all`: `0.75 ms` GT + `0.07 ms` RT | *queued* (`CeilNoHud`, `AllHud`) | **`HudCache` (`SInvalidationPanel` at 30/60 Hz while driving, pushed in `06384a66`)** | *queued* (`CeilWall1`) — est. `-0.55 to -0.65 ms` GT | **Completely invisible** at 30–60 Hz (modal/aim/countdown stay full rate) | Removes hidden `0.54 ms` unnamed Slate work + `0.21 ms` `screens` from `unreal_and_unnamed`. |

*Verified **< 10% alone** across both `merged_crowd` & `crowd_700` (omitted above): `SingleLayerWater` (`-0.22 to -0.41 ms` GPU), `Translucency` (`-0.28 ms` GPU), `Sky+Fog` (`-0.05 ms` GPU), `SSR` (`-0.06 ms`), `SSAO` (`-0.45 to -0.50 ms` GPU). Watch `dam_wave` (7,120 plants + Dam lake) in `cut-ab-batch` for map-specific >10% cuts.*

---

## 4. Object-by-Object Outliers (Counted From Models, Levels & Live `MeshDrawCommandStats`; FPS Isolation Queued)

*Sorted by worst performance waste per visible pixel (huge invisible or near-invisible wins first).*

| Object / Model Group | Exact Cost Now (`counted` + `mesh-coast1850` + `mesh-cut-ab-merged_560` + `mesh-cut-ab-crowd700_710`) | Materials / Draw Calls | WPO / Shadow / LODs | Simplification / Stand-In (Status) | FPS Gained (where it matters) | What You'd Notice |
|---|---|---|---|---|---|---|
| **1. Puffs, Drops, Sparks & Tornado Balls (`/Engine/BasicShapes/Sphere.Sphere`)** | **#1 MESH IN ALL THREE SCENES:** **`984,000 tris`** (`1,025` inst × 2 = `1.97M tris/f`) in `merged_crowd`; **`346,560 tris`** (`361` inst × 2 = `693k tris/f`) in `crowd_700`; **`144,960 tris`** (`151` inst × 2 = `290k tris/f`) in `redwater_wave`! | 1–2 mats (`M_Puff` = **#1–2 material!**) | `M_Puff` masked -> runs BOTH DepthPass & BasePass; `Balls` casts shadows; **960 tris/sphere!** | **DONE ON `perf-all` (`db930641`):** Fixed `LightShapes.cpp` UE5 non-HISM ISMC LOD0 trap (`Ball(3)` 1,280 tris -> **`Ball(1)` 80-tri smooth icosphere = 12× fewer tris, `-1.80M` tris/frame**!) + `LightTornado` 1-piece mesh (26 balls -> 1 twister)! | *queued* (`LightShapes`, `StandInCheapPuffs`, `PuffsGone`) | **Completely invisible** on drops/sparks/puffs (±0.5–1.4 px smooth sphere) |
| **2. Weapon Props (585 pieces, 425 cast shadows)** | Up to **28.5k tris each** (`Whale` 28.5k, `Nest` 24.9k, `Find_Wheel` 23.0k, `GrownUp` 16.2k, `Sharknado` 27.4k, `Wave_L/R` **109k tris** in `crowd_700` & **86k** in `redwater_wave`, `FloWave` 43–64k, `Boing` 15.4k) | 1–5 mats; ALL use `M_Prop` **`BLEND_MASKED` + `two_sided=True`** | WPO + full VSM shadows = **`10.14 ms` `ShadowDepths` in `merged_crowd`!** **ZERO LODs across all 585 pieces!** | 1) **`VsmTune`** (`-7.61 ms` GPU, keeps VSM shadows, ON in `perf-all`!) + **`WeaponShadows`** soft ovals (`perf-all`); 2) Unreal auto-LODs (50%/20%) on 113 pieces > 5k tris; 3) Solid-or-gone fade (`SkipBelow 0.55`) | **`-7.61 to -11.89 ms` GPU** (`45 → 72–112 fps` in `merged_crowd`!) | `VsmTune` keeps real shadows; `WeaponShadows` gives soft ovals; LODs invisible > 25 m; removing stipple looks **better** |
| **3. Hero Buggy (Default Car)** — even when only 45 px wide! | **#1 DRAW-CALL MESH IN `crowd_700` & `redwater_wave`:** **`Body` = `27` BasePass DCs (`101,776 tris`) + 3–4× `Wheel` = `27–36` BasePass DCs (`34k–45k tris`) + `Driver` (`19.6k`) = `57–63` BasePass DCs (`~230–252` total DCs!)**, **100% of the `157k–168k`-tri `AnisotropyPass`**, + `SyncBodies` `0.30 ms` driving (10.7× parked)! **In `redwater_wave` (`cut-ab-redwater_cut_ism.png`), the buggy is a tiny ~45-pixel speck in the background yet still burns `157,316 tris` (`12.1%` of the entire BasePass!) and MORE DCs (`57`) than ALL 261 visible plants (`36`) AND the centerpiece Water Tank (`42`)!** | **68 material slots** (`Body`: 28, each `Wheel`: 9) | Casts dynamic shadow; **ZERO LODs**; `GenerateOverlapEvents=true`; Anisotropic materials | 1) **`r.AnisotropicMaterials=0`** (ON in `perf-all`, kills 157k–168k-tri Aniso pass); 2) **`BuggyClean`** (pushed in `06384a66`: overlaps off + 30 Hz Driver URO); 3) Unreal auto-LODs + bake/merge Buggy to 3–4 mats like `MonsterTruck` (53k/4) & `Motorcycle` (22k/3) | *queued* (`BuggyClean`, `BuggyGone`, `StandInSimpleBuggyTank`) | **Completely invisible** |
| **4. Standard Towers (15 types, up to 45 standing)** | **#1 STATIC GEOMETRY WALL in `crowd_700`:** `StaticMeshComponent` = **`1,932,938 tris` / `345` BasePass DCs (`+1,820` total DCs in ladder!)**. Worst single parts in `crowd_700`: `01_Dock_and_accumulator` (**132k**), `Core_Penguin_Yaw` (**106k**), `F6_SeaKing` (**75k**), `LW_Body` (**73k**), `Core_Icebox` (**67k**), `O4_Relays` (**56k**), `LW_Head` (**48k**)! | **1,820–2,190 DCs**; `two_sided=True` on 11 newer towers | All pools `Movable`; 6,925 updated instances/f (`EndOfFrameUpdates` 1.16–1.61 ms); older 4 towers missing LODs | **MEASURED (`TowerSkins` PR 241):** 1 baked skin mesh per tower (`2,185→606` DCs on `towers_35`, `1,801→766` on `crowd_700`, `2,609→1,188` on `merged_14`!) + static/moving split (`perf-towers`) | **`TowerSkins`: `towers_35` `56.5→80.6 fps` (`90.8` w/ throttle), `crowd_700` CPU ceil `97.6→121.9 fps` (-52% to -72% DCs!)** | **11/15 towers pixel-identical (`<0.1%` diff) at 10 m** (3 fixable glass/mip/edge bugs) |
| **5. Water Tank (`ATankActor`)** — center of every map | **164,810 tris** across **73 components** (**71,174 tris / 19 DCs** visible on Coast) + hidden 84k-tri / 20.7 MB duplicate map tank on Coast | **99 material slots** (~35–51 visible comps/state) | `TankStatic` (`perf-all`) made 44/73 static; Wave/Goggles/Eyes move every frame | Merge the 44 static parts per damage state into **1 static mesh** (50 DCs → 1 DC!) + delete hidden Coast duplicate | *queued* (`TankGone`, `StandInSimpleBuggyTank`) | **Completely invisible** |
| **6. Bosses (`SurfVan`, `BoardGiant`, `SurferKing`, `SharkRider`)** | **#2 & #3 non-puff meshes in `merged_crowd`:** 1 `SurfVan` = **`64,888 tris`** + 1 `BoardGiant` = **`59,860 tris`** = **`124,748 tris`** in BasePass + Velocity + Shadows! (`SurferKing` 82–94k / 3 mats; `SharkRider` 54–58k) | 1–3 mats | WPO skinning + VSM shadow; **`SurfVan`, `BoardGiant`, `SurferKing` have ZERO LODs!** | Unreal auto-LOD1 (40%) + LOD2 (15%) + simple shadow proxy | *queued* (`BossesGone`) | **Invisible** beyond ~20 m |
| **7. Merged Towers (14 towers)** | **102k–174k tris EACH** (`SnowGlobe` 174k/8 mats, `EelOfFortune` 171k/6, `CarWash` 171k/6, `Frankenfridge` 164k, `BadHairDay` 163k, `FreeSamples` 161k) | **5–8 mats each** (+ `Aim` up to 45.7k tris) | Casts shadows; LOD1 still 53–79k, LOD2 still 17–26k | Earlier LOD (`wb.MergedLodScale 0.35–0.5`) + Unreal mesh reduction (~45k / 15k / 5k) | *queued* (`MergedTowersGone`, `StandInLodAggressive`) | **Invisible** beyond ~15 m |
| **8. Driver (`ABuggyPawn::Driver`)** | **19,604 tris** `USkeletalMeshComponent` = **`0.11–0.12 ms` GT `Animation` + `0.11 ms` worker every single frame** (+ 19.6k tris in AnisotropyPass on finished game) | 1 mat | Full CPU skeletal anim + shadow every frame; **no LODs** | **`BuggyClean` (pushed in `06384a66`!):** URO + 30 Hz anim tick on tiny ~40 px driver; plus LOD1 (~4k tris) | *queued* (`BuggyClean`, `DriverGone`) | **Completely invisible** while driving |
| **9. Surfers + Gear (400–700 active)** | `Surfer` 10.7k/4k/1.1k/351; `TowerBreaker` 23.4k; `Gear` 3k. **GPU cost is tiny:** +1,100 surfers (`400→1500`) added only **`+0.31 ms` GPU** (`cr-scale`), and only **9–38** of 700 cast shadows at all (`research-audited.md`)! | 1 mat/mesh × ~6 looks × 4 LODs + gear | WPO + VSM shadows; CPU `surfers_walk`+`draw` scales linearly | `CrowdExtraShadows` (gear shadows off, in `perf-all`) + `CrowdFast` parallel + 30 Hz far step (>40 m). *Painted crowd discs bring almost nothing since <=38 cast shadows.* | *queued* (`CrowdGone`, `CrowdGearGone`, `StandInCrowdBlobs`, `StandInCrowdCards`) | Gear shadow cut invisible; flat cards >28 m look noticeably flat |
| **10. Plants, Palms, Bushes & Lake Weeds** | **Redwater (`crowd_700`):** ALL 259 visible plants combined = ONLY **`34` DCs / `41,178 tris` (`1.5%` of BasePass!!)**. **Coast:** 3,169 plants (<10k tris in view). **Dam:** 7,120 plants (5.3M LOD0 tris: 3,600 `Tuft`, 950 `Reed`, 900 `Lake_weed`, 380 mussels). | 1 mat/species (HISM) | Wind WPO (off >110 m, `Rigid` VSM); 4 LODs | Drop small ground-cover shadows (`CullScenery`, in `perf-all`); paint Dam lake-floor mussels & weeds into ground | *queued* (`SmallPlantsGone`, `TreesGone`, `StandInPaintedGround` on `dam_wave`) | Invisible on Dam lake floor & far grass |

### Painted / Quality A/B Tests (verified): `coast1.txt`

```text
coast1 (coast_wave): 7880 pictures recorded, 8004 planned
base: FrameTime 11.17, GPUTime 10.93, RenderThreadTime 11.18, GameThreadTime 6.49, RHIThreadTime 2.19, RHI/DrawCalls 1549.50, RHI/PrimitivesDrawn 1645753.00
card: TemporalSuperResolution 2.35, ShadowDepths 1.44, Basepass 0.79, ShadowProjection 0.75, NaniteBasePass 0.63, Unaccounted 0.56, NaniteVisBuffer 0.52, SSAO 0.49, SingleLayerWater 0.42, RenderVelocities 0.33, Postprocessing 0.24, SingleLayerWaterDepthPrepass 0.20, ReflectionEnvironment 0.17, Prepass 0.16, NaniteReadback 0.14, Lights 0.13, BeginOcclusionTests 0.12, TranslucentLighting 0.11, RenderDeferredLighting 0.09, Translucency 0.07, SubmitBufferUploads 0.07, SSAOSetup 0.07, ScreenSpaceReflections 0.06

tsr100         Frame -1.01 +-0.52 | GPU -0.88 +-0.06 | RenderThread -1.18 +-0.46 | GameThread -0.46 +-0.94 | RHIThread -0.08 +-0.14 | DrawCalls -2 | PrimitivesDrawn +3253
   card: TemporalSuperResolution -0.82, ShadowDepths +0.06

tsr_light      Frame -1.06 +-0.48 | GPU -1.01 +-0.09 | RenderThread -1.04 +-0.41 | GameThread +0.25 +-0.23 | RHIThread +0.05 +-0.07 | DrawCalls +5 | PrimitivesDrawn +3061
   card: TemporalSuperResolution -0.85, ShadowDepths -0.08

inside75       Frame -2.67 +-0.75 | GPU -2.67 +-0.06 | RenderThread -2.69 +-0.64 | GameThread -0.21 +-0.31 | RHIThread -0.04 +-0.04 | DrawCalls -4 | PrimitivesDrawn +524
   card: TemporalSuperResolution -0.54, ShadowDepths -0.37, ShadowProjection -0.30, SSAO -0.27, NaniteBasePass -0.22, SingleLayerWater -0.14

inside67       Frame -2.86 +-0.95 | GPU -3.29 +-0.08 | RenderThread -2.87 +-0.86 | GameThread +0.80 +-0.39 | RHIThread +0.04 +-0.07 | DrawCalls -66 | PrimitivesDrawn +2270
   card: TemporalSuperResolution -0.69, ShadowDepths -0.39, ShadowProjection -0.38, SSAO -0.33, NaniteBasePass -0.26, SingleLayerWater -0.18

shadow_soft    Frame -0.89 +-0.16 | GPU -0.79 +-0.05 | RenderThread -1.01 +-0.21 | GameThread -0.32 +-0.29 | RHIThread -0.07 +-0.04 | DrawCalls +14 | PrimitivesDrawn +1332
   card: ShadowDepths -0.57, ShadowProjection -0.08

shadow_rays    Frame -0.39 +-0.20 | GPU -0.63 +-0.15 | RenderThread -0.51 +-0.23 | GameThread -0.10 +-0.61 | RHIThread -0.06 +-0.05 | DrawCalls -2 | PrimitivesDrawn -13022
   card: ShadowProjection -0.31, ShadowDepths +0.06

shadow_csm     Frame -0.17 +-0.86 | GPU -0.07 +-0.17 | RenderThread -0.08 +-1.02 | GameThread -0.19 +-0.60 | RHIThread -0.00 +-0.12 | DrawCalls +363 | PrimitivesDrawn +1136934
   card: ShadowDepths +0.75, ShadowProjection -0.63, Basepass -0.06, SingleLayerWater -0.05, SubmitBufferUploads -0.04, Unaccounted -0.03

shadow_near    Frame +0.11 +-0.54 | GPU -0.02 +-0.14 | RenderThread -0.15 +-0.68 | GameThread +0.02 +-0.60 | RHIThread +0.03 +-0.03 | DrawCalls -2 | PrimitivesDrawn +7900
   card: 

shadow_small   Frame -0.32 +-0.21 | GPU -0.13 +-0.12 | RenderThread -0.08 +-0.20 | GameThread +0.05 +-0.25 | RHIThread +0.02 +-0.06 | DrawCalls -91 | PrimitivesDrawn +3822
   card: 

no_vrs         Frame +0.06 +-0.07 | GPU +0.17 +-0.08 | RenderThread +0.11 +-0.06 | GameThread -0.17 +-0.34 | RHIThread -0.08 +-0.09 | DrawCalls +9 | PrimitivesDrawn +8380
   card: NaniteBasePass +0.13, ShadowDepths -0.03

no_mirror      Frame -0.15 +-0.20 | GPU -0.01 +-0.13 | RenderThread -0.12 +-0.24 | GameThread -0.07 +-0.46 | RHIThread -0.11 +-0.08 | DrawCalls +8 | PrimitivesDrawn +54
   card: ScreenSpaceReflections -0.05, SingleLayerWater -0.04

no_ao          Frame -0.44 +-0.75 | GPU -0.58 +-0.02 | RenderThread -0.24 +-0.82 | GameThread +0.99 +-0.80 | RHIThread +0.05 +-0.10 | DrawCalls -5 | PrimitivesDrawn +698
   card: SSAO -0.49, SSAOSetup -0.07, ShadowDepths +0.04, RenderDeferredLighting -0.03

lod_half       Frame -0.46 +-0.57 | GPU -0.15 +-0.04 | RenderThread -0.19 +-0.60 | GameThread -0.99 +-0.52 | RHIThread -0.16 +-0.06 | DrawCalls -8 | PrimitivesDrawn +1616
   card: ShadowDepths -0.08

far_half       Frame -0.27 +-1.47 | GPU -0.12 +-0.11 | RenderThread +0.28 +-0.97 | GameThread +0.40 +-0.51 | RHIThread -0.04 +-0.08 | DrawCalls -90 | PrimitivesDrawn +1226
   card: RenderVelocities -0.04, Basepass -0.03

no_volfog      Frame -0.26 +-0.09 | GPU -0.01 +-0.12 | RenderThread -0.44 +-0.14 | GameThread -0.12 +-0.27 | RHIThread -0.11 +-0.09 | DrawCalls -5 | PrimitivesDrawn -4150
   card: ShadowDepths -0.06

no_shadows     Frame -3.31 +-2.47 | GPU -2.50 +-0.09 | RenderThread -2.79 +-2.26 | GameThread +0.65 +-1.64 | RHIThread -0.01 +-0.14 | DrawCalls -356 | PrimitivesDrawn +135752
   card: ShadowDepths -1.51, ShadowProjection -0.81, TemporalSuperResolution +0.09, SingleLayerWater -0.05, SubmitBufferUploads -0.05
```

### Painted / Quality A/B Tests (verified): `merged1.txt`

```text
merged1 (merged_crowd): 4118 pictures recorded, 5282 planned
base: FrameTime 19.29, GPUTime 18.66, RenderThreadTime 19.39, GameThreadTime 8.62, RHIThreadTime 2.45, RHI/DrawCalls 711.00, RHI/PrimitivesDrawn 219203.00
card: ShadowDepths 8.36, TemporalSuperResolution 2.58, Basepass 0.94, ShadowProjection 0.70, Unaccounted 0.67, NaniteBasePass 0.64, Prepass 0.63, SSAO 0.51, NaniteVisBuffer 0.46, RenderVelocities 0.34, SingleLayerWater 0.31, Postprocessing 0.25, SingleLayerWaterDepthPrepass 0.23, ReflectionEnvironment 0.20, Lights 0.16, RenderDeferredLighting 0.16, NaniteReadback 0.14, TranslucentLighting 0.12, SSAOSetup 0.08, Translucency 0.08, SubmitBufferUploads 0.07, ScreenSpaceReflections 0.06

tsr100         Frame -1.69 +-1.30 | GPU -1.04 +-1.30 | RenderThread -1.58 +-1.08 | GameThread -0.72 +-0.64 | RHIThread -0.16 +-0.12 | DrawCalls +0 | PrimitivesDrawn -30
   card: TemporalSuperResolution -1.01, ShadowDepths +0.64

tsr_light      Frame -1.29 +-0.22 | GPU -0.79 +-0.12 | RenderThread -1.18 +-0.08 | GameThread +0.30 +-0.64 | RHIThread +0.10 +-0.05 | DrawCalls +18 | PrimitivesDrawn +8478
   card: TemporalSuperResolution -0.95, ShadowDepths +0.29, Basepass +0.03

inside75       Frame -5.68 +-0.99 | GPU -5.54 +-0.52 | RenderThread -5.79 +-0.74 | GameThread -0.89 +-1.43 | RHIThread -0.04 +-0.24 | DrawCalls +5 | PrimitivesDrawn +5926
   card: ShadowDepths -3.50, TemporalSuperResolution -0.63, ShadowProjection -0.30, SSAO -0.28, NaniteBasePass -0.27, Basepass -0.20

inside67       Frame -6.43 +-1.48 | GPU -6.83 +-0.40 | RenderThread -6.75 +-1.22 | GameThread -1.04 +-0.90 | RHIThread +0.05 +-0.27 | DrawCalls -4 | PrimitivesDrawn -4
   card: ShadowDepths -3.42, TemporalSuperResolution -0.78, ShadowProjection -0.37, NaniteBasePass -0.34, SSAO -0.33, Basepass -0.25

shadow_soft    Frame -5.09 +-3.81 | GPU -5.30 +-0.68 | RenderThread -5.29 +-1.59 | GameThread +0.03 +-2.09 | RHIThread -0.07 +-0.05 | DrawCalls -20 | PrimitivesDrawn -16637
   card: ShadowDepths -5.08, TemporalSuperResolution +0.05, Unaccounted -0.03, NaniteBasePass -0.03

shadow_rays    Frame -1.40 +-1.26 | GPU -0.69 +-0.43 | RenderThread -1.66 +-0.48 | GameThread -2.63 +-0.93 | RHIThread -0.30 +-0.11 | DrawCalls +3 | PrimitivesDrawn -41
   card: ShadowProjection -0.20, TemporalSuperResolution -0.20, ShadowDepths +0.12

shadow_csm     Frame -3.09 +-0.57 | GPU -4.92 +-1.00 | RenderThread -4.67 +-0.76 | GameThread +0.56 +-1.88 | RHIThread +0.01 +-0.26 | DrawCalls +313 | PrimitivesDrawn +339212
   card: ShadowDepths -4.44, ShadowProjection -0.54, TemporalSuperResolution -0.06, Basepass -0.04, Unaccounted -0.04, RenderVelocities -0.04

shadow_near    Frame +0.84 +-0.54 | GPU +1.02 +-0.10 | RenderThread +0.86 +-0.45 | GameThread +0.68 +-0.28 | RHIThread +0.09 +-0.01 | DrawCalls +17 | PrimitivesDrawn +9860
   card: ShadowDepths +0.49, Basepass +0.09, Prepass +0.04, RenderVelocities +0.03

shadow_small   Frame -0.55 +-0.19 | GPU -0.08 +-0.23 | RenderThread -0.84 +-0.32 | GameThread -1.63 +-1.28 | RHIThread -0.34 +-0.21 | DrawCalls -31 | PrimitivesDrawn +79
   card: ShadowDepths +0.44

no_ao          Frame +0.11 +-0.27 | GPU +0.34 +-0.12 | RenderThread -0.01 +-0.31 | GameThread -0.12 +-1.32 | RHIThread +0.08 +-0.17 | DrawCalls -8 | PrimitivesDrawn -18034
   card: SSAO -0.51, ShadowDepths +0.26, RenderDeferredLighting -0.08, SSAOSetup -0.08, Basepass +0.08, TemporalSuperResolution -0.07

lod_half       Frame -0.33 +-0.75 | GPU -0.13 +-0.70 | RenderThread -0.30 +-0.67 | GameThread -0.04 +-0.03 | RHIThread +0.13 +-0.18 | DrawCalls +13 | PrimitivesDrawn -3486
   card: ShadowDepths -0.37, TemporalSuperResolution -0.11, Basepass +0.08, Prepass +0.05

no_volfog      Frame -0.32 +-0.02 | GPU -0.73 +-0.20 | RenderThread -0.32 +-0.02 | GameThread -1.63 +-0.71 | RHIThread -0.29 +-0.09 | DrawCalls -12 | PrimitivesDrawn -10294
   card: ShadowDepths -0.78, TemporalSuperResolution +0.09

no_shadows     Frame -10.61 +-0.63 | GPU -10.79 +-0.16 | RenderThread -10.52 +-0.84 | GameThread +0.44 +-0.01 | RHIThread -0.03 +-0.06 | DrawCalls -235 | PrimitivesDrawn -92070
   card: ShadowDepths -9.76, ShadowProjection -0.71, Basepass -0.07, SubmitBufferUploads -0.05, RenderDeferredLighting -0.05, TemporalSuperResolution +0.04
```

