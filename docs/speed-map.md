# Wipeout Buggy — Live Speed Map

*Generated automatically by `Game/Tools/speed_map.py` on **2026-12-24 17:47** from commit `2a94176f` (`perf-lab`: Join the newest perf-all).*

> **Goal:** slowest 1% never below **144 fps (6.94 ms)** at **100% internal resolution (`r.ScreenPercentage 100`, 1920×1080)**, then push toward 500 fps without hurting visuals or gameplay.
> **Measurement rule:** Always verify internal render scale (`r.ScreenPercentage 100` -> `TSR.History.Guide` **33.75 MB**, vs. UE default auto ~75% -> 19.25 MB). Do **not** mix pre-16:25 75%-auto averages or quiet-PC averages with runs taken while browser video is playing; within-run ABBA switch deltas stay valid.

Re-generate anytime:
```sh
python Game/Tools/speed_map.py --results <results-dir> --traces <traces-dir> --out docs/speed-map.md
```

## 0. Where to Cut First — Biggest Verified Costs

Synthesized from headless Unreal Insights `.utrace` (100% internal 1080p on `yardstick-big`) and UE CSV Profiler captures (`perf-all`, 75% auto-res — ratios and CPU/RenderThread costs apply directly; full 100% ABBA switch sweep & `endgame` cost map are queued and will populate Sections 1–3 automatically as soon as they land):

| Pipeline Stage | Hotspot | Measured Cost | Source & Notes |
|---|---|---:|---|
| **GPU (100% 1080p)** | `ShadowDepths` + `RenderVirtualShadowMaps` + `ShadowProjection` | **2.65–9.05 ms** (+0.74–0.96 ms proj) | `yardstick-big` 100% Insights (`merged_crowd` VSM `Batched` alone 8.28 ms = ~45% of GPU; still 1.27–1.62 ms on `perf-all` at 75%) |
| **GPU (100% 1080p)** | `BasePass` + `PrePass` + `NaniteBasePass` + `NaniteVisBuffer` | **2.18–4.0 ms** | 2.18–2.99 ms on `perf-all` (75%), ~3.6–4.0 ms at 100% |
| **GPU (100% 1080p)** | `TemporalSuperResolution` + `RenderVelocities` + `PostProcess` | **1.37–2.95 ms** | TSR 200% history = 2.49–2.64 ms at 100%; 100% history saves ~1 ms; 75% internal scale cuts total GPU 20–35% |
| **GPU (100% 1080p)** | `PrepareImageBasedVRS` (`ContrastAdaptiveShading`) | **2.31 ms** (when on) | Observed in fullscreen 100% `yardstick-merged.utrace` — verify software VRS cost in ABBA! |
| **GPU (100% 1080p)** | `RenderDeferredLighting` / `SSAO` / `ReflectionEnvironment` | **0.48–2.17 ms** | `Lights` + `ScreenSpace` pre-lighting + `SSAO` (0.21 ms at 75%) + reflections |
| **GPU + RenderThread** | `BeginOcclusionTests` (hardware occlusion queries) | **818 DC/f (`towers_35`), 446 DC/f (`crowd_700`)** | **37% of all 2,190 draw calls** in `towers_35` + 0.30–0.36 ms GPU + heavy RT overhead |
| **GPU (100% 1080p)** | `SingleLayerWater` + `SingleLayerWaterDepthPrepass` | **0.32–0.63 ms** | Active whenever sea/water is visible (`towers_35` 0.40 ms at 75%, `merged_crowd` 0.63 ms at 100%) |
| **RenderThread** | `RenderOther` + `RDG_CollectResources` + `RDG` + `RDG_Execute` | **3.79–4.39 ms** | Scales directly with draw calls (`2,190` in `towers_35`, `1,812` in `crowd_700`, `605` in `merged_crowd`) |
| **RenderThread** | `EventWait/Visibility` + `InitViews_Scene` | **1.46–2.05 ms** (max **27.5 ms**) | Visibility task waits + major 1% low hitch contributor |
| **RenderThread** | `RenderShadows` + `ShadowInitDynamic` (RT + Workers) | **0.75–0.84 ms RT** + **0.45–0.56 ms workers** | Worker spikes up to **20.0 ms** in `ShadowInitDynamic` (`towers_35`) |
| **GameThread** | `StaticMeshComponent` component ticks (`next` baseline) | **1.65–1.94 ms** (`2,391 calls/f`) | Seen in `crowd_700` Insights — disabling unnecessary `bCanEverTick` cuts pure GameThread overhead |
| **GameThread** | `EndOfFrameUpdates` (`DeferredRenderUpdates` / transforms) | **0.76–1.61 ms** (max **10.1 ms**) | Largest non-gameplay chunk inside `unreal_and_unnamed` on `perf-all` (`crowd_700` 1.61 ms, `towers_35` 1.17 ms) |
| **GameThread** | `UI` / Slate (`WB_SRoundScreens_OnPaint` + layout) | **0.58–0.74 ms** (max **19.9 ms**) | Steady ~0.65 ms plus severe 1% low spikes (19.9 ms in `towers_35`; `UiMeasure` cache just added) |
| **GameThread** | `surfers_walk` + `surfers_draw` (`WB_ACrowd_Advance/Draw`) | **0.74–0.98 ms** (`perf-all`) | Down from 2.33 ms on `next` |
| **GameThread** | `weapons_draw` + `weapons` (`WB_AArsenal_Draw/Advance`) | **0.63–0.98 ms** (`perf-all`) | Still ~0.76 ms in `merged_crowd`, 0.63 ms in `crowd_700` |
| **GameThread** | `towers_aim` + `towers_move_parts` | **0.59–0.70 ms** (`perf-all`) | Active across 35–45 towers (`towers_35`, `crowd_700`) |
| **GameThread + Workers** | `Physics` + `SyncBodies` | **0.27–0.52 ms GT** + **0.39–0.70 ms workers** | **Huge 1% low killer:** spikes to **5.2 ms GT / 25.5 ms workers** |
| **1% Low Hitch Killers** | `EventWait` (28.9 ms), `UI` (19.9 ms), `ShadowInitDynamic` (20.0 ms), `Physics` (25.5 ms), `TickActors` (12–31 ms), `EndOfFrameUpdates` (10.1 ms), `UpdateStreamingState` (2.7 ms) | **11–44 ms worst frames** | Drops 1% low to 58–90 fps even when average is 111–130 fps |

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
| `crowd_700` | Redwater | auto | 700 | 45 | 123.5 | 65.5 | 7.72 | 7.62 | 7.01 | 2.36 | 30.3 | 1812 | 470k | 4.17 | `perf-all-153117-1` |
| `merged_crowd` | Coast | auto | 450 | 8 | 130.4 | 90.4 | 6.09 | 7.65 | 6.84 | 2.26 | 40.9 | 605 | 464k | 3.25 | `perf-all-153117-1` |
| `redwater_wave` | Redwater | auto | 400 | 12 | 126.4 | 93.7 | 7.06 | 7.89 | 7.41 | - | 26.2 | - | - | 3.96 | `perf-rest-042839-2` |
| `towers_35` | Coast | auto | 247 | 35 | 110.8 | 58.3 | 6.19 | 8.93 | 7.50 | 2.55 | 43.6 | 2190 | 689k | 3.64 | `perf-all-153117-1` |

