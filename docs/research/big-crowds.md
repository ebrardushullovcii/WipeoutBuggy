# Running huge crowds smoothly in Unreal 5.9

**Research, 23 December 2026.** Nothing here has been measured in the game, so every gain is a reasoned guess. **[decisions.md](../decisions.md) wins** wherever this says something else.

The game’s way of drawing crowds is sound and should stay. The likely big costs are shadows, enemies that keep too much detail at a distance, and towers drawn at full detail everywhere. The first step is one run of the crowd test that already exists.

**Already in the code** (read at `e6bdd6e`): big searches go through the list of surfers instead of thousands of cells, bosses no longer widen everybody’s search, and puffs upload once per frame. **Not yet:** everything in the table below.

## What to do, in order

The order is my judgement of speed gained for work spent. Run the crowd test first, because its numbers may change the order.

| # | Change | Why | Work | How to test |
| --- | --- | --- | --- | --- |
| 1 | **Fewer and tighter enemy shadows.** Let only the nearest two detail levels cast shadows, and lower BoundsScale from 2.5 to the smallest value that never clips. | Epic says models moved by their material redraw their shadows every frame, and that non-Nanite models cost much more in virtual shadow maps. Our enemies are both. | A few lines | Crowd test with enemy shadows on, two levels, one level, off. Compare graphics card time. |
| 2 | **Switch to lighter enemy models sooner**, about 6, 15 and 35 m instead of 12, 30 and 60 m. Add the missing fourth level to the kite surfer, car hunter, crowd carrier and small surfer. | At today’s switch points there is about one screen pixel per visible triangle, or less (my estimate, below). | A few lines, plus four small models | Add the three distances to the F1 menu. Compare time and film the change-over. |
| 3 | **Turn on Nanite for the solid moving pieces of towers.** Keep glass as separate normal pieces. | Towers are drawn at full detail at any distance. Nanite lowers detail by itself, supports whole pieces that move and turn, and is cheaper in shadows. | Small import change, then a visual check | One tower type first: 20 copies, Nanite on and off. Also check the green and red placement ghost still shows. |
| 4 | **Solid material for enemies beyond the first level.** Keep the see-through-capable (masked) one for the nearest level and for enemies that are fading. | The masked material is only there for fading near the camera. Epic calls masked materials fairly expensive compared with solid ones. | Small | Crowd test with 1,000 enemies, masked and solid. |
| 5 | **Warm up every weapon effect, enemy and tower behind the loading screen**, and wait until Unreal has finished preparing its shaders. | First use of an effect can freeze a frame. Saber measured 50 to 100 ms per prepared shader on PC. | Medium | Start with `-clearPSODriverCache` and `r.PSOPrecache.Validation 2`, then fire every weapon once. |
| 6 | **Tidy the crowd’s game code**, only if the test’s MoveMs is above about 2 ms with 1,000 enemies. See Game code below. | Real savings are likely, but nobody has measured the need. | Medium | MoveMs before and after. |

**Not worth doing now:** moving the crowd to Unreal’s Mass system, or rewriting the 420 puffs in Niagara.

## How the game works today

This comes from reading the public code on 23 December 2026, not from running it.

- **Drawing:** each enemy look has up to four models, each drawn as one instanced mesh. Bones are read from a texture in the material, two frames blended. This is the same idea the shipped horde games below use.
- **Updating:** every enemy’s position is sent to the graphics card each frame in one batch per model. Enemies behind the camera are sent too.
- **Shadows:** virtual shadow maps are on. The three nearest detail levels cast shadows, with no distance limit of their own.
- **Towers:** every moving part is its own mesh with Nanite off. The tower exporter has no lighter versions, so a tower 200 m away is drawn in full.
- **Movement:** plain data in one list, with a 3 m grid for finding neighbours. There are no actors and no physics bodies, which is already the cheap way.
- **Already good:** the crowd test logs fps, slowest 1%, worst frame, processor and graphics times, and takes the number of enemies, towers and weapons.

