# Wipeout Buggy — Live Speed Map

*Generated automatically by `Game/Tools/speed_map.py` on **2026-12-24 17:24** from commit `6fdcab7b` (`perf-lab`: Merge perf-all: ready-made voices play the sounds that come in the background).*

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

### Big Cuts (whole-block removals): `big-cuts.md`

# Big Cuts: Take It Away Completely, Then Replace It Cheaply

*Updated 24 December 2026 (17:19) — **LIVE RESULTS LANDING (v0.3)**: pure-ceiling (`cut-norender`) and shadows-off (`ren-noshadow`) are measured on the real RTX 4060 at 1920×1080, 100% internal resolution (`33.75 MB` TSR guide verified). `base-show` is finishing right now, followed by `cut-bare`, `cut-ab-batch` (symmetric 10-rung put-back ladder + 19 single-block cuts + `MeshDrawCommandStats`), and peer runs.*

## The Most Important Line (Plain Words)

**Even with the entire 3D graphics card turned completely OFF (`ShowFlag.Rendering 0`, GPU = `0.3–0.5 ms`), the finished game only hits `94 fps` (`crowd_700`), `108.5 fps` (`merged_crowd`), and `162.4 fps` (`redwater_wave`) — nowhere near 300 fps (`measured`, `cut-norender`).**

**That means TWO whole-picture walls are splitting the missing 200+ fps, and neither one alone can break past ~100–160 fps:**

1. **Wall #1 — Per-frame CPU & RenderThread engine churn (`6.0–10.3 ms` GameThread, `5.0–8.6 ms` RenderThread EVEN WITH ZERO 3D RENDERING, `measured`):** Even when the GPU draws nothing, the finished game still burns `3.0–4.0 ms` in Unreal end-of-frame component/transform updates (`unreal_and_unnamed`), `1.4–2.4 ms` moving & aiming 45 towers' 2,400 separate components, `1.1–1.6 ms` uploading/rebuilding instanced surfer & weapon pools (`bRebuild`), and `5.0–8.6 ms` on the RenderThread processing those dirty components/proxies and Slate UI. That alone caps `crowd_700` at **94 fps** regardless of how cheap the graphics become. *(This is what `perf-all`'s C++ optimizations — `TowerGroups`, `Rebuild` off, `FightBeat 60 Hz`, `CrowdFast`, `HudBatch` — directly attack.)*
2. **Wall #2 — Non-Nanite Dynamic VSM Shadows eat half the GPU (`9.1–11.8 ms` GPU in `merged_crowd`, `measured`):** Turning shadows OFF (`ren-noshadow`) cut `merged_crowd` GPU time from **`21.38 → 9.54 ms` (-55% GPU, jumping from 45.9 → 90.3 fps even while the owner's show was playing)**, `crowd_700` GPU from **`11.58 → 8.68 ms` (-25%)**, and `redwater_wave` GPU from **`10.05 → 7.96 ms` (-21%)**.
3. **Why they ONLY pay big TOGETHER:** Cutting shadows or graphics alone hits Wall #1 (`94 / 109 / 162 fps` ceiling in the finished game). Fixing CPU/RenderThread alone (`perf-all`) hits Wall #2 (`9.5–21.4 ms` GPU). Fixing **BOTH together** (Wall #1 CPU/RT + Wall #2 shadows + TSR 100% / VRS off / RenderThread occlusion wait) is what unlocks **144 → 200+ fps**.

---

## 1. Finished Game Baseline & Ceiling Ladder (1920×1080, 100% Internal Resolution)

Baseline of the finished Development build (`yardstick-big`, `base.json`, pre-show; will also compare against `base-show.json` once the current queue clears):

