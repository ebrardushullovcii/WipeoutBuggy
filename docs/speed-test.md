# Fixed speed test

One repeatable speed test that always measures the same five heavy moments — same seed, place, camera, crowd, towers, weapons and length (~2 minutes in total) — so any slowdown shows up right away in `Build.ps1` and in the F1 menu.

## 1. Heaviest moments in the simulation

Measured with `WORKERS=3 nice -n 15 node sim/heaviest.mjs`: **432 rounds** across all three maps (`Coast`, `Redwater`, `Dam`), `Medium` and `Hard`, normal (waves 1–15) and endless (up to wave 40), three player skills (`0.20`, `0.50`, `0.85`), and three playstyles (`car`, `mixed`, `tower`), sampling every active second:

- **Normal rounds (W1–15):** 324 rounds (216 with today's `Ready` set + 108 with all weapons, all working towers and a 35-tower cap), **416,665 active seconds**.
- **Endless rounds (W16–40):** 108 rounds started (80 won wave 15 and entered endless, with both tower paths to tier 6 and up to 35 towers), **138,825 active seconds**.

### Peak load at once (normal vs endless)

Numbers are the per-round peak across all active seconds: median round peak, 95th percentile, and highest ever seen (with the map, difficulty, wave, skill and style where it happened).

| Metric | Normal med | Normal p95 | Normal max (where) | Endless med | Endless p95 | Endless max (where) |
|---|---:|---:|---|---:|---:|---|
| Surfers alive | 262 | 361 | **428** (Dam Hard W14, 0.20 car) | 458 | 478 | **484** (Redwater Hard W32, 0.50 car) |
| Surfers in camera view (120 m cone) | 77 | 105 | **167** (Dam Hard W15, 0.50 tower) | 128 | 203 | **227** (Dam Hard W35, 0.50 tower) |
| Surfers within 40 m of car | 73 | 97 | **115** (Dam Hard W15, 0.50 tower) | 61 | 135 | **177** (Coast Hard W29, 0.50 tower) |
| Surfers within 20 m of car | 41 | 53 | **86** (Dam Medium W15, 0.50 tower) | 38 | 91 | **128** (Coast Hard W29, 0.50 tower) |
| Densest crowd within 15 m radius | 38 | 49 | **95** (Dam Hard W15, 0.50 car) | 108 | 236 | **245** (Coast Medium W39, 0.85 car) |
| Densest crowd within 25 m radius | 57 | 71 | **112** (Dam Hard W15, 0.50 car) | 125 | 240 | **250** (Coast Medium W39, 0.85 car) |
| Towers standing | 9 | 17 | **17** (Coast Medium W15, 0.20 tower) | 21 | 35 | **35** (Coast Medium W33, 0.20 tower) |
| Towers in camera view | 5 | 10 | **11** (Dam Medium W15, 0.20 tower) | 9 | 12 | **12** (Coast Medium W26, 0.50 tower) |
| Finished tier-6 towers | 3 | 5 | **7** (Redwater Hard W15, 0.85 mixed) | 8 | 14 | **17** (Redwater Medium W40, 0.85 tower) |
| Merged towers | 0 | 0 | **0** (endless-only rule) | 0 | 1 | **1** (Coast Hard W28, 0.50 tower) |
| XP drops on ground | 97 | 139 | **186** (Redwater Medium W15, 0.20 car) | 281 | 503 | **595** (Redwater Medium W39, 0.50 mixed) |
| Active weapon ground/storm zones | 0 | 14 | **70** (Redwater Hard W8, 0.85 tower) | 0 | 35 | **40** (Redwater Hard W40, 0.50 tower) |
| Fan tornadoes | 0 | 4 | **5** (Coast Medium W15, 0.20 tower) | 2 | 6 | **6** (Redwater Medium W29, 0.20 car) |
| Whirlpool pools | 0 | 2 | **3** (Coast Medium W14, 0.50 mixed) | 1 | 4 | **6** (Redwater Hard W35, 0.50 tower) |
| Active lifeguards | 0 | 8 | **13** (Dam Medium W12, 0.50 tower) | 3 | 16 | **20** (Coast Hard W37, 0.85 mixed) |
| Weapon fires / sec (1 s peak) | 4 | 8 | **11** (Redwater Hard W15, 0.85 car) | 7 | 12 | **14** (Coast Hard W23, 0.50 tower) |
| Weapon fires / sec (5 s sustained) | 2.4 | 4.8 | **8.2** (Redwater Hard W15, 0.85 car) | 4.8 | 10.8 | **13.8** (Coast Hard W33, 0.50 tower) |
| Super weapons carried at once | 0 | 2 | **3** (Coast Medium W15, 0.20 car) | 2 | 4 | **5** (Dam Hard W21, 0.50 mixed) |

Why endless exceeds the `MostEnemiesAlive = 450` cap (up to **484**): `CrowdCarrier` bursts into 9 `SmallSurfer`s when beaten, `SurferKing` bursts into 20, and a queued group of up to 12 spawns together as soon as the live count drops below 450.

### Peak simultaneous count by enemy kind

| Enemy kind | Normal med | Normal p95 | Normal max (where) | Endless med | Endless p95 | Endless max (where) |
|---|---:|---:|---|---:|---:|---|
| `Surfer` | 216 | 306 | **358** (Dam Hard W14) | 373 | 418 | **422** (Coast Hard W39) |
| `SmallSurfer` | 27 | 65 | **117** (Dam Medium W12) | 45 | 96 | **139** (Coast Hard W37) |
| `TowerBreaker` | 13 | 18 | **19** (Coast Hard W14) | 26 | 36 | **38** (Coast Medium W39) |
| `CarHunter` | 21 | 29 | **35** (Redwater Hard W13) | 41 | 62 | **67** (Redwater Medium W36) |
| `KiteSurfer` | 20 | 38 | **45** (Coast Medium W13) | 31 | 72 | **80** (Coast Medium W36) |
| `CrowdCarrier` | 18 | 24 | **24** (Coast Hard W14) | 37 | 49 | **54** (Coast Medium W39) |
| `Boss` | 1 | 1 | **1** (W8 & W15) | 2 | 2 | **2** (W25+ both bosses) |

### How often heavy moments happen

| Threshold | Normal rounds reaching it | Normal active wave time | Endless rounds reaching it | Endless active wave time |
|---|---:|---:|---:|---:|
| `>= 200` surfers alive | 74.4% | 3.73% | 100.0% | 21.69% |
| `>= 300` surfers alive | 25.9% | 0.34% | 92.5% | 7.83% |
| `>= 400` surfers alive | 0.9% | < 0.01% | 70.0% | 2.51% |
| `>= 450` surfers (spawn cap) | 0.0% | 0.00% | 58.8% | 1.23% |
| `>= 100` surfers in camera view | 8.3% | 0.02% | 77.5% | 0.59% |
| `>= 200` surfers in camera view | 0.0% | 0.00% | 5.0% | 0.01% |
| `>= 80` surfers within 15 m | 0.9% | 0.01% | 66.3% | 4.39% |
| `>= 120` surfers within 15 m | 0.0% | 0.00% | 41.3% | 1.39% |

In normal rounds, 200+ surfers is routine (about three in four rounds, concentrated in waves 13–15), and 300+ happens in about one in four rounds. Above 400 almost never occurs outside Dam/Redwater Hard W14–15, but becomes everyday in endless.

### Heaviest wave on each map (normal rounds, W1–15)

| Map & difficulty | Heaviest wave | Alive med | Alive p95 | Alive max | In view p95 / max | Cluster 15 m p95 / max | Towers med / max |
|---|---|---:|---:|---:|---:|---:|---:|
| **Coast** Medium | **W15** (W14 close behind) | 251 | 338 | **364** | 81 / 84 | 37 / 42 | 9 / 17 |
| **Coast** Hard | **W15** (W14 p95: 340) | 270 | 336 | **366** | 100 / 105 | 47 / 56 | 9 / 17 |
| **Redwater** Medium | **W14** (W15 max: 332) | 221 | 299 | **332** | 71 / 74 | 39 / 42 | 9 / 17 |
| **Redwater** Hard | **W14** | 269 | 367 | **400** | 95 / 106 | 51 / 58 | 9 / 17 |
| **Dam** Medium | **W14** alive / **W15** crowding | 271 | 381 | **387** | 122 / 141 | 64 / 93 | 9 / 17 |
| **Dam** Hard | **W14** alive / **W15** crowding | 275 | 393 | **428** | 165 / 167 | 76 / 95 | 9 / 17 |

**Skill & style note:** lower-skill car-focused players (`0.20 car`) let the biggest normal-round crowds pile up (median peak 302, max **428**) because fewer towers thin the back of the pack, while `tower` players build the most structures (15–17 in normal rounds, hitting the 35-tower cap by endless wave ~33).

### Weapon firing frequency (while carried)

Measured in active combat seconds (excluding between-wave breathers). The top 10 fastest-firing weapons plus all currently `Ready` weapons:

| Weapon | Kind | Ready | Avg fires/s | Peak 5 s rate | Peak 1 s |
|---|---|---|---:|---:|---:|
| `StormGrid` | Super | Plan | **2.12/s** | 4.00/s | 4/s |
| `GhostArmy` | Super | Plan | **1.60/s** | 2.20/s | 3/s |
| `GhostCars` | Weapon | Plan | **1.27/s** | 2.20/s | 3/s |
| `LaserHeadlights` | Weapon | Plan | **0.81/s** | 4.00/s | 4/s |
| `LightningLink` | Weapon | Plan | **0.69/s** | 2.00/s | 3/s |
| `FlamingoBlender` | Super | Plan | **0.52/s** | 4.00/s | 4/s |
| `CrabBombers` | Super | Plan | **0.44/s** | 1.40/s | 2/s |
| `SeagullSwarm` | Weapon | Plan | **0.37/s** | 2.00/s | 2/s |
| `SlipAndSlide` | Super | Plan | **0.37/s** | 2.00/s | 2/s |
| `MeteorShower` | Super | Plan | **0.36/s** | 1.00/s | 2/s |
| `MeteorLanding` | Weapon | Ready | **0.28/s** | 0.80/s | 2/s |
| `Tsunami` | Super | Ready | **0.27/s** | 1.40/s | 2/s |
| `Pinball` | Super | Ready | **0.27/s** | 1.60/s | 2/s |
| `CoconutMortar` | Weapon | Ready | **0.27/s** | 0.80/s | 2/s |
| `SharkPack` | Weapon | Ready | **0.21/s** | 2.00/s | 2/s |
| `BoomerangSurfboard` | Weapon | Ready | **0.21/s** | 1.00/s | 2/s |
| `BeachBall` | Weapon | Ready | **0.18/s** | 1.00/s | 2/s |
| `BubbleBlower` | Weapon | Ready | **0.17/s** | 1.00/s | 2/s |
| `PersonalWave` | Weapon | Ready | **0.13/s** | 0.80/s | 2/s |
| `RubberDuckArmy` | Weapon | Ready | **0.11/s** | 0.80/s | 2/s |
| `WhaleDrop` | Weapon | Ready | **0.10/s** | 0.60/s | 2/s |
| `Sharknado` | Super | Plan | **0.09/s** | 0.60/s | 2/s |

Note that `sim/game.mjs` runs at `DT = 0.25 s`, so weapons with short intervals + `FasterFiring` (like `StormGrid`, `LaserHeadlights`, `FlamingoBlender`) hit the 4/s simulation tick ceiling; in the real game at 60+ fps they can fire slightly faster still.

### Where the simulation knows less than the real game

- **Flying pieces, wipeout tumbles and bowling:** the sim applies damage and instant knockback along the road. In Unreal, beaten surfers fly through the air, bowl into neighbours (`AArsenal::MoveBowls`), play wipeout/trick animation clips, and spawn foam, confetti and bursts (`AFxField`).
- **Splashes, picture strips and GPU overdraw:** the sim has no rendering and does not track translucent quads. In the real game, heavy combat layers `AFxStrips` (splashes, explosions, fire, lightning — capped at 160 active strips and 150% screen cover) on top of `AFxField` (instanced balls, jets, bolts, rings, waves, snowmen) and `UPuffField` smoke/dust. Overdraw is often the GPU bottleneck in thick crowds.
- **Multi-piece weapon & tower visuals:** merged weapons spawn many animated props and round effects (`GhostArmy` six prams + babies + Babysitter, `StormGrid` up to 40 wool strands + LaserCat + plugged-in towers, `Sharknado` shark moat around the tank, `MeteorShower` falling coconuts + moon gravity). Thirty-five tier-6 towers each animate moving parts (`ATowerActor::Animate`), draw beams/bolts/tornadoes, and cast shadows.
- **3D terrain, water, plants, wildlife and physics:** the sim runs on a flat 2D road map with no Chaos car suspension, no camera frustum culling or LOD switches, no wind-animated foliage (`AArtInstances`), no ocean/lake wave shaders (`ASea`, `AWaterSkin`), and no birds/wildlife (`ABirds`, `AWildlife`).
- **Enemies not in `waves.csv` yet:**
  - Four modeled enemies exist in code (`NewerEnemies.cpp`) but are not in the wave tables yet: **Rubber surfer**, **Surfer leader** (carries a chest), **Surfer chain** (forms a ring around the car), and **Tough surfers** in gear.
  - Ten further planned enemies in [new-enemies.md](new-enemies.md) are not in `data/enemies.csv` or the sim yet (Beachcomber, Melon dad with flying melons, Worried mum, Cardboard sneak, Hitchhiker riding the car, Sandcastle builder spawning 12 extra small surfers, Balloon seller, Lullaby singer, Get-along twins with two bodies per pair, Tire roller).
- **Features only partially in the sim:**
  - **Endless reactions** ([endless.md](endless.md)) — 15 state-combo reactions with extra popups, meshes and AoE — are not in `sim/game.mjs` yet.
  - **Off-road roaming** (`CrowdWalk.cpp` / `FWalkGrid`) spreads surfers across open ground around towers, whereas the sim keeps most surfers on road splines.
  - **Merged towers** (`data/merged_towers.csv`) are mostly `Ready=False` and the sim brain rarely places adjacent pairs on the same group, so the sim saw at most 1 merged tower while real endless players can build several.
  - **Road items** ([road-items.md](road-items.md)) and **Max Volume** ([max-volume.md](max-volume.md)) are not in the sim loop yet.

---

## 2. The five fixed scenes

Each scene runs with a fixed seed, fixed car position/loop, fixed camera (`ARoundController::Watch`), **3 s warmup** (mesh preloading, settling, not measured) and **20 s measured** (~23 s per scene, **~2 minutes total** for all five including two level loads). Coast's three scenes run back-to-back first so the test only changes maps twice.

| # | Scene | Map | Seed | Surfers | Towers | Car loadout | What it isolates |
|---:|---|---|---:|---:|---:|---|---|
| 1 | `coast_wave` | Coast | 101 | **360** (W15 Hard mix + `BoardGiant`) | 12 (tier 6/2) | 6 weapons (incl. `Tsunami`, `Pinball`) + 3 effects | Fullest normal wave on Coast (sim peak: 366) |
| 2 | `towers_35` | Coast | 404 | **240** (spread across all 4 roads) | **35** (all squares, tier 6/2, all 5 ready kinds) | 1 (car parked) | All 35 finished towers visible and firing in one frame (endless cap) |
| 3 | `merged_crowd` | Coast | 505 | **450** (224 tight around car + `BoardGiant` + `SurfVan`) | 8 (tier 6/2 near Road 0) | **6 merged weapons** (`Tsunami`, `Pinball`, `StormGrid`, `GhostArmy`, `MeteorShower`, `Sharknado`) + 6 max effects | Worst endless combat: 6 merged weapons + round effects in a 220+ crowd |
| 4 | `redwater_wave` | Redwater | 202 | **400** (W14 Hard mix + `SharkRider`) | 12 (tier 6/2) | 6 weapons (incl. `Tsunami`, `Pinball`) + 3 effects | Fullest normal wave on Redwater (sim peak: 400) |
| 5 | `dam_wave` | Dam | 303 | **420** (W14/15 Hard mix + `SurferKing`) | 12 (tier 6/2) | 6 weapons (incl. `Tsunami`, `Pinball`) + 3 effects | Fullest normal wave on Dam (sim peak: 428 alive, 167 in view) |

If a map level (`Redwater` or `Dam`) is not cooked/built yet in a given build, that scene is cleanly marked `skipped: "map not built yet"` instead of failing.

### Four crowds: how many surfers and towers are possible

`crowd_400`, `crowd_700`, `crowd_1000` and `crowd_1500` are the Redwater scene with that many surfers and **45 finished towers**. Nothing else differs, so together they say what each surfer costs. They aren't part of `all`, so comparing versions takes as long as before and stays comparable.

```powershell
.\WipeoutBuggy.exe -SpeedTest=crowds -SpeedTag=crowds -SpeedSeconds=20 "-ExecCmds=t.MaxFPS 0, r.VSync 0"
```

### A crowd right around the car: what grows faster than its number

`packed_0`, `packed_100`, `packed_200` and `packed_400` are one late wave on the coast with 614 surfers, 30 towers and six super weapons. Only the number of surfers within 15 m of the car changes. Whoever dies or falls behind is put next to the car again, and they take so many hits that few die. So this is worse than a real wave, and good for finding what gets out of hand. `packed_200_chain` adds the Chain reaction, where beaten surfers explode. There, new surfers only come once the beaten ones are gone, as in a wave that really has 614. So fewer are alive than in the others.

```powershell
.\WipeoutBuggy.exe -SpeedTest=packed -SpeedTag=packed -SpeedSeconds=20 "-ExecCmds=t.MaxFPS 0, r.VSync 0"
```

### What every scene reports

Measured the same way as `ARoundTest::Crowd` (`FApp::GetDeltaTime()`, `GGameThreadTime`, `GRenderThreadTime`, `RHIGetGPUFrameCycles()`, plus `ACrowd::MoveMs` and `DrawMs`):

- **Total frame:** average FPS & ms, worst 1% FPS & ms (99th percentile), longest single frame ms.
- **Game thread:** average ms, worst 1% ms, longest single frame ms (plus `crowd_move_ms` / `crowd_draw_ms`).
- **Where the game thread's time goes:** `game_parts_ms` splits the average into 17 parts, such as the surfers walking, towers aiming, tower parts moving, weapons, shots, sounds, the minimap, the other screens and the car. `game_parts_slowest_1_ms` does the same for the slowest 1% of the frames alone, so it shows what makes them slow. `unreal_and_unnamed` is the rest. Both also stand in the log, the biggest part first. A new part only needs a line in `FrameCost.h` and a scope around the code.
- **Drawing (render thread):** average ms, worst 1% ms, longest single frame ms.
- **Graphics card (GPU):** average ms, worst 1% ms, longest single frame ms.

Results are written to `Saved/SpeedTests/<tag>.json` and printed to the log.

---

## 3. How to run it

### In the F1 test menu (while playing)

1. Press **F1** and open the **Speed test** page.
2. Press **Enter** on any of the five scenes — or **Run all 5 scenes (about 2 minutes)** — to run it immediately.
3. Progress and the finished numbers appear at the top of the screen, and each scene's line in the F1 menu keeps its last result (`avg fps`, `1% low`, `max ms`, `G / D / GPU ms`).
4. **Stop running test** cancels early and gives the car and camera back. **Seconds per scene** (default 20 s) and **Fixed test camera** (default On) are saved in `DrivingTune.json` and can be reset like any other F1 line. Automated `-SpeedTest=` runs ignore `DrivingTune.json`.

### From the command line (packaged build or editor)

Run all five scenes (~2 minutes):

```powershell
.\WipeoutBuggy.exe -RenderOffscreen -unattended -nosound -windowed -ResX=1280 -ResY=720 `
  -SpeedTest=all -SpeedTag=speed -Seed=1 "-ExecCmds=t.MaxFPS 0, r.VSync 0"
```

Run a subset of scenes (separated by `+`), or override the measured length per scene:

```powershell
.\WipeoutBuggy.exe -SpeedTest=coast_wave+towers_35+merged_crowd -SpeedTag=quick -SpeedSeconds=10
```

### Which models cost the most (also without a graphics card)

Add `-SpeedPieces` to see, model by model, how many are really shown, how many triangles they bring, how many shadow triangles, and how much of the picture they'd cover if nothing stood in front of them:

```powershell
.\WipeoutBuggy.exe -SpeedTest=merged_crowd -SpeedTag=pieces -SpeedPieces
```

It writes `Saved/SpeedTests/pieces-merged_crowd-pieces.csv`, the most triangles first. The map itself isn't in it, because Unreal picks its triangles by itself (Nanite). Don't compare frame rates from such a run, because the counting takes time.

For two pictures of the same moment, before and after a switch, add `-SpeedPieces -SpeedPicture=<file.png> -SpeedPair=LightShapes+LightTornado`. The world stops there, so nothing but the switch is different. It saves `<file>-LightShapes-0.png` and `-1.png` (the switch's first and second choice), and so on, and then closes the game.

### Which materials cost the most (also without a graphics card)

Add `-SpeedMaterials` for a table of every material in the picture: its kind (solid, holes, see-through), whether it's lit, how many steps its shaders take for a pixel, a point and the depth pass, how many pictures it reads, how many pieces wear it and how many triangles they have:

```powershell
.\WipeoutBuggy.exe -SpeedTest=merged_crowd -SpeedTag=mats -SpeedMaterials
```

It writes `Saved/SpeedTests/mats-merged_crowd-materials.csv` and `-material-kinds.csv`, the second summed up per parent material. The shader steps are only known where the editor is, so a packaged game leaves them at 0. In the editor's game a 0 means that shader wasn't made yet when the table was written, and a second run has it. Add `-SpeedMaterialPixels` to count how much of the picture each solid material really covers. That one needs the editor's game too (`UnrealEditor-Cmd ... -game`). The world stops for it, every piece is drawn as a number, and the game ends afterwards. The numbered picture is saved beside the tables.

To swap one material everywhere while the game runs, add `-SpeedSwap=<material>:<what>`, several joined with `+`:

```powershell
.\WipeoutBuggy.exe -SpeedTest=merged_crowd -SpeedTag=sea -SpeedSwap=M_Sea:plain+M_Disc:hide
```

`plain` is Unreal's plain grey paint, `hide` takes the pieces out of the picture, and a path such as `/Game/Art/Materials/M_PlainWater` puts that material on. A name fits the material itself and everything made from it. This works in a packaged game. Compare the graphics card's time and not the frame rate, because the swap looks through all pieces twice a second. [speed-materials.md](speed-materials.md) has the ranking for `merged_crowd` and the runs that prove it.

What it found on 24 December, with `LightShapes` off and on:

| `merged_crowd` | Unreal's own balls | Lighter balls |
|---|---:|---:|
| Triangles in the picture, without the map | 1,580,000 | 810,000 |
| Of that balls | 743,000 (about 770 balls) | 112,000 |

With `LightTornado` on as well, the towers' tornadoes are one piece each instead of 26 balls. What they'd cover together goes from about 6 whole pictures to about 2, and another 100,000 triangles go.

### What casts a shadow (also without a graphics card)

Add `-ShadowReport` for a list of everything that casts a shadow while the test runs. It writes `Saved/SpeedTests/<tag>-<scene>-shadows.csv`, the most draw orders first, with these columns next to the usual ones:

- **ShadowCache and MaterialsThatMove**: if a model's material moves its points, its shadow is drawn anew in every picture.
- **MovedComponents**: how many really changed their place since the picture before. **MarkedAsMoving**: how many groups Unreal treats that way anyway.
- **OrdersTooSmall**: already left out by Unreal (`r.Shadow.RadiusThreshold`). **OrdersTooSmallAlone**: only there because small parts lie in one group, and Unreal looks at the box around the whole group.

The log gets every light with it. `"-ShadowReportThen=r.MeshDrawCommands.LogDynamicInstancingStats 1"` also logs how many draw orders each step really gets, shadows included, after equal ones were joined. That's the exact number, `RHI/DrawCalls` isn't.

A second list, `<tag>-<scene>-drawn.csv`, has everything that was in the picture, with a shadow or not. **MotionOrdersThoughStill** counts what Unreal draws as moving although it stands still, like plants in the wind.

### Which thread really held up the slow pictures

Add `-ThreadWork` to measure how long the game, drawing and RHI threads really worked in each picture, by the processor's own clock per thread:

```
.\WipeoutBuggy.exe -SpeedTest=merged_crowd+towers_35+crowd_700 -SpeedTag=threads -ThreadWork "-ExecCmds=t.MaxFPS 0, r.VSync 0, r.ScreenPercentage 100"
```

The log gets a few lines per scene, starting with `ThreadWork`: median and slowest 1% of each thread, the ten slowest pictures, who held up the slowest 1%, and how much of the processor other programs used. `Saved/SpeedTests/<tag>-<scene>-threads.csv` has every picture.

- **Why not Unreal's own draw time (`draw_ms`)?** It's the whole picture minus the waiting that Unreal knows of. Waiting it doesn't know of, such as for helper tasks, or time in which another program had the core, counts as drawing. And if the known waiting adds up to more than the picture, it reports the whole picture. So a draw time as long as the picture proves nothing.
- **A thread held up a picture** if it worked for at least four fifths of it. If no thread did, they waited for the card, the driver, helper tasks or a free core.
- The three numbers of a picture belong to the same picture, but the game thread works on it a little earlier than the drawing thread.

### In `Build.ps1` / `Version.ps1` (automatic version comparison)

`Game/Tools/Version.ps1` now uses `-SpeedTest=all` in place of `-RoundTest=crowd`:

- `.\Build.ps1 -Package` (or `.\Build.ps1 -Check`) runs the old desktop build and the new build by turns (**2 turns each**, ~8 minutes total) with the player's own `GameUserSettings.ini` and uncapped FPS. `-NoSpeed` skips it.
- Each scene is compared separately and prints a warning (`SLOWER`) only when average FPS drops by **> 5%** or worst 1% FPS drops by **> 10%** **and** the drop exceeds the old version's own turn-to-turn spread.
- The first time a build with `-SpeedTest` runs against an older desktop version that did not have it yet, `Version.ps1` runs the new version once to verify no crash and save a baseline; comparison starts automatically on the next build.
- History is appended to `%LOCALAPPDATA%\WipeoutBuggy\Versions\speed-scenes.csv` (one row per scene with full game/draw/GPU splits) and `speed.csv` (one summary row per version).

### Reproducing the simulation numbers

```sh
WORKERS=3 nice -n 15 node sim/heaviest.mjs
```

### Bigger crowds: what's measured, and what isn't

Measured on 23 December 2026 with the game's real C++ on a small stand-in for Unreal, on a cloud computer. That covers the game's own calculation. **It doesn't cover Unreal's own work:** drawing, moving parts, ground traces, sounds, screens and the graphics card.

| Surfers, with 45 towers | Before | After |
|---:|---:|---:|
| 400 | 2.5 ms | 1.9 ms |
| 700 | 3.6 ms | 2.4 ms |
| 1,000 | 4.6 ms | 3.1 ms |
| 1,500 | 6.1 ms | 4.3 ms |

- **Nothing plays differently:** in six scenes on three maps and in one whole round on Redwater, the place, turn, health and mood of every surfer were the same as before, bit for bit.
- **On the PC,** the surfers took 1.3 of 10.4 ms with 403 alive and 12 towers, before this change. The other 9 ms aren't explained yet. The split above is there to find them.
- **The limit is now 700 at once** instead of 450, on the "Crowd" page as "Most surfers at once". That's a careful step, not a measured maximum. Going to 1,000 needs `-SpeedTest=crowds` on the PC first: 60 fps on average, and the slowest 1% clearly under 20 ms.

What changed: who stands where and how high the ground is are now looked up in flat lists instead of hash maps. A tower's hidden parts no longer turn. Dust and splashes go to the graphics card in one piece. At the tank there are eight rows instead of four, so big crowds don't stand inside each other.

### Code layout and minimal hooks

All new code lives in new files:
- `Game/Source/WipeoutBuggy/SpeedTest.h`
- `Game/Source/WipeoutBuggy/SpeedTest.cpp`
- `Game/Source/WipeoutBuggy/SpeedTestPage.cpp`
- `sim/heaviest.mjs`

Only three existing C++ files have 1-line hooks (`DriveGameMode.cpp`, `RoundController.cpp`, `TunePanel.cpp`), also saved standalone as [docs/speed-test/hooks.patch](speed-test/hooks.patch) in case they need to be applied on top of another branch.