## 7. X-Ray Breakdown (Unreal Insights & CSV Profiler)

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

### Trace: `perf-all-153117-1-merged_crowd.csv`
Avg **130.4 fps** (7.67 ms), 1% low **90.4 fps** (11.07 ms), worst **40.87 ms**.

**GameThread top exclusive timers (ms/frame):** `TickActors` 2.51, `EventWait` 1.56, `EndOfFrameUpdates` 0.76, `UI` 0.58, `WorldTickMisc` 0.23, `Physics` 0.22, `SyncBodies` 0.20, `ViewportMisc` 0.18

**RenderThread top exclusive timers (ms/frame):** `RenderOther` 2.00, `EventWait/Visibility` 1.79, `RenderShadows` 0.69, `RenderThreadOther` 0.55, `RDG_CollectResources` 0.54, `RDG` 0.38, `RenderPostProcessing` 0.23, `RDG_Execute` 0.19

**GPU top exclusive timers (ms/frame):** `TemporalSuperResolution` 1.00, `ShadowDepths` 0.93, `Basepass` 0.81, `Unaccounted` 0.47, `Prepass` 0.42, `NaniteVisBuffer` 0.39, `RenderVelocities` 0.35, `ShadowProjection` 0.35

**RenderThread by category (exclusive ms/frame):** Other 3.79, Visibility & Culling 1.96, Shadows (VSM/CSM) 0.77, PostProcess, TSR & Velocities 0.25, Lighting & Reflections 0.23, ISM / Scene Proxy Updates 0.21, BasePass & PrePass 0.14, Water & Translucency 0.13, Wait & Sync 0.09, Slate & HUD 0.07

**GPU by category (exclusive ms/frame):** BasePass & PrePass 2.24, PostProcess, TSR & Velocities 1.60, Shadows (VSM/CSM) 1.27, Other 0.53, Lighting & Reflections 0.53, Water & Translucency 0.43, Visibility & Culling 0.16, Slate & HUD 0.09