### Where the triangles go (my estimate)

- **1,000 enemies: about 1.6 million triangles.** This assumes 40, 160, 300 and 500 enemies in the four distance bands. The basic surfers average 10,671, 3,999, 1,074 and 352 triangles.
- **20 towers at 155,000 each: about 3.1 million**, whatever the distance. The four towers imported today are lighter: the lightning tower’s heaviest build is 89,376 and the water cannon’s is 85,386.
- Shadows draw many of these again.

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

These are proposals built from the models already in the repo and the findings below, not Epic rules. The other rules for models are in [cloud-guide.md](../cloud-guide.md).

| Model | Near | Second | Third | Far | Other limits |
| --- | --: | --: | --: | --: | --- |
| Normal enemy | 10,000 | 4,000 | 1,000 | 350 | Up to 30 bones, one solid material |
| Small enemy in packs | 2,500 | 900 | 300 | 120 | Up to 12 bones |
| Large enemy, few at once | 15,000 | 5,000 | 1,400 | 450 | Up to 30 bones |
| Tower, everything visible at the highest upgrade | 150,000 | 40,000 | 12,000 | 4,000 | Up to 20 visible moving pieces |

- **All four levels for every enemy.** The four newer enemies stop at three today.
- **Three bones per point at most.** The baker drops the fourth.
- **Towers: whole pieces that move, turn or scale.** Bending parts can’t use Nanite well, so make them small separate pieces.
- **Keep glass, water and glow in their own pieces.** Nanite does not support see-through materials.
- **Lighter tower levels are still useful with Nanite**, for the glass, for weapons with baked movement and for weaker PCs.
- **Animation stays close to the body.** Aim for poses within 1.5 times the standing size, so shadow and visibility boxes can shrink.
- **Textures:** one 2048 colour and one 1024 roughness/metal picture per enemy. For towers, 4096 colour only when it is visibly better than 2048 in the game camera.

## How to measure it

