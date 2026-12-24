# Speed: the outside view — what 10x weaker hardware simply skips

**We are paying a full realistic-cinema graphics tax every frame for a bright toy game with one fixed sun and zero local lights—switching to Unreal's Mobile Forward renderer nearly doubled our MacBook's frame rate (up to 59.5–59.9 fps in `merged_crowd`) and cut the PC's graphics card time 2.7× to 3.9×, dropping TSR for FXAA saves 14.3 ms (+50% FPS) on this Mac (and 2.8–3.0 ms GPU on the PC), and we have now proved fading works cleanly without TSR: keeping weapons, dust, and dying surfers solid (`ViewSolid + ViewShrinkAway`) is faster than today's dots across every renderer while `RealFade` (`M_Mist` + real alpha) solves the remaining tornado cone, flat ground rings, and camera blockers.**

*Research, suggestions, and Apple M3 measurements, 24 December 2026. Nothing here is decided. Grounded in live Apple M3 offscreen runs (`1920×1080`, `r.ScreenPercentage 100`, same-run ABBA + pixel-checked screenshots) and cross-checked with Windows PC measurements in [speed-numbers.md](speed-numbers.md), [speed-findings.md](speed-findings.md), [speed-map.md](speed-map.md), and [speed-light-and-shadows.md](speed-light-and-shadows.md).*

## Why this view matters

Other teams are tuning our C++ loops, tower meshes, draw calls, and Shipping builds inside Unreal 5.9's default desktop pipeline: **Deferred G-Buffer + Nanite Visibility Buffer + Virtual Shadow Maps (VSM) + Temporal Super Resolution (TSR) + Single Layer Water + Hardware Occlusion Queries**.

That pipeline was built for dark, realistic worlds with dozens of moving lights, dynamic global illumination, and noisy ray-traced reflections. Our game has **one fixed-angle sun, one sky light, no Lumen, no local lights, and a bright painted-toy style**. When teams on a Switch, an iPhone, or a low-spec PC hit 60–120 fps with a similar look—or when engines like id Tech 7 push 300–500 fps—the secret is not micro-tuning those passes. **They simply do not run them.**

---

## Ranking: 10 big cuts (each ≥ 10%)

Ordered by measured and expected impact on Wipeout Buggy at `1920×1080`, `r.ScreenPercentage 100` (goal: ≤ 6.9 ms 1% low for 144 fps, then toward 300–500 fps).

