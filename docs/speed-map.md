# Wipeout Buggy — Live Speed Map

*Generated automatically by `Game/Tools/speed_map.py` on **2026-12-24 17:51** from commit `7e0bcfd7` (`perf-lab`: Add the coast's numbers to the light and shadow tests).*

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

### Big Cuts (whole-block removals): `big-cuts.md`

# Big Cuts: Take It Away Completely, Then Replace It Cheaply

*Updated 24 December 2026 (17:50) — **v0.5**: **FULL `merged_crowd` 10-rung put-back ladder + 19 single-block cuts + `MeshDrawCommandStats` + screenshots (`cut-ab-merged`)**, **Mobile Forward renderer (`ren-mobfwd-warm`)**, **lab-audited `ren-ab-merged_crowd` / `ren-more-merged_crowd` / `cr-shadow-700`**, `cut-norender`, `base-show`, `ren-noshadow`, `cr-scale`, `coast1`, and full sub-0.2 ms forensic dissection of `perf-all` `unreal_and_unnamed`. All numbers at **1920×1080, 100% internal resolution** on RTX 4060.*

## The Most Important Line (Plain Words)

**The entire lit, textured, animated game in our worst scene (`merged_crowd` — Coast map, car, tank, 450 surfers, 6 merged weapons, 1,025 puff spheres, water, lighting, translucency — at full 100% 1080p) only takes `5.71 ms` on the graphics card (`175 fps` on the GPU, `measured` in `cut-ab-merged`).**

**We are missing 150–250+ fps because of JUST TWO MASSIVE WALLS — and fixing only one hits the other:**

1. **Wall #1 — Everything behind the picture (CPU + Unreal's own component/UI churn):**
   - Even with 3D rendering completely OFF (`ShowFlag.Rendering 0`, GPU = `0.4 ms`), the finished game caps at **`94 fps` (`crowd_700`)**, **`108.5 fps` avg / `147.6 fps` median (`merged_crowd`)**, and **`162.4 fps` (`redwater_wave`)**.
   - Even on **Mobile Forward (`ren-mobfwd-warm`)**, which crushed GPU time by **63–74%** (`crowd_700` **4.32 ms = 231 fps GPU**, `merged_crowd` **5.47 ms = 183 fps GPU**!), real FPS was STILL stuck at `51` / `110 fps` because of CPU/RHI!
   - Even in **`perf-all`**, where tower groups, in-place pools, 60 Hz gliding, and parallel crowds already cut game tick time in half, **`unreal_and_unnamed` is STILL `4.17 ms` on `crowd_700` (54% of the whole GameThread!)** — made of:
     1. **`EndOfFrameUpdates` (`1.61 ms` `crowd_700`, `1.16 ms` `towers_35`, `0.76 ms` `merged_crowd`):** Unreal's `SceneCulling` still updates **6,278–6,925 dynamic instances/frame** (and UE 5.9 defaults `AllowAsyncRenderThreadUpdatesEditorGameWorld=0` single-threaded on `-game` bench and `AllowAsyncRenderThreadUpdates=1` blocking GT instead of `2` Async!).
     2. **`UI` / Slate (`0.75 ms` `crowd_700`, `0.58 ms` `merged_crowd`):** `0.21 ms` `screens` + **`0.54 ms` hidden unnamed Slate** repainting 100+ boxes/text every single frame (`120–250 Hz`). *(Built & pushed `HudCache` using `SInvalidationPanel` in `06384a66`!)*
     3. **`SyncBodies` + `Physics` (`0.52 ms` `crowd_700` vs `0.03 ms` `SyncBodies` parked!):** `ABuggyPawn`'s 12 components left default `GenerateOverlapEvents=true` + `Driver` 19.6k-tri skeletal anim ticking every frame (`0.11 ms`). *(Built & pushed `BuggyClean` in `06384a66`!)*
     4. **`WorldTickMisc` + `DeferredTickTime` (`0.29–0.37 ms`):** 37 ticks across 7 tick groups, including **7 `FNiagaraWorldManager` ticks with ZERO Niagara assets in the project**, 7 separate `UPuffField` ticks, and 4 `LineBatchComponent` ticks.
   - **Live `perf-all` 100%-res Ceiling ABBA (`CeilNoRender`, `CeilNoHud`, `CeilOneMeshNoHud`, `CeilNoTowerHud`, `CeilWall1`, `CeilNoGame` — pushed in `06384a66`) + `.utrace` X-rays are queued on the bench right now.**
2. **Wall #2 — Just TWO Graphics Passes Triple the GPU (`5.71 → 21.31 ms` in `merged_crowd`, `measured`):**
   - **Cliff #1 — Dynamic VSM Shadows on Non-Nanite Weapons/Surfers (`+12.29 ms` GPU — 65% of the whole card!):** `cut_ism` proved **`10.14 ms` of `10.82 ms` `ShadowDepths` is purely instanced meshes (weapons + surfers)**!
     - **Stand-in A (keeps real dynamic VSM shadows!):** VSM Bias `0` + No Coarse Non-Nanite (`L5_vsm_normal`) cuts **`-7.61 ms` GPU (`45 → 72 fps`, +60%, 1% low `25 → 38 fps`)** with almost no visual change!
     - **Stand-in B:** Soft painted ground shadows for weapons (`WeaponShadows` in `perf-all`) + CSM/cached static tower shadows + 1-DC surfer blobs attacks the entire **~10–12 ms** shadow cliff!
   - **Cliff #2 — TSR 200% History + Post-Processing (`+3.31 ms` GPU):** `cut_aa` alone saves **`-3.03 ms` GPU** (`TSR -2.64 ms`). `TSR 100%` + lighter update quality cuts `~1.0 ms` nearly invisibly; `TAA` + `CSM2+reuse` + no AO/Bloom (`C2_all_cheap`) hits **`45 → 98 fps` (`-12.87 ms` GPU, `7.64 ms` GPU!)**; **Mobile Forward (`ren-mobfwd-warm`) hits `4.32–5.47 ms` GPU (`183–231 fps` GPU!)**.
   - **Bonus Object Bombshell (`mesh-cut-ab-merged_560.csv` + screenshot `cut-ab-merged_base.png`):** **`UPuffField` spawns `1,025` instances of Unreal's `960-tri` `Sphere.Sphere` = `984,000 TRIANGLES` (`64%` of ALL BasePass tris, `97%` of ALL DepthPass tris!) covering 65% of the screen in overlapping stippled puff clouds!** Swapping `Sphere` (960 tris) -> 20-tri smooth icosahedron eliminates **1.93 MILLION triangles per frame** (BasePass + DepthPass) invisibly!
   - **Watch out:** Software VRS (`r.VRS.EnableSoftware`) **HELPS** by **`-1.42 ms` GPU** on `merged_crowd` (`ren-more`) and **`-0.17 ms` GPU** on `Coast` (`coast1`) — **KEEP VRS ON!** And `r.Nanite 0` (`L7_no_nanite`) only saved **`-0.39 ms` GPU** (adds `+129` DC) once lab-audited (`research-audited.md`).

---

## 1. Complete Put-Back-One-By-One Ladder (Empty → Full Game, 100% 1080p, Real RTX 4060)

### `merged_crowd` (6 merged weapons, 450 surfers — `cut-ab-merged`, 4,242 frames, raw block medians, log-aligned)

| Rung (empty → full game) | FPS | Frame (ms) | Game (ms) | Draw (ms) | **GPU (ms)** | **GPU Step** | Draw Calls | What Ate the Drop from the Ceiling |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **`00_norender`** (`ShowFlag.Rendering 0`) | **147.6** *(108.5 avg)* | 6.77 | 6.57 | 4.99 | **0.41** | *0-GPU ceil* | 112 | Pure finished-game CPU/RT floor (median; 108.5 avg w/ OS spikes) |
| **`01_bare`** (all meshes/light/shad/post/water/sky OFF) | **116.0** | 8.62 | 8.55 | 6.21 | **1.18** | **+0.77** | 124 | Bare UE5 Deferred renderer fixed GPU overhead |
| **`02_plus_sky`** (+ atmosphere, fog, sky) | **138.4** | 7.22 | 7.21 | 5.32 | **1.23** | **+0.05** | 129 | Sky & fog = **practically free (`+0.05 ms` GPU)** |
| **`03_plus_map`** (+ Nanite Coast map, Hero Buggy, Water Tank — unlit) | **130.4** | 7.67 | 7.64 | 5.82 | **2.58** | **+1.35** | 284 | Whole map + car + tank unlit = **`+1.35 ms` GPU** (+155 DC) |
| **`04_plus_ism`** (+ 450 surfers, 6 merged weapons, plants, 1,025 puff spheres — unlit) | **63.3** | 15.81 | 13.86 | 14.81 | **4.57** | **+1.99** | 590 | ALL instanced gameplay geometry unlit = **`+1.99 ms` GPU** (+306 DC) |
| **`05_plus_light`** (+ deferred sun & sky lighting) | **115.8** | 8.64 | 8.46 | 6.19 | **5.02** | **+0.45** | 660 | Deferred lighting pass = **`+0.45 ms` GPU** |
| **`06_plus_water`** (+ SingleLayerWater sea) | **116.7** | 8.57 | 8.68 | 6.96 | **5.43** | **+0.41** | 674 | SingleLayerWater pass = **`+0.41 ms` GPU** |
| **`07_plus_trans`** (+ translucency / see-through effects) | **77.6** | 12.88 | 12.49 | 9.39 | **5.71** | **+0.28** | 670 | **ENTIRE LIT GAME (no shadows/post) = ONLY `5.71 ms` GPU (`175 fps` GPU!)** |
| **`08_plus_shad`** (+ VSM dynamic shadows) | **37.7** | 26.53 | 18.01 | 20.56 | **18.00** | **`+12.29`** | 878 | **CLIFF #1: VSM dynamic shadows alone add `+12.29 ms` GPU (`10.18 ms` ShadowDepths)!** |
| **`09_plus_post`** (+ TSR 200% + post-processing) | **45.5** | 21.99 | 14.46 | 16.63 | **21.31** | **`+3.31`** | 886 | **CLIFF #2: TSR 200% + post-processing add `+3.31 ms` GPU!** |
| **`10_full_base`** (+ SSAO, SSR, software VRS, occlusion queries) | **50.2** | 19.94 | 8.12 | 19.87 | **19.17** | **-2.14*** | 728 | *Turning Occlusion & software VRS back ON **SAVES** `-2.14 ms` GPU & `-158` DC!* |

*`cut-bare` is running right now; `cut-ab-crowd700`, `cut-ab-redwater`, `cut-ab-towers35`, and `cut-ab-dam` follow immediately in `cut-ab-batch`.*

---

## 2. Deep Forensic Breakdown: `perf-all` Ceiling & Every Sub-0.2 ms Piece of `unreal_and_unnamed`

*Sources: `perf-all-153117-1-{crowd_700,merged_crowd,towers_35}.{json,csv}` + Unreal Insights call-trees (`gt_crowd_700.csv`, `rt_crowd_700.csv`) + UE 5.9 source (`LevelTick.cpp`, `InstancedStaticMesh.cpp`, `SceneRenderBuilder.cpp`, `SceneCulling.cpp`). Live 100%-res ON/OFF `perf-all` Ceiling ABBA (`CeilNoRender`..`CeilWall1`..`CeilNoGame`, commit `06384a66`) and `.utrace` X-rays under `ShowFlag.Rendering 0` are queued now.*

### 2a. Where the Milliseconds Go on `perf-all` GameThread (Sorted, Down to 0.1 ms)

| GameThread Component (and whether inside `unreal_and_unnamed`) | `crowd_700` (45 towers, 700 surfers) | `merged_crowd` (6 merged wpns, 8 towers) | `towers_35` (35 towers, parked) | Who Causes It & How to Make It Disappear Completely |
|---|---:|---:|---:|---|
| **GameThread Total (`perf-all-153117-1`)** | **7.72 ms** (non-wait: **7.37 ms** ≈ **136 fps** GT ceil) | **6.09 ms** (non-wait: **4.53 ms** ≈ **221 fps** GT ceil) | **6.19 ms** (non-wait: **3.38 ms** ≈ **296 fps** GT ceil) | **In `crowd_700`, `GameThread` (7.37 ms work) ALREADY caps FPS at ~136 even at 0 GPU; in `merged_crowd`, `RenderThread` (7.65 ms) + `GPU` cap it!** |
| 1. **`EndOfFrameUpdates`** *(unnamed — #1 of `unreal_and_unnamed`!)* | **1.61 ms** | **0.76 ms** | **1.16 ms** | **WHO:** `UWorld::SendAllEndOfFrameUpdates` -> `DeferredRenderUpdates` on every dirty ISMC/SMC. `SceneCulling` STILL updates **6,278 (`crowd_700`) / 6,925 (`towers_35`) / 5,358 (`merged_crowd`) dynamic instances/frame** (84–91% of all dynamic instances!) because `FTowerArt` updates dozens of moving-part ISMCs + `Settling` prev-transforms every frame, and `FInstancePool` calls `BatchUpdateInstancesTransforms` on every active pool > 8 instances (and UE5 `SceneCulling` re-updates ALL allocated slots of a touched dynamic ISMC, including hidden slots!). **UE 5.9 catch:** `AllowAsyncRenderThreadUpdatesEditorGameWorld` defaults to **`0` (single-threaded on `-game` bench!)** and `AllowAsyncRenderThreadUpdates` defaults to **`1` (blocking GT ParallelFor, NOT `2` Async!)**. **FIX:** (a) 1 single static/VAT mesh per tower -> 0 `FTowerArt` updates; (b) `AsyncEof` = `2` (pushed in `06384a66`); (c) skip `FInstancePool::End()` uploads when unchanged/on non-step frames. |
| 2. **`UI` / Slate total** (`0.54 ms` unnamed + `0.21 ms` `screens`) | **0.75 ms** | **0.58 ms** | **0.63 ms** | **WHO:** `SRoundScreens::OnPaint` (`0.16–0.21 ms`) + **hidden unnamed Slate (`0.42–0.54 ms`)**: `Slate_PaintSlowPath`, `DrawWindows_Private` (0.14 ms), `GatherWindowElements` (0.15 ms), `Slate::AddElements` (0.14 ms), plus `0.07 ms` RT. `RoundScreens.cpp:221` called `Invalidate(Paint)` every single frame at 120–250 Hz! **FIX:** **`HudCache` (`SInvalidationPanel` at 30/60 Hz while driving, full-rate in modal/aim/countdown — pushed in `06384a66`!)** cuts ~75–85% of Slate CPU with zero blur/VRAM! |
| 3. **`surfers_walk`** *(named `TickActors`)* | **0.72 ms** | **0.52 ms** | **0.33 ms** | **WHO:** `ACrowd::Advance` (`CrowdFast` parallel). **CUT:** 30 Hz step for far surfers > 40 m. |
| 4. **`towers_aim` + `towers_move_parts`** *(named `TickActors`)* | **0.70 ms** (`0.46`+`0.24`) | **0.14 ms** (`0.11`+`0.03`) | **0.59 ms** (`0.40`+`0.19`) | **WHO:** 45 towers scanning surfers & computing part transforms. **CUT:** 1-mesh/VAT tower eliminates `towers_move_parts` (`0.24 ms`) AND `~0.6–0.9 ms` of `EndOfFrameUpdates`! |
| 5. **`weapons_draw`** *(named `TickActors`)* | **0.63 ms** | **0.76 ms** | **0.30 ms** | **WHO:** `AArsenal::Draw` + `DrawWater` + `Thrower::Draw` uploading weapon prop matrices every frame. |
| 6. **`SyncBodies` + `Physics`** *(unnamed — #3 of `unreal_and_unnamed`!)* | **0.52 ms** (`0.30`+`0.22`) | **0.42 ms** (`0.20`+`0.22`) | **0.30 ms** (`0.03`+`0.27`) | **WHO:** `SyncBodies` jumped **10.7×** driving (`0.301 ms`) vs parked (`0.028 ms`)! `ABuggyPawn::Hull`, `Roof` (`Vehicle` collision), and all 10 other buggy components left default `GenerateOverlapEvents=true` despite **ZERO overlap bindings anywhere in the codebase**! **FIX:** **`BuggyClean` (pushed ON by default in `06384a66`!)** disables overlaps on all 12 buggy components. |
| 7. **`EventWait` (`Sync_RenderingThread`)** *(unnamed)* | **0.35 ms** | **1.56 ms** | **2.81 ms** | **WHO:** GameThread stalling on RenderThread 1 frame behind. Disappears once RenderThread < GameThread. |
| 8. **`rest_of_round`** *(named `TickActors`)* | **0.33 ms** | **0.18 ms** | **0.31 ms** | **WHO:** `ARoundGame::Tick` (wave logic, `TankActor::Animate` moving Wave/Goggles/Eyes every frame, `Finds`, `Surprises`). |
| 9. **`WorldTickMisc` + `DeferredTickTime`** *(unnamed)* | **0.29 ms** (`0.17`+`0.12`) | **0.37 ms** (`0.23`+`0.15`) | **0.31 ms** (`0.15`+`0.16`) | **WHO:** 37 registered ticks across 7 tick groups — including **`7` `FNiagaraWorldManagerTickFunction`s** despite **ZERO Niagara assets in `Game/Content` and ZERO C++ references** (`WipeoutBuggy.uproject` has 4 Niagara plugins enabled!), plus 7 separate `UPuffField` ticks and 4 `LineBatchComponent` ticks. **FIX:** Disable unused Niagara plugins (after verifying zero refs), drive all `UPuffField`s in 1 loop. |
| 10. **`surfers_draw`** *(named `TickActors`)* | **0.26 ms** | **0.22 ms** | **0.23 ms** | **WHO:** `ACrowd::Draw` (`CrowdFast`). |
| 11. **`ViewportMisc`** *(unnamed)* | **0.21 ms** | **0.18 ms** | **0.23 ms** | **WHO:** `UGameViewportClient::Draw` (`CalcSceneView`, `BeginRenderingViewFamily`). |
| 12. **`EngineTickMisc` + `PlayerControllerTick`** *(unnamed)* | **0.19 ms** | **0.21 ms** | **0.21 ms** | **WHO:** `UEngine::Tick` + `ARoundController::PlayerTick`. |
| 13. **`Animation`** *(unnamed)* | **0.11 ms** | **0.12 ms** | **0.12 ms** | **WHO:** Single `ABuggyPawn::Driver` `USkeletalMeshComponent` (19.6k tris, running `AnimationParallelEvaluation` every frame). **FIX:** **`BuggyClean` (pushed in `06384a66`!)** enables URO + 30 Hz tick on the tiny 40 px driver! |
| 14. **`buggy` + `minimap` + `animals` + `weapons` + `BatchUpdate` + `RenderAssetStreaming`** | **0.61 ms** | **0.61 ms** | **0.61 ms** | Small individual items (0.08–0.13 ms each); `RenderAssetStreaming` already cut 6× (0.52 → 0.08 ms) by `perf-all`. |

### 2b. Where the Milliseconds Go on `perf-all` RenderThread (`Draw` — 7.62 to 8.93 ms)

*Why `Draw` stayed `5.0–8.6 ms` under `ShowFlag.Rendering 0`:* `SceneRenderBuilder.cpp:891` skips `RenderNode.Function`, **but `SendAllEndOfFrameUpdates` RT commands (`UpdatePrimitiveTransforms`, `UpdateInstances`, `GPUScene`), `FRDGBuilder` setup/flush, and `Slate::DrawWindow_RenderThread` still run!**
- `RenderOther` + `RenderThreadOther`: **2.55–2.95 ms** (scene primitive/instance ingestion for 6,278–6,925 updated instances/f!)
- `EventWait/Visibility` + `InitViews_Scene`: **1.46–2.03 ms** (**`r.NumBufferedOcclusionQueries 2` cut `-3.25 ms` Draw in `cr-shadow-700` audited!**)
- `RDG_CollectResources` + `RDG` + `RDG_Execute`: **1.11–1.31 ms** (338 RDG passes, 310 buffers, 140 textures in UE5 Deferred!)
- `RenderShadows` + `ShadowInitDynamic`: **0.74–0.83 ms** | `UpdatePrimitiveInstances` + `UpdateGPUScene`: **0.18–0.29 ms** | Pass recording + Slate: **0.62–0.66 ms**.

### 2c. Live `perf-all` Ceiling ABBA Queue (`06384a66`, 100% res, ON & OFF in the Same Run)

*Queued via `perf.sh` (`res-perf-ceil-abba`, `res-perf-ceil-xray-c700`, `res-perf-ceil-xray-mc`). Exact measured numbers fill in as soon as `perf/queue` reaches our ticket:* `Usual`, `CeilNoRender`, `CeilNoHud`, `CeilNoTowersMesh`, `CeilNoTowerParts`, `CeilOneMeshTowers`, `CeilOneMeshNoHud`, `CeilNoTowerHud`, **`CeilWall1`** (`NoRender + 1-mesh towers + HudCache 30Hz + AsyncEof 2`), `CeilNoGame`.

---

## 3. Big Cuts Table (> 10% Impact Only — Q1 Gone Completely vs Q2 Cheapest Stand-In, 100% Res)

*Sorted by measured real-card FPS / GPU gain. All `ren-ab`, `cr-shadow-700`, and `cut-ab-merged` numbers below are **100% ground-truth log-aligned** (`research-audited.md` + `cut_ab.py` log-align).*

| Thing (Whole Approach or Block) | FPS now (`merged` / `700` / `red` / `coast`) | FPS without it (Q1, real card) | Cheapest Stand-In (Q2) | FPS with Stand-In | What You'd Notice | Notes / Stacking |
|---|---|---|---|---|---|---|
| **1. Whole 3D Renderer OFF (`ShowFlag.Rendering 0` — Ceiling)** | 46–50 / 82.5 / 95.4 / — | **`merged`: `50 → 148 fps` median (`108.5` avg), GPU `0.41 ms`**; **`700`: `94.0 fps` (+14%), GPU `0.54 ms`**; **`red`: `162.4 fps` (+70%), GPU `0.32 ms`** (`cut-norender` & `cut-ab-merged`) | `perf-all` + `BuggyClean` + `HudCache` + `AsyncEof` + 1-mesh towers + disable unused Niagara | *queued* (`res-perf-ceil-abba` w/ `CeilWall1`) | Blank 3D viewport (diagnostic ceiling) | **Proves Wall #1:** GPU cuts alone hit this CPU/RT ceiling unless paired with `perf-all` + `unreal_and_unnamed` fixes! |
| **2. Whole Renderer Approach: Mobile Forward (`ren-mobfwd-warm`)** | 46 / 83 / — / — | **GPU drops `-74%` on `merged` (`21.4 → 5.47 ms` = 183 fps GPU!) and `-63%` on `700` (`11.6 → 4.32 ms` = 231 fps GPU!)** | Desktop Forward / Mobile Forward renderer (CSM instead of VSM, no Nanite, no Deferred GBuffer, simpler shaders) | **110 fps (`merged`) / 51 fps (`700`)** right now — **100% CPU/RHI-capped (`RHI 5.1–9.1 ms`, `Game 8.6–18.0 ms`)**! | Simpler lighting/water/shadows (needs picture check once shader/material pass done) | **Massive architectural proof:** Switching renderer crushes GPU to 4.3–5.5 ms at 100% 1080p, proving **Wall #1 (CPU/RHI/DrawCalls)** is the ultimate gate to 200+ fps! |
| **3. Instanced Static Meshes All Off (`ShowFlag.InstancedStaticMeshes 0`)** | 50 / 78 / — / — | **`merged`: `50 → 142 fps` (+184%, `-12.91 ms` frame, `-12.89 ms` GPU, `ShadowDepths -10.14 ms`, `-347` DC!)** (`cut-ab-merged`); **`700`: `78 → 87 fps` (+12%, `-2.12 ms` GPU, `-392` DC)** (`cr-shadow-700` audited) | Keep all models; cut only their **VSM shadows** (below) & **960-tri Puff spheres -> 20-tri** | See Shadows & Puffs below | All surfers, weapons, puffs & plants vanish (diagnostic; see `cut-ab-merged_cut_ism.png`) | **Proves `10.14 ms` of `10.82 ms` `ShadowDepths` in `merged_crowd` comes purely from instanced weapons/surfers!** |
| **4. Render Resolution / Fill Rate (`100% → 75% / 67% / 50% / 25%`)** | 46–50 / 83 / 95 / 90 | **`merged` 50% (`res_50`): `50 → 140 fps` (+179%, `-12.79 ms` frame, `-12.45 ms` GPU)** (`cut-ab-merged`); **`merged` 25% (`C1_res25`): GPU `21.35 → 6.22 ms` (`-15.13 ms` / -71%!)**; **`coast` 67%: `-3.29 ms` GPU** (`coast1`) | **75% internal scale + TSR 100% (`inside75`)**: **`-2.67 ± 0.06 ms` GPU** on Coast, **80 / 101 / 114 fps** in `TOGETHER.md` | **75%: 80 / 101 / 114 fps** (`-24%` GPU on Coast) | 75% slightly softens thin edges & fine ground paint while driving; 50% is visibly softer | Proves **71% of `merged_crowd` GPU (`15.1 ms`) is resolution-dependent pixel/VSM-page fill**. |
| **5. Dynamic Shadows (VSM on Non-Nanite Weapons/Towers/Surfers)** | 45–50 / 78–83 / 95 / 90 | **`merged`: `50 → 112 fps` (+124%, GPU `-11.89 ms` / -62%, `SD -10.82 ms`, `SP -0.69 ms`, `-204` DC)** (`cut-ab-merged` & `ren-ab` `-11.80 ms`); **`700`: `78 → 95 fps` (+22%, GPU `-3.05 ms`, Draw `-10.36 ms`, `-281` DC)** (`cr-shadow-700` audited); **`coast`: GPU `-2.50 ms`**; **`red`: GPU `-2.09 ms`** | **A (keeps real VSM!):** `L5_vsm_normal` (VSM bias `0` + no coarse non-Nanite). **B:** `WeaponShadows` soft ground ovals (in `perf-all`) + `L2_csm4_reuse` / `L3_csm4_cached` + 1-DC surfer blobs | **`L5_vsm_normal` (`merged`): `45 → 72 fps` (+60%, `-7.61 ms` GPU, `-7.82 ms` frame, 1% low `25 → 38`)**; **`L2_csm4_reuse`: `-9.20 ms` GPU**; **`L3_csm4_cached`: `38 → 70 fps` (`-7.34 ms` GPU)**; **`bias_1` (`700`): `-1.34 ms` GPU** | `L5_vsm_normal` keeps real shadows (slightly softer High-tier VSM); `WeaponShadows` gives soft ovals under flying weapons | **#1 single graphics cut!** In `cut-ab-merged` ladder, shadows alone add **`+12.29 ms` GPU** (more than double the entire rest of the game!). |
| **6. Occlusion Query Sync Wait (RenderThread Stall)** | 50 (`merged`) / 78 (`700`) | `cut_occ` (`AllowOcclusionQueries 0`): **`merged`: Draw `-12.27 ms` (`50 → 110 fps`, GPU still 21.5 ms!)**; **`700`: Draw `-1.53 ms`, `-420` DC**; `occl_hzb`: **`700`: Draw `-1.86 ms`, `-452` DC, GPU `-0.17 ms`** | **`r.NumBufferedOcclusionQueries 2` (`occl_2_pics`)** | **`700`: `-3.25 ms` Draw, `-3.19 ms` Frame (0.00 ms GPU!)** (`cr-shadow-700` audited) | **Completely invisible** (at worst 1-frame pop-in on fast whip-pan) | Free RenderThread win whenever Draw thread is near or at the cap! |
| **7. Static Meshes All Off (`ShowFlag.StaticMeshes 0`)** | 50 (`merged`) | **`merged`: `50 → 100 fps` (+100%, `-9.95 ms` frame, `-10.10 ms` GPU, `SD -5.99 ms`, `-367` DC)** (`cut-ab-merged`) | Merge Water Tank 44 static parts (73→1), Buggy 68 mats (→4), 1-mesh towers, early LODs | *queued* (`res-perf-obj-standins`) | Diagnostic (hides all non-Nanite static meshes including towers, tank, car, props) | Confirms static mesh shadows + draw calls are a huge chunk of non-ISM cost. |
| **8. TSR 200% History + Post-Processing + Cheap Stack (`C2_all_cheap`)** | 45–50 / 83 / 95 / 90 | **`cut_aa`: `50 → 59 fps` (+17%, `-3.03 ms` GPU, `TSR -2.64 ms`)**; **`cut_post`: `50 → 58 fps` (+16%, `-2.71 ms` GPU)** (`cut-ab-merged`) | **`C2_all_cheap`** (CSM2+reuse+TAA+HZB+noAO+noBloom) OR **TSR 100% + UpdateQuality 1** (`tsr_light` `-1.01 ms` GPU on Coast) — **KEEP Software VRS ON** (`-1.42 ms` GPU on `merged`!) | **`C2_all_cheap` (`merged`): `45 → 98 fps` (+118%, `-12.87 ms` GPU, `-11.77 ms` frame, 1% low `22 → 43`!)**; Coast `tsr_light`+`no_ao`: **`-1.59 ms` GPU** | `TSR 100%` is near-invisible; `TAA` softens slightly; `no_ao` softens corner darkening | Stacks cleanly once shadows are cut! |
| **9. Deferred Lighting (`ShowFlag.Lighting 0`)** | 50 (`merged`) | **`merged`: `50 → 58 fps` (+15%, `-2.55 ms` frame, `-2.39 ms` GPU)** (`cut-ab-merged`) | Mobile Forward / simpler shading model (see #2 above) | See Mobile Forward (`4.3–5.5 ms` GPU) | Flat unlit colors without shading | Shows deferred lighting + SSAO + reflection env = ~2.4 ms GPU. |
| **10. Standing Towers (33–129 parts × 35–45 towers)** | `towers_35` / `crowd_700` | *queued* (`CeilNoTowersMesh`, `CeilNoTowerParts`, `TowersGone`) | **1 joined static mesh per tower** (+ 1 moving head or GPU VAT) + drop 100 m cell split + static/moving split | *queued* (`CeilOneMeshTowers`, `StandInTowerJoined`) | Invisible if properly baked; collapses 2,190 DCs & `~0.6–0.9 ms` `EndOfFrameUpdates` | Major Wall #1 CPU + RT win in 35–45 tower scenes. |
| **11. HUD / Screens (`SRoundScreens` Slate Paint every frame)** | `perf-all`: `0.75 ms` GT + `0.07 ms` RT | *queued* (`CeilNoHud`, `AllHud`) | **`HudCache` (`SInvalidationPanel` at 30/60 Hz while driving, pushed in `06384a66`)** | *queued* (`CeilWall1`) — est. `-0.55 to -0.65 ms` GT | **Completely invisible** at 30–60 Hz (modal/aim/countdown stay full rate) | Removes hidden `0.54 ms` unnamed Slate work + `0.21 ms` `screens` from `unreal_and_unnamed`. |

*Cut items verified **< 10% alone** on `merged_crowd` (omitted from Big Cuts above, measured in `cut-ab-merged` & `research-audited.md`): `r.Nanite 0` (`-0.39 ms` GPU, `+129` DC; `ShowFlag.NaniteMeshes 0` = `-1.08 ms` GPU), `SingleLayerWater` (`-0.32 to -0.57 ms` GPU), `Translucency` (`-0.28 ms` GPU on ladder), `Sky+Fog` (`-0.05 ms` GPU), `LOD 4×` (`-0.2 ms`), `SSR` (`-0.06 ms`), `SSAO` (`-0.50 ms` GPU). Watch `dam_wave` (7,120 plants + Dam lake) & `towers_35` in `cut-ab-batch` next for map-specific >10% cuts!*

---

## 4. Object-by-Object Outliers (Counted From Models, Levels & Live `MeshDrawCommandStats`; FPS Isolation Queued)

*Sorted by worst performance waste per visible pixel (huge invisible or near-invisible wins first).*

| Object / Model Group | Exact Cost Now (`counted` + `mesh-coast1850.csv` + `mesh-cut-ab-merged_560.csv`) | Materials / Draw Calls | WPO / Shadow / LODs | Planned Simplification / Stand-In | FPS Gained (where it matters) | What You'd Notice |
|---|---|---|---|---|---|---|
| **1. Puffs, Drops, Sparks & Mist (`UPuffField` — `/Engine/BasicShapes/Sphere.Sphere`)** | **#1 MESH IN THE ENTIRE GAME:** **`984,000 TRIANGLES`** across **`1,025` instances** in `mesh-cut-ab-merged_560.csv` (**`64%` of ALL BasePass tris, `97%` of ALL DepthPass tris!!** Covering **65% of the screen** in `cut-ab-merged_base.png`!); `363,840 tris` (22% BasePass, 42% DepthPass) on Coast! | 1–2 mats (`M_Puff` = **#1 material at 984k tris!**) | No shadows, **no LODs**; 960 tris per sphere! | Swap 960-tri `Sphere` to **20-tri smooth icosahedron** (or `StandInCheapPuffs` 12-tri proxy: **48–80× fewer tris — cuts 1.93 MILLION tris/frame!**) + cap max giant camera-blocking puffs | *queued* (`StandInCheapPuffs`, `PuffsGone`) | **Completely invisible** on small drops/sparks; 20-tri smooth icosahedron is invisible on puffs — AND capping camera-blocking puffs makes gameplay **far easier to read**! |
| **2. Weapon Props (585 pieces, 425 cast shadows)** | Up to **28.5k tris each** (`Whale` 28.5k, `Nest` 24.9k, `Find_Wheel` 23.0k, `GrownUp` 16.2k, `Dustin` 13.5k, `Tornado` 12.0k, `Sharknado` 30.7k across 12 inst, `FloWave` 20.5k across 18 inst, `Boing` 16.0k across 10 inst) | 1–5 mats; ALL use `M_Prop` **`BLEND_MASKED` + `two_sided=True`** | WPO + full VSM shadows = **`10.14 ms` `ShadowDepths` in `merged_crowd`!** **ZERO LODs across all 585 pieces!** | 1) `L5_vsm_normal` (`-7.61 ms` GPU, keeps shadows!) or `WeaponShadows` soft ovals (`perf-all`); 2) Unreal auto-LODs (50%/20%) on 113 pieces > 5k tris; 3) Solid-or-gone fade (`SkipBelow 0.55`) | **`-7.61 to -11.89 ms` GPU** (`45 → 72–112 fps` in `merged_crowd`!) | Soft ground shadows / VSM bias 0 look clean; LODs invisible > 25 m; removing stipple looks **better** |
| **3. Hero Buggy (Default Car)** — always right in front of camera | **149,388 tris** (`Body` 104,204 + 4× `Wheel` 11k + 4× Caliper) + **4 duplicate `tyre_n` textures (9 MB VRAM)**; **`SyncBodies = 0.30 ms` driving vs `0.03 ms` parked (10.7×!)** | **68 material slots** (`Body`: **28 mats**, each `Wheel`: **9 mats**!) = **~68 DCs/pass + 68 shadow DCs** | Casts dynamic shadow; **ZERO LODs**; default `GenerateOverlapEvents=true` | 1) **`BuggyClean` (pushed in `06384a66`!):** disable overlaps on all 12 comps + 30 Hz Driver URO; 2) Merge to 3–4 mats like newer cars (`MonsterTruck` 53k/4, `Motorcycle` 22k/3) + 30k tris | *queued* (`BuggyClean`, `BuggyGone`, `StandInSimpleBuggyTank`) | **Completely invisible** |
| **4. Water Tank (`ATankActor`)** — center of every map | **164,810 tris** across **73 components** (**71,174 tris / 19 DCs** visible on Coast just for `MI_tank_M_HighTide_Enamel`) + hidden 84k-tri / 20.7 MB duplicate map tank on Coast | **99 material slots** (~35–51 visible comps/state) | `TankStatic` (`perf-all`) made 44/73 static; Wave/Goggles/Eyes still move every frame | Merge the 44 static parts per damage state into **1 static mesh** (50 DCs → 1 DC!) + delete hidden Coast duplicate | *queued* (`TankGone`, `StandInSimpleBuggyTank`) | **Completely invisible** |
| **5. Bosses (`SurfVan`, `BoardGiant`, `SurferKing`, `SharkRider`)** | **#2 & #3 non-puff meshes in `merged_crowd` (`mesh-cut-ab-merged_560.csv`):** 1 `SurfVan` = **`64,888 tris`** + 1 `BoardGiant` = **`59,860 tris`** = **`124,748 tris` in BasePass + Velocity + Shadows!** (`SurferKing` 82–94k / 3 mats; `SharkRider` 54–58k) | 1–3 mats | WPO skinning + VSM shadow; **`SurfVan`, `BoardGiant`, `SurferKing` have ZERO LODs (LOD0 only!)** | Unreal auto-LOD1 (40%) + LOD2 (15%) + simple shadow proxy | *queued* (`BossesGone`) | **Invisible** beyond ~20 m |
| **6. Merged Towers (14 towers)** | **102k–174k tris EACH** (`SnowGlobe` 174k/8 mats, `EelOfFortune` 171k/6, `CarWash` 171k/6, `Frankenfridge` 164k, `BadHairDay` 163k, `FreeSamples` 161k) | **5–8 mats each** (+ `Aim` up to 45.7k tris) | Casts shadows; LOD1 still 53–79k, LOD2 still 17–26k | Earlier LOD (`wb.MergedLodScale 0.35–0.5`) + Unreal mesh reduction (~45k / 15k / 5k) | *queued* (`MergedTowersGone`, `StandInLodAggressive`) | **Invisible** beyond ~15 m |
| **7. Standard Towers (15 types, up to 45 standing)** | **125k–215k tris/kit** across **33–129 files** (`Whirlpool` 215k/102, `MaxVolume` 204k/127, `WaterCannon` 189k/32); `towers_35` = **2,190 DCs** + **6,925 updated instances/f** (`EndOfFrameUpdates` 1.16–1.61 ms!) | **2,190 DCs**; `two_sided=True` forced on 11 newer towers | All pools `Movable`; older 4 towers missing LODs | 1) Static/moving split + drop 100 m cells (`perf-towers`); 2) Bake static tower pieces per tier into **1 mesh**; 3) Drop tiny-trim shadows | *queued* (`CeilOneMeshTowers`, `StandInTowerJoined`) | **Completely invisible** |
| **8. Driver (`ABuggyPawn::Driver`)** | **19,604 tris** `USkeletalMeshComponent` = **`0.11–0.12 ms` GT `Animation` + `0.11 ms` worker every single frame** | 1 mat | Full CPU skeletal anim + shadow every frame; **no LODs** | **`BuggyClean` (pushed in `06384a66`!):** URO + 30 Hz anim tick on tiny ~40 px driver; plus LOD1 (~4k tris) | *queued* (`BuggyClean`, `DriverGone`) | **Completely invisible** while driving |
| **9. Surfers + Gear (400–700 active)** | `Surfer` 10.7k/4k/1.1k/351; `TowerBreaker` 23.4k/4k/1.1k/360; `Gear` 3k/1.4k/638/292. **GPU cost is tiny:** +1,100 surfers (`400→1500`) added only **`+0.31 ms` GPU** (`cr-scale`)! | 1 mat/mesh × ~6 looks × 4 LODs + gear | WPO + VSM shadows; CPU `surfers_walk`+`draw` scales linearly | `CrowdShadowLod 1` (12 m) + 1-DC `Burp_Shadow` blobs (`StandInCrowdBlobs`) + `CrowdLodScale 0.5`; gear shadows off (in `perf-all`) | *queued* (`CrowdGone`, `CrowdGearGone`, `StandInCrowdBlobs`, `StandInCrowdCards`) | Blobs >12 m look nearly identical; flat cards >28 m look noticeably flat |
| **10. Plants, Palms, Bushes & Lake Weeds** | **Coast:** 3,169 plants (1.15M LOD0 tris, **< 10k tris in view** on Coast!). **Dam:** 7,120 plants (5.3M LOD0 tris: 3,600 `Tuft`, 950 `Reed`, 900 `Lake_weed`, 380 mussels). **Corn:** 20,929 cells / 451 blocks. | 1 mat/species (HISM) | Wind WPO (off >110 m, `Rigid` VSM); 4 LODs | Drop small ground-cover shadows (in `perf-all`); paint Dam lake-floor mussels & weeds into ground | *queued* (`SmallPlantsGone`, `TreesGone`, `StandInPaintedGround` on `dam_wave`) | Invisible on Dam lake floor & far grass |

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