**Suggested target:** 60 fps at 1080p on an RTX 3060 or 4060 class card with 8 GB of video memory, 16 GB of memory and 6 cores. In the [November 2026 Steam survey](https://store.steampowered.com/hwsurvey/), 1080p has 49.92% of players, 8 GB cards 35.01% and 16 GB of memory 41.39%.

**Suggested budget:** 60 fps is 16.7 ms per frame. Aim for game code under 12 ms, render thread under 12 ms, graphics card under 14 ms and the slowest 1% under 20 ms. These run side by side, so don’t add them up.

1. Run the existing crowd test with `Surfers=300`, `1000` and `2000`, first with `CrowdTowers=0`, then `10` and `20`, then with weapons.
2. Turn off V-Sync, the frame limit and dynamic resolution. Keep the same seed, camera and settings.
3. Run each setting three times and alternate old and new. At 60 fps, 28 seconds gives only about 17 frames in the slowest 1%.
4. Lower the render size to 50%. If the frame time doesn’t change, the processor is the limit. A big drop means pixels are the limit. A small drop points to shapes and shadows.
5. Use `stat gpu` or ProfileGPU to split shadows from the main picture, and `r.Shadow.Virtual.Stats 1` for shadow pages.
6. Record one separate run in Unreal Insights with `-trace=cpu,gpu,frame,bookmark` for the worst frames ([Insights reference, 5.9](https://dev.epicgames.com/documentation/unreal-engine/unreal-insights-reference-in-unreal-engine-5)).
7. Use a packaged build. The editor adds its own cost.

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

- My calculation: a 4096 picture with all its smaller copies takes 10.7 MiB (BC1) or 21.3 MiB (BC7). A 2048 takes 2.7 or 5.3 MiB.
- So one tower takes 13 to 27 MiB, and 20 different ones 270 to 530 MiB. That fits in 8 GB, but maps, crowd and shadows share it.
- Load towers, enemies and effects before the round, not at first use.
- Leave incremental garbage collection off. It is [still experimental in 5.9](https://dev.epicgames.com/documentation/unreal-engine/incremental-garbage-collection-in-unreal-engine).

### Shader stutter

- [Shader preparation is on by default in 5.9](https://dev.epicgames.com/documentation/unreal-engine/pso-precaching-for-unreal-engine), so its absence from our settings is fine.
- By default an object stays **invisible** until its shader is ready. A first shot could therefore be missing, not only slow.
- Hold the loading screen until `FShaderPipelineCache::NumPrecompilesRemaining()` is 0. `stat PSOPrecache` shows what was missed.

### Game code

This part is my view from reading the code. I found few measured sources for it.

1. Let a tower keep its target while it is valid. Search again every 4 to 10 frames, spread across towers.
2. Replace the grid’s hash map of lists with one sorted list. Check whether the second rebuild per step is needed.
3. Look at 6 to 8 neighbours at most, and update the pushing of far enemies every second or third step.
4. Split the large surfer record, so that position, speed and health sit together.
5. Use several cores last. Epic’s Mass developer said it [usually didn’t pay off](https://forums.unrealengine.com/t/synchronising-and-updating-actor-transforms-in-mass-entity-performance/2573360.md) below 10,000 entities (5.5 to 5.6, about Mass itself).

## What shipped games did

| Game | Crowd size | What they did |
| --- | --- | --- |
| [Deep Rock Galactic: Survivor](https://unity.com/en/blog/optimizing-deep-rock-galactic-survivor-for-mobile) (Unity) | Tests with 1,000 enemies, or 500 plus weapons | Movement baked into a texture, one shared model and material, a search tree instead of physics checks, one flow map for all paths |
| [Cataclismo](https://80.lv/articles/learn-how-this-unity-powered-rts-displays-thousands-of-entities-on-screen-at-the-same-time) (Unity) | Over 50 units against 1,000 enemies | Baked movement textures, instancing, flow maps |
| [Space Marine 2 and World War Z](https://enginearchitecture.org/downloads/REAC_2025_Saber.pdf) (Saber’s own engine) | Swarms of 1,000 and more | Up to 8 detail levels plus a flat picture, visibility checks on the graphics card in about 0.5 ms, shaders prepared while loading |
| [Age of Darkness](https://forums.unrealengine.com/t/talks-and-demos-lighting-the-path-pathfinding-for-60k-units-in-age-of-darkness-unreal-fest-gold-coast-2024/2108516) (Unreal Fest talk) | 65,000 units | Their own flow map system |
| [Mass demo](https://80.lv/articles/simulating-5-000-zombies-using-mass-in-unreal-engine-5) (Unreal 5, not a shipped game) | 5,000 zombies | About 100 fps on an i5-11600K and RX 7800 XT, described as barebones |

The two games closest to ours in crowd size both bake movement into textures and use instancing, as our game does. Flow maps suit open ground. Surfers leave the roads now, and the maps already have grids for that, see [enemies-off-road.md](../enemies-off-road.md).

## What is still unknown

- **No timing from our own game.** All expected gains are reasoned, not measured.
- **The rendering part of the 5.9 release notes.** The page was cut off before it, so a change there may be missing here.
- **How finished Nanite for animated models is in 5.9.** The Nanite page lists it as supported without a label.
- **Whether the placement ghost works on Nanite towers.** Test it before switching all towers.
- **The game was read through a page reader, not a full copy.** Check the quoted settings in the code before changing them.

**Checked in two places:** non-Nanite shadow cost, shadows redrawn for moving models, masked against solid materials, baked movement for hordes, and Mass being experimental. The other claims rest on the one source linked beside them.

## More from a second look

A second, separate study of the same question agrees on keeping the design. This is what it adds. All of it is unmeasured too.

### Measuring

- **The real worst case is 450 surfers, 20 to 35 towers and six weapons.** Neither crowd test covers that. `-WeaponTest=chaos` has no option for towers, and `-RoundTest` runs its own path search inside the measured frames.
- **Report milliseconds, not only fps.** An average hides the slow frames.
- **Use a real window.** `-nullrhi` says nothing about frame time, and `-RenderOffscreen` [isn’t representative](https://forums.unrealengine.com/t/ue-5-8-memory-leak-with-renderoffscreen-and-uncapped-frame-rate/2743934) either.
- **Put switches on an F1 page “Cost”:** crowd not drawn, crowd shadows off, towers off, water off, puffs off, all shadows off (`r.ShadowQuality 0`), half resolution (`r.ScreenPercentage 50`). The crowd shares its passes with everything else, so a switch is the simplest way to price it.
- **Compare fairly:** on, off, off, on in blocks of 5 seconds. Believe a difference only above 0.2 ms and above twice the noise of one setting against itself.

A first budget for that worst case, all estimates:

| | Goal | Alarm |
| --- | --- | --- |
| Whole frame, median | 12 ms | 14 ms |
| Whole frame, slowest 1% | 15 ms | 16.7 ms |
| Game thread | 8 ms | 10 ms |
| Render thread | 9 ms | 11 ms |
| Graphics card | 11 ms | 13 ms |

### More things to try

- **One flag in `FInstancePool::End()`.** The fifth argument of `BatchUpdateInstancesTransforms` marks the drawing object as changed for every pool and every frame. [One report](https://github.com/Unreal-portfolio/Tortunavy/issues/566) says that rebuilds it each time, and nobody has confirmed that for 5.9. Make it a switch, compare, and look for surfers that freeze or pop.
- **`r.TSR.History.ScreenPercentage 100`** instead of 200. Epic says 200 makes that step [four times as expensive](https://dev.epicgames.com/documentation/en-us/unreal-engine/temporal-super-resolution-in-unreal-engine). Quality levels set it too, so apply it after them.
- **A frame cap at the monitor’s refresh rate** by default. It feels steadier and keeps the PC cooler.
- **Towers:** don’t move hidden parts, and animate towers beyond about 80 m only 15 to 20 times a second.
- **Nanite towers and the build preview:** overlay materials [aren’t drawn on Nanite meshes](https://forums.unrealengine.com/t/overlay-material-nanite/2745196), so switch Nanite off on the green and red preview.
- **Load towers, tank and effects before the round.** `LoadPieces` loads a tower’s parts when the first one gets built.
- **Mist and dust** cost the most among the effects, because many see-through layers overlap. Remove them at 85% of their life, and allow about 60 mist and 80 dust puffs at once.
- **Water:** let the picture quality control `r.Water.SingleLayer.Reflection`. Today it’s fixed at 3 in `DefaultEngine.ini`, which wins over quality levels.

### Don’t bother with

Mass, MassCrowd, AnimToTexture, Unreal’s navigation mesh, Detour crowds, ZoneGraph, moving surfers on several cores, Nanite for surfers, the Water plugin, Niagara Fluids, MegaLights or DLSS. They are experimental, a beta, or made for far bigger numbers than ours.

### Faster builds, untested

- **Only numbers in `data/*.csv` changed:** no build. The game rereads them each round.
- **`-cookincremental`** for `BuildCookRun` could shorten packaging a lot. Epic called it a beta in 5.8.
- **Don’t compile with `-GameOnly` and then package with `-SkipCompile`.** That can cook with an old editor DLL, which is [a known cause of “Serial size mismatch”](https://forums.unrealengine.com/t/serial-size-mismatch-crash/2700521).

**Game code read:** `Crowd.cpp`, `InstancePool.cpp`, `TowerActor.cpp`, `RoundTest.cpp` and `PuffField.cpp` in `Game/Source/WipeoutBuggy`, `Game/Tools/build_round.py`, and the READMEs of the [surfers](../../art/surfers/crowd/README.md) and the [newer enemies](../../art/more-enemies/README.md).
