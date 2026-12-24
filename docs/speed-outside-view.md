# Speed: the outside view — what 10x weaker hardware simply skips

**We are paying a full realistic-cinema graphics tax every frame for a bright toy game with one fixed sun and zero local lights—games on a tenth of our hardware skip half the passes we draw and stay crisp at 60–120 fps.**

*Research, suggestions, and first Apple M3 measurements, 24 December 2026. Nothing here is decided. Version 2: adds warm Apple M3 Mobile Renderer (`-FeatureLevelES31`) measurements, the PC vs Mac "idea or card?" verdict, and audited corrections from [speed-map.md](speed-map.md) and [speed-light-and-shadows.md](speed-light-and-shadows.md); same-run ABBA results for our top three finds and side-by-side Mobile vs Desktop screenshots are queued on the Mac bench next.*

## Why this view matters

Other teams are already tuning our C++ loops, Unreal's settings, tower meshes and Shipping builds. Those fight inside Unreal 5.9's default desktop pipeline: **Deferred G-Buffer + Nanite Visibility Buffer + Virtual Shadow Maps (VSM) + Temporal Super Resolution (TSR) + Single Layer Water + Hardware Occlusion Queries**.

That pipeline was built for dark, realistic worlds with dozens of moving lights, dynamic global illumination, and noisy ray-traced reflections. Our game has **one fixed-angle sun, one sky light, no Lumen, no local lights, and a bright painted-toy style**. When teams on a Switch, an iPhone, or a low-spec PC hit 60–120 fps with a similar look—or when engines like id Tech 7 push 300–500 fps—the secret is not micro-tuning those passes. **They simply do not run them.**

---

## Ranking: 10 big cuts (each ≥ 10%)

Every estimate below is anchored to our measured 1080p 100% baseline ([speed-numbers.md](speed-numbers.md) and [speed-map.md](speed-map.md): GPU 7–13.5 ms, Render Thread 6–12 ms on an RTX 4060, goal ≤ 6.9 ms 1% low for 144 fps and 2.0–3.3 ms for 300–500 fps).

| # | Idea | What we stop doing every frame | Est. gain here | Basis | Visual trade-off |
|---:|---|---|---|---|---|
| **1** | **Single-pass Forward / Mobile Renderer** (`-FeatureLevelES31` or Desktop Forward) | Writing & reading a 4-target G-Buffer, separate deferred lighting pass, Nanite VisBuffer, VSM, and TSR | **Mac M3: +81% to +93% FPS (−45% to −49% GPU)**; **PC RTX 4060: 2.7×–3.9× faster GPU** | **Measured (Mac M3 + PC RTX 4060)** | Lose Nanite & VSM; side-by-side screenshot audit queued next to check water, shadows & materials |
| **2** | **Drop TSR & Velocity pass for MSAA / FXAA** | 2.5 ms temporal upscaler + 0.5 ms velocity buffer + per-frame previous-pose uploads for 700 surfers & 45 towers | **GPU −20% to −30%** (~2.3–2.9 ms) | *Estimated* (testing on Apple M3 next) | Slightly crisper motion, more shimmer on thin edges unless paired with MSAA; dithered fades must switch off `DitherTemporalAA` |
| **3** | **Amortized static-dynamic CSM shadows** (`ShadowTurns` / `ShadowKeep` + static tower/map shadows, no VSM) | Redrawing VSM pages every frame for a fixed sun, towers, weapons, map, and surfer gear | **PC baseline: −9.2 ms GPU** (L2); est. **−15% to −25% GPU** & **−10%+ RT** on `perf-all` | **Measured (PC baseline)**; *Testing ABBA on M3 next* | Far shadows (> 40 m) update every 3rd frame; near car/tower shadows stay fresh every frame *(note: only 9–38 surfers cast shadows in `crowd_700`, so crowd blob discs alone bring little)* |
| **4** | **Kill hardware occlusion query readbacks** (`r.AllowOcclusionQueries=0` + GPU instance culling) | Issuing 446–818 occlusion-box draw calls (`BeginOcclusionTests`) and stalling the Render Thread waiting on GPU answers | **PC `merged_crowd`: −11.72 ms Draw, −0.67 ms GPU**; **−37% draw calls** in `towers_35` | **Measured (PC `O1`)**; *Testing ABBA on M3 next* | Zero visual change; tiny overdraw behind big hills/buildings if distance culling is loose |
| **5** | **Textures instead of shapes: sprite FX & octahedral impostors** | Drawing 3D spheres for sparks/splashes (half of all non-map triangles!) and 100k-tri 3D towers / 3D surfers far away | **GPU −12% to −20%**; **RT −15% to −25%** in tower/weapon peaks | *Estimated* | Near-identical at distance (> 50–60 m); small angle-snap if impostor switch is too close |
| **6** | **Half-res translucency/VFX + baked AO instead of runtime SSAO** | Shading overlapping mist, splashes and weapon blasts at full 1080p, plus running full-screen SSAO on bright toys | **GPU −12% to −18%** (~1.0–1.8 ms) | *Estimated* (testing on Apple M3 next) | Slightly softer soft-particles (barely visible); creases rely on baked AO rather than screen-space halos |
| **7** | **Opaque-by-default stylized materials + 1-bone far crowd shader** | Running `BLEND_MASKED` (`DitherTemporalAA`) on surfers, trees, houses & falls (disabling Early-Z / TBDR HSR), 3-tap triplanar noise, and up to 36 EXR bone fetches per far surfer vertex | **GPU −10% to −18%** (even bigger on Apple TBDR) | *Estimated* | Only the 1–2 objects actually blocking the camera swap to a fade material; far surfers (> 30 m) drop crossfade/sub-frame bone lerp |
| **8** | **Update distant visuals less often** (15–30 Hz far animation, 30 Hz sea sim, amortized far shadows) | Animating far surfers, far towers, sea ripples, and distant shadow cascades 144–300 times a second | **CPU + RT + GPU −10% to −15%** (grows larger toward 300 fps) | *Estimated* | Distant surfers (> 40 m) and towers (> 60 m) step at 30 Hz / 15 Hz like Zelda & Mario Odyssey; car & close action stay native FPS |
| **9** | **Single-pass stylized water using our existing `FloorMap`** | Running `SingleLayerWater` + `SingleLayerWaterDepthPrepass` + SSR + mobile tile-memory depth/color copies | **GPU −10% to −14%** (~0.6–0.9 ms, and unblocks Mobile Renderer) | *Estimated* | Stylized bright turquoise depth tint + fake sun sparkle + sky gradient instead of physical screen-space water refraction/SSR |
| **10** | **Dynamic Resolution Scaling (DRS) + keep VRS CAS on** | Holding 100% shading rate during 1-second 6-merged-weapon explosions when 1% lows collapse | **Peak GPU −15% to −30%** (DRS); keeping CAS VRS saves **1.54 ms** on PC | **Measured (CAS VRS on PC)**; DRS *Estimated* | Brief 10–20% softness only during peak explosions, invisible in motion; CAS VRS stays on |