**Draw calls by pass (avg/max):** `Basepass` 170 (max 414), `RenderVelocities` 159 (max 390), `ShadowDepths` 125 (max 270), `BeginOcclusionTests` 54 (max 148), `SlateUI` 33 (max 104), `Prepass` 10 (max 67), `Translucency` 4 (max 10), `SingleLayerWater` 3 (max 9)

### Trace: `perf-all-153117-1-towers_35.csv`
Avg **110.8 fps** (9.03 ms), 1% low **58.3 fps** (17.15 ms), worst **43.64 ms**.

**GameThread top exclusive timers (ms/frame):** `EventWait` 2.81, `TickActors` 2.19, `EndOfFrameUpdates` 1.17, `UI` 0.63, `Physics` 0.27, `ViewportMisc` 0.23, `DeferredTickTime` 0.16, `WorldTickMisc` 0.15

**RenderThread top exclusive timers (ms/frame):** `RenderOther` 2.23, `EventWait/Visibility` 1.78, `RenderShadows` 0.75, `RenderThreadOther` 0.71, `RDG_CollectResources` 0.60, `EventWait` 0.54, `RDG` 0.44, `RDG_Execute` 0.28

**GPU top exclusive timers (ms/frame):** `Basepass` 1.04, `TemporalSuperResolution` 0.96, `ShadowDepths` 0.90, `Prepass` 0.68, `NaniteBasePass` 0.58, `Unaccounted` 0.49, `NaniteVisBuffer` 0.39, `ShadowProjection` 0.38

**RenderThread by category (exclusive ms/frame):** Other 4.39, Visibility & Culling 2.05, Shadows (VSM/CSM) 0.84, Wait & Sync 0.57, ISM / Scene Proxy Updates 0.27, PostProcess, TSR & Velocities 0.27, Lighting & Reflections 0.24, BasePass & PrePass 0.15, Water & Translucency 0.14, Slate & HUD 0.07

**GPU by category (exclusive ms/frame):** BasePass & PrePass 2.99, PostProcess, TSR & Velocities 1.37, Shadows (VSM/CSM) 1.28, Other 0.56, Lighting & Reflections 0.49, Water & Translucency 0.44, Visibility & Culling 0.30, Slate & HUD 0.07

**Draw calls by pass (avg/max):** `BeginOcclusionTests` 819 (max 1679), `Basepass` 461 (max 949), `Prepass` 385 (max 814), `ShadowDepths` 332 (max 692), `RenderVelocities` 74 (max 200), `SlateUI` 22 (max 76), `Translucency` 10 (max 22), `SingleLayerWaterDepthPrepass` 4 (max 8)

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

### Big Cuts (whole-block removals): `big-cuts.md`

# Big Cuts: Take It Away Completely, Then Replace It Cheaply

*Updated 24 December 2026 (17:36) — **v0.4**: Finished-game 0-GPU ceiling (`cut-norender`), `base-show`, `ren-noshadow`, `ren-ab-merged_crowd`, true event-aligned `cr-shadow-700`, `cr-scale`, `coast1`, plus the **full sub-0.2 ms forensic breakdown of `unreal_and_unnamed`** in `perf-all`. Live `perf-all` 100%-res Ceiling ABBA (`CeilNoRender`, `CeilNoHud`, `CeilNoTowersMesh`, `CeilNoTowerParts`, `CeilOneMeshTowers`, `CeilOneMeshNoHud`, `CeilNoTowerHud`, `CeilNoGame` — pushed in `cff37e68`) and Insights `.utrace` X-rays are queued on the bench right now.*

## The Most Important Line (Plain Words)

**It is NOT just the graphics card — it is TWO separate walls, and cutting graphics alone will NEVER reach 144–300 fps:**