| Scene | FPS now | Slowest 1% | Game (ms) | Draw (ms) | GPU (ms) | What caps it right now |
|---|---:|---:|---:|---:|---:|---|
| **6 merged weapons, 450 surfers** (`merged_crowd`) | **45.9** | 30–33 | 7.56 | 21.78 | **21.38** | **GPU** (9.1 ms VSM shadows + 2.6 ms TSR + 1.5 ms BasePass) |
| **700 surfers, 45 towers** (`crowd_700`) | **82.5** | 56–61 | 8.71 | 12.09 | **11.58** | **GPU + CPU close** (GPU 11.6 ms, GameThread 8.7 ms = 115 fps ceiling) |
| **Redwater wave, 400 surfers** (`redwater_wave`) | **95.4** | 43–88 | 6.09 | 10.48 | **10.05** | **GPU** (shadows + TSR + painted desert shader + lighting) |
| **Goal (minimum)** | **144+** | **144** | **≤ 6.9** | **≤ 6.9** | **≤ 6.9** | All three threads must be under 6.9 ms |

### Ceiling & Put-Back-One-By-One Ladder (`cut-batch1` + `cut-ab-*`)

*Queued now — live measured numbers will replace `pending` as each run lands:*

| Rung (empty → full game) | `merged_crowd` FPS / ms | `crowd_700` FPS / ms | `redwater_wave` FPS / ms | What eats the drop from the ceiling |
|---|---:|---:|---:|---|
| `00_norender` (`ShowFlag.Rendering 0` — pure CPU/HUD ceiling, **measured**) | **108.5 fps** / 9.22 ms (G 8.95, D 6.39, GPU 0.36) | **94.0 fps** / 10.64 ms (G 10.32, D 8.62, GPU 0.54) | **162.4 fps** / 6.16 ms (G 6.05, D 4.96, GPU 0.32) | **PROVEN < 300 fps WALL:** `unreal_and_unnamed` 3.0–4.0 ms + 2,400 tower parts 1.4–2.4 ms + `bRebuild` proxy churn (`Draw` still 5.0–8.6 ms with 0 GPU!) |
| `01_bare` (all meshes, lighting, shadows, water, post, AA, sky OFF) | *pending* | *pending* | *pending* | Empty UE5 render pipeline fixed cost |
| `02_plus_sky` (+ atmosphere, fog, sky) | *pending* | *pending* | *pending* | Sky & height fog cost |
| `03_plus_map` (+ Nanite map, car, tank — no ISMs/surfers/weapons/plants) | *pending* | *pending* | *pending* | Static map + hero car + tank geometry floor |
| `04_plus_ism` (+ surfers, weapons, plants, splashes, driver — unlit) | *pending* | *pending* | *pending* | All instanced crowd/weapon/plant geometry |
| `05_plus_light` (+ deferred sun & sky lighting) | *pending* | *pending* | *pending* | Deferred lighting pass |
| `06_plus_water` (+ SingleLayerWater sea/lake) | *pending* | *pending* | *pending* | Water depth prepass + SLW shader + refraction |
| `07_plus_trans` (+ translucency / see-through weapons & effects) | *pending* | *pending* | *pending* | Translucent overdraw right in front of camera |
| `08_plus_shad` (+ VSM dynamic shadows) | *pending* | *pending* | *pending* | Dynamic shadow pass (biggest single cliff) |
| `09_plus_post` (+ TSR 200% + post-processing / bloom / tonemap) | *pending* | *pending* | *pending* | TSR + post-processing cost |
| `10_full_base` (+ SSAO, SSR, software VRS, occlusion queries) | **45.9** / 21.8 ms | **82.5** / 12.1 ms | **95.4** / 10.5 ms | Full shipping-like baseline |

---

## 2. Big Cuts Table (> 10% Impact Only — Q1 Gone Completely vs Q2 Cheapest Stand-In)

*Rows below will be sorted by real measured FPS gain once `cut-batch1`, `cut-ab-*`, and `perf-all` stand-in runs complete. Current GPU-step costs from `recording` are noted in parentheses until replaced by real before/after card FPS.*