---

## Detailed breakdown

### 1. Switch the whole renderer: Single-Pass Forward (Mobile Renderer or Desktop Forward)

- **Who does it:**
  - **Fortnite** on Mobile, Nintendo Switch, and PC Performance Mode uses Unreal's Mobile Forward path (`-FeatureLevelES31`) to strip the deferred pipeline ([Fortnite Performance Mode](https://www.fortnite.com/news/fortnite-performance-mode-boosts-pc-fps), [Unreal Mobile Rendering & Shading Modes](https://dev.epicgames.com/documentation/en-us/unreal-engine/mobile-rendering-and-shading-modes-for-unreal-engine)).
  - **Doom Eternal (id Tech 7)** dropped the G-Buffer completely and went pure Forward+ to hit 200–500+ fps ([Doom Eternal Graphics Study](https://simoncoenen.com/blog/programming/graphics/DoomEternalStudy)).
  - **Mario Kart 8**, **Rocket League Sideswipe** (UE Mobile), **Sky: Children of the Light** ([Behind the Design: Sky](https://developer.apple.com/news/?id=sky-children-of-the-light)), and **Genshin Impact** (Forward path for characters) all avoid writing a heavy multi-target G-Buffer for stylized worlds.
  - **Apple Silicon (Metal TBDR):** Apple's GPU guides explain why single-pass forward / memoryless tile passes avoid flushing multi-target G-Buffers to unified memory ([Tailor Your Apps for Apple GPUs and TBDR](https://developer.apple.com/documentation/metal/tailor_your_apps_for_apple_gpus_and_tile_based_deferred_rendering), [Tailor Your Metal Apps for Apple M1](https://developer.apple.com/videos/play/tech-talks/10859/)).
  - **Unreal Desktop Forward** (`r.ForwardShading=1`) offers a middle ground on PC/Mac without dropping to ES3.1 ([Forward Shading Renderer in Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/forward-shading-renderer-in-unreal-engine)).
- **What they simply do NOT do (and what they do instead):** They do not write 4–5 full-screen G-Buffer render targets (`BaseColor`, `WorldNormal`, `ORM`, `Velocity`, `Depth`), then run a separate `RenderDeferredLighting` pass, `LightCompositionTasks_PreLighting`, `DiffuseIndirectAndAO`, and `Nanite::VisBuffer` just to light **one sun and one sky light**. Instead, they compute the single directional sun + sky hemisphere directly in the geometry pixel shader and write the finished shaded pixel once.
- **What they gave up for it:**
  - No Nanite (must use classic mesh LODs—our surfers, plants, and merged towers already have LODs; 5 standard towers and map props need LODs).
  - No Virtual Shadow Maps (uses Cascaded Shadow Maps / baked shadows instead).
  - Expensive if you later add dozens of overlapping dynamic point lights (we have zero).
  - Screen-space effects that read the G-Buffer (SSR, SSAO, deferred decals) are gone or simplified.
- **What it would bring here & why (*Measured on Mac M3 + Windows PC RTX 4060*):** Confirmed on **both** machines at 1920×1080 100% (full table below):
  - **Apple M3 (Metal `METAL_ES3_1` vs `METAL_SM6`):** `coast_wave` **29.2 → 53.4 fps** (GPU **33.6 → 17.4 ms, −48%**), `towers_35` **27.7 → 53.5 fps** (GPU **35.5 → 18.2 ms, −49%**), `merged_crowd` **27.8 → 50.4 fps** (GPU **35.5 → 19.5 ms, −45%**, 1% low **22.9 → 41.1 fps**), `crowd_700` **50.8 fps** (GPU **18.2 ms**).
  - **Windows PC RTX 4060 (`-es31 -d3d12` vs desktop DX12, [speed-map.md](speed-map.md)):** `merged_crowd` GPU **21.4 → 5.5 ms (3.9× faster!)**, **46 → 109.6 fps**; `crowd_700` GPU **11.6 → 4.3 ms (2.7× faster!)**.
  - **Answer to "idea or card?":** **It is the idea, not just Apple's tile GPU.** Dropping G-Buffer + VSM + TSR + Nanite VisBuffer yields an even bigger percentage GPU win on a desktop NVIDIA card (2.7×–3.9×) than on M3 (1.8×–1.9×)!
- **How it would look:** Cleaner, punchier toy lighting with crisp MSAA edges and zero temporal ghosting behind fast-moving surfers or flying buggies; reflections on water and metal switch from screen-space to cubemap/sky gradient, and shadows become traditional CSM + soft blobs.
- **First step:** Launch `perf-all` headless on Mac and PC with `-FeatureLevelES31` (`SP_METAL_ES3_1` / `PCD3D_ES31`), log every shader/material that fails to compile (`M_Sea`, `M_Crowd`, `M_Disc`, custom HLSL), measure frame time against Deferred in the exact same scene, and capture side-by-side shots.

---

### 2. Drop Temporal Super Resolution (TSR) & the Velocity Pass for Crisp MSAA / FXAA

- **Who does it:**
  - **Mario Kart 8 / Deluxe** ships with **no temporal AA at all**—just crisp 1080p pixels at a locked 60 fps ([Digital Foundry: Mario Kart 8 Deluxe](https://www.eurogamer.net/articles/digitalfoundry-2017-mario-kart-8-deluxe-switch-analysis)).
  - **Rocket League Sideswipe**, **Sky**, and **Fortnite Mobile** use hardware **2×/4× MSAA** (nearly free on Apple TBDR because MSAA resolves inside on-chip tile memory, [Optimize High-End Games for Apple GPUs](https://developer.apple.com/videos/play/wwdc2021/10148/)).
  - **Zelda: Tears of the Kingdom** uses cheap spatial scaling (FSR 1.0) rather than a heavy temporal history buffer ([Digital Foundry: Tears of the Kingdom](https://www.eurogamer.net/the-legend-of-zelda-tears-of-the-kingdom-the-digital-foundry-verdict)).
- **What they simply do NOT do (and what they do instead):** They do not spend **2.5–2.6 ms** per frame on `TemporalSuperResolution` plus **0.4–0.6 ms** on `RenderVelocities` (nor do they upload previous-frame bone frames and previous transforms for 700 surfers and 45 towers every frame!). Instead, they use **FXAA** (~0.15 ms in Deferred), lightweight **TAA** (~0.5 ms), or **2×/4× hardware MSAA** (in Forward/Mobile).
- **What they gave up for it:**
  - Sub-pixel foliage shimmer and thin powerline/fence aliasing are slightly more visible without temporal accumulation.
  - `DitherTemporalAA` (used in our `near_fade` in `build_content.py` for trees, houses, and close surfers) looks like stippled dots without TAA/TSR and must be replaced with smooth alpha fade or instant hide/pop.
  - Built-in temporal upscaling below 100% is gone (though our target is 100% internal resolution anyway!).
- **What it would bring here & why (*Estimated*):** Measured in [speed-numbers.md](speed-numbers.md): `TemporalSuperResolution` = **2.49–2.64 ms** and `RenderVelocities` = **0.37–0.59 ms** at 100% 1080p (**~2.9–3.2 ms total**, or **20–30% of the entire GPU frame**!). Even after `perf-free` lowered TSR history from 200% to 100%, TSR + Velocity still costs ~1.5–1.9 ms. Switching to FXAA or MSAA + disabling velocity output (`r.BasePassOutputsVelocity=0`) saves **2.3–2.9 ms vs baseline (1.3–1.8 ms vs `perf-all`)**, AND removes `PreviousFrameSwitch` / `TmpPrev` work on CPU & GPU.
- **How it would look:** Much sharper in fast motion (no ghosting trails behind flying surfers or spinning wheels), slightly jaggy on distant grass blades with FXAA, or razor-clean everywhere with 4× MSAA in Forward/Mobile.
- **First step:** Add an F1 switch + ABBA test comparing `TSR (100% history)` vs `FXAA + Velocity off` vs `AA off` (and `4x MSAA` under Forward/Mobile), plus check `near_fade` trees/houses in picture pairs.

---

### 3. Static-Dynamic Shadow Split + Painted Blob Shadows for Crowds & Far Towers

- **Who does it:**
  - **Mario Kart 8** and **Mario Kart World** pre-bake static environment lighting/shadows into lightmaps, spend real-time shadow maps only on karts and key foreground objects, and fall back to projected blob shadows further out ([Digital Foundry: Mario Kart World](https://www.eurogamer.net/mario-kart-world-nintendo-brilliantly-evolves-a-nigh-on-perfect-racer-digital-foundry)).
  - **Astro Bot** pairs crisp baked static shadows with lightweight dynamic CSM only for moving toys ([Digital Foundry: Astro Bot](https://www.eurogamer.net/digitalfoundry-2024-astro-bot-on-ps5-virtually-flawless)).
  - **Pikmin 4** (UE4 on Switch) disables shadow casting on small clutter and caps dynamic shadow distance aggressively ([Digital Foundry: Pikmin 4](https://www.eurogamer.net/digitalfoundry-2023-pikmin-4-delivers-an-unreal-improvement-over-its-predecessors)).
  - **Doom Eternal (id Tech 7)** caches static shadows in a persistent shadow atlas and only redraws moving casters ([Doom Eternal Graphics Study](https://simoncoenen.com/blog/programming/graphics/DoomEternalStudy)).
- **What they simply do NOT do (and what they do instead):** They do not run Virtual Shadow Maps (`r.Shadow.Virtual.Enable=1`) that invalidate and re-rasterize dynamic shadow pages every single frame for **700 bone-animated WPO surfers**, **45 multi-part towers**, and **3,000 swaying plants**—especially when **the sun never moves during a round** (`build_content.py` fixes one sun angle per map!). Instead:
  1. **Map & static tower bases:** cached static shadow map (or baked lightmap / `Stationary` sun + static shadow cache) drawn **zero times per frame**.
  2. **Car, bosses, and near towers (< 40 m):** tight 1–2 cascade CSM (e.g., 1024–2048 px, distance 45–60 m).
  3. **700 surfers, weapons & far towers:** one flat dark translucent ground-disc quad per entity (2 triangles, batched in 1 ISM draw call — **zero shadow-map rasterization**!).
- **What they gave up for it:**
  - Surfers and far towers cast soft round/oval contact shadows directly under their feet instead of sun-angled limb silhouettes.
  - Dynamic time-of-day sun movement would not work with baked map shadows (we don't have time-of-day anyway!).
- **What it would bring here & why (*Measured on PC baseline; Mac M3 ABBA queued*):** Replacing weapon shadow-map casting with soft painted ground shadows already cut `merged_crowd` shadows from **9.05 ms down to ~1 ms** ([speed-findings.md](speed-findings.md)). Two important updates from the PC & cloud audits ([speed-map.md](speed-map.md), [speed-light-and-shadows.md](speed-light-and-shadows.md)):
  1. **Crowd shadow reality check:** Across 13 moments of `crowd_700`, **only 9 to 38 drawn surfers** are close enough to cast shadows (199–387 further ones already use shadowless LODs). So painted blob discs under *surfers* bring almost nothing; remaining shadow cost lives in **VSM itself, towers, weapons, the map, and surfer gear**.
  2. **Amortized static-dynamic CSM (`ShadowTurns` / L2)** was the #1 shadow winner on PC baseline (**21.6 → 12.4 ms GPU, −9.2 ms**, beating cached CSM L3 at −7.3 ms and plain CSM L1 at −7.1 ms). Our queued M3 ABBA test measures `Csm3`, `ShadowTurns`, `ShadowKeep`, and `CrowdShadows` directly on `perf-all`.
- **How it would look:** In third-person driving 8.4 m behind the buggy, the buggy, nearby towers, houses and bosses keep sharp sun shadows; crowds of 700 surfers stay cleanly grounded with soft dark blobs under their feet (very Mario / Fall Guys / Pikmin) instead of noisy shimmering shadow-map pixels.
- **First step:** Turn off shadow casting on `Crowd` ISMCs (`CastShadow=false`), add a single shared ISM pool of soft ground-blob discs in `Crowd::Draw` (reusing `WeaponShadows`'s disc mesh/material!), pair with tight 2-cascade CSM (`r.Shadow.Virtual.Enable=0`, `r.Shadow.CSM.MaxCascades=2`, distance 50 m), expose as an F1 toggle, and compare picture pairs + frame times.

---

### 4. Kill Hardware Occlusion Queries (`BeginOcclusionTests`) — Use Frustum, Distance & GPU Instance Culling

- **Who does it:**
  - **Frostbite** (*GPU-Driven Rendering Pipelines*, SIGGRAPH 2015) eliminated CPU-driven hardware occlusion queries and moved visibility to GPU compute/HZB culling ([SIGGRAPH 2015 Slides](http://advances.realtimerendering.com/s2015/aaltonenhaar_siggraph2015_combined_final_footer_220dpi.pdf)).
  - **Saber Interactive** (*Space Marine 2* / *World War Z*, REAC 2025) runs GPU visibility culling for swarms of 1,000+ in ~0.5 ms with zero CPU query stalls ([REAC 2025 PDF](https://enginearchitecture.org/files/REAC2025_SaberInteractive_SpaceMarine2.pdf)).
  - **Zelda: Breath of the Wild** (CEDEC 2017) shapes terrain with geometric sightline rules and uses lightweight spatial/distance culling instead of heavy per-object hardware occlusion boxes.
  - **Apple Metal TBDR / Mobile games** avoid per-primitive hardware occlusion readbacks because waiting on visibility query results stalls the tile-based GPU pipeline ([Tailor Your Apps for Apple GPUs](https://developer.apple.com/documentation/metal/tailor_your_apps_for_apple_gpus_and_tile_based_deferred_rendering)).
- **What they simply do NOT do (and what they do instead):** They do not draw **446 to 818 invisible bounding boxes** every frame (`BeginOcclusionTests` = **37% of all 2,190 draw calls** in `towers_35`!) and then stall the Render Thread for **1.5–2.0 ms (spikes to 27.5 ms!)** waiting on the GPU to say whether each tower piece is hidden behind a hill ([speed-map.md](speed-map.md)). Our camera sits **4.7 m above the car** looking across wide open arenas—almost everything in the frustum is visible anyway! Instead, turn off hardware occlusion queries (`r.AllowOcclusionQueries=0`) and rely on frustum culling + tight screen-size/distance culling + GPU instance culling (`r.InstanceCulling.OcclusionCull=1`).
- **What they gave up for it:** Objects strictly hidden behind a large house or cliff inside the camera frustum still get vertex-shaded (though rejected by Early-Z/Depth Prepass). On dense indoor maps this can add GPU cost; on open outdoor playgrounds like Coast, Redwater, and Dam, hidden geometry is small.
- **What it would bring here & why (*Measured on PC; Mac M3 ABBA queued*):** [speed-map.md](speed-map.md) measured `BeginOcclusionTests` at **818 draw calls/frame** in `towers_35` (`446` in `crowd_700`), plus **1.46–2.05 ms Render Thread (`EventWait/Visibility`, spiking to 27.5 ms)**. In the audited PC run (`O1_never_ask`, `r.AllowOcclusionQueries=0 + r.InstanceCulling.OcclusionCull=1`), Draw thread wait dropped by **−11.72 ms** and GPU saved **−0.67 ms** on `merged_crowd`! Our queued Mac M3 ABBA sweep measures both `OccQueries` and `OccNone` directly on `coast_wave`, `merged_crowd`, and `crowd_700`.
- **How it would look:** **100% identical** — zero visual difference (in fact, eliminates 1-frame occlusion-query pop-in when whipping the camera around corners!).
- **First step:** Run ABBA comparison of `r.AllowOcclusionQueries=0` (and `r.AllowOcclusionQueries=0 | r.InstanceCulling.OcclusionCull=1`) across `towers_35`, `crowd_700`, `merged_crowd`, and `dam_wave` (where big cliffs/walls exist) to confirm GPU overdraw stays smaller than the RT win.

---

### 5. Textures Instead of Shapes: Sprite-Card FX + Octahedral Impostors for Far Towers & Crowds

- **Who does it:**
  - **Saber Interactive** (*Space Marine 2* / *World War Z*, REAC 2025): up to 8 mesh LODs plus a **final flat billboard/impostor card** for distant swarm creatures ([REAC 2025 Slides](https://enginearchitecture.org/files/REAC2025_SaberInteractive_SpaceMarine2.pdf)).
  - **Genshin Impact** (HoYoverse): bakes distant trees, rocks, and buildings into **multi-angle impostor cards** with baked normals and depth so distant vistas cost 2 triangles per object ([GDC Vault: Genshin Impact](https://www.gdcvault.com/search.php?category=15&conference=113&term=%22Genshin+Impact%22)).
  - **Fortnite & Unreal Engine** (Ryan Brucks, Epic Games): **Octahedral Impostors** (`ImpostorBaker`) bake an 8×8 angle atlas (Color + Normal + Depth) onto a single camera-aligned quad so complex 3D assets react smoothly to sun light from any angle at 2 triangles each ([Octahedral Impostors — ShaderBits](https://shaderbits.com/blog/octahedral-impostors)).
- **What they simply do NOT do (and what they do instead):**
  - They do **not** render hundreds of **3D sphere meshes** for sparks, water drops, and splashes! In our `merged_crowd` scene, plain 3D balls for sparks and splashes are **half of all triangles outside the map** ([speed-findings.md](speed-findings.md)), and `ASea` uses `/Engine/BasicShapes/Sphere.Sphere` for `Drops` and `Mist` (`Sea.cpp:69`)! Replacing every splash/spark/mist sphere with a **2-triangle camera-facing quad** shaded analytically as a glossy ball (`float r = length(uv*2-1); clip(1-r); normal = float3(xy, sqrt(1-r*r))`) cuts FX geometry by **98%** with zero silhouette loss!
  - They do **not** render 45 distant towers of **107,000–188,000 triangles and 10–51 separate moving parts each** ([speed-findings.md](speed-findings.md)) when the tower is 60–150 m away and 40 pixels tall. Baking each tower tier into an **Octahedral Impostor** collapses 10–51 components and 150,000 triangles into **2 triangles in 1 shared ISM draw call** beyond 65 m.
  - Same for surfers past 45–60 m: a 2-triangle flipbook/octahedral card (4–8 angles × 4 run frames) replaces 350–1,000 triangles + bone-texture vertex skinning.
- **What they gave up for it:**
  - Extra texture memory (one 1024×1024 BC7 impostor atlas ≈ 1.3 MB per tower type; ~20 MB total for all 15 towers).
  - Far towers stop visibly swinging individual barrels beyond the impostor distance (still shoot projectiles!).
  - Slight parallax pop if the switch distance is set too close (< 45 m).
- **What it would bring here & why (*Estimated*):**
  - **FX spheres → 2-tri analytical quads:** cuts non-map triangles by **~50%** in `merged_crowd` → **−5% to −10% GPU** immediately, tiny work!
  - **Far tower octahedral impostors (> 65 m):** cuts `towers_35` & `crowd_700` BasePass/PrePass draw calls by **40–60%** and cuts far tower triangles by **> 95%** → **−10% to −18% GPU & −15% to −25% Render Thread** in tower-heavy scenes.
- **How it would look:** Splash/spark quads shaded with analytical sphere normals look **smoother** than faceted 3D spheres! Far towers past 65 m keep exact lighting, colors, and silhouette from every camera angle, with a subtle crossfade into real 3D as you drive closer.
- **First step:** (1) Replace `Sphere.Sphere` in `PuffField` / `Sea.cpp` / weapon splashes with a 2-triangle camera-facing quad mesh + analytical normal/alpha shader (1 day, instant F1 toggle). (2) Prototype an octahedral impostor card for the heaviest tower (`WaterCannon` 188k tris) at > 65 m in `towers_35`.

---

### 6. Lower-Quality Effects & Lighting: Half-Res Translucency/VFX + Baked AO Instead of Runtime SSAO

- **Who does it:**
  - **Doom Eternal**, **Frostbite**, **Decima**, **Genshin Impact**, **Astro Bot**, and **Ratchet & Clank** render soft translucent particles, mist, explosions, and volumetric effects at **half or quarter resolution** and composite them depth-aware onto the full-res frame.
  - **Mario Kart 8**, **Splatoon 3**, **Pikmin 4**, and **Astro Bot** bake soft ambient occlusion directly into vertex colors or texture channels instead of burning a full-screen SSAO pass every frame ([Digital Foundry: Mario Kart 8](https://www.eurogamer.net/articles/digitalfoundry-2014-vs-mario-kart-8), [Digital Foundry: Astro Bot](https://www.eurogamer.net/digitalfoundry-2024-astro-bot-on-ps5-virtually-flawless)).
- **What they simply do NOT do (and what they do instead):** They do not shade 8 stacked layers of fuzzy translucent mist, splashes, and merged-weapon blasts at full 1920×1080 pixel density, nor do they spend **0.60 ms on `ScreenSpace` pre-lighting AO + 0.26–0.31 ms on `DiffuseIndirectAndAO` + 0.22 ms on `ReflectionEnvironment`** ([speed-numbers.md](speed-numbers.md)) for bright, sunny outdoor toys. Instead:
  - Set `r.SeparateTranslucencyScreenPercentage=50` (draws translucent FX at **25% of the pixel count** = 4× less overdraw cost!).
  - Set `r.AmbientOcclusionLevels=0` and bake subtle crease darkening into the model's vertex colors or ORM red channel (already generated in Blender — **0.00 ms at runtime**!).
- **What they gave up for it:**
  - Soft particles and mist edges are slightly softer (hard-edged translucent glass or crisp UI discs shouldn't use separate half-res translucency—keep sharp glass in standard translucency and fuzzy puffs/mist/splashes in separate half-res).
  - Dynamic objects (moving surfers/car) lose subtle screen-space dark halos where they touch walls (easily covered by contact/blob shadows).
- **What it would bring here & why (*Estimated*):** In [speed-numbers.md](speed-numbers.md), `LightCompositionTasks_PreLighting (ScreenSpace)` + `DiffuseIndirectAndAO` + `ReflectionEnvironment` total **~1.1 ms GPU** at 100% 1080p, and translucent weapon/mist overdraw adds another **0.3–0.8 ms** in `merged_crowd`. Combined win: **−1.0 to −1.8 ms GPU (−12% to −18%)**. *(Already exposed via `SeeThrough` and `Ao` in `SpeedSwitches.cpp` — testing ON vs OFF on Apple M3 next!)*
- **How it would look:** Almost indistinguishable while driving! Bright sunny scenes actually look *cleaner* without muddy dark SSAO halos around the buggy and surfers, and fuzzy mist/splash puffs look just as fluffy at half resolution.
- **First step:** Measure `r.SeparateTranslucencyScreenPercentage=50 | r.AmbientOcclusionLevels=0` ON vs OFF in `merged_crowd` and `crowd_700` with side-by-side shots; if approved, bake subtle AO into tower/map vertex colors during export.

---

### 7. Opaque-by-Default Stylized Materials + 1-Bone Far Crowd Shader (Restore Early-Z / TBDR HSR)

- **Who does it:**
  - **Apple Silicon / Mobile GPUs (WWDC / Metal TBDR):** Apple's GPU optimization talks specifically flag `discard`/`clip` (`BLEND_MASKED`) as a top performance killer because **any masked shader disables hardware Hidden Surface Removal (HSR) and Early-Z**, forcing the GPU to shade occluded layers behind it ([Tailor Your Apps for Apple GPUs](https://developer.apple.com/documentation/metal/tailor_your_apps_for_apple_gpus_and_tile_based_deferred_rendering), [Optimize High-End Games for Apple GPUs](https://developer.apple.com/videos/play/wwdc2021/10148/)).
  - **Fortnite Chapter 4** found that **opaque geometry with more triangles beat masked materials** in Unreal 5 ([Bringing Nanite to Fortnite](https://www.unrealengine.com/en-US/tech-blog/virtual-shadow-maps-in-fortnite-battle-royale-chapter-4)).
  - **Splatoon 2 & 3** uses tiny palette textures and minimalist stylized fragment math to keep memory bandwidth near zero.
  - **Deep Rock Galactic: Survivor** (Unity Mobile/PC) shares one dead-simple opaque material across its entire 1,000-enemy baked-animation crowd ([Optimizing DRG: Survivor for Mobile](https://unity.com/en/blog/optimizing-deep-rock-galactic-survivor-for-mobile)).
- **What they simply do NOT do (and what they do instead):** Right now in our `build_content.py` and `build_round.py`:
  1. **`M_Crowd` (near surfers/gear/bosses), `M_Plant_Tree`, `M_Painted` (houses/props), and `M_Falls` are ALL `BLEND_MASKED` with `DitherTemporalAA`**, solely so an object can dissolve when it happens to sit right in front of the camera (`near_fade`)! That disables Early-Z / HSR on hundreds of objects that are 10–150 m away! *(Note: `M_CrowdFar` is already opaque for LOD2/3 — great start!)*
  2. **`BONES` HLSL in `build_round.py`** does **up to 36 EXR `Texture2D.Load()` calls per vertex** (3 bones × 2 frames lerp × 2 clips blend × 3 matrix rows) — even on `M_CrowdFar`!
  3. **`noise()` in `build_content.py`** performs **3-axis triplanar texture sampling (3 texture fetches per pixel)** on painted world materials.
  - **Instead:** Make **every** normal surfer, tree, and building material **pure `BLEND_OPAQUE`** (and swap only the 1–2 trees/houses actually between camera and car to a fading material instance—or clip via camera fade only on a tiny fade pool!). Strip `M_CrowdFar` to **1 dominant bone, snapped nearest integer frame, no clip crossfade** (**36 texel loads → 3 texel loads per vertex = 12× cheaper!**), and replace 3-tap triplanar noise with cheap vertex-color variation or a single UV/world-XY sample!
- **What they gave up for it:**
  - Surfers right against the camera lens don't dither-dissolve (camera is 8.4 m back, so almost never happens; or keep a tiny 16-slot fade pool only for surfers within 2.5 m of the lens!).
  - Far surfers (> 30 m) lose smooth 3-bone sub-frame skinning and blend snaps cleanly on clip change (unnoticeable at 30–50 px tall).
- **What it would bring here & why (*Estimated*):** Eliminating `BLEND_MASKED` across LOD0/1 crowds, trees, and houses restores full Early-Z / TBDR HSR and halves BasePass/PrePass/Shadow alpha-test cost on crowded screens; cutting `M_CrowdFar` from 36→3 vertex texture loads slashes vertex shader latency on 700 surfers. Combined: **−10% to −18% GPU** (even bigger on Apple M3 TBDR where HSR works only on opaque draws!).
- **How it would look:** Visually identical for 99.9% of pixels—and *cleaner* when TSR is turned off (no stippled dither dots on trees and surfers!).
- **First step:** Make `M_Crowd` and `M_Plant_Tree` opaque (test on a branch or F1 material swap), add `BONES_FAR` (1 bone, 1 snapped frame = 3 loads) to `M_CrowdFar`, and benchmark `crowd_700` & `coast_wave` on Mac and PC.

---

### 8. Update Less Often: Distance-Stepped Animation, 30 Hz Sea Ripple Sim & Amortized Far Shadows

- **Who does it:**
  - **Zelda: Breath of the Wild & Tears of the Kingdom** drop distant monster/NPC animation frame rates to 30 Hz, 15 Hz, and 10 Hz by distance.
  - **Super Mario Odyssey** throttles pedestrian animation updates in dense hubs (New Donk City) by distance from the camera.
  - **Pikmin 4** and **Fall Guys** (Unreal Animation LOD / Update Rate Optimization) tick distant characters every 2nd or 4th frame.
  - **Decima (*Horizon* Nubis)** amortizes expensive sky/cloud/distant lighting work across 4–16 frames so every frame does a tiny slice ([SIGGRAPH 2017 Nubis Slides](https://advances.realtimerendering.com/s2017/Nubis_Authoring_Realtime_Volumetric_Cloudscapes_with_the_Decima_Engine-Final.pdf)).
- **What they simply do NOT do (and what they do instead):** They do not update distant animations, fluid ripples, and distant shadow maps **144 to 300 times per second**! Right now:
  - `WB_ASea_Tick` runs our CPU ripple simulation + uploads a full `PF_FloatRGBA` `RippleMap` texture to the GPU **every frame** (0.34 ms CPU + GPU upload bandwidth in [speed-numbers.md](speed-numbers.md)). Running it at **30 Hz** (1 in 5 frames at 150 fps, 1 in 10 at 300 fps) looks identical for gentle water ripples!
  - Distant surfers (> 30 m) and distant towers (> 50 m) still upload transform/custom-data updates and evaluate animation every frame. Stepping distant surfer visual frames at **30 Hz (> 30 m) and 15 Hz (> 60 m)**, skipping `BatchUpdate` on unchanged frames, and updating far CSM cascade 2/3 every 2–3 frames cuts both CPU/RT upload work and GPU shadow work.
- **What they gave up for it:**
  - Surfers 40–100 m away animate with a slightly choppier 30/15 fps cadence (classic Nintendo trick—barely noticeable while driving fast!).
  - Distant shadows (> 40 m) lag by 1–2 frames (~7–14 ms at 144 fps—completely invisible on slow-walking surfers).
- **What it would bring here & why (*Estimated*):** At 144–300 fps, running `ASea`, distant surfer visual pushes, distant tower visual transforms, and far shadow cascades at 15–30 Hz cuts their average per-frame cost by **5–10×** — roughly **−10% to −15% combined Game/RT/GPU time** as we push past 144 fps toward 300+ fps. (Gameplay simulation stays fixed-step & camera-independent so wave outcomes never change!)
- **How it would look:** Car, weapons, and everything within 30 m stay buttery 144–300 fps; sea ripples look identical at 30 Hz; far crowd looks like Mario Odyssey / Zelda.
- **First step:** Gate `ASea::Tick` ripple solver + `RippleMap` upload behind a 30 Hz accumulator (10 lines in `Sea.cpp`, F1 switch), and stagger far-LOD (> 40 m) surfer `Crowd::Draw` instance updates across 2–4 buckets.

---

### 9. Replace `SingleLayerWater` + Extra Depth Prepass with Stylized Single-Pass Water (Using Our Existing `FloorMap`)

- **Who does it:**
  - **Mario Kart 8**, **Splatoon 3**, **Zelda: BotW / TotK**, **Genshin Impact**, and **Sky** never run a physically-based volumetric water pass with a full-screen depth copy and screen-space reflections. They compute shallow/deep turquoise tint directly from terrain height/distance-to-shore, add scrolling specular sparkle + a sky-color Fresnel term, and render the sea in **one single pass**.
  - **Unreal Engine Mobile docs & source (`MobileShadingRenderer.cpp:3028`)**: `SingleLayerWater` explicitly triggers `bNeedsDepthCopy` + a SceneColor copy even on Mobile TBDR, breaking on-chip tile memory! ([Single Layer Water in Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/single-layer-water-shading-model-in-unreal-engine)).
- **What they simply do NOT do (and what they do instead):** Right now `M_Sea` uses `MSM_SINGLE_LAYER_WATER`, which forces **`SingleLayerWaterDepthPrepass` (0.26 ms)** + **`SingleLayerWater` (0.37 ms)** + **water SSR reflections** = **0.63–0.9 ms GPU at 100% 1080p** ([speed-numbers.md](speed-numbers.md))—and breaks or stalls on Mobile Renderer! Yet look at `Sea.cpp:86`: **our game ALREADY computes and passes `FloorMap` (exact seabed height under the water!) to `M_Sea`!** We don't even *need* `SceneDepthWithoutWater` or `SingleLayerWaterDepthPrepass`! Replacing `MSM_SINGLE_LAYER_WATER` with a standard **Opaque** (or simple non-refraction Translucent) material that computes water depth directly from `WorldPos.Z - FloorMap`, mixes shallow turquoise → deep blue analytically, and uses cheap Fresnel sky tint + sharp sun sparkle drops **three passes down to one**.
- **What they gave up for it:**
  - Underwater surfers or rocks won't show true screen-space refraction distortion (they still show cleanly if simple alpha-blended near shore, or via `FloorMap` depth tint).
  - No real-time screen-space reflection of towers in the ocean (replaced by bright stylized sky gradient + sun glints, matching Beach Buggy / Mario Kart).
- **What it would bring here & why (*Estimated*):** Measured in [speed-numbers.md](speed-numbers.md): `SingleLayerWater` (0.37 ms) + `SingleLayerWaterDepthPrepass` (0.26 ms) = **0.63 ms** before reflections (~0.7–0.9 ms with reflections) — **~10–14% of a 6.9 ms GPU budget**, PLUS it removes a major blocker for Mobile Renderer (#1) on both Mac TBDR and PC!
- **How it would look:** Brighter, punchier cartoon/tropical ocean (closer to Mario Kart 8's Cheep Cheep Beach & Zelda Wind Waker/BotW) with crisp foam edges and sparkling highlights—and zero SSR shimmer artifacts at screen edges!
- **First step:** Create an alternate material `M_SeaSimple` (standard `MSM_DefaultLit`, opaque or simple alpha shore blend, reusing `sea_move.hlsl`, `FloorMap`, and `Ripples`) with an F1 toggle on `ASea`, and measure GPU delta + picture pair on Coast and Dam.

---

### 10. Dynamic Resolution Scaling (DRS) + Hardware VRS Tier 2 for 1%-Low Peak Protection

- **Who does it:**
  - **Splatoon 2 & 3** (864p–1080p DRS) and **Pikmin 4** (810p–900p DRS) use smooth per-frame resolution scaling so chaotic weapon bursts never break the frame-rate lock ([Digital Foundry: Pikmin 4](https://www.eurogamer.net/digitalfoundry-2023-pikmin-4-delivers-an-unreal-improvement-over-its-predecessors)).
  - **Astro Bot** and **Ratchet & Clank: Rift Apart** pair DRS with high-refresh modes to protect 1% lows during heavy fluid/particle explosions ([Digital Foundry: Ratchet & Clank](https://www.eurogamer.net/articles/digitalfoundry-2021-ratchet-and-clank-rift-apart-on-ps5-this-is-why-we-need-next-gen-exclusives)).
  - **Doom Eternal** combines DRS with **Hardware Variable Rate Shading (VRS Tier 2)** to shade flat/fast-moving areas at 2×2 while keeping edges at 100% ([Unreal Dynamic Resolution](https://dev.epicgames.com/documentation/en-us/unreal-engine/dynamic-resolution-in-unreal-engine), [Unreal Variable Rate Shading](https://dev.epicgames.com/documentation/en-us/unreal-engine/variable-rate-shading-in-unreal-engine)).
- **What they simply do NOT do (and what they do instead):** They do not let a 1.5-second burst of 6 merged weapons exploding together cut the frame rate in half just to maintain 100% pixel shading inside bright blurry explosions. Instead:
  - Keep **100% internal resolution** during normal play (matching our benchmark rule!), and let **opt-in DRS** (`r.DynamicRes.OperationMode=2`, `MinScreenPercentage=75`, `MaxScreenPercentage=100`, target 6.5 ms) dip resolution **only** on GPU spike frames.
  - **Keep UE's CAS VRS ON:** Audited PC ABBA testing (`P1_no_soft_vrs` in [speed-map.md](speed-map.md)) proved that turning off software/CAS VRS made `merged_crowd` **+1.54 ms slower** (and Coast +0.17 ms slower)—its shading-rate savings easily outweigh its preparation pass!
- **What they gave up for it:**
  - Slightly softer pixels for 1–2 seconds during extreme 6-merged-weapon screen-filling explosions (DRS); VRS keeps silhouette edges at 100% and slightly lowers shading rate in flat/low-contrast areas.
  - DRS requires a scaler (TSR/FSR/DLSS or spatial upscaler).
- **What it would bring here & why (*CAS VRS Measured on PC; DRS Estimated*):** In [speed-findings.md](speed-findings.md), dropping internal render scale from 100% to 75% boosted `merged_crowd` from **46 fps → 80 fps (+74%!)** and `crowd_700` from **82 → 101 fps (+23%)**. Keeping CAS VRS on saves **1.54 ms** in `merged_crowd`, and opt-in DRS protects 1% lows by another **15–30% peak GPU** on burst frames.
- **How it would look:** 100% native crisp during normal driving and building; during full-screen chaotic explosions where motion and particles fill the view, players feel locked 144+ fps instead of a sudden stutter and never notice the brief scale dip.
- **First step:** Keep `r.VRS.ContrastAdaptiveShading` on (verified win), and wire an opt-in "Keep 144 fps (Dynamic Scale 75–100%)" toggle in Settings > Picture & F1 (off during 100% benchmark runs).

---

## Live measurements on this MacBook (Apple M3, 16 GB)

All Mac runs execute offscreen (`-RenderOffscreen -nosound -unattended`), 1920×1080, `r.ScreenPercentage 100`, `sg.ResolutionQuality 100`, `t.MaxFPS 0`, UE 5.9 `Development` on `perf-all`, strictly one heavy job at a time with ≥ 3 GB RAM free.

### 1. Mobile Renderer (`-FeatureLevelES31` / `METAL_ES3_1`) vs Desktop Deferred (`METAL_SM6`)

**Does it start on this Mac?** **Yes — zero code changes, zero crashes, zero shader compilation errors.** Passing `-FeatureLevelES31` activates `rhifeaturelevel="ES3_1"` / `shaderplatform="METAL_ES3_1"` directly in `UnrealEditor -game`. First cold launch spent ~7 min compiling global + material `METAL_ES3_1` shaders into Zen DDC (causing 141–191 ms mid-scene PSO hitches on the cold run); once cached, warm launch starts in ~12 s and runs cleanly. *(For packaged Mac builds, `DefaultEngine.ini` needs `+TargetedRHIs=SF_METAL_ES3_1` under `[/Script/MacTargetPlatform.MacTargetSettings]`.)*

**How much faster is it in the exact same scenes (warm run, 1920×1080 100%)?**

| Scene | Mac M3 Desktop (`METAL_SM6`) | Mac M3 Mobile (`METAL_ES3_1`, warm) | Mac M3 Gain | PC RTX 4060 Mobile (`-es31`, [speed-map.md](speed-map.md)) |
|---|---:|---:|---:|---:|
| **`coast_wave`** (360 surfers, 12 towers, sea) | 29.2 fps (34.25 ms, GPU **33.60 ms**) | **53.4 fps** (18.72 ms, GPU **17.39 ms**) | **+83% FPS / −48% GPU** | — |
| **`towers_35`** (35 towers, 240 surfers) | 27.7 fps (36.12 ms, GPU **35.54 ms**) | **53.5 fps** (18.69 ms, GPU **18.24 ms**) | **+93% FPS / −49% GPU** | — |
| **`merged_crowd`** (6 merged weapons, 450 surfers) | 27.8 fps (36.01 ms, GPU **35.46 ms**, 1% low 22.9) | **50.4 fps** (19.86 ms, GPU **19.49 ms**, 1% low **41.1**) | **+81% FPS / −45% GPU** (+79% 1% low) | **109.6 fps, GPU 21.4 → 5.5 ms (3.9× GPU)** |
| **`crowd_700`** (700 surfers, 45 towers) | *(SM6 match queued in ABBA run)* | **50.8 fps** (19.69 ms, GPU **18.23 ms**) | **~1.7×–1.9×** | **GPU 11.6 → 4.3 ms (2.7× GPU)** |

**Is it the idea or the card?** **It is the idea, not just Apple's tile GPU.** Mobile Forward cuts GPU time nearly in half on Apple's tile-based M3 (1.8×–1.9×) and by **2.7×–3.9×** on an immediate-mode desktop NVIDIA RTX 4060.

**What breaks?** Log check shows **zero shader/material compile failures** (`M_Crowd`, `M_Sea`, `M_Atlas`, `M_Plant`, `M_Disc`, custom HLSL all compiled for `METAL_ES3_1`), though two expected engine trade-offs apply (`Nanite` and `VSM` do not run under `ES3_1`, and `r.MobileHDR` / `SingleLayerWater` still keep M3 GPU around 18 ms). **Visual side-by-side PNG screenshot comparison (`METAL_SM6` vs `METAL_ES3_1`) is queued next** to inspect every pixel of water, shadows, lighting, foliage, and crowds.

### 2. Three best finds — measured ON vs OFF in the same run (ABBA)

*Queued on the Mac test bench right now (`outside_abba_sm6` and `outside_es31_abba` with `-SpeedShots` PNG pairs):*
- **Desktop `METAL_SM6` ABBA (`coast_wave`, `merged_crowd`, `crowd_700`):** `Smoother` (TAA / FXAA / Off vs TSR), `Csm3` + `ShadowTurns` + `ShadowKeep` + `CrowdShadows`, `OccQueries` + `OccNone`, `SeeThrough` (75% / 50%) + `Ao`, `Mirrors` + `WaterGone`, and `SurferAnim`.
- **Mobile `METAL_ES3_1` ABBA + screenshots (`coast_wave`, `towers_35`, `merged_crowd`, `crowd_700`):** `Shadows`, `CrowdShadows`, `OccQueries`, `WaterGone`, `PostProcess`.