1. **Wall #1 — Everything behind the picture (CPU + Unreal's own component/UI churn):** Even when we shut the entire 3D graphics card completely OFF (`ShowFlag.Rendering 0`, GPU = `0.3–0.5 ms`), the finished game only hits **`94 fps` (`crowd_700`)**, **`108.5 fps` (`merged_crowd`)**, and **`162.4 fps` (`redwater_wave`)** (`measured`, `cut-norender`).
   - **And even in `perf-all`**, where tower groups, in-place pools, 60 Hz gliding, and parallel crowds already cut game tick time in half, **`unreal_and_unnamed` is STILL `4.17 ms` on `crowd_700` (54% of the whole GameThread!) and `3.25 ms` on `merged_crowd`** — plus **`RenderThread` still spends `3.2–4.2 ms` outside GPU wait**!
   - **We now know EVERY tenth of a millisecond inside `unreal_and_unnamed` (full table in §2 below):**
     1. **`EndOfFrameUpdates` (`1.61 ms` `crowd_700`, `1.16 ms` `towers_35`, `0.76 ms` `merged_crowd`):** Unreal's `SceneCulling` is STILL updating **6,278–6,925 dynamic instances/frame** and removing **600–840/frame** (because `FTowerArt` updates dozens of separate moving-part ISMCs + `Settling` prev-transforms every frame, and `FInstancePool` re-uploads every active pool > 8 instances every frame). **Engine catch:** UE 5.9 defaults `AllowAsyncRenderThreadUpdatesEditorGameWorld = 0` (single-threaded on `-game` bench!) and `AllowAsyncRenderThreadUpdates = 1` (blocking GameThread ParallelFor instead of `2` = truly Async)!
     2. **`UI` / Slate (`0.75 ms` `crowd_700`, `0.58 ms` `merged_crowd`):** `SRoundScreens` only times `0.21 ms` inside `screens`, hiding **`0.54 ms` of unnamed Slate overhead** (`Slate_PaintSlowPath`, `DrawWindows_Private`, `GatherWindowElements`, `Slate::AddElements`) because HUD widgets repaint 100+ boxes/text shapes **every single frame at 120–250 Hz** instead of caching in an `SRetainerWidget` at 20–30 Hz!
     3. **`SyncBodies` + `Physics` (`0.52 ms` `crowd_700`, `0.42 ms` `merged_crowd` vs `0.03 ms` `SyncBodies` parked on `towers_35`):** Driving the buggy wakes Chaos broadphase + overlap checks (`Hull` and `Roof` have `Vehicle` collision with default `GenerateOverlapEvents=true`) and syncs 12 attached child components every physics step.
     4. **`WorldTickMisc` + `DeferredTickTime` (`0.29–0.37 ms`):** 37 registered ticks across 7 tick groups — including **`7` `FNiagaraWorldManagerTickFunction`s** even though the game has **ZERO Niagara assets in `Game/Content` and ZERO references in `Game/Source`**, plus 7 separate `PuffField` ticks and 4 `LineBatchComponent` ticks.
     5. **`ViewportMisc` (`0.21 ms`), `EngineTickMisc` + `PlayerControllerTick` (`0.20 ms`), `Animation` (`Driver` skeletal mesh `0.11–0.12 ms`), `BatchUpdateInstancesTransforms` (`0.10 ms`), `RenderAssetStreaming` (`0.08 ms`, already cut 6× by `perf-all`).**
   - **Live `perf-all` ceiling ABBA + `.utrace` X-ray (`CeilNoRender`, `CeilOneMeshNoHud`, `CeilNoTowerHud`, `CeilNoGame`, pushed in `cff37e68`) is queued now** to give the exact 100%-res ON/OFF ceiling FPS with zero PC-noise drift.
2. **Wall #2 — VSM Dynamic Shadows on Non-Nanite Weapons/Towers/Surfers + Nanite/TSR Overhead (`measured` at 100% res):**
   - **All shadows OFF (`ren-noshadow`):** `merged_crowd` jumps **`45.9 → 90.3 fps` (+97%, GPU `21.38 → 9.54 ms` / -55%)**; `crowd_700` GPU **`-2.88 ms` (`78 → 95 fps` in ABBA `cr-shadow-700`)**; `redwater_wave` GPU **`-2.09 ms`**.
   - **VSM Bias `0` + No Coarse Non-Nanite (`L5_vsm_normal` in `ren-ab-merged_crowd` — KEEPING full dynamic shadows!):** `merged_crowd` jumps **`45 → 69 fps` (+52%, `-8.79 ms` frame, `-9.37 ms` GPU, 1% low `14 → 43 fps`!)** — almost the ENTIRE shadow savings without deleting shadows!
   - **Nanite OFF (`L7_no_nanite` in `ren-ab-merged_crowd`):** `merged_crowd` jumps **`46 → 62 fps` (+35%, `-6.01 ± 0.91 ms` frame, `-6.72 ms` GPU!)**.
   - **Buffered Occlusion Queries (`r.NumBufferedOcclusionQueries 2`, `occl_2_pics` in `cr-shadow-700` — completely invisible!):** `crowd_700` jumps **`78 → 89 fps` (+14%, `-1.58 ms` frame, `-1.62 ms` Draw)**.
   - **Internal Resolution 75% / 67% (`coast1` ABBA):** `-2.67 ms` / `-3.29 ms` GPU on Coast; `TSR 100%` `-0.88 ms` GPU; `VRS CAS` actually **helps** by `-0.17 ms` GPU on Coast (keep ON there).