| Thing (Whole Approach or Block) | FPS now (`merged` / `700` / `red`) | FPS without it (Q1) | Cheapest Stand-In (Q2) | FPS with Stand-In | What You'd Notice | Notes / Stacking |
|---|---|---|---|---|---|---|
| **Whole 3D Renderer OFF (`ShowFlag.Rendering 0` — Ceiling Check)** | 45.9 / 82.5 / 95.4 | **108.5 (+136%) / 94.0 (+14%) / 162.4 (+70%)**; GPU **0.36 / 0.54 / 0.32 ms** (`measured`, `cut-norender`) | `perf-all` C++ fixes (`TowerGroups` + `Rebuild` off + `FightBeat 60 Hz` + `CrowdFast` + `HudBatch`) lift this CPU ceiling first | *pending* (`perf-all` bench) | Diagnostic ceiling (blank 3D viewport, HUD only) | **Proves < 300 fps ceiling is CPU/RenderThread churn (`Game 6.1–10.3 ms`, `Draw 5.0–8.6 ms` with 0 GPU)**. Every GPU cut below ONLY turns into 144–300 fps when stacked on top of `perf-all` CPU fixes! |
| **Dynamic Shadows (VSM on non-Nanite weapons/towers/surfers)** | 45.9 / 82.5 / 95.4 (GPU: 21.4 / 11.6 / 10.1 ms) | **90.3 fps (+97%)** in `merged_crowd`; GPU **21.4 → 9.54 ms (-55%)** / **11.6 → 8.68 ms (-25%)** / **10.1 → 7.96 ms (-21%)** (`measured`, `ren-noshadow`) | Soft painted ground shadows for weapons (`Burp_Shadow`, in `perf-all`) + CSM / cached static tower shadows + 1-DC blob shadows for far surfers | *pending* (`perf-all` + `StandInCrowdBlobs`) | Weapon shadows become soft dark ovals on ground; far surfer shadows become soft blobs; close/building shadows stay crisp | **#1 GPU cut in `merged_crowd` (-11.8 ms GPU, ~2× FPS)**. Note: `crowd_700`/`redwater` FPS was CPU-capped at 71/70 fps during `ren-noshadow` by a 252–281 ms OS/paging spike — ABBA (`cut-ab-*`) will give drift-free FPS. |
| **TSR 200% History + Post-Processing + Software VRS** | 46 / 83 / 95 | *pending* (`recording`: ~3.5–4.5 ms GPU) | TSR 100% history + Software VRS OFF + lighter AA (TAA/FXAA) + 1-step/no SSAO | *pending* | TSR 100% + VRS OFF is near-invisible; FXAA adds thin-edge shimmer while driving | Stacks directly with shadow cut once shadows stop dominating GPU. |
| **Instanced Meshes All Off (Weapons + Surfers + Plants + Splashes)** | 46 / 83 / 95 | *pending* (`cut-noism`) | Split into sub-cuts below (`Weapons`, `Surfers`, `Towers`, `Plants`) | *pending* | Diagnostic ceiling for all instanced gameplay geometry | Shows total GPU + Draw cost of everything instanced. |
| **Rendering Resolution / Fill Rate (100% → 75% / 50%)** | 46 / 83 / 95 | **80 / 101 / 114** at 75% (`TOGETHER.md` measured); 50% *pending* | Dynamic / optional 75–85% internal scale + TSR 100% | 80 / 101 / 114 (75%) | Slightly softer thin edges and fine ground patterns while driving | Proves how much of the remaining frame is pure pixel fill rate. |
| **Occlusion Query Sync Wait + Tower Cell Splitting (RenderThread Wall)** | `perf-all` Draw: 7.6–9.0 ms | *pending* (`occ_buf2`, `cut_occ`, `TowerNoCells`) | `r.NumBufferedOcclusionQueries 2` (or GPU-only `InstanceCulling.OcclusionCull 1`) + drop 100 m tower cells + separate static/moving tower pools | *pending* | Zero visual change (1-frame pop-in at worst with buffered queries) | **Only pays FPS once GPU < Draw thread (~7 ms)** — essential to break 144 → 200+ fps. |
| **SingleLayerWater (`M_Sea`) + Water SSR** | Coast / Dam / `merged` | *pending* (`cut_water`) | Opaque painted water material (skips `SingleLayerWaterDepthPrepass`, refraction scene copy, and full-res SSR) | *pending* | Water keeps painted color & foam, loses underwater refraction & sharp reflections | Matters on Coast, Dam, Ship (maps with water); 0 ms on Redwater/Corn/Airport/Ski/Moon. |

### Painted / Quality A/B Tests: `coast1.txt`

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