| # | Idea | What we stop doing every frame | What it brings here | Basis | Visual trade-off |
|---:|---|---|---|---|---|
| **1** | **Single-pass Forward / Mobile Renderer** (`-FeatureLevelES31` or Desktop Forward) | Writing & reading a 4-target G-Buffer, separate deferred lighting pass, Nanite VisBuffer, VSM, and TSR | **Mac M3: +81% to +93% FPS (−45% to −49% GPU)**; **PC RTX 4060: GPU 2.7×–3.9× faster vs `next` (4.3–5.5 ms), though Desktop Lean SM6 beats it in real PC FPS (97–109 vs 84–103) because Mobile loses Nanite and doubles RHI** | **Measured (Mac M3 + PC RTX 4060)** | World stays bright and crisp! Main blocker: without TSR, `DitherTemporalAA` turns faded weapon clouds/puffs into grainy gray balloons (needs #8); shorter far-shadow range on wide aerial shots; no water SSR |
| **2** | **Drop TSR & Velocity pass for FXAA / TAA / MSAA** | Running a 13–15 ms TSR pass on M3 (1.5–2.6 ms on RTX 4060) + velocity buffer + previous-pose uploads | **Mac M3 SM6 ABBA: +28.7% to +35.0% frame (+13.0–15.1 ms, +28.8% to +35.5% GPU) with FXAA**; **+24.2% to +29.5% with TAA**; **+25.7% to +32.3% AA Off** | **Measured (Mac M3 ABBA + PC `cut_aa` −2.75 to −3.03 ms)** | Normal world is razor-sharp at 1080p 100%, **but** `DitherTemporalAA` clouds/faded weapons turn into grainy gray balloons under FXAA and salt-and-pepper static under TAA until #8 replaces dithered fading |
| **3** | **Kill hardware occlusion query readbacks** (`r.AllowOcclusionQueries=0` + GPU culling or adaptive `SmartOcc`) | Issuing 453–823 occlusion-box draw calls (`BeginOcclusionTests`) and stalling the Render Thread waiting on GPU answers | **Mac M3 ABBA: Draw −16% to −74% (SM6) & −31% to −69% (ES3.1, +12.8–13.2 ms 1% low)**; **PC RTX 4060: `towers_35` 50→76 fps (−779 DC, −6.4 ms Frame)**, **but GPU-bound `merged_crowd` lost +2.4 to +3.2 ms Frame without `GTSyncType=1` (explained below)** | **Measured (Mac M3 ABBA + PC `O1`)** | **Zero visual change** (verified in shot pair); on GPU-bound maps without GPU culling, disabling queries sends hidden hills into rasterization |
| **4** | **Amortized static-dynamic CSM shadows** (`ShadowTurns`, no VSM) | Redrawing VSM pages every frame for a fixed sun, towers, weapons, map, and surfer gear | **Mac M3 SM6 ABBA (`perf-all`): `ShadowTurns` Every 3rd/4th = +6.0% to +16.5% (+2.5–7.7 ms) on `crowd_700`/`coast_wave`** (+3.5% on `merged_crowd`); **PC baseline: −9.2 ms GPU**; inside ES3.1 shadows are still **28–33% of GPU** | **Measured (Mac M3 ABBA + PC L2)** | Virtually indistinguishable in our M3 shot pair; far shadows (> 40 m) update every 3rd–4th frame while near car/tower shadows stay fresh every frame |
| **5** | **Single-pass stylized water using our existing `FloorMap`** | Running `SingleLayerWater` + `SingleLayerWaterDepthPrepass` + SSR + 11 texture samples/pixel on ocean maps | **Mac M3 SM6 ABBA (`WaterGone` ceiling): +13.7% (+5.87 ms, +30.5 ms 1% low) on `coast_wave` and +8.8% (+3.83 ms) on `merged_crowd`**; PC Insights: **0.53–0.65 ms GPU** | **Measured ceiling** (Mac M3 ABBA + PC Insights); replacement *Estimated* | Stylized bright turquoise depth tint (from `FloorMap`, already computed!) + sky Fresnel + sun sparkle instead of physical screen-space water refraction/SSR |
| **6** | **Drop `DitherTemporalAA`: solid shrinking (`ViewSolid + ViewShrinkAway`) + real-blend only for clouds, flat rings & camera blockers** | Running `BLEND_MASKED` + `DitherTemporalAA` on `M_Puff`, `M_Prop`, `M_Crowd`, `M_Merged`, `M_Plant_Tree`, `M_Leaf`, `M_Thin`, `M_Falls`, `M_Wildlife`, and `M_Finale`—disabling Early-Z/TBDR HSR and creating grainy balloons without TSR | **Measured (`merged_crowd`, Mac M3 ABBA): `ViewSolid + ViewShrinkAway` is +1.0% to +5.8% FASTER than today's dots (+8.7%–12.2% Game, +1.0%–5.9% GPU, −11%–14% RHI) and unlocks FXAA (−14.3 ms / +50% FPS Mac, −2.8–3.0 ms GPU PC) & Mobile ES3.1 (59.5 fps Mac!)**; base-material `BLEND_OPAQUE` Early-Z/HSR gain *Est. −10% to −15% GPU* on top | **Measured** (`ViewSolid + ViewShrinkAway` & `RealFade` across TSR/FXAA/AA Off/ES3.1); base `BLEND_OPAQUE` HSR gain *Estimated* | **Huge win without TSR:** solid weapons & beaten surfers stay crisp and bright with zero haze; swap `AFxField::Twisters` to `M_Mist`/thin jets and give flat ground rings + camera blockers real alpha blending |
| **7** | **Half-res translucency/VFX + drop runtime SSAO & heavy PostProcess** (baked AO instead) | Shading overlapping mist/splashes at full 1080p, running runtime SSAO on bright toys, and full HDR mobile post-process | **Mac M3 ES3.1 ABBA: `PostProcess Off` = +11.9% to +15.0% (+2.1–2.7 ms)**; **Mac M3 SM6 ABBA: `SeeThrough 50%` = +6.0% (+2.67 ms, +16.7 ms 1% low) in `merged_crowd`**; **PC: `SSAO` 0.51 ms + `cut_post` −2.7 to −3.3 ms** | **Measured** (Mac M3 ABBA + PC `cut_post`) | Visually near-identical in our M3 shot pairs; slightly softer fuzzy spray/foam and cleaner bright toy look without muddy SSAO halos |
| **8** | **Textures instead of shapes: 2-tri sprite-card FX + octahedral impostors for far towers & crowds** | Drawing 3D spheres for sparks/splashes and 107k–188k-tri multi-part 3D towers far away | **Est. GPU −12% to −20%**; **RT −15% to −25%** in tower/weapon peaks *(80-tri `LightBall` & 1-piece `LightTwister` already landed on `perf-all`; `TowerSkins` PR 241 already cut tower DCs −52% to −72% and jumped `towers_35` 56.5→80.6 fps on PC!)* | *Estimated* (`TowerSkins` **Measured** on PC) | Analytical normal-shaded splash quads look smoother than faceted balls; far towers (> 65 m) keep full sun-lit silhouette at 2 triangles each |
| **9** | **Update distant visuals less often** (30 Hz sea sim, distance-stepped far animation & amortized cascades) | Stepping sea ripples (`RippleMap` upload), far surfer animations, far tower parts, and far shadows 144–300 times/s | **Est. CPU + RT + GPU −10% to −15%** as FPS climbs toward 144–300+ *(amortized shadows already **Measured** in #4)* | *Estimated* (cascades **Measured** in #4) | Car, weapons, and near action stay native FPS; distant crowds (> 40 m) step at 30/15 Hz like Zelda & Mario Odyssey; sea ripples look identical at 30 Hz |
| **10** | **Dynamic Resolution Scaling (DRS) + keep CAS VRS on** | Holding 100% shading rate during 1-second 6-merged-weapon explosions when 1% lows collapse | **Peak GPU −15% to −30%** (opt-in DRS); keeping Software/CAS VRS on already saves **0.17–1.54 ms** across 4 PC tests (`P1_no_soft_vrs` / `cut_vrs`) | **Measured (CAS VRS & 75% scale on PC)**; DRS *Estimated* | 100% crisp during normal play; brief 10–20% softness only on explosion spike frames to protect 144 fps 1% lows |

---

## Live measurements on this MacBook (Apple M3, 16 GB)

All runs executed offscreen (`-RenderOffscreen -nosound -unattended`), `1920×1080`, `r.ScreenPercentage 100`, `sg.ResolutionQuality 100`, `t.MaxFPS 0`, UE 5.9 `Development`, serialized strictly one heavy job at a time with ≥ 8 GB RAM free.

### Part A — Mobile Renderer (`-FeatureLevelES31` / `METAL_ES3_1`) vs Desktop Deferred (`METAL_SM6`)

**1. Does it start cleanly on this Mac?**
**Yes — zero code changes, zero crashes, zero shader compilation errors.** Passing `-FeatureLevelES31` to `UnrealEditor -game` switches cleanly to `rhifeaturelevel="ES3_1"` / `shaderplatform="METAL_ES3_1"`. First cold launch spent ~7 min compiling global + material `METAL_ES3_1` shaders into Zen DDC; once cached, warm launches start in ~12 s and run smoothly. *(Packaged Mac builds need `+TargetedRHIs=SF_METAL_ES3_1` under `[/Script/MacTargetPlatform.MacTargetSettings]` in `DefaultEngine.ini`.)*

**2. Both threads and the card in the exact same scenes (`1920×1080`, 100% internal scale)**

| Scene | Mac M3 Desktop SM6 (`perf-all`, clean baseline) | Mac M3 Mobile ES3.1 (`2d5c717`, warm) | Mac M3 Speedup | PC RTX 4060 Desktop SM6 Default vs Lean SM6 vs Mobile Forward ([speed-map.md](speed-map.md)) |
|---|---|---|---|---|
| **`coast_wave`** (360 surfers, 12 towers, sea) | **29.2 fps** (1% 13.8) · Frame 34.25 · Game **5.13** · Draw **34.17** · GPU **33.60** · RHI 1.81 ms | **53.4 fps** (1% 21.9) · Frame 18.72 · Game **8.19** · Draw **18.31** · GPU **17.39** ms | **+83% FPS / −48% GPU** (−46% Draw) | — |
| **`towers_35`** (35 towers, 240 surfers) | **27.7 fps** (1% 15.1) · Frame 36.12 · Game **4.03** · Draw **36.10** · GPU **35.54** · RHI 1.99 ms | **53.5 fps** (1% 32.1) · Frame 18.69 · Game **3.57** · Draw **18.47** · GPU **18.24** ms | **+93% FPS / −49% GPU** (+113% 1% low) | — |
| **`merged_crowd`** (6 merged weapons, 450 surfers) | **27.8 fps** (1% 22.9) · Frame 36.01 · Game **4.67** · Draw **35.99** · GPU **35.46** · RHI 1.95 ms | **50.4 fps** (1% **41.1**) · Frame 19.86 · Game **3.60** · Draw **19.67** · GPU **19.49** ms | **+81% FPS / −45% GPU** (+79% 1% low) | SM6 Def: 11.78 GPU (21.4 on `next`) → Lean SM6: **109.0 fps** (6.65 GPU, 8.10 D, 3.17 RHI) → Mobile ES31: **102.8–109.6 fps** (**5.06–5.47 GPU**, 8.11 D, 5.45 RHI, 7.29M tris) |
| **`crowd_700`** (700 surfers, 45 towers) | ~25–29 fps *(~40–43 ms Usual during SM6 shot sweep; Redwater `redwater_wave` clean baseline 31.9 fps / 30.86 GPU)* | **50.8 fps** (1% 16.4) · Frame 19.69 · Game **8.56** · Draw **19.20** · GPU **18.23** ms | **~+80% FPS / −46% GPU** | SM6 Def: 70.0 fps (10.32 GPU, 13.82 D, 3.52 RHI) → Lean SM6: **97.3 fps** (5.22 GPU, 7.30 D, 2.75 RHI) → Mobile ES31: **84.3 fps** (**4.28 GPU**, 9.95 D, 7.70 RHI, 5.84M tris) |

**3. Is it the idea or the card?**
**Both—and the PC vs Mac split tells the whole story:**
- **On the GPU itself, it is the idea, not just Apple's tile chip:** Mobile Forward slashes GPU time by **−45% to −49%** on Apple's M3 TBDR and by **−57% to −61%** vs `perf-all` SM6 (**2.7× to 3.9×** vs `next`) on NVIDIA's immediate-mode RTX 4060 (**4.3–5.5 ms GPU at 100% 1080p!**).
- **On real FPS on the PC, however, Desktop Lean SM6 (`ren-ed-lean`) beats Mobile Forward** (`97.3 vs 84.3 fps` on `crowd_700`, `109.0 vs 102.8 fps` on `merged_crowd`) because Mobile Forward turns off Nanite, raising submitted triangles from **2.4–2.9M → 5.8–7.3M** and inflating the DX12 RHI thread **1.7×–3.8×** (`5.45–12.91 ms` vs `2.75–3.38 ms`)—while Desktop Lean SM6 already lands within 0.7–1.6 ms of Mobile GPU (`4.09–6.65 ms`).
- **On Apple Silicon (M3 TBDR), Mobile Forward is a much bigger win** because skipping the 4-target Deferred G-Buffer + TSR avoids massive unified-memory bandwidth flushes, nearly doubling real FPS (`28 → 53 fps`).

**4. What breaks in Mobile Renderer? (Side-by-side 1080p M3 screenshots)**

![Desktop SM6 vs Mobile ES3.1 on Coast](speed-outside-view/m3-sm6-vs-es31-coast.jpg)

![Desktop SM6 vs Mobile ES3.1 on crowd_700](speed-outside-view/m3-sm6-vs-es31-crowd700.jpg)

![Desktop SM6 TSR vs FXAA grainy gray balloons on merged_crowd](speed-outside-view/m3-tsr-vs-fxaa-balloons.jpg)

- **Zero shader or crash breaks:** All custom shaders (`M_Crowd` EXR bone skinning, `M_Sea` ocean, `desert_ground.hlsl`, `M_Plant` wind, `M_Falls`, `M_Atlas`, `M_AtlasGlass`, `M_Disc`) compiled and rendered without error. Towers, water tank, duck, 700 surfers, waterfalls, flowers, canyons, and close shadows all stay bright and clean.
- **Visual break #1 (THE BLOCKER) — Grainy gray balloons / stippled `DitherTemporalAA`:** Clearly visible in the `crowd_700` Mobile shot (bottom-left and bottom-right clouds/twisters) and the `merged_crowd` FXAA shot (giant stippled balloons filling the top of the frame). We traced this in source code to **two exact places**, both using `BLEND_MASKED` + `DitherTemporalAA` (`near_fade`):
  1. **`M_Puff`** (`build_content.py:359`, used by `UPuffField`, `AFxField::Balls`, `AFxField::Twisters`, `AFxField::Beams`): every translucent cloud, steam puff, smoke sphere, and tornado funnel (`Solid = 0.5–0.9`) uses `DitherTemporalAA`. Without TSR, every sphere turns into a grainy gray balloon!
  2. **`M_Prop` / `M_PropWater`** (`build_weapons.py:41`, used by `FPropArt` for every weapon model like `StormCat`, `Sharknado`, `GrownUp`, `Tsunami`): whenever `FCalmView` fades a weapon blocking the camera/road (`Fade < 1.0`), `DitherTemporalAA` turns it into a polka-dot curtain!
  - **Open question — fading without TSR:** Our project *already has* real hardware alpha-blending equivalents on disk using the exact same bone/custom-data layout: **`M_Mist`** (`BLEND_TRANSLUCENT`, `mist.hlsl` soft rim + depth fade + near-camera fade, same 5 `PerInstanceCustomData` floats as `M_Puff`) and **`M_PropGlass`** (`BLEND_TRANSLUCENT`, `TLM_SURFACE`, same `props.exr` bones & 4 floats as `M_Prop`, `OPACITY = Fade` when `Alpha=1, AlphaPainted=0`). Until this real-blend fading path is proven cleanly in motion without TSR (routing only translucent puffs/twisters to `M_Mist` and only the 1–3 actively fading weapon props to `M_PropGlass`), both Mobile Forward and FXAA stay visually blocked by grainy gray balloons.
- **Visual break #2 — Shorter shadow distance on wide aerial views:** In `towers_35` (high camera), distant towers and beach huts lose dynamic shadows beyond Mobile CSM's shorter cascade range, while combat views (`coast_wave`, `crowd_700`) keep crisp CSM shadows.
- **Visual trade-off #3 — Flatter ocean without SSR:** Waves, turquoise shore depth gradient, and rock shoreline foam render cleanly, just without SSR tower reflections.
- **Visual trade-off #4 — Thinner edges slightly jaggy without MSAA:** Default `r.MobileMSAA` is off; `r.MobileMSAA=4` is nearly free on Apple TBDR tile memory and worth testing.

---

### Part B — Occlusion queries in `merged_crowd`: Mac vs PC, and why

The PC saw `O1_never_ask` (`r.AllowOcclusionQueries=0 + r.InstanceCulling.OcclusionCull=1`) win big on tower-heavy scenes (`towers_35` **50 → 76 fps, −779 DC, −6.40 ms Frame**), **yet lose +2.39 to +3.2 ms in Frame time on `merged_crowd`** even while Draw dropped **−11.72 ms** and GPU dropped **−0.67 ms** ([speed-map.md](speed-map.md)).

**What our Mac M3 measured across all 4 scenes (ABBA ON vs OFF):**

| Scene & Renderer | Switch | Draw Thread Δ | GPU Δ | Frame Δ | 1% Low Δ |
|---|---|---:|---:|---:|---:|
| **`merged_crowd` (Mac SM6)** | `OccQueries=Off` | **−18.0% (−8.13 ms)** | **−1.3% (−0.59 ms)** | **−0.9% (−0.42 ms faster)** | **+11.50 ms better** |
| **`merged_crowd` (Mac SM6)** | `OccNone` (`+InstanceCulling.OcclusionCull=1`) | **−16.2% (−7.16 ms)** | **−1.3% (−0.59 ms)** | **−1.2% (−0.54 ms faster)** | +0.12 ms |
| **`merged_crowd` (Mac Mobile ES3.1)** | `OccQueries=Off` | **−68.9% (−12.67 ms)** | **−5.2% (−0.92 ms)** | **−8.6% (−1.59 ms faster!)** | **+13.18 ms better** |
| **`towers_35` (Mac Mobile ES3.1)** | `OccQueries=Off` | **−61.7% (−11.18 ms)** | −0.8% (−0.14 ms) | **−4.5% (−0.83 ms faster)** | **+12.83 ms better** |
| **`coast_wave` (Mac SM6)** | `OccQueries=Off` *(NO GPU cull!)* | −7.7% (−3.10 ms) | **+4.7% (+1.87 ms SLOWER!)** | **+4.8% (+1.93 ms SLOWER!)** | −0.99 ms |
| **`coast_wave` (Mac SM6)** | `OccNone` *(WITH GPU cull!)* | **−19.4% (−8.09 ms)** | **−4.0% (−1.65 ms faster)** | **−3.8% (−1.58 ms faster)** | **+29.93 ms better** |
| **`crowd_700` (Mac SM6)** | `OccNone` / `OccQueries=Off` | **−74.2% (−29.79 ms) / −69.6% (−27.82 ms)** | **+1.8% (+0.70 ms SLOWER) / −0.2%** | **+1.8% (+0.73 ms SLOWER) / +1.7% (+0.69 ms)** | −0.38 / +1.22 ms |

**Why PC `merged_crowd` lost +2.4–3.2 ms Frame while Mac `merged_crowd` gained (and why Mac `coast_wave`/`crowd_700` show the exact flip side):**
1. **Loss of the implicit GPU pacing fence (`r.GTSyncType=0`):** When GPU is heavily overloaded (PC `merged_crowd` at 20.5 ms GPU vs ~8 ms CPU), hardware occlusion query readbacks act as an implicit 1-frame GPU fence on the Render Thread. Turning `r.AllowOcclusionQueries=0` without `r.GTSyncType=1` drops Draw by −11.7 ms on PC (and −29.8 ms on Mac `crowd_700`), letting GameThread/RenderThread race ahead of the GPU until the DX12 command queue / swapchain stalls in bursts (+2.4–3.2 ms Frame latency!). That is why `SmartOcc` (`496d8b5e`) pairs `AllowOcclusionQueries=0` with `r.GTSyncType=1` and keeps near-skip queries when GPU-backlogged.
2. **Extra un-culled world geometry when GPU-bound:** Look directly at our Mac SM6 `coast_wave` pair: `OccQueries=Off` *alone* made `coast_wave` **+1.93 ms (+4.8%) slower** (+1.87 ms GPU!) because Coast's coastal hills stopped occluding buildings/props behind them, whereas turning `OccNone` (`+ r.InstanceCulling.OcclusionCull=1`) **reversed it to −1.58 ms (−3.8%) faster**! Similarly on Redwater `crowd_700`, even with Draw slashed **−74.2% (−29.8 ms!)**, un-occluded canyon mesas added **+0.70 ms GPU** and made Frame time **+0.73 ms slower** while M3 remained GPU-bound at 40 ms.
3. **Why Mac Mobile ES3.1 won cleanly in `merged_crowd` (−8.6% Frame, −5.2% GPU, −68.9% Draw):** On Apple's tile GPU (TBDR), opaque triangles submitted without CPU occlusion queries are rejected on-chip by hardware Hidden Surface Removal (HSR) *before* fragment shading—and without DX12's heavy GPU-backlog stall, eliminating occlusion-box draws saves both Draw (−12.7 ms) and GPU (−0.92 ms) cleanly.

---

### Part C — Same-Run ABBA Results (ON vs OFF in the exact same run, Apple M3, 1920×1080 100%)

#### Desktop `METAL_SM6` (`outside_abba_sm6`, `2d5c717`, 20 switches × 3 scenes, 1.8 s/block + `-SpeedShots`)

*Note: Capturing 114 full-res PNGs across 20 switches in one session raised the within-run `Usual` baseline to ~40–47 ms (vs 34–36 ms clean in Part A). Within-run ABBA `%` deltas compare ON vs immediately adjacent OFF blocks in the exact same scene.*

| Switch (Outside-View Find) | `coast_wave` (Frame Δ / GPU Δ / Draw Δ) | `merged_crowd` (Frame Δ / GPU Δ / Draw Δ) | `crowd_700` (Frame Δ / GPU Δ / Draw Δ) | Visual check (1080p shot pairs) |
|---|---|---|---|---|
| **`Smoother = FXAA (1)`** *(Drop TSR)* | **+13.10 ms (+31.2%)** / +30.9% GPU / +31.0% Draw | **+13.02 ms (+28.7%)** / +28.8% GPU / +28.7% Draw | **+15.09 ms (+35.0%)** / +35.5% GPU / +35.0% Draw | World razor-sharp; `M_Puff`/`M_Prop` dithered clouds turn into grainy balloons! |
| **`Smoother = Off (0)`** *(No AA ceiling)* | **+10.32 ms (+25.7%)** / +29.3% GPU | **+13.17 ms (+27.9%)** / +28.2% GPU | **+13.60 ms (+32.3%)** / +32.1% GPU | Raw jagged edges; confirms FXAA costs almost nothing vs TSR |
| **`Smoother = TAA (2)`** *(Drop TSR → TAA)* | **+11.53 ms (+25.8%)** / +21.8% GPU | **+11.12 ms (+24.2%)** / +24.5% GPU | **+12.82 ms (+29.5%)** / +28.8% GPU | Still shows dither static in motion; 5–7% behind FXAA |
| **`WaterGone = Off`** *(SingleLayerWater ceiling)* | **+5.87 ms (+13.7%)** / +13.3% GPU / +30.5 ms 1% low | **+3.83 ms (+8.8%)** / +8.4% GPU / +7.8 ms 1% low | −1.08 ms (−2.6%) *(Redwater has little ocean)* | Diagnostic ceiling; proves `M_Sea` costs ~9–14% on Coast |
| **`ShadowTurns` (Every 4th / Every 3rd)** *(Amortized CSM vs VSM)* | **4th: +3.95 ms (+9.5%, +9.7% GPU)** · 3rd: +2.45 ms (+6.0%) · 2nd: +2.90 ms (+7.0%) | **4th: +1.61 ms (+3.5%, +4.2% GPU)** · On: +1.29 ms (+2.7%) *(2nd/3rd noisy CPU spikes)* | **3rd: +7.65 ms (+16.5%, +11.0% GPU, +48.6 ms 1%!)** · **4th: +4.39 ms (+10.5%, +9.3% GPU, +57.4 ms 1%!)** · 2nd: +3.21 ms (+7.8%) | Virtually indistinguishable vs VSM in shot pair! *(Note: plain `Csm3` & `ShadowKeep` were −2% to −13% slower on M3 SM6)* |
| **`SeeThrough = 50%`** *(Half-res translucency)* | −0.44 ms (−1.1%) | **+2.67 ms (+6.0%)** / +6.1% GPU / **+16.69 ms 1% low** | −0.57 ms (−1.4%) | Indistinguishable on mist/foam/splashes; shines when 6 weapons fill the screen |
| **`OccNone`** *(`AllowOcclusionQueries=0` + GPU cull)* | **+1.58 ms (+3.8%)** / +4.0% GPU / **−19.4% Draw** (+29.9 ms 1%) | +0.54 ms (+1.2%) / +1.3% GPU / **−16.2% Draw** | −0.73 ms (−1.8% GPU-bound) / **−74.2% Draw (−29.8 ms!)** | **100% identical**; cuts Draw up to 74% (see Part B for GPU-bound caveat) |
| **`OccQueries = Off`** *(`AllowOcclusionQueries=0` alone)* | −1.93 ms (−4.8% GPU) / −7.7% Draw | +0.42 ms (+0.9%) / +1.3% GPU / **−18.0% Draw** (+11.5 ms 1%) | −0.69 ms (−1.7%) / **−69.6% Draw (−27.8 ms!)** | Confirms GPU instance culling is required on hilly Coast |
| **`SurferAnim = Off`** *(Crowd CPU+WPO off — diagnostic)* | −0.62 ms (−1.4%) | −0.43 ms (−1.0%) | **+2.76 ms (+6.4%)** / +5.3% GPU / **+41.4% Game!** | Meaningful at 700 surfers (+5.3% GPU, +41% Game); tiny below 450 |
| **`Mirrors = Off`** *(SSR + water refl off)* | −1.10 ms (−2.8%) | +2.63 ms (+5.4%, +2.6% GPU) | +1.65 ms (+3.8%) | Modest share of total `SingleLayerWater` cost |
| **`CrowdShadows = Never`** | −0.79 ms (−1.8%) | +0.35 ms (+0.8%) | +0.37 ms (+0.9%) | Confirms cloud audit (only 9–38 surfers cast shadows in `crowd_700`) |

#### Mobile `METAL_ES3_1` (`outside_es31_abba`, `07bf2ef`, internal ABBA inside Mobile Renderer)

| Switch inside Mobile Renderer | `towers_35` | `merged_crowd` | `crowd_700` | `coast_wave`* |
|---|---|---|---|---|
| **`OccQueries = Off`** (`r.AllowOcclusionQueries=0`) | **−61.7% Draw (−11.2 ms)**, +4.5% Frame (+0.83 ms), **+12.8 ms 1% low** | **−68.9% Draw (−12.7 ms)**, **+8.6% Frame (+1.59 ms)**, +5.2% GPU, **+13.2 ms 1% low** | **−30.8% Draw (−5.4 ms)**, +4.0 ms 1% low | **−47.1% Draw (−8.0 ms)** |
| **`Shadows = Left out`** (`r.ShadowQuality=0`, ceiling) | **+13.5% Frame** (+2.39 ms, +16.0% GPU) | **+28.9% Frame** (+4.72 ms, **+32.9% GPU**) | **+23.0% Frame** (+4.06 ms, **+31.2% GPU**) | **+27.2% Frame** (+4.55 ms, **+28.0% GPU**) |
| **`PostProcess = Off`** (Bloom/AO/etc. off) | **+11.9% Frame** (+2.12 ms, +11.8% GPU) | +4.8% Frame (+0.85 ms, +5.4% GPU) | **+15.0% Frame** (+2.74 ms, +15.6% GPU) | **+13.9% Frame** (+2.43 ms, +14.8% GPU) |
| **`WaterGone = Off`** (sea ceiling) | +4.9% Frame (+0.89 ms, +5.0% GPU) | +2.3% Frame (+0.38 ms) | +3.9% Frame (+0.71 ms) | *(opening-block startup anomaly; excluded)* |
| **`CrowdShadows = Never`** | +0.4% Frame | +7.6% Frame (+1.33 ms, +7.7% GPU) | −0.7% GPU (noise) | *(opening-block startup anomaly; excluded)* |

*\*In `outside_es31_abba`, `coast_wave`'s opening two blocks (`WaterGone`, `CrowdShadows`) hit a startup transition; `OccQueries`, `Shadows`, and `PostProcess` on `coast_wave`, plus all rows on `towers_35`, `merged_crowd`, and `crowd_700`, had clean steady 16.3–18.7 ms baselines.*

### Part D — Can fading work without TSR? `ViewSolid` vs `RealFade` (`merged_crowd`, 1920×1080 lossless proof)

**Verdict: YES.** Both approaches eliminate the grainy weapon/cloud stippling without TSR, and testing them head-to-head on `perf-all` + `c758acca` (`ViewSolid` + `ViewShrinkAway`) across **TSR**, **FXAA**, **Nothing (AA Off)**, and **Mobile Forward (`-FeatureLevelES31`)** answers both decision questions clearly:

1. **Solid (`ViewSolid + ViewShrinkAway`) wins over full-weapon translucency (`RealFade`) for weapons, dust, beaten surfers, animals, and finale:**
   - **Faster on every renderer, zero extra draw calls, zero 1%-low spikes:** `ViewSolid + ViewShrinkAway` beats today's dots by **+0.4 to +1.8 ms** (+1.0% to +5.8% Frame/GPU, **+8.7% to +12.2% Game**, **−11% to −14% RHI**), whereas routing all ~25 fading weapon pools to translucent `M_PropGlass` (`RealFade`) added **+2.9 to +3.5 ms Draw** and **+0.5 to +1.5 ms GPU** on Desktop SM6 (plus lazy-pool hitches) and made overlapping weapons look hazy/milky in heavy fights.
   - **Use real blending (`M_Mist` / `M_PropGlass` / `M_MergedGlass` / translucent `M_Thin`) ONLY where shrinking doesn't fit:** the ordinary/tower tornado funnel (`AFxField::Twisters` at `RoundGame.cpp:1124` & `ArsenalWeapons.cpp:1279`), flat ground indicators (`Warning_Ring`, `Shark_Ripple`), and the 1–2 houses/towers/props directly blocking the camera.
2. **Dropping TSR is worth 14.3 ms (+50% FPS) on Mac M3 (and 2.8–3.0 ms GPU on PC RTX 4060) — easily big enough to finish the cloud's full dot-removal list:**
   - With `ViewSolid 1 + ViewShrinkAway 1` in `merged_crowd` (`1920×1080`, `r.ScreenPercentage 100`):
     - **TSR → FXAA:** **`43.08 → 28.75 ms`** (**saves `14.33 ms` Frame / `14.34 ms` GPU / `14.32 ms` Draw / `16.94 ms` 1% low — +50% FPS!**)
     - **TSR → Nothing (AA Off):** **`43.08 → 29.48 ms`** (**saves `13.60 ms` Frame / `13.61 ms` GPU — +46% FPS!** FXAA costs ~0 ms vs AA Off and cleans up thin-edge stair-stepping.)
     - **TSR → Mobile Forward (`-FeatureLevelES31`):** **`43.08 → 16.82 ms`** (**saves `26.26 ms` — 2.56× FPS, 23.2 → 59.5 fps!**)

#### Full 3-case × 4-renderer table (`merged_crowd`, Apple M3, `1920×1080`, `r.ScreenPercentage 100`, 4.0 s ABBA, post-ABBA screenshots)

| Renderer / AA | Case 1: `ViewSolid 0, ViewShrinkAway 0` (Dots — today) | Case 2: `ViewSolid 1, ViewShrinkAway 1` (Solid shrink) | Case 3: `RealFade + ViewShrinkAway 1` (Real alpha blend) |
|---|---|---|---|
| **TSR (`r.AntiAliasingMethod 4`)** | **23.0 fps** · Frame 43.53 (1% 47.47) · Game **4.69** · Draw **43.52** · GPU **43.09** · RHI 1.98 ms | **23.2 fps** · Frame **43.08** (+0.45 ± 0.39 ms, **+1.0%**) · 1% **47.27** · Game **4.81** · Draw **43.07** · GPU **42.66** (+1.0%) · RHI 1.95 ms | **20.9 fps** · Frame 47.82 (−4.64 ± 10.93 ms vs 43.18) · 1% 152.75 · Game 12.61 · Draw 37.94 · GPU 44.49 (−3.5%) · RHI 2.54 ms |
| **FXAA (`r.AntiAliasingMethod 1`)** | **34.4 fps** · Frame 29.11 (1% 31.11) · Game **4.50** · Draw **29.10** · GPU **28.68** · RHI 1.96 ms | **34.8 fps** · Frame **28.75** (+0.36 ± 0.42 ms, **+1.2%**) · 1% **30.33** (+0.78) · Game **4.11** (+8.7%) · Draw **28.75** (+1.2%) · GPU **28.32** (+1.3%) · RHI **1.74** ms | **32.9 fps** · Frame 30.43 (+0.17 ± 5.25 ms vs 30.60) · 1% 79.54 (−5.19) · Game 10.08 · Draw **29.85** (**−2.94 ms / −10.9%**) · GPU 29.27 (−1.9%) · RHI 2.77 ms |
| **Nothing / AA Off (`r.AntiAliasingMethod 0`)** | **31.9 fps** · Frame 31.30 (1% 34.13) · Game **4.43** · Draw **31.30** · GPU **30.86** · RHI 2.07 ms | **33.9 fps** · Frame **29.48** (+1.82 ± 0.70 ms, **+5.8%**) · 1% **31.47** (+2.66) · Game **3.89** (+12.2%) · Draw **29.48** (+5.8%) · GPU **29.05** (+5.9%) · RHI **1.79** ms | **33.0 fps** · Frame 30.30 (+0.17 ± 3.56 ms vs 30.47) · 1% 75.44 (−5.47) · Game 8.45 · Draw **29.98** (**−3.54 ms / −13.4%**) · GPU 29.34 (−2.5%) · RHI 2.61 ms |
| **Mobile Forward (`-FeatureLevelES31`)** | **56.5 fps** · Frame 17.70 (1% 19.63) · Game **2.70** · Draw **17.55** · GPU **17.35** ms | **59.5 fps** · Frame **16.82** (+0.88 ± 0.32 ms, **+5.0%**) · 1% **18.97** (+0.66) · Game **2.41** (+10.7%) · Draw **16.72** (+4.7%) · GPU **16.47** (+5.1%) ms | **59.9 fps** · Frame **16.70** (+1.06 ± 1.29 ms, **+6.0%**) · 1% **19.07** (+33.48) · Game 3.17 · Draw **16.56** (+6.0%) · GPU **16.34** (+6.0%) ms |

#### What still looks wrong without TSR in each case (pixel-checked at full 1920×1080 lossless)

- **Case 1 (`ViewSolid 0, ViewShrinkAway 0`, FXAA/AA Off):** Giant coarse-dotted white tornado cone (`AFxField::Twisters`), ghostly dotted beaten surfers & surfboards on the grass (`M_Crowd`), polka-dot faded weapons (`M_Prop`), and dotted dust puffs (`M_Puff`).
- **Case 2 (`ViewSolid 1, ViewShrinkAway 1`, FXAA/AA Off/ES3.1):** Weapons, dust, and beaten surfers are **100% solid, crisp, and dot-free**, leaving four concrete items for the cloud to finish:
  1. **Ordinary/tower tornado funnel (`AFxField::Twisters` at `RoundGame.cpp:1124` & `ArsenalWeapons.cpp:1279`):** still a huge coarse-dotted white cone in the upper-left of `merged_crowd` (even visible under TSR!). Swapping `Twisters` to `M_Mist` or `FWeaponStage::Twister` thin jets removes it completely.
  2. **Flat ground rings (`Warning_Ring`, `Shark_Ripple`):** skipped by `CanShrink` (`Half.Z < 0.12 * min(X, Y)`), so they still dither on `M_Prop` whenever `Fade < 1`. Route them to existing `M_PropGlass` real alpha.
  3. **Driving-camera proximity & map materials (`near_fade` + `DitherTemporalAA` still in `.uasset`):** `M_Thin` (houses between camera & car, already isolated by `ABuggyPawn::FadeWalls` → flip `M_Thin` to `BLEND_TRANSLUCENT`, 3 lines in `build_content.py`), `M_Merged` (towers near camera → `M_MergedGlass` already exists on disk!), `M_Plant_Tree`/`M_Leaf` (trees/canopies 2.2–5.5 m from camera), `M_Falls` (waterfalls, hard edge or translucent `Mask`), and `< 4 m` `M_Prop` / `< 2.5 m` `M_Crowd` near-lens cuts. Once those are off `DitherTemporalAA`, flip all base materials (`M_Prop`, `M_Puff`, `M_Crowd`, `M_Merged`, `M_Plant_Tree`, `M_Leaf`, `M_Wildlife`, `M_Finale`) from `BLEND_MASKED` to `BLEND_OPAQUE` to restore full Early-Z & TBDR HSR!
  4. **Thin-edge aliasing in AA Off:** raw stair-stepping on electric arcs, flagpoles, and sea-foam edges; **FXAA removes almost all of it at ~0 ms cost** (and `r.MobileMSAA=4` handles it in Mobile Forward).
- **Case 3 (`RealFade + ViewShrinkAway 1`, FXAA/AA Off/ES3.1):** **Zero dots anywhere in `merged_crowd`** (covers tornado cone via `M_Mist`, flat ground rings via `M_PropGlass`, and `< 4.2 m` near-camera weapons), **but** overlapping translucent weapons wash out contrast in dense fights and cost +2.9–3.5 ms Draw / +0.5–1.5 ms GPU on Desktop SM6. Still needs the map materials (`M_Thin`, `M_Merged`, `M_Plant_Tree`, `M_Leaf`, `M_Falls`) for driving views.

**Full-size `1920×1080` lossless motion captures (unresized PNGs — open full screen to judge):**

- **FXAA — Case 1 (`Dots 0/0`, 34.4 fps):** [m3-dots-fxaa-1080p.png](speed-outside-view/m3-dots-fxaa-1080p.png)
- **FXAA — Case 2 (`ViewSolid + ViewShrinkAway`, 34.8 fps, +50% vs TSR):** [m3-viewsolid-fxaa-1080p.png](speed-outside-view/m3-viewsolid-fxaa-1080p.png)
- **FXAA — Case 3 (`RealFade + ViewShrinkAway`, 32.9 fps, zero dots):** [m3-realfade-fxaa-1080p.png](speed-outside-view/m3-realfade-fxaa-1080p.png)
- **AA Off — Case 2 (`ViewSolid + ViewShrinkAway`, 33.9 fps):** [m3-viewsolid-noaa-1080p.png](speed-outside-view/m3-viewsolid-noaa-1080p.png)
- **TSR — Case 2 (`ViewSolid + ViewShrinkAway`, 23.2 fps):** [m3-viewsolid-tsr-1080p.png](speed-outside-view/m3-viewsolid-tsr-1080p.png)
- **TSR — Case 3 (`RealFade + ViewShrinkAway`, 20.9 fps):** [m3-realfade-tsr-1080p.png](speed-outside-view/m3-realfade-tsr-1080p.png)
- **Mobile Forward ES3.1 — Case 2 (`ViewSolid + ViewShrinkAway`, 59.5 fps):** [m3-viewsolid-es31-1080p.png](speed-outside-view/m3-viewsolid-es31-1080p.png)
- **Mobile Forward ES3.1 — Case 3 (`RealFade + ViewShrinkAway`, 59.9 fps):** [m3-realfade-es31-1080p.png](speed-outside-view/m3-realfade-es31-1080p.png)

- **Note on Mobile Forward on PC:** Even with dots solved, the PC's Desktop Lean SM6 (`ren-ed-lean`) currently beats Mobile Forward in real FPS (`97.3 / 109.0` vs `84.3 / 102.8`) because Mobile disables Nanite (raising submitted triangles 2.4–2.9M → 5.8–7.3M and doubling DX12 RHI time). Mobile Forward only becomes competitive on PC *after* `TowerSkins` + weapon/prop LODs bring non-Nanite triangles down—whereas **FXAA on Desktop SM6** harvests the TSR win immediately on both Mac (+14.3 ms) and PC (−2.8–3.0 ms GPU).

---

## Detailed breakdown of the 10 ideas

### 1. Switch the whole renderer: Single-Pass Forward (Mobile Renderer or Desktop Forward)

- **Who does it:**
  - **Fortnite** on Mobile, Nintendo Switch, and PC Performance Mode uses Unreal's Mobile Forward path (`-FeatureLevelES31`) to strip the deferred pipeline ([Fortnite Performance Mode](https://www.fortnite.com/news/fortnite-performance-mode-boosts-pc-fps), [Unreal Mobile Rendering & Shading Modes](https://dev.epicgames.com/documentation/en-us/unreal-engine/mobile-rendering-and-shading-modes-for-unreal-engine)).
  - **Doom Eternal (id Tech 7)** dropped the G-Buffer completely and went pure Forward+ to hit 200–500+ fps ([Doom Eternal Graphics Study](https://simoncoenen.com/blog/programming/graphics/DoomEternalStudy)).
  - **Mario Kart 8**, **Rocket League Sideswipe** (UE Mobile), **Sky: Children of the Light** ([Behind the Design: Sky](https://developer.apple.com/news/?id=sky-children-of-the-light)), and **Genshin Impact** (Forward path for characters) avoid writing heavy multi-target G-Buffers for stylized worlds.
  - **Apple Silicon (Metal TBDR):** Single-pass forward / memoryless tile passes keep pixel data inside on-chip tile memory instead of flushing G-Buffers to unified RAM ([Tailor Your Apps for Apple GPUs and TBDR](https://developer.apple.com/documentation/metal/tailor_your_apps_for_apple_gpus_and_tile_based_deferred_rendering), [Tailor Your Metal Apps for Apple M1](https://developer.apple.com/videos/play/tech-talks/10859/)).
  - **Unreal Desktop Forward** (`r.ForwardShading=1`) is the SM5/SM6 middle ground on PC/Mac ([Forward Shading Renderer in Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/forward-shading-renderer-in-unreal-engine)).
- **What they simply do NOT do (and what they do instead):** They do not write 4–5 full-screen G-Buffer render targets (`BaseColor`, `WorldNormal`, `ORM`, `Velocity`, `Depth`), then run `RenderDeferredLighting`, `LightCompositionTasks_PreLighting`, `DiffuseIndirectAndAO`, and `Nanite::VisBuffer` just to light **one sun and one sky light**. Instead, they shade the single sun + sky hemisphere directly in one forward pass and write the final pixel once.
- **What they gave up for it:**
  - No Nanite (needs classic mesh LODs—on PC, losing Nanite increased triangles from 2.4–2.9M to 5.8–7.3M and doubled DX12 RHI time until tower/prop LODs land).
  - No Virtual Shadow Maps (uses Mobile/Desktop CSM or baked shadows).
  - No TSR (uses MSAA/FXAA; requires replacing `DitherTemporalAA` stippling—Idea #6—otherwise weapon clouds turn into grainy gray balloons).
  - No screen-space G-Buffer effects (SSR, SSAO, deferred decals).
- **What it would bring here & why (*Measured on Mac M3 + PC RTX 4060*):**
  - **Mac M3 (`METAL_ES3_1` vs `METAL_SM6`):** `coast_wave` **29.2 → 53.4 fps (−48% GPU)**, `towers_35` **27.7 → 53.5 fps (−49% GPU)**, `merged_crowd` **27.8 → 50.4 fps (−45% GPU, 1% low 22.9 → 41.1 fps)**, `crowd_700` **~28 → 50.8 fps (−46% GPU)**.
  - **PC RTX 4060 (`-es31 -d3d12`, [speed-map.md](speed-map.md)):** GPU drops to **3.42–5.47 ms** (2.7×–3.9× faster GPU than `next`, −44% to −61% vs `perf-all` SM6), **but** Desktop Lean SM6 currently wins real PC FPS (**97.3 / 109.0 fps** vs Mobile's **84.3 / 102.8 fps**) because Desktop Lean keeps Nanite and cuts RHI 2×–3× (`2.75–3.38 ms` vs `5.45–12.91 ms`).
- **How it would look:** Bright, crisp, vibrant toy look (see comparison pictures above) once `DitherTemporalAA` stippling is replaced by real alpha blending (#6), Mobile CSM range is tuned, and `r.MobileMSAA=4` is enabled.
- **First step:** Prove `RealFade` (#6) eliminates the grainy gray balloons inside Mobile Forward, pair it with `TowerSkins` / prop LODs (to fix Mobile's RHI triangle spike on PC), and test `r.MobileMSAA=4` on Apple M3.

---

### 2. Drop Temporal Super Resolution (TSR) & the Velocity Pass for FXAA / TAA / MSAA

- **Who does it:**
  - **Mario Kart 8 / Deluxe** ships with **no temporal AA at all**—just crisp 1080p pixels at a locked 60 fps ([Digital Foundry: Mario Kart 8 Deluxe](https://www.eurogamer.net/articles/digitalfoundry-2017-mario-kart-8-deluxe-switch-analysis)).
  - **Rocket League Sideswipe**, **Sky**, and **Fortnite Mobile** use hardware **2×/4× MSAA** (virtually free on Apple TBDR inside on-chip tile memory, [Optimize High-End Games for Apple GPUs](https://developer.apple.com/videos/play/wwdc2021/10148/)).
  - **Zelda: Tears of the Kingdom** uses cheap spatial scaling rather than a heavy temporal history buffer ([Digital Foundry: Tears of the Kingdom](https://www.eurogamer.net/the-legend-of-zelda-tears-of-the-kingdom-the-digital-foundry-verdict)).
- **What they simply do NOT do (and what they do instead):** They do not run a heavy multi-pass `TemporalSuperResolution` upscaler + `RenderVelocities` pass + per-frame previous-pose uploads for 700 surfers and 45 towers on a clean stylized game rendered at 100% native resolution. Instead, they use **FXAA** (`r.AntiAliasingMethod=1`), lightweight **TAA** (`=2`), or **4× hardware MSAA** in Forward/Mobile.
- **What they gave up for it:**
  - Slightly more shimmer on thin distant edges and grass blades with FXAA (clean with 4× MSAA in Forward).
  - **`DitherTemporalAA` clouds and faded weapons turn into grainy gray balloons under FXAA** (and salt-and-pepper static under TAA)—making Idea #6 (`RealFade`) a hard prerequisite!
- **What it would bring here & why (*Measured on Mac M3 ABBA + PC `cut_aa`*):**
  - **Mac M3 SM6 ABBA (`Smoother`, 1080p 100%, `perf-all`):** Replacing `TSR (100% history)` with **`FXAA (1)` saved `+13.02 to +15.09 ms` (`+28.7% to +35.0%` frame / `+28.8% to +35.5%` GPU / `+10.6 to +21.2 ms` 1% low!)** across all three scenes! Even **`TAA (2)` saved `+11.12 to +12.82 ms` (`+24.2% to +29.5%`)**.
  - **PC RTX 4060 ([speed-map.md](speed-map.md)):** `cut_aa` saves **−2.75 to −3.03 ms GPU**; Low TSR 100% (`fast_tsr0_100`) already trims TSR from 2.4–2.6 ms down to 0.95 ms, and FXAA saves another **−1.01 ms GPU** on top of Fast Mode once `RealFade` fixes the clouds!
- **How it would look:** Checked side-by-side in our 1080p M3 shot pairs: towers, water tank, canyons, and 700 surfers look **sharper** in FXAA with zero temporal ghosting behind flying surfers—only the `DitherTemporalAA` clouds break until #6 replaces them.
- **First step:** Pair `Smoother = FXAA` with `RealFade` (#6), disable `r.BasePassOutputsVelocity` when FXAA/MSAA is selected, and compare 1080p 100% driving shots on both Mac and PC.

---

### 3. Kill Hardware Occlusion Queries (`BeginOcclusionTests`) — Use GPU Instance Culling or Adaptive `SmartOcc`

- **Who does it:**
  - **Frostbite** (*GPU-Driven Rendering Pipelines*, SIGGRAPH 2015) eliminated CPU-driven hardware occlusion query readbacks and moved visibility to GPU culling ([SIGGRAPH 2015 Slides](http://advances.realtimerendering.com/s2015/aaltonenhaar_siggraph2015_combined_final_footer_220dpi.pdf)).
  - **Saber Interactive** (*Space Marine 2* / *World War Z*, REAC 2025) runs GPU visibility culling for 1,000+ swarms in ~0.5 ms with zero CPU query stalls ([REAC 2025 PDF](https://enginearchitecture.org/files/REAC2025_SaberInteractive_SpaceMarine2.pdf)).
  - **Zelda: Breath of the Wild** (CEDEC 2017) uses geometric sightline design and lightweight spatial/distance culling instead of per-object occlusion boxes.
  - **Apple Metal TBDR / Mobile GPUs** specifically avoid hardware occlusion query readbacks because waiting on visibility answers stalls the tile pipeline ([Tailor Your Apps for Apple GPUs](https://developer.apple.com/documentation/metal/tailor_your_apps_for_apple_gpus_and_tile_based_deferred_rendering)).
- **What they simply do NOT do (and what they do instead):** They do not draw **453–823 invisible bounding boxes** every frame (`BeginOcclusionTests` = **38% of all 2,189 draw calls** in `towers_35`!) and stall the Render Thread waiting on GPU answers in an open-sky arena. Instead, either disable hardware queries with GPU instance culling + `r.GTSyncType=1` when CPU/Draw-bound (many towers), or use `r.NeverOcclusionTestDistance` + `r.DownsampledOcclusionQueries=1` (`SmartOcc`, already landed in `496d8b5e`) when GPU-backlogged!
- **What they gave up for it:** Objects completely behind a large hill or house inside the camera frustum still run vertex shaders (then get Early-Z/TBDR-HSR rejected); requires pairing with `r.InstanceCulling.OcclusionCull=1` and `r.GTSyncType=1` so an overloaded GPU does not hitch frame pacing.
- **What it would bring here & why (*Measured on Mac M3 ABBA + PC `O1`*):**
  - **Mac M3 Desktop SM6 (`OccNone`):** Draw thread **−16.2% (`merged_crowd`)**, **−19.4% (`coast_wave`, +3.8% Frame, +29.9 ms 1% low)**, **−74.2% (`crowd_700`, −29.8 ms Draw!)**.
  - **Mac M3 Mobile ES3.1 (`OccQueries=Off`):** Draw thread **−30.8% (`crowd_700`), −47.1% (`coast_wave`), −61.7% (`towers_35`, +12.8 ms 1% low), −68.9% (`merged_crowd`, +8.6% Frame, +13.2 ms 1% low)**.
  - **PC RTX 4060 ([speed-map.md](speed-map.md)):** `O1_never_ask` lifted `towers_35` **50 → 76 fps (−779 DC, −6.40 ms Frame)** and slashed `merged_crowd` Draw **−11.72 ms** (requiring `r.GTSyncType=1` or `SmartOcc` so GPU-bound `merged_crowd` doesn't suffer +2.4–3.2 ms queue latency).
- **How it would look:** **100% visually identical** (verified in M3 shot pairs—zero pixels changed, and eliminates 1-frame occlusion pop-in when whipping the camera!).
- **First step:** Verify `SmartOcc` (`496d8b5e`) + `OccNoneSync` (`r.GTSyncType=1`) across `merged_crowd`, `towers_35`, and `crowd_700` on both Mac and PC.

---

### 4. Amortized Static-Dynamic CSM Shadows (`ShadowTurns`, No VSM)

- **Who does it:**
  - **Mario Kart 8**, **Mario Kart World**, and **Astro Bot** keep static world shadows cached/baked and spend dynamic shadow maps only on nearby moving objects ([Digital Foundry: Mario Kart World](https://www.eurogamer.net/mario-kart-world-nintendo-brilliantly-evolves-a-nigh-on-perfect-racer-digital-foundry), [Digital Foundry: Astro Bot](https://www.eurogamer.net/digitalfoundry-2024-astro-bot-on-ps5-virtually-flawless)).
  - **Pikmin 4** (UE4 Switch) caps shadow distance tightly and disables shadow casting on small clutter ([Digital Foundry: Pikmin 4](https://www.eurogamer.net/digitalfoundry-2023-pikmin-4-delivers-an-unreal-improvement-over-its-predecessors)).
  - **Doom Eternal (id Tech 7)** caches static shadow atlas tiles so untouched geometry never redraws ([Doom Eternal Graphics Study](https://simoncoenen.com/blog/programming/graphics/DoomEternalStudy)).
- **What they simply do NOT do (and what they do instead):** They do not run Virtual Shadow Maps (`r.Shadow.Virtual.Enable=1`) that invalidate and re-rasterize pages every frame for a sun that never moves. Instead, they split static vs dynamic shadows using **amortized CSM depth reuse (`ShadowTurns`: static cascades every 3rd–4th frame, near dynamic cascades every frame)**. *(Important reality check from both the cloud count and our Mac ABBA: only **9–38 drawn surfers** cast shadows in `crowd_700`—our M3 `CrowdShadows=Never` saved only +0.8–0.9% on SM6—so the real remaining shadow cost lives in **VSM/CSM itself, towers, weapons, map, and surfer gear**.)*
- **What they gave up for it:** Far shadows (> 40 m) refresh every 3–4 frames (~21–28 ms at 144 fps) and have traditional CSM texel softness vs VSM's virtualized pixels; dynamic time-of-day sun movement would not fit cached static shadows (we have one fixed sun per map).
- **What it would bring here & why (*Measured on Mac M3 ABBA + PC L2*):**
  - **Mac M3 SM6 (`perf-all`, AFTER `VsmTune` & `WeaponShadows`):** `ShadowTurns` saved **`+7.65 ms` (`+16.5%` Frame, `+11.0%` GPU, +48.6 ms 1% low)** at Every 3rd and **`+4.39 ms` (`+10.5%`, +57.4 ms 1% low)** at Every 4th on `crowd_700`, **`+3.95 ms` (`+9.5%`, `+9.7%` GPU)** on `coast_wave`, and **`+1.61 ms` (`+3.5%`, `+4.2%` GPU)** on `merged_crowd`. *(Plain `Csm3` and `ShadowKeep` were slower than VSM on M3 SM6—amortizing cascades via `ShadowTurns` was the key win!)*
  - **PC RTX 4060 ([speed-map.md](speed-map.md)):** `L2_csm4_reuse` (`ShadowTurns`) won across all three scenes: `merged_crowd` **−9.20 to −9.74 ms GPU**, `crowd_700` **−2.62 ms GPU**, `towers_35` **60 → 82 fps (−1.66 ms GPU, −3.55 ms Draw, −138 DC)**.
  - **Inside Mobile Renderer (`METAL_ES3_1`):** `Shadows = Left out` saved **+23% to +29% frame (+4.1–4.7 ms, +28–33% GPU)** — proving shadows are STILL the single biggest remaining GPU slice even in Mobile Forward!
- **How it would look:** Checked side-by-side in our 1080p M3 `coast_wave` shot pair (`VSM` vs `ShadowTurns`): virtually indistinguishable on the water tank, towers, and ground!
- **First step:** Keep `ShadowTurns` + `TowerStaticShadow` Static-mobility promotion (`9e3b67ea`) and apply static-shadow caching inside Mobile Renderer too to cut that remaining 28–33% ES3.1 shadow slice.

---

### 5. Replace `SingleLayerWater` + Extra Depth Prepass with Single-Pass Stylized Water (Using Our Existing `FloorMap`)

- **Who does it:**
  - **Mario Kart 8**, **Splatoon 3**, **Zelda: BotW / TotK**, **Genshin Impact**, and **Sky** never run a physically-based volumetric water pass with a full-screen depth copy and screen-space reflections. They compute shallow/deep turquoise tint from terrain height/shore distance, add scrolling specular sparkle + a sky Fresnel term, and render water in **one single pass**.
  - **Unreal Engine 5.9 (`MobileShadingRenderer.cpp:3028`)**: `SingleLayerWater` forces `bNeedsDepthCopy` + a full SceneColor copy out of tile memory even on Mobile TBDR ([Single Layer Water in Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/single-layer-water-shading-model-in-unreal-engine)).
- **What they simply do NOT do (and what they do instead):** Inspecting `Game/Tools/shaders/sea_look.hlsl` and `Sea.cpp` shows **two huge wastes**:
  1. `M_Sea` uses `MSM_SINGLE_LAYER_WATER`, which forces `SingleLayerWaterDepthPrepass` + `SingleLayerWater` + SSR—yet the **only** line in `sea_look.hlsl` that needs `SceneDepthWithoutWater` (`SceneZ`) is `Thick` (water depth), when **`ASea::FeelGround()` ALREADY passes exact seabed depth (`F.x`) and shore distance (`F.y`) in `FloorMap`!**
  2. `sea_look.hlsl` executes **11 texture samples per water pixel** (1 `Floor`, 1 `Ripples`, and **9 separate `Waves.Sample` calls** for drift, swell, foam, caustics, and glints!).
  - **Instead:** Build a single-pass `MSM_DefaultLit` (Opaque or simple shore-alpha) `M_SeaSimple` that computes depth directly from `-F.x * 100`, trims `Waves` fetches from 9 → 2–3, and uses our existing analytical `Sky` Fresnel + sun sparkle—zero extra depth prepass, zero scene copy, zero SSR!
- **What they gave up for it:** Underwater objects lose physical screen-space refraction distortion (shallow shoreline transparency still works cleanly via `FloorMap` alpha), and the sea shows a bright stylized sky gradient instead of SSR tower reflections.
- **What it would bring here & why (*Measured ceiling on Mac M3 ABBA + PC Insights*):**
  - **Mac M3 Desktop SM6 (`WaterGone` ABBA ceiling):** **`+5.87 ms` (`+13.7%` Frame / `+13.3%` GPU / `+30.45 ms` 1% low!)** on `coast_wave` and **`+3.83 ms` (`+8.8%` Frame / `+8.4%` GPU)** on `merged_crowd`! (Negligible on Redwater `crowd_700`, which has almost no ocean.)
  - **PC RTX 4060 ([speed-map.md](speed-map.md)):** `SingleLayerWater` + `SingleLayerWaterDepthPrepass` = **0.53–0.65 ms** GPU before SSR (~8–11% of a 6.9 ms GPU budget).
  - **Mac M3 Mobile ES3.1:** `WaterGone` was +0.89 ms (+4.9%) in `towers_35` and +0.71 ms (+3.9%) in `crowd_700`—simpler `M_SeaSimple` removes the tile-memory depth copy completely!
- **How it would look:** Brighter, punchier cartoon tropical sea (like Mario Kart 8's Cheep Cheep Beach & Wind Waker/BotW) with the exact same shoreline waves, foam rings, and sun glints—and zero SSR shimmer at screen edges.
- **First step:** Measure `StandInSimpleWater` (opaque painted sheet) directly against `M_Sea` ON vs OFF on Coast (`coast_wave`, `merged_crowd`), then author `M_SeaSimple` (`MSM_DefaultLit`, 3 texture taps, `Thick = max(-F.x * 100, 0)`) in `build_content.py`.

---

### 6. Drop `DitherTemporalAA`: Solid Shrinking (`ViewSolid + ViewShrinkAway`) + Real-Blend Only for Clouds, Flat Rings & Camera Blockers

- **Who does it:**
  - **Apple Silicon / Mobile GPUs (WWDC / Metal TBDR):** Apple's Metal guides highlight `discard`/`clip` (`BLEND_MASKED`) as a prime GPU killer because **any masked shader disables hardware Hidden Surface Removal (HSR) and Early-Z**, forcing the GPU to shade occluded geometry behind it ([Tailor Your Apps for Apple GPUs](https://developer.apple.com/documentation/metal/tailor_your_apps_for_apple_gpus_and_tile_based_deferred_rendering), [Optimize High-End Games for Apple GPUs](https://developer.apple.com/videos/play/wwdc2021/10148/)).
  - **Fortnite Chapter 4** found **opaque geometry beat masked materials** in UE5 ([Virtual Shadow Maps in Fortnite](https://www.unrealengine.com/en-US/tech-blog/virtual-shadow-maps-in-fortnite-battle-royale-chapter-4)).
  - **Deep Rock Galactic: Survivor** (Unity Mobile/PC) shares one dead-simple opaque material across its entire 1,000-enemy baked-animation crowd ([Optimizing DRG: Survivor for Mobile](https://unity.com/en/blog/optimizing-deep-rock-galactic-survivor-for-mobile)).
  - **Splatoon 2 & 3** uses tiny palette textures and minimalist opaque fragment shaders to keep memory bandwidth near zero.
- **What they simply do NOT do (and what they do instead):** Across `build_content.py`, `build_weapons.py`, `build_merged.py`, `build_round.py`, `build_wildlife.py`, and `build_finale.py`, **10 materials (`M_Puff`, `M_Prop`/`M_PropWater`, `M_Boss`, `M_Crowd`/`M_CrowdWater`, `M_Merged`, `M_Plant_Tree`, `M_Leaf`, `M_Thin`, `M_Falls`, `M_Wildlife`, `M_Finale`) use `BLEND_MASKED` + `DitherTemporalAA`**, disabling Early-Z/TBDR HSR and creating grainy balloons without TSR.
  - **Instead (proven in Part D):** Shrink fading weapons, dust, beaten surfers, animals, and finale pieces while keeping them 100% solid (`ViewSolid + ViewShrinkAway`, zero extra draw calls, zero translucency overdraw), and use real blending (`M_Mist` / `M_PropGlass` / `M_MergedGlass` / translucent `M_Thin`) **only** for the ordinary tornado funnel, flat ground rings (`Warning_Ring`, `Shark_Ripple`), and the 1–2 walls/towers/props blocking the camera. Then flip all solid base materials from `BLEND_MASKED` to `BLEND_OPAQUE`.
- **What they gave up for it:** Fading weapons shrink out of the way rather than ghosting transparently (which actually reads cleaner and brighter in dense fights); objects within 2.5–6 m of the lens use a clean cut or real-blend swap instead of stippled dots.
- **What it would bring here & why (*Measured in Part D; base `BLEND_OPAQUE` HSR gain Estimated*):** Even before re-importing base materials as `BLEND_OPAQUE`, **`ViewSolid + ViewShrinkAway` is already +1.0% to +5.8% faster than today's dots** (`+8.7%–12.2%` Game, `+1.0%–5.9%` GPU, `−11%–14%` RHI across TSR, FXAA, AA Off, and Mobile ES3.1), **and unlocks dropping TSR for FXAA (−14.3 ms / +50% FPS on Mac, −2.8–3.0 ms GPU on PC) and Mobile Forward (59.5 fps on Mac)**! Flipping the 8 solid base materials from `BLEND_MASKED` to `BLEND_OPAQUE` adds an **est. −10% to −15% GPU** on top by restoring Early-Z & TBDR HSR.
- **How it would look:** Checked at full `1920×1080` lossless in Part D: crisp, vibrant, zero temporal blur and zero stipple once the ordinary tornado cone (`AFxField::Twisters`), flat ground rings, and driving-camera `near_fade` shaders are finished.
- **First step:** Ship `ViewSolid + ViewShrinkAway` (`c758acca`), swap `AFxField::Twisters` (`RoundGame.cpp:1124`, `ArsenalWeapons.cpp:1279`) to `M_Mist` or thin jets, give flat ground rings (`Warning_Ring`, `Shark_Ripple`) + `M_Thin` + `M_Merged` real alpha blending, cut `< 4 m` near-camera items cleanly, give `M_Falls` a hard/translucent edge, and flip the solid base materials to `BLEND_OPAQUE`.

---

### 7. Half-Res Translucency/VFX + Drop Runtime SSAO & Heavy PostProcess (Baked AO Instead)

- **Who does it:**
  - **Doom Eternal**, **Frostbite**, **Decima**, **Genshin Impact**, **Astro Bot**, and **Ratchet & Clank** shade soft translucent particles, mist, and explosions at **half or quarter resolution** and composite depth-aware onto the full-res frame.
  - **Mario Kart 8**, **Splatoon 3**, **Pikmin 4**, and **Astro Bot** bake ambient occlusion into vertex colors or texture channels instead of burning a full-screen SSAO pass every frame ([Digital Foundry: Mario Kart 8](https://www.eurogamer.net/articles/digitalfoundry-2014-vs-mario-kart-8), [Digital Foundry: Astro Bot](https://www.eurogamer.net/digitalfoundry-2024-astro-bot-on-ps5-virtually-flawless)).
- **What they simply do NOT do (and what they do instead):** They do not shade stacked layers of fuzzy mist/splashes at full 1080p, nor spend 0.5–2.7 ms on runtime `SSAO` and multi-pass bloom on bright sunny toys. Instead:
  - Set `r.AmbientOcclusionLevels=0` (bake soft crease darkening into model vertex colors/ORM red channel in Blender — **0.00 ms runtime!**).
  - Set `r.SeparateTranslucencyScreenPercentage=50` (**4× fewer pixels** on fuzzy mist, spray, and weapon blasts — even MORE valuable once `RealFade` moves translucent puffs/clouds to real `BLEND_TRANSLUCENT`!).
  - Under Mobile Renderer, strip heavy mobile HDR post-processing (`PostProcess` / `r.BloomQuality=0`).
- **What they gave up for it:** Soft particles become slightly softer (keep crisp translucent glass on standard translucency, fuzzy puffs/mist on half-res separate translucency); dynamic objects lose dark SSAO contact halos where they touch walls (replaced cleanly by baked AO + shadows).
- **What it would bring here & why (*Measured on Mac M3 ABBA + PC `cut_post`*):**
  - **Mac M3 Mobile ES3.1:** `PostProcess = Off` saved **`+2.12 to +2.74 ms` (`+11.9% to +15.0%` Frame/GPU)** on `coast_wave`, `towers_35`, and `crowd_700`!
  - **Mac M3 Desktop SM6:** `SeeThrough = 50%` saved **`+2.67 ms` (`+6.0%` Frame / `+6.1%` GPU / `+16.69 ms` 1% low!)** in `merged_crowd`! *(Runtime SSAO `Corners` was measured on PC at 0.50–0.51 ms.)*
  - **PC RTX 4060 ([speed-map.md](speed-map.md)):** `SSAO` = **0.50–0.51 ms**, `cut_post` = **−2.71 to −3.26 ms GPU** (TSR + Bloom + SSAO + Tonemapper).
- **How it would look:** Checked directly in our 1080p M3 shot pairs (`SeeThrough-50` on SM6 and `PostProcess-Off` on ES3.1): fuzzy splashes and waves are **indistinguishable**, and bright sunny maps look cleaner and punchier with `PostProcess` off!
- **First step:** Pair `r.SeparateTranslucencyScreenPercentage=50` with `RealFade` (#6) so real translucent clouds render at quarter pixel cost, drop `r.AmbientOcclusionLevels=0` (with baked vertex/ORM AO), and trim mobile bloom/post.

---

### 8. Textures Instead of Shapes: 2-Tri Sprite-Card FX + Octahedral Impostors for Far Towers & Crowds

- **Who does it:**
  - **Saber Interactive** (*Space Marine 2* / *World War Z*, REAC 2025): up to 8 mesh LODs plus a **final flat billboard/impostor card** for distant swarm creatures ([REAC 2025 Slides](https://enginearchitecture.org/files/REAC2025_SaberInteractive_SpaceMarine2.pdf)).
  - **Genshin Impact** (HoYoverse): bakes distant trees, rocks, and buildings into **multi-angle impostor cards** with baked normals and depth at 2 triangles each ([GDC Vault: Genshin Impact](https://www.gdcvault.com/search.php?category=15&conference=113&term=%22Genshin+Impact%22)).
  - **Fortnite & Unreal Engine** (Ryan Brucks, Epic Games): **Octahedral Impostors** (`ImpostorBaker`) bake an 8×8 angle atlas (Color + Normal + Depth) onto a single camera-aligned quad so complex 3D assets react smoothly to sunlight from any angle ([Octahedral Impostors — ShaderBits](https://shaderbits.com/blog/octahedral-impostors)).
- **What they simply do NOT do (and what they do instead):**
  - They do **not** render hundreds of 3D spheres for sparks, drops, and splashes. *(Note: `perf-all` already started this by swapping 960-tri `BasicSphere` to 80-tri `LightBall` and 26-ball tornadoes to 1-piece `LightTwister`! Going to a 2-tri camera-facing quad cuts FX triangles another **40×** with a smoother circular outline.)*
  - They do **not** draw 45 distant towers of **107k–188k triangles and 33–129 separate moving parts each** ([speed-map.md](speed-map.md)) when a tower is 65–150 m away and 40 pixels tall. Baking each tower tier into an **Octahedral Impostor** collapses 33–129 components and 150,000 triangles into **2 triangles in 1 shared ISM draw call** beyond 65 m.
  - Same for surfers past 45–60 m: a 2-triangle flipbook/octahedral card (4–8 angles × 4 run frames) replaces 350–1,000 triangles + bone skinning.
- **What they gave up for it:**
  - Extra VRAM (~1.3 MB per 1024×1024 BC7 impostor atlas; ~20 MB total for all 15 tower types).
  - Far towers stop visibly swinging individual barrels beyond the impostor distance (still fire projectiles).
  - Subtle angle transition if the switch distance is set too close (< 45 m).
- **What it would bring here & why (*Estimated; `TowerSkins` already Measured on PC*):** `TowerSkins` (PR 241, 1 joined mesh per tower) ALREADY cut tower draw calls **−52% to −72%** and jumped PC `towers_35` **56.5 → 80.6 fps (+43%, 90.8 w/ `TowerThrottle`)** and `crowd_700` CPU ceiling **97.6 → 121.9 fps (+25%)**! Adding an **Octahedral Impostor LOD** beyond 65 m cuts remaining distant tower triangles by **> 95%** and collapses all 15 tower types into 1 shared atlas draw call → **est. −12% to −20% GPU & −15% to −25% Render Thread** in tower/weapon peaks (especially critical for Mobile Forward where losing Nanite raised triangles to 5.8–7.3M!).
- **How it would look:** Analytical 2-tri splash/spark quads look **rounder** than 80-tri icospheres; far towers past 65 m keep exact lighting, colors, and silhouette from every camera angle, smoothly swapping to full 3D as you drive closer.
- **First step:** Prototype an octahedral impostor LOD for the heaviest tower (`WaterCannon`, 188k tris) beyond 65 m in `towers_35`, and test 2-tri analytical sphere quads against `LightBall` (80 tris) in `PuffField`.

---

### 9. Update Distant Visuals Less Often (30 Hz Sea Sim, Distance-Stepped Far Animation & Amortized Far Shadows)

- **Who does it:**
  - **Zelda: Breath of the Wild & Tears of the Kingdom** drop distant monster/NPC animation frame rates to 30 Hz, 15 Hz, and 10 Hz by distance.
  - **Super Mario Odyssey** throttles pedestrian animation updates in New Donk City by distance from the camera.
  - **Pikmin 4** and **Fall Guys** (Unreal Animation LOD / Update Rate Optimization) tick distant characters every 2nd or 4th frame.
  - **Decima (*Horizon* Nubis)** amortizes expensive volumetric/sky work over 4–16 frames ([SIGGRAPH 2017 Nubis Slides](https://advances.realtimerendering.com/s2017/Nubis_Authoring_Realtime_Volumetric_Cloudscapes_with_the_Decima_Engine-Final.pdf)).
- **What they simply do NOT do (and what they do instead):** They do not step gentle water ripples, distant crowd animations, far tower animations, and distant shadow cascades **144 to 300 times a second**. Right now:
  - `ASea::Tick` runs our CPU fluid ripple solver + uploads a `PF_FloatRGBA` `RippleMap` texture to the GPU **every frame** (0.34 ms CPU + GPU upload bandwidth in [speed-numbers.md](speed-numbers.md)) — running it at **30 Hz** looks identical for water ripples and cuts its cost 5–10× at 144–300 fps!
  - Distant surfers (> 40 m) and distant towers (> 60 m) can step visual frames at **30 Hz / 15 Hz** and skip `BatchUpdate` on unchanged frames (while keeping deterministic fixed-step gameplay simulation untouched!).
  - Far CSM cascades (> 40 m) updating every 3rd–4th frame (`ShadowTurns`) is already proven in #4!
- **What they gave up for it:** Surfers 40–100 m away animate at a 30/15 Hz cadence (classic Nintendo trick—barely noticed while driving fast); far shadows lag by 1–3 frames (~7–21 ms at 144 fps).
- **What it would bring here & why (*Estimated combined; amortized shadows Measured in #4*):** At 144–300 fps, capping `ASea` ripple sim, far crowd/tower visual updates, and far shadow cascades to 15–30 Hz cuts their per-frame cost by **5–10×** → **est. −10% to −15% combined CPU/RT/GPU** as we push from 144 fps toward 300+ fps.
- **How it would look:** Buggy, weapons, and everything within 30–40 m stay native 144–300 fps; sea ripples look identical at 30 Hz; far crowd looks like Zelda / Mario Odyssey.
- **First step:** Gate `ASea::Tick` ripple solver + `RippleMap` GPU upload to 30 Hz (3 lines in `Sea.cpp`) and update far LOD3 (`> 60 m`) surfer pools every 3rd frame in `CrowdFast.cpp` behind an F1 toggle, then measure ON vs OFF on `coast_wave` and `crowd_700`.

---

### 10. Dynamic Resolution Scaling (DRS) + Keep CAS VRS On for 1%-Low Peak Protection

- **Who does it:**
  - **Splatoon 2 & 3** (864p–1080p DRS) and **Pikmin 4** (810p–900p DRS) use smooth per-frame resolution scaling so chaotic weapon bursts never break the frame lock ([Digital Foundry: Pikmin 4](https://www.eurogamer.net/digitalfoundry-2023-pikmin-4-delivers-an-unreal-improvement-over-its-predecessors)).
  - **Astro Bot** and **Ratchet & Clank: Rift Apart** pair DRS with 60/120 Hz targets to hold rock-solid 1% lows during heavy fluid/particle explosions ([Digital Foundry: Ratchet & Clank](https://www.eurogamer.net/articles/digitalfoundry-2021-ratchet-and-clank-rift-apart-on-ps5-this-is-why-we-need-next-gen-exclusives)).
  - **Doom Eternal** combines DRS with Variable Rate Shading (VRS) to shade flat/fast-moving areas at 2×2 while keeping edges at 100% ([Unreal Dynamic Resolution](https://dev.epicgames.com/documentation/en-us/unreal-engine/dynamic-resolution-in-unreal-engine), [Unreal Variable Rate Shading](https://dev.epicgames.com/documentation/en-us/unreal-engine/variable-rate-shading-in-unreal-engine)).
- **What they simply do NOT do (and what they do instead):** They do not let a 1.5-second burst of 6 merged weapons exploding together halve the frame rate just to hold 100% pixel shading inside blurry bright explosions. Instead:
  - Keep **100% internal resolution** during normal play (matching our benchmark rule!), and let **opt-in DRS** (`r.DynamicRes.OperationMode=2`, `MinScreenPercentage=75`, `MaxScreenPercentage=100`, target 6.5 ms) dip internal scale **only** on GPU spike frames.
  - **Keep UE's CAS VRS ON:** Four independent PC ABBA tests (`P1_no_soft_vrs` & `cut_vrs` in [speed-map.md](speed-map.md)) proved turning CAS/software VRS *off* made GPU **+0.17 to +1.54 ms slower** across every scene!
- **What they gave up for it:** Brief 10–20% softness for 1–2 seconds during extreme screen-filling explosions (DRS); requires an active upscaler (TSR/FSR/DLSS or spatial scaler).
- **What it would bring here & why (*CAS VRS & 75% scale Measured on PC; DRS Estimated*):** In [speed-findings.md](speed-findings.md) and [speed-map.md](speed-map.md), 75% internal scale saved **−5.54 ms GPU** (`merged1`) and **−2.13 ms GPU / −10.26 ms Frame** on top of Fast Mode (`fast_res_75`), lifting `merged_crowd` **46 → 80 fps (+74%)**; keeping CAS VRS on saves up to **1.54 ms**. As an opt-in 1%-low safety net, DRS saves **15–30% peak GPU** right on the slowest 1% of frames.
- **How it would look:** 100% native crisp during normal driving and building; during full-screen chaotic explosions where motion and particles fill the view, players feel locked 144+ fps instead of a sudden hitch.
- **First step:** Keep `r.VRS.ContrastAdaptiveShading` on (verified PC win), and wire an opt-in "Keep 144 fps (Dynamic Scale 75–100%)" toggle in Settings > Picture & F1 (off during 100% benchmark runs).