3. **Why they ONLY pay big TOGETHER:** Cutting shadows/graphics alone hits Wall #1 (`94 / 109 / 162 fps` in finished game). Fixing CPU/RenderThread alone (`perf-all`) hits Wall #2 (`9.5–21.4 ms` GPU). Fixing **BOTH together** (Wall #1 CPU/RT/EndOfFrame/UI + Wall #2 shadows/Nanite/TSR) is what breaks **144 → 200+ fps**.

---

## 1. Finished Game Baseline & Show Impact (1920×1080, 100% Internal Resolution)

| Scene | `base` pre-show (16:36) | `base-show` (17:20, video playing) | `cut-norender` (`ShowFlag.Rendering 0`) | Gain vs `base` / vs `base-show` | What caps it right now |
|---|---|---|---|---|---|
| **`merged_crowd`** (6 merged weapons, 450 surfers) | **45.9 fps** (21.8 ms \| G 7.56, D 21.78, GPU **21.38**) | **44.2 fps** (22.6 ms \| G 9.38, D 22.61, GPU **21.71**) | **108.5 fps** (9.22 ms \| G **8.95**, D **6.39**, GPU **0.36**) | **+136% / +145%** | **GPU** (9.1–11.8 ms VSM shadows + TSR + BasePass) until shadows cut, then **CPU** |
| **`Crowd_700`** (700 surfers, 45 towers) | **82.5 fps** (12.1 ms \| G 8.71, D 12.09, GPU **11.58**) | **68.4 fps** (14.6 ms \| G 12.04, D 14.41, GPU **12.22**) | **94.0 fps** (10.64 ms \| G **10.32**, D **8.62**, GPU **0.54**) | **+14% / +37%** | **BOTH** (CPU 8.7–10.3 ms ceiling + GPU 11.6 ms) |
| **`redwater_wave`** (400 surfers, 15 towers) | **95.4 fps** (10.5 ms \| G 6.09, D 10.48, GPU **10.05**) | **61.8 fps*** (16.2 ms \| G 12.58, D 12.41, GPU **10.61**) | **162.4 fps** (6.16 ms \| G **6.05**, D **4.96**, GPU **0.32**) | **+70% / +163%** | **GPU** (shadows + TSR + desert shader); *`base-show` had one 5,295 ms OS hitch |
| **`Crowd_400` → `Crowd_700` → `Crowd_1500`** (`cr-scale`) | — | **71.9 → 63.3 → 43.8 fps** (1% low **31.4 → 19.5 → 7.2 fps**) | GPU flat: **12.17 → 12.33 → 12.48 ms** (+0.31 ms for +1,100 surfers!) | Game **10.71 → 12.99 → 21.50 ms** (2×!) | **100% CPU scaling wall** (`surfers_walk` 0.87→3.42, `towers_aim` 0.89→3.38, `unreal_and_unnamed` 4.21→6.42 ms) |

