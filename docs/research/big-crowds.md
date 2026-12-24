# Running huge crowds smoothly in Unreal 5.9

**Research, 23 December 2026.** Nothing here has been measured in the game, so every gain is a reasoned guess. **[decisions.md](../decisions.md) wins** wherever this says something else.

The game’s way of drawing crowds is sound and should stay. The likely big costs are towers drawn at full detail, enemy shadows, and enemies that keep too much detail at a distance. Earlier notes report 130 to 140 fps, but not how many enemies were there, and I found no results of the heaviest moments. So the first step is one run of the fixed speed test.

**Read from the `next` branch** on 23 December 2026, 20:00 UTC, not from `main`. That branch also brings three documents that go with this one: [speed-code.md](https://github.com/ebrardushullovcii/wipeoutbuggy/blob/next/docs/speed-code.md) (what the code costs), [speed-models.md](https://github.com/ebrardushullovcii/wipeoutbuggy/blob/next/docs/speed-models.md) (what every model costs) and [speed-test.md](https://github.com/ebrardushullovcii/wipeoutbuggy/blob/next/docs/speed-test.md) (the fixed test). Where they count or measure something, follow them.

## What to do, in order

The order is my judgement of speed gained for work spent. Run the speed test first (F1, then the Speed test page), change one thing, and run it again.

| # | Change | Why | Work | How to test |
| --- | --- | --- | --- | --- |
| 1 | **Turn on Nanite for the solid parts of the nine standard towers.** For merged towers, switch to lighter models at 25 and 65 m instead of 50 and 115 m. | Five standard towers have no lighter versions at all, so 35 of them can reach about 3.1 million triangles. Merged towers bend with bones inside a masked material, so Nanite suits them badly. | One import setting and one line | `towers_35` scene. Ghost towers in the building view need Nanite forced off, because their green and red overlay [reportedly isn’t drawn on Nanite](https://forums.unrealengine.com/t/overlay-material-nanite/2745196). |
| 2 | **Only the nearest two enemy detail levels cast shadows** (`L < 2` instead of `L < 3` in `Crowd.cpp`). Then lower BoundsScale from 2.5 to the smallest value that never clips. | Epic says models moved by their material redraw their shadows every frame, and non-Nanite models cost much more there. Four enemies have no fourth level, so today they cast shadows at any distance. | One line, then a check | `merged_crowd` scene. Compare graphics card time. |
| 3 | **Switch to lighter enemy models sooner**, at about 6, 15 and 35 m instead of 12, 30 and 60 m. | At today’s switch points there is about one screen pixel per visible triangle, or less (my estimate, below). | One line, better as F1 sliders | `merged_crowd` and `dam_wave`. Film the change-over. |
| 4 | **Solid material for enemies, props and merged towers.** Keep the masked one for things that are fading or right at the camera. | The masked material is only there for fading. Epic calls masked materials fairly expensive compared with solid ones. | Small to medium | `merged_crowd` with both materials. |
| 5 | **Wait for shaders behind the loading screen**, and load towers there too. | First use can freeze a frame. Saber measured 50 to 100 ms per prepared shader on PC. Weapons already load ahead on `next`, but nothing waits for the shaders. | Medium | Start with `-clearPSODriverCache` and `r.PSOPrecache.Validation 2`, then use every weapon and tower once. |

**Not worth doing now:** moving the crowd to Unreal’s Mass system, rewriting the puffs in Niagara, or making lighter versions of finished models by hand. Lighter versions of finished models are only wanted if the game turns out too slow.

## How the game works today

This comes from reading the `next` branch and its speed reports on 23 December 2026, not from running the game.

- **Crowd size:** the project’s simulation peaks at 428 enemies in normal rounds and 484 in endless, with at most 167 and 227 in view. The game needs hundreds, not thousands.
- **Drawing:** each enemy look has up to four models, each drawn as one instanced mesh. Bones are read from a texture in the material. The shipped horde games below use the same idea.
- **Updating:** every enemy’s position goes to the graphics card each frame, in one batch per model.
- **Shadows:** virtual shadow maps are on, and the three nearest detail levels cast shadows.
- **Standard towers:** 10 to 51 separate moving parts each, with Nanite off. Four of the nine have lighter versions, used from 60 and 150 m.
- **Merged towers:** 12 towers of 106,521 to 183,665 triangles, with lighter versions from 50 and 115 m.
- **Already fixed on `next`:** plants have viewing distances and small ones cast no shadow, and four processor fixes are in.

### Where the triangles go (from the project’s model count)

- **Basic surfers:** about 1.0 million at 290 alive and 1.5 million at 450, estimated with a normal mix of distances.
- **35 standard towers of one kind:** 2.4 to 3.1 million at the highest normal upgrade, and 665 to 1,995 draw calls. Shadows can add as many draw calls again.
- **17 merged towers of one kind:** 1.8 to 3.1 million up close, or 0.8 to 1.5 million with the second level.
- The full list is in [speed-models.md](https://github.com/ebrardushullovcii/wipeoutbuggy/blob/next/docs/speed-models.md).

### Why enemies should get lighter sooner (my estimate)

This assumes 1080p, a 90 degree view and a 1.8 m surfer that fills a quarter of the square of its height. Half of the triangles face the camera.

| Switch point | Height on screen | Pixels per visible triangle, before the switch |
| --- | --: | --: |
| 12 m (today, full model) | 144 px | 1.0 |
| 30 m (today, second model) | 58 px | 0.4 |
| 60 m (today, third model) | 29 px | 0.4 |
| 6 m (proposed) | 288 px | 3.9 |
| 15 m (proposed) | 115 px | 1.7 |
| 35 m (proposed) | 49 px | 1.1 |

## Limits for new models

These are proposals that fit the [rules for models](../cloud-guide.md) (lighter versions from the start, 2K textures, no shadows from small props) and the models already made. They are not Epic rules.

| Model | Near | Second | Third | Far | Other limits |
| --- | --: | --: | --: | --: | --- |
| Normal enemy | 12,000 | 4,000 | 1,000 | 350 | Up to 30 bones, one solid material |
| Small enemy in packs | 2,500 | 900 | 300 | 120 | Up to 12 bones |
| Large enemy, few at once | 15,000 | 5,000 | 1,400 | 450 | Up to 30 bones |
| Standard tower, highest normal upgrade | 90,000 | 37,000 | 15,000 | none | Up to 20 separately moving parts, still parts joined |
| Merged tower | 150,000 | 60,000 | 20,000 | none | Few materials, as few bones as the clips need |

- **All four levels for every new enemy.** The kite surfer, car hunter, crowd carrier and small surfer stop at three today.
- **Three bones per point at most.** The baker drops the fourth.
- **Textures: 2K colour and 1K roughness/metal, never 4K.**
- **Standard towers: whole parts that move, turn or scale.** Bending parts can’t use Nanite well.
- **Keep glass, water and glow in their own pieces.** Nanite does not support see-through materials.
- **Animation stays close to the body.** Aim for poses within 1.5 times the standing size, so shadow and visibility boxes can shrink.
- **Merged towers could go lower.** The project’s model report suggests 70,000 to 80,000 near. Decide after the speed test, because these models are finished and approved.

## How to measure it

**Suggested target:** 60 fps at 1080p on an RTX 3060 or 4060 class card with 8 GB of video memory, 16 GB of memory and 6 cores. In the [November 2026 Steam survey](https://store.steampowered.com/hwsurvey/), 1080p has 49.92% of players, 8 GB cards 35.01% and 16 GB of memory 41.39%.

**Suggested budget:** 60 fps is 16.7 ms per frame. Aim for game code under 12 ms, render thread under 12 ms, graphics card under 14 ms and the slowest 1% under 20 ms. These run side by side, so don’t add them up.

1. Use the fixed speed test on `next`: F1, then Speed test, or `-SpeedTest=all`. It runs five scenes with a fixed seed, place and camera, up to 450 enemies and 35 towers, in about 2 minutes.
2. Run it in a real 1080p window for decisions about graphics. The documented command draws off-screen at 1280 x 720, which is fine for comparing versions but not for the target.
3. Turn off V-Sync, the frame limit and dynamic resolution. Keep the same settings.
4. Run each setting three times and alternate old and new. At 60 fps, 20 seconds gives only about 12 frames in the slowest 1%.
5. Lower the render size to 50%. If the frame time doesn’t change, the processor is the limit. A big drop means pixels are the limit. A small drop points to shapes and shadows.
6. Use `stat gpu` or ProfileGPU to split shadows from the main picture, and `r.Shadow.Virtual.Stats 1` for shadow pages.
7. Record one separate run in Unreal Insights with `-trace=cpu,gpu,frame,bookmark` for the worst frames ([Insights reference, 5.9](https://dev.epicgames.com/documentation/unreal-engine/unreal-insights-reference-in-unreal-engine-5)).

## Findings by topic

Each line names its version. “My view” marks an idea of mine rather than a sourced fact.

### Crowd systems

- **Batched instanced meshes are quick enough.** A developer [measured 20,000 moving entities](https://forums.unrealengine.com/t/profiling-mass-representation-native-ism-vs-bulk-ism-updates-vs-ndc/2844794) in 5.8.4 on a Ryzen 9 3900X. Game thread time was 2.93 ms with nothing drawn, 5.86 ms with one batch call per frame, 4.10 ms with Niagara data channels and 9.34 ms with Mass’s normal drawing. The author calls the results preliminary, and Epic has not replied.
- My view: our crowd uses that same batch call, so drawing 1,000 to 2,000 enemies should cost the game thread well under 1 ms. The game’s DrawMs will confirm it.
- **Mass is still experimental** in the [5.9 docs](https://dev.epicgames.com/documentation/en-us/unreal-engine/mass-entity-in-unreal-engine), and so was [Mass Avoidance](https://dev.epicgames.com/documentation/unreal-engine/mass-avoidance-in-unreal-engine) on a page about 5.8. A roadmap card calls MassEntity beta.
- **Epic’s newer route** is Mass with instanced skinned meshes, [recommended for 5.8](https://forums.unrealengine.com/t/animbank-and-instanced-skinned-mesh-component/2734825) with a warning that bugs are possible. A user [reported a memory leak](https://forums.unrealengine.com/t/mass-crowds-using-skinnedmeshinstance-leak-gpu-memory-every-wave-of-spawned-and-killed-entities-permanently-grows-the-animation-track-pool-5-8/2742508) with each wave of killed enemies in 5.8. I found no answer or fix, and that pattern is exactly ours.
- **Off-screen instances are skipped by the graphics card**, one by one, [with or without Nanite](https://forums.unrealengine.com/t/nanite-isms-best-practices/2598128) (Epic staff, 2025).
- 5.8 added `r.SceneCulling.HierarchicalCPUCulling` for non-Nanite instanced meshes, [off by default](https://tomlooman.com/unreal-engine-5-8-performance-highlights/). It is a one-line test, if it still exists in 5.9.
- The Animation Budget Allocator and Animation Sharing work on skeletal mesh components, which our crowd doesn’t have. My view: skip both.

### Shadows

- [Epic’s 5.9 page](https://dev.epicgames.com/documentation/unreal-engine/virtual-shadow-maps-in-unreal-engine) says materials that move points always invalidate their stored shadows every frame. The area is set by the model’s bounding box.
- The same page says non-Nanite models are much more expensive in virtual shadow maps. [Fortnite’s team](https://www.unrealengine.com/en-US/tech-blog/virtual-shadow-maps-in-fortnite-battle-royale-chapter-4) saw this with their landscape and moved most scenery to Nanite. They left player models non-Nanite because there are few of them. We have hundreds.
- Since 5.7, moving shadows from the sun are [redrawn by design](https://forums.unrealengine.com/t/constant-invalidation-of-vsm-dynamic-shadows-in-5-7-0/2686534), but only for things that moved recently (Epic staff). Standing scenery stays cheap.
- Settings to try: `r.Shadow.RadiusThreshold` higher, and `r.Shadow.Virtual.MarkCoarsePagesDirectional 0`. Check fog and glass with the second one.
- Keep the sun still during play. Any movement of it redraws every stored shadow.
- My view: a soft dark blob under far enemies would hide the missing shadow. Epic says contact shadows can cheaply cover things that aren’t in the shadow map.
- Older cascaded shadows are not a safe escape. One [5.5.4 project](https://forums.unrealengine.com/t/very-high-shadowdepths-cost-with-csm-despite-aggressive-shadow-optimization-ue-5-5-4/2735050) reports 8 to 10 ms for them combined with Nanite scenery, which is our mix.

### Nanite and materials

- The [5.9 Nanite page](https://dev.epicgames.com/documentation/unreal-engine/nanite-virtualized-geometry-in-unreal-engine) supports solid and masked materials, not see-through ones. Whole pieces may move, turn and scale. Movement of single points is limited.
- Masked materials are “fairly expensive” compared with solid ones ([5.9 content guide](https://dev.epicgames.com/documentation/unreal-engine/working-with-naniteenabled-content?lang=en-US)). [Fortnite’s team](https://www.unrealengine.com/tech-blog/bringing-nanite-to-fortnite-battle-royale-in-chapter-4?lang=en-US) usually found solid leaves with more triangles faster. Both are about Nanite. My view: the same direction holds for our normal meshes, but the size is unknown.
- My view: don’t put today’s enemies on Nanite. Their bones move every point, and the guide says that cost grows with the number of points.
- 5.9 has [faster Nanite culling](https://www.unrealengine.com/news/unreal-engine-5-9-is-now-available), with no numbers given.
- On an old RX 580 in 5.5, a [stress test of 8,192 copies](https://crdg.jp/studio-tech-1/en/2025/05/29/3438/) ran at 24 to 53 fps with normal detail levels and 55 to 60 fps with Nanite. In a lighter test the two were about equal.

### Effects

- [Lightweight Niagara emitters](https://dev.epicgames.com/documentation/unreal-engine/niagara-lightweight-emitters-overview) are much cheaper than normal ones in most cases, but limited to 18 fixed modules (5.9).
- A Niagara system with one particle can cost as much as one with 64 ([5.9](https://dev.epicgames.com/documentation/en-us/unreal-engine/scalability-and-best-practices-for-niagara)). If you use it later, share one system per effect type, not one per hit.
- My view: 420 puffs is small. The risk is large see-through puffs stacked in front of the camera. Test by filling the screen, and cap puff size near the camera.
- The TSR upscaler cost about 1.5 ms in Fortnite on PS5 and Xbox Series X ([5.9 page](https://dev.epicgames.com/documentation/unreal-engine/temporal-super-resolution-in-unreal-engine?lang=en-US)). The crowd already sends the previous pose it needs.

### Memory and loading

- My calculation: a 4096 picture with all its smaller copies takes 10.7 MiB (BC1) or 21.3 MiB (BC7). A 2048 takes 2.7 or 5.3 MiB, so 2K saves three quarters.
- The project’s model report estimates about 1.7 GB for all textures together, with 433 MB of that in menu pictures that are mostly stored uncompressed. Compressing those is one import setting.
- Load towers and effects before the round, not at first use.
- Leave incremental garbage collection off. It is [still experimental in 5.9](https://dev.epicgames.com/documentation/unreal-engine/incremental-garbage-collection-in-unreal-engine).

### Shader stutter

- [Shader preparation is on by default in 5.9](https://dev.epicgames.com/documentation/unreal-engine/pso-precaching-for-unreal-engine), so its absence from our settings is fine.
- By default an object stays **invisible** until its shader is ready. A first shot could therefore be missing, not only slow.
- Hold the loading screen until `FShaderPipelineCache::NumPrecompilesRemaining()` is 0. `stat PSOPrecache` shows what was missed.

### Game code

The project’s own code report, [speed-code.md](https://github.com/ebrardushullovcii/wipeoutbuggy/blob/next/docs/speed-code.md), goes deeper than this research, so follow that one. Its times are estimates too.

1. **Finding neighbours and tower targets is cheap.** The report estimates 0.1 to 0.4 ms per frame with 290 enemies and 35 towers.
2. **Ground checks against the detailed map cost far more** per call. Animals, splashes and the building view were the worst places, and fixes for them are on `next`.
3. **A slow frame makes the next one slower**, because the fight then runs two to four times. Limiting that protects the worst frames.
4. **Use several cores last.** Epic’s Mass developer said it [usually didn’t pay off](https://forums.unrealengine.com/t/synchronising-and-updating-actor-transforms-in-mass-entity-performance/2573360.md) below 10,000 entities (5.5 to 5.6, about Mass itself).

## What shipped games did

| Game | Crowd size | What they did |
| --- | --- | --- |
| [Deep Rock Galactic: Survivor](https://unity.com/en/blog/optimizing-deep-rock-galactic-survivor-for-mobile) (Unity) | Tests with 1,000 enemies, or 500 plus weapons | Movement baked into a texture, one shared model and material, a search tree instead of physics checks, one flow map for all paths |
| [Cataclismo](https://80.lv/articles/learn-how-this-unity-powered-rts-displays-thousands-of-entities-on-screen-at-the-same-time) (Unity) | Over 50 units against 1,000 enemies | Baked movement textures, instancing, flow maps |
| [Space Marine 2 and World War Z](https://enginearchitecture.org/downloads/REAC_2025_Saber.pdf) (Saber’s own engine) | Swarms of 1,000 and more | Up to 8 detail levels plus a flat picture, visibility checks on the graphics card in about 0.5 ms, shaders prepared while loading |
| [Age of Darkness](https://forums.unrealengine.com/t/talks-and-demos-lighting-the-path-pathfinding-for-60k-units-in-age-of-darkness-unreal-fest-gold-coast-2024/2108516) (Unreal Fest talk) | 65,000 units | Their own flow map system |
| [Mass demo](https://80.lv/articles/simulating-5-000-zombies-using-mass-in-unreal-engine-5) (Unreal 5, not a shipped game) | 5,000 zombies | About 100 fps on an i5-11600K and RX 7800 XT, described as barebones |

The two games closest to ours in crowd size both bake movement into textures and use instancing, as our game does. Flow maps suit open ground. Our enemies mostly follow roads, and `next` already has its own walking grid for the ones that leave them.

## What is still unknown

- **No measured heaviest moment.** I found no speed test results from the PC on `next`. All expected gains are reasoned, not measured.
- **The rendering part of the 5.9 release notes.** The page was cut off before it, so a change there may be missing here.
- **How finished Nanite for animated models is in 5.9.** The Nanite page lists it as supported without a label.
- **How much the enemy change-over shows at 6, 15 and 35 m.** Only a look in the game can tell.

**Checked in two places:** non-Nanite shadow cost, shadows redrawn for moving models, masked against solid materials, baked movement for hordes, and Mass being experimental. The other claims rest on the one source linked beside them.

## More from a second look

A second, separate study of the same question agrees on keeping the design. This is what it adds. It was read from `main` at `e6bdd6e`, so check each point against `next` first. All of it is unmeasured too.

### Measuring

- **Report milliseconds, not only fps.** An average hides the slow frames.
- **Use a real window.** `-nullrhi` says nothing about frame time, and `-RenderOffscreen` [isn’t representative](https://forums.unrealengine.com/t/ue-5-8-memory-leak-with-renderoffscreen-and-uncapped-frame-rate/2743934) either.
- **Put switches on an F1 page “Cost”:** crowd not drawn, crowd shadows off, towers off, water off, puffs off, all shadows off (`r.ShadowQuality 0`), half resolution (`r.ScreenPercentage 50`). The crowd shares its passes with everything else, so a switch is the simplest way to price it.
- **Compare fairly:** on, off, off, on in blocks of 5 seconds. Believe a difference only above 0.2 ms and above twice the noise of one setting against itself.

### More things to try

- **One flag in `FInstancePool::End()`.** The fifth argument of `BatchUpdateInstancesTransforms` marks the drawing object as changed for every pool and every frame. [One report](https://github.com/Unreal-portfolio/Tortunavy/issues/566) says that rebuilds it each time, and nobody has confirmed that for 5.9. Make it a switch, compare, and look for surfers that freeze or pop.
- **`r.TSR.History.ScreenPercentage 100`** instead of 200. Epic says 200 makes that step [four times as expensive](https://dev.epicgames.com/documentation/en-us/unreal-engine/temporal-super-resolution-in-unreal-engine). Quality levels set it too, so apply it after them.
- **A frame cap at the monitor’s refresh rate** by default. It feels steadier and keeps the PC cooler.
- **Towers:** don’t move hidden parts, and animate towers beyond about 80 m only 15 to 20 times a second.
- **Mist and dust** cost the most among the effects, because many see-through layers overlap. Remove them at 85% of their life, and allow about 60 mist and 80 dust puffs at once.
- **Water:** let the picture quality control `r.Water.SingleLayer.Reflection`. Today it’s fixed at 3 in `DefaultEngine.ini`, which wins over quality levels.

### Don’t bother with

Mass, MassCrowd, AnimToTexture, Unreal’s navigation mesh, Detour crowds, ZoneGraph, moving surfers on several cores, Nanite for surfers, the Water plugin, Niagara Fluids, MegaLights or DLSS. They are experimental, a beta, or made for far bigger numbers than ours.

### Faster builds, untested

- **Only numbers in `data/*.csv` changed:** no build. The game rereads them each round.
- **`-cookincremental`** for `BuildCookRun` could shorten packaging a lot. Epic called it a beta in 5.8.
- **Don’t compile with `-GameOnly` and then package with `-SkipCompile`.** That can cook with an old editor DLL, which is [a known cause of “Serial size mismatch”](https://forums.unrealengine.com/t/serial-size-mismatch-crash/2700521).

**Game code read:** `Crowd.cpp`, `InstancePool.cpp`, `TowerActor.cpp`, `RoundTest.cpp` and `PuffField.cpp` in `Game/Source/WipeoutBuggy`, `build_round.py` and `build_weapons.py` in `Game/Tools`, and the READMEs of the [surfers](../../art/surfers/crowd/README.md) and the [newer enemies](../../art/more-enemies/README.md).