*(Note on owner's show: background video adds only +0.3–0.6 ms GPU, but adds +2 to +6.5 ms CPU noise and occasional multi-second hitches — therefore all new runs use within-run ON/OFF ABBA so background noise cancels out.)*

---

## 2. Deep Forensic Breakdown: `perf-all` Ceiling & Every Sub-0.2 ms Piece of `unreal_and_unnamed`

*Sources: `perf-all-153117-1-{crowd_700,merged_crowd,towers_35}.{json,csv}` + Unreal Insights call-trees (`gt_crowd_700.csv`, `rt_crowd_700.csv`) + UE 5.9 source inspection (`LevelTick.cpp`, `InstancedStaticMesh.cpp`, `SceneRenderBuilder.cpp`, `SceneCulling.cpp`). Live 100%-res ON/OFF `perf-all` ABBA (`CeilNoRender`..`CeilNoGame`, commit `cff37e68`) and `.utrace` under `ShowFlag.Rendering 0` are queued now and will replace the `estimated ceiling` row below with exact measured numbers.*

### 2a. Where the Milliseconds Go on `perf-all` GameThread (Sorted, Down to 0.1 ms)

| GameThread Component (and whether inside `unreal_and_unnamed`) | `crowd_700` (45 towers, 700 surfers) | `merged_crowd` (6 merged wpns, 8 towers) | `towers_35` (35 towers, parked) | Who Causes It & How to Make It Disappear Completely |
|---|---:|---:|---:|---|
| **GameThread Total (`perf-all-153117-1`)** | **7.72 ms** (non-wait: **7.37 ms** ≈ **136 fps** GT ceiling) | **6.09 ms** (non-wait: **4.53 ms** ≈ **221 fps** GT ceiling) | **6.19 ms** (non-wait: **3.38 ms** ≈ **296 fps** GT ceiling) | **In `crowd_700`, `GameThread` (7.37 ms work) ALREADY sets a ~136 fps ceiling; in `merged_crowd`, `RenderThread` (7.65 ms) + `GPU` set it!** |
| 1. **`EndOfFrameUpdates`** *(unnamed — #1 piece of `unreal_and_unnamed`!)* | **1.61 ms** | **0.76 ms** | **1.16 ms** | **WHO:** `UWorld::SendAllEndOfFrameUpdates` -> `DeferredRenderUpdates` on every dirty `UInstancedStaticMeshComponent` & `UStaticMeshComponent`. In `perf-all`, `SceneCulling` STILL updates **6,278 (`crowd_700`) / 6,925 (`towers_35`) / 5,358 (`merged_crowd`) dynamic instances/frame** and removes **600–843/frame** because `FTowerArt` touches ~150+ 100m-cell moving-part ISMCs + `Settling` prev-transforms every frame, and `FInstancePool` calls `BatchUpdateInstancesTransforms` on every active pool > 8 instances every frame! Also **UE 5.9 defaults `AllowAsyncRenderThreadUpdatesEditorGameWorld=0` (single-threaded on `-game` bench!) and `AllowAsyncRenderThreadUpdates=1` (blocking GameThread)**. **MAKE IT DISAPPEAR:** (a) 1 single static mesh per tower (or GPU WPO/VAT tower anim -> 0 `FTowerArt` updates), (b) dirty-flag / skip `FInstancePool::End()` uploads on unchanged/glide frames & raise `StaticCheckLimit`, (c) test `AllowAsyncRenderThreadUpdates=2` (true async worker overlap). |
| 2. **`UI` / Slate total** (`0.54 ms` unnamed + `0.21 ms` `screens`) | **0.75 ms** | **0.58 ms** | **0.63 ms** | **WHO:** `SRoundScreens::OnPaint` (`0.16–0.21 ms`) + **hidden Slate overhead (`0.42–0.54 ms` inside `unreal_and_unnamed`!)**: `Slate_PaintSlowPath`, `Slate::DrawWindows_Private` (0.14 ms), `GatherWindowElements` (0.15 ms), `Slate::AddElements` (0.14 ms), plus `0.07 ms` RT + `0.05 ms` GPU. Every single frame at 120–250 Hz, Slate redraws 100+ HUD boxes, lines, and outlined strings from scratch! **MAKE IT DISAPPEAR:** Wrap `SRoundScreens` in an **`SRetainerWidget`** updating at **20–30 Hz** (4–8× fewer Slate paints, invisible to players) -> cuts `0.75 ms` down to `~0.12 ms`! |
| 3. **`surfers_walk`** *(named `TickActors`)* | **0.72 ms** | **0.52 ms** | **0.33 ms** | **WHO:** `ACrowd::Advance` (`CrowdFast` parallel separation + path walk). **CUT:** 30 Hz step (`FightBeat 30` for far surfers > 40 m) or spatial grid simplification. |
| 4. **`weapons_draw`** *(named `TickActors`)* | **0.63 ms** | **0.76 ms** | **0.30 ms** | **WHO:** `AArsenal::Draw` + `DrawWater` + `Thrower::Draw` uploading weapon prop matrices into `FInstancePool` every frame. **CUT:** 60 Hz / frustum skip + pool static skip. |
| 5. **`SyncBodies` + `Physics`** *(unnamed — #3 piece of `unreal_and_unnamed`!)* | **0.52 ms** (`0.30` + `0.22`) | **0.42 ms** (`0.20` + `0.22`) | **0.30 ms** (`0.03` + `0.27`) | **WHO:** Look at `SyncBodies`: **`0.301 ms` driving (`crowd_700`) vs `0.028 ms` parked (`towers_35`) — a 10.7× jump!** `ABuggyPawn::Hull` (`SetSimulatePhysics(true)`, `bUseCCD=true`) + attached `Roof` (`Vehicle` collision profile) BOTH leave `bGenerateOverlapEvents = true` (UE default!), running broadphase overlap sweeps and syncing 12 attached child components every physics step! **MAKE IT DISAPPEAR:** `SetGenerateOverlapEvents(false)` on `Hull`, `Roof`, `Body`, `Board`, `Driver`, `Wheels[4]`, `Calipers[4]` + disable unnecessary Chaos debug/field ticks (`ChaosDebugDrawComponent`, `PhysicsFieldComponent`). |
| 6. **`towers_aim` + `towers_move_parts`** *(named `TickActors`)* | **0.70 ms** (`0.46` + `0.24`) | **0.14 ms** (`0.11` + `0.03`) | **0.59 ms** (`0.40` + `0.19`) | **WHO:** 45 towers scanning surfers & computing bone/part transforms. **CUT:** 1 single static/VAT mesh per tower eliminates `towers_move_parts` (`0.24 ms`) AND the `~0.6–0.9 ms` of `EndOfFrameUpdates` it triggers! |
| 7. **`EventWait` (`Sync_RenderingThread`)** *(unnamed)* | **0.35 ms** | **1.56 ms** | **2.81 ms** | **WHO:** GameThread stalling waiting for RenderThread 1 frame behind. Disappears automatically once RenderThread < GameThread. |
| 8. **`rest_of_round`** *(named `TickActors`)* | **0.33 ms** | **0.18 ms** | **0.31 ms** | **WHO:** `ARoundGame::Tick` (wave logic, tank hit checks, `TankActor::Animate` still moving Wave/Goggles/Eyes every frame, `Finds`, `Surprises`). |
| 9. **`WorldTickMisc` + `DeferredTickTime`** *(unnamed)* | **0.29 ms** (`0.17` + `0.12`) | **0.37 ms** (`0.23` + `0.15`) | **0.31 ms** (`0.15` + `0.16`) | **WHO:** `UWorld::Tick` dispatching **37 registered ticks across 7 tick groups** (`ProcessUntilTasksComplete` barriers) — including **`7` `FNiagaraWorldManagerTickFunction`s** even though the project has **ZERO Niagara assets in `Game/Content` and ZERO C++ references** (`WipeoutBuggy.uproject` has 4 Niagara plugins enabled!), plus **7 separate `UPuffField` ticks**, **4 `LineBatchComponent` ticks**, `ChaosDebugDrawComponent`, `AbstractNavData`. **MAKE IT DISAPPEAR:** Disable unused Niagara plugins (verify zero refs first), drive all 7 `UPuffField`s from 1 loop in `RoundGame::Tick`, turn off debug/nav ticks! |
| 10. **`surfers_draw`** *(named `TickActors`)* | **0.26 ms** | **0.22 ms** | **0.23 ms** | **WHO:** `ACrowd::Draw` (`CrowdFast`). |
| 11. **`ViewportMisc`** *(unnamed)* | **0.21 ms** | **0.18 ms** | **0.23 ms** | **WHO:** `UGameViewportClient::Draw` (`CalcSceneView`, `BeginRenderingViewFamily` setup). |
| 12. **`EngineTickMisc` + `PlayerControllerTick`** *(unnamed)* | **0.19 ms** (`0.10` + `0.10`) | **0.21 ms** (`0.10` + `0.11`) | **0.21 ms** (`0.11` + `0.10`) | **WHO:** `UEngine::Tick` + `ARoundController::PlayerTick` camera/input. |
| 13. **`Animation`** *(unnamed)* | **0.11 ms** | **0.12 ms** | **0.12 ms** | **WHO:** Single `ABuggyPawn::Driver` `USkeletalMeshComponent` (19.6k tris, running `AnimationParallelEvaluation` every frame). **CUT:** Enable `bEnableUpdateRateOptimizations = true` (30 Hz) or rigid pose -> ~0.03 ms. |
| 14. **`buggy` + `minimap` + `animals_and_leaves` + `weapons` + `BatchUpdate` + `RenderAssetStreaming`** | **0.61 ms** (`0.11`+`0.11`+`0.11`+`0.10`+`0.10`+`0.08`) | **0.61 ms** | **0.61 ms** | Individual small ticks (each 0.08–0.13 ms); `RenderAssetStreaming` already dropped 6× (0.52 → 0.08 ms) via `P9` + `TowerGroups`. |

### 2b. Where the Milliseconds Go on `perf-all` RenderThread (`Draw` — 7.62 to 8.93 ms!)

*Why `Draw` ALSO stayed `5.0–8.6 ms` under `ShowFlag.Rendering 0` in the finished game:* UE 5.9's `SceneRenderBuilder.cpp:891` skips `RenderNode.Function` when `ShowFlag.Rendering == 0`, **but `SendAllEndOfFrameUpdates` RT commands (`UpdatePrimitiveTransforms`, `UpdateInstances`, `GPUScene`), `FDeferredUpdateResource::UpdateResources`, `FRDGBuilder` setup/flush, and `Slate::DrawWindow_RenderThread` STILL RUN!**

| RenderThread Component (`perf-all-153117-1`) | `crowd_700` | `merged_crowd` | `towers_35` | Who Causes It & How to Cut It |
|---|---:|---:|---:|---|
| **RenderThread Total** | **7.62 ms** | **7.65 ms** | **8.93 ms** | **Sets frame rate in `merged_crowd` & `towers_35` whenever GPU < 8 ms!** |
| `RenderOther` + `RenderThreadOther` | **2.87 ms** (`2.07` + `0.80`) | **2.55 ms** (`2.00` + `0.55`) | **2.95 ms** (`2.23` + `0.72`) | `FScene::UpdateAllPrimitiveSceneInfos`, `SendAllEndOfFrameUpdates` RT ingestion, `SceneCulling::PostSceneUpdate` (6,278–6,925 updated instances/f!), scene bookkeeping. **Cut by 1-mesh static towers + fewer dirty ISMCs.** |
| `EventWait/Visibility` + `InitViews_Scene` | **1.46 ms** (`1.27` + `0.19`) | **1.95 ms** (`1.79` + `0.16`) | **2.03 ms** (`1.78` + `0.25`) | RenderThread stalling waiting for hardware occlusion queries & visibility tasks! **`r.NumBufferedOcclusionQueries 2` cut `-1.62 ms` Draw in `cr-shadow-700`!** |
| `RDG_CollectResources` + `RDG` + `RDG_Execute` | **1.18 ms** (`0.55` + `0.40` + `0.23`) | **1.11 ms** (`0.54` + `0.38` + `0.19`) | **1.31 ms** (`0.60` + `0.44` + `0.28`) | Fixed cost of **338 RDG passes, 310 buffers, 140 textures** per frame in UE5 Deferred + Nanite + VSM + TSR! Only shrinks by cutting passes (Mobile/Forward, CSM instead of VSM, Nanite off, AO/SSR/Bloom/VolFog off). |
| `RenderShadows` + `ShadowInitDynamic` | **0.74 ms** | **0.77 ms** | **0.83 ms** | VSM shadow view/page setup + Nanite/non-Nanite shadow draw lists. |
| `EventWait` (GPU/RHI sync) | **0.55 ms** | **0.07 ms** | **0.54 ms** | Stalling on RHI/GPU fence. |
| `UpdatePrimitiveInstances` + `UpdateGPUScene` | **0.29 ms** (`0.16` + `0.12`) | **0.18 ms** (`0.08` + `0.10`) | **0.24 ms** (`0.12` + `0.12`) | GPU Scene upload for 6,278–6,925 dirty instances/frame. |
| `RenderPostProcessing` + `RenderLighting` + `BasePass` + `Translucency` + `Slate` | **0.62 ms** | **0.62 ms** | **0.66 ms** | Pass command recording. |

### 2c. Live `perf-all` Ceiling ABBA Queue (`cff37e68`, 100% res, ON & OFF in the Same Run)

*Queued now via `perf.sh` (`res-perf-ceil-abba`, `res-perf-ceil-xray-c700`, `res-perf-ceil-xray-mc`). Will fill exact measured numbers on arrival:*

| Ceiling Config (`-SpeedCompare=Ceiling`) | `crowd_700` FPS / Frame / Game / Draw / Unnamed | `merged_crowd` FPS / Frame / Game / Draw / Unnamed | Question Answered |
|---|---|---|---|
| `Usual` (100% res, rendering ON) | *queued* | *queued* | Baseline `perf-all` at 100% res |
| `CeilNoRender` (`ShowFlag.Rendering 0`) | *queued* | *queued* | **Q1:** Exact `perf-all` 0-GPU ceiling & which thread sets it |
| `CeilNoHud` (`NoRender` + `AllHud` + `Numbers`) | *queued* | *queued* | Exact ceiling gain when signs cost nothing |
| `CeilNoTowersMesh` (`NoRender` + `TowersGone`) | *queued* | *queued* | Cost of tower ISMCs alone (still ticking) |
| `CeilNoTowerParts` (`NoRender` + `NoTowerParts` + `TowersGone`) | *queued* | *queued* | Cost of tower part updates + `EndOfFrameUpdates` |
| `CeilOneMeshTowers` (`NoRender` + 1 static mesh/tower) | *queued* | *queued* | **Q3a:** Ceiling if every tower were 1 single mesh |
| `CeilOneMeshNoHud` (`NoRender` + 1-mesh towers + `NoHUD`) | *queued* | *queued* | **Q3b:** Ceiling if every tower = 1 mesh AND signs = 0 ms |
| `CeilNoTowerHud` (`NoRender` + `GroupTowers` + `NoHUD`) | *queued* | *queued* | **Q3c:** Ceiling with both towers & signs completely gone |
| `CeilNoGame` (`NoRender` + bare UE5, all game off) | *queued* | *queued* | Bare UE5 engine floor |

---

## 3. Big Cuts Table (> 10% Impact Only — Q1 Gone Completely vs Q2 Cheapest Stand-In, 100% Res)

*Sorted by measured real-card FPS / GPU gain. Entries marked `queued` are running right now in `cut-batch1`, `cut-ab-batch`, and `res-perf-obj-standins`.*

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

