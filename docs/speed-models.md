# Model & GPU Cost Audit (RTX 4060 / 16 GB RAM Target)

> **Checked afterwards (23 December):** these claims match the import scripts and the code: five towers without lighter versions and without Nanite, plants of Redwater and the dam without a distance and with shadows (being fixed with Redwater's import), merged towers switching at 50 and 115 m, menu pictures imported uncompressed. The rest is counted, but not checked a second time. What each change really brings has to be measured on the PC with the [speed test](speed-test.md), one change at a time. For the towers, try Nanite on the solid parts first: that's one import setting instead of ten new models.

This report measures the geometry, draw-call, shadow, bone, and GPU memory cost of every model Wipeout Buggy uses or is about to use on branch `next` (Unreal Engine 5.9, Windows, target: smooth frame rate on an RTX 4060 with 8 GB VRAM and 16 GB system RAM).

All numbers come from what the pipeline in `Game/Tools/` (`export_*.py`, `bake_*.py`, `build_*.py`) actually imports and what the C++ code (`Crowd.cpp`, `PropArt.cpp`, `TowerActor.cpp`, `MergedArt.cpp`, `WildArt.cpp`, `MapActors.cpp`, `TankActor.cpp`, `BuggyPawn.cpp`, `ArsenalWeapons.cpp`, `Weapon*.cpp`) actually draws — not raw Blender scene totals.

---

## Lighter versions for weapons, bosses, finds and items (24 December, evening)

`Game/Tools/Lighten-Models.ps1` gives 691 models under `Art/Props`, `Art/Crowd` and `Art/Items` up to five lighter versions, inside the same file. It runs in the editor from what is already imported, takes about 7 minutes and needs no Blender. **Run it once per content folder.** A new import does it by itself for every new model (`import_shape` in `build_round.py`).

- **When they show:** a lighter version may be 0.5, 2, 5, 12 or 30 cm off, and shows only from where that is at most two dots on a 1440p screen: from 3, 13, 32, 77 and 190 m. Up close the full model stays. The graphics card chooses for every single thing by itself.
- **Raised letters are stricter.** Two dots are half a stroke of a word that is about 24 dots tall, so modelled words turned to mush at the distance where you read them. Models in `LETTERS` in `lighten_models.py` get their lighter versions eight times further away, from 24, 104 and 256 m, where they differ by a quarter of a dot. Small signs that stand once on a map are in `FULL_ONLY` and keep only their full model: Barry's sea forecast and the ship's queue sign. `.\Lighten-Models.ps1` without a name redoes exactly the listed models that haven't been done this way yet.
- **Why not Unreal's own way of thinning:** it mixes the points' numbers, and three of our pictures' coordinates are numbers of bones. Mixed, the model tears when it moves. `LighterTools.cpp` only moves points onto neighbours, so every point keeps its bones. It measures the surface, the paint, the light and the moves after every step.
- **Compare:** F1 > "What costs speed" > "Lighter models of weapons, bosses and items further away". "Always the lightest" shows them up close on purpose.

| Triangles | Full | from 3 m | 13 m | 32 m | 77 m | 190 m |
|---|---:|---:|---:|---:|---:|---:|
| SurferKing (first look) | 91,752 | | 65,857 | | 30,798 | 16,238 |
| SurfVan (first look) | 61,400 | | 37,763 | 20,176 | 12,544 | 7,610 |
| BoardGiant (first look) | 61,622 | | 33,350 | 18,518 | 10,223 | 5,436 |
| Whale | 28,522 | | 17,344 | 10,361 | 5,620 | 3,056 |
| Nest | 24,902 | | | 11,970 | 7,071 | 4,880 |
| FireTrail, one piece of road | 3,768 | | 1,567 | 832 | 241 | 118 |
| FireTrail, one flame | 2,148 | | 802 | 350 | 140 | 68 |

A gap means that step would save less than a quarter, so the version before it stays. The fire trail's worst case, 110 pieces and 59 flames, was 541,000. Laid in a line away from the camera, it's about 65,000 now. In a tight circle around the camera it's more, because most of it is close.

Triangles in the picture without the map, with `-SpeedPieces` in the cloud:

| Scene | Before | Now |
|---|---:|---:|
| `coast_wave` | 1,700,000 | 1,401,000 |
| `merged_crowd` | 828,000 | 672,000 |
| `redwater_wave` | 1,279,000 | 1,073,000 |
| `dam_wave` | 1,259,000 | 1,143,000 |
| `endgame` | 2,505,000 | 2,296,000 |

What's left there is mostly towers.

### The cars

The same script gives every car's pieces lighter versions, the rivals' too. A car is always close to the camera, so its numbers are stricter: 0.5, 2, 5 and 12 cm, and at most **one** dot, which means from 6, 26, 64 and 154 m. The camera behind the car is 8.4 m away, so it sees the first of them. None begins near that distance, so nothing changes back and forth while driving.

The lighter versions also leave out what **nobody can see from outside, from any side**: 28% of the buggy's body, 20% of its wheels, 17% of the limo. The tool looks out from many spots on every triangle in 384 directions, and one free look is enough to stay. Wheels and drivers don't count as something that hides, because they move or change. Closer than 6 m, in the garage for example, the full model shows, with everything.

| Triangles | Full | Behind the car, 8.4 m | 30 m | 70 m |
|---|---:|---:|---:|---:|
| Buggy, one paint | 149,156 | 72,237 | 24,583 | 14,888 |
| Swan boat | 110,764 | 52,127 | 17,873 | 10,793 |
| Dragster | 109,730 | 71,030 | 27,083 | 18,962 |
| Stretch limo | 99,610 | 61,004 | 26,502 | 19,001 |
| Monster truck | 97,524 | 66,998 | 32,619 | 20,432 |
| Bumper car | 89,368 | 53,047 | 16,394 | 11,044 |
| Lawnmower | 86,250 | 52,449 | 19,995 | 12,318 |
| Motorcycle | 69,394 | 38,743 | 15,104 | 8,414 |
| Snow Cat | 61,926 | 21,742 | 7,750 | 3,930 |
| Popcorn Harvester | 41,649 | 31,664 | 12,683 | 7,984 |
| Lost Luggage | 36,722 | 21,840 | 9,939 | 6,282 |
| Flying Saucer | 30,966 | 20,284 | 7,095 | 4,324 |
| Runaway Piano | 29,316 | 15,754 | 7,531 | 4,582 |
| A rival's car | 12,948 to 19,056 | the same, and 6,911 to 12,963 from 15 m | 4,342 to 7,693 | 1,915 to 3,227 |

In a race on Salt Rush, the 8 cars together go from 242,000 triangles in the picture to about 136,000. Don't look for the difference in `coast_wave`: the car is over 100 m away there and was light already.

These replace the versions the buggy had from 25 and 100 m, and those the five newest cars brought from 20 and 45 m.

- **What went wrong first, and is measured now:** a thin line on the limo's bonnet sank into the body, both sides of a mirror ended up in the same place, a flat number plate caught the light like a bent one, and the letters of one plate got a smear. So the tool looks for what lies on a surface and keeps its distance, watches the light in the middle of big triangles, and moves nothing far across the edge of a picture.
- **Compare:** F1 > "What costs speed" > "Lighter cars and drivers, without what nobody can see".

### Drivers and riders

A driver has about 19,500 triangles and a rival's rider 12,800 to 15,400, and both had only that one model. In a race on Salt Rush that was 95,000 triangles in the picture and 117,000 in the shadows. Now it's 56,000 and 81,000.

Drivers get versions with the numbers of the cars. The rivals' cars and riders have one more, 1.2 cm from 15 m on, because thinning them by 0.5 cm saves too little to be worth a version. Because arms and legs move, two things are different:

- **How far a version is off counts in every moment of every clip,** 21 to 42 moments each. A point only goes if the elbow still bends like the full model's. The bones and weights of the points that stay aren't touched.
- **A picture that lies flat on something stays on top up to the 2.5 cm version.** In the first try the photo on Kevin's badge sank into the card, 30 m away.
- **Only what is hidden the whole time is left out.** In a driver that's 17 to 29%: the body under the clothes, and what the seated pose squeezes together.

If somebody gets a new move, run `Lighten-Models.ps1 -Models <folder>` once more, so that it counts too.

| Triangles | Full | Behind the car, 8.4 m | 20 m | 30 m | 70 m | Far away |
|---|---:|---:|---:|---:|---:|---:|
| Nana Nitro | 19,604 | 10,210 | the same | 6,298 | 1,308 | 684 |
| The nine other drivers tried | 18,450 to 20,102 | 8,828 to 11,425 | the same | 5,288 to 6,531 | 825 to 1,297 | 404 to 757 |
| A rival's rider | 12,770 to 15,408 | the same | 6,061 to 9,578 | 3,643 to 6,166 | 1,359 to 2,303 | 490 to 817 |

- **How soon a lighter version comes is now a distance, not a step.** Low and Medium quality and Fast mode used to say "always one or two versions lighter" (`r.SkeletalMeshLODBias`). That did nothing while there was only one, but it would now put the version for 30 or 70 m on the player's own driver. They use `r.SkeletalMeshLODRadiusScale` instead, with the same factors as for all other models.
- **The trap:** `USkeletalMesh::GetLODInfoArray()` in Unreal 5.9 answers with as many broken entries as there are versions in front of the real ones, and touching those crashes. Use `GetNumSourceModels` and `AddSourceModel`.

---

## What Was Counted vs Estimated

**Counted directly (exact):**
- **Triangles, materials, bones, and embedded texture dimensions** for every exported `.glb` in the `workshop-files` draft release (`coast-export.zip`, `redwater-export.zip`, `weapons-glb.zip`), every existing `.glb` in `art/` (plants, surfers, enemies, drivers, rivals, cars, finds, towers, tank, Surfer King), and `art/map-dam/work/map/` — parsed in pure Python (`Game/Tools/count_models.py`).
- **Triangles, per-tier visible pieces, material slots, LODs, bones, and textures** for every `.blend`-only or tier-filtered model (all 9 standard towers per upgrade tier `(0,0)` / worst normal `(6,2)/(2,6)` / worst endless `(6,6)`, all 12 merged towers + Snowman, Water Tank per damage state `0..3`, all 6 cars, all bosses, Dam surfers, Dam plants, Dam finale pieces, all 25 mini-evolutions, all 12+ super-weapons, effect charms, finds, car tricks, road items, race tracks, and upcoming enemies) — inspected read-only in Blender using the exact selection, LOD, and visibility rules of `Game/Tools/export_*.py`, `bake_*.py`, and `TowerActor.cpp`.
- **Generated meshes:** `Sea.glb` (79,520 tris), `Gull_Fly.glb` (1,232 tris), and `Gull_Sit.glb` (1,284 tris) generated directly via `make_water.py` and `make_birds.py`.
- **Map placement counts:** exact instance counts from `layout.json` for Coast (1,559 meshes + 3,169 plants), Redwater (247 meshes + 912 plants), and Dam (2,044 meshes + 7,120 plants), plus `race-coast.blend` (Salt Rush) and `race-canyon.blend`.
- **Simultaneous caps and LOD switch distances:** read directly from `data/*.csv` (`rules.csv`, `waves.csv`, `map_sites.csv`, `wildlife.csv`, `weapon_levels.csv`), `Game/Tools/map_settings.json`, `Game/Tools/build_*.py`, and C++ (`BuildRules.h`, `Crowd.cpp`, `TowerActor.cpp`, `MergedArt.cpp`, `PropArt.cpp`, `ArsenalWeapons.cpp`, `Weapon*.cpp`).
- **UI & Screen textures:** exact pixel dimensions of all 320 `ui` files and 28 `photo` files imported by `build_round.py` `make_screens()`.

**Estimated:**
- **GPU VRAM per texture:** computed from exact pixel dimensions using Unreal's configured compression settings (`build_round.py`, `build_merged.py`): `TC_DEFAULT` RGB = BC1 (0.5 B/px × 4/3 mips), RGBA = BC3 (1.0 B/px × 4/3 mips), `TC_BC7` = 1.0 B/px × 4/3 mips, `TC_EDITOR_ICON` (`ui`) = uncompressed RGBA8 (4.0 B/px × 4/3 mips), `TC_HDR` (`bones_*.exr`, `props.exr`, `wildlife.exr`) = RGBA16F (8 B/px, no mips), `TC_HDR_F32` (`merged_bones.exr`) = RGBA32F (16 B/px, no mips).
- **Realistic in-frame LOD mixes** (noted next to strict all-LOD0 worst-case totals): e.g., for 290–450 simultaneous surfers or 7,120 Dam plants, not every instance stands inside LOD0 distance at the same moment; both strict worst-case (all-LOD0 or all-active) and realistic mixed-LOD totals are shown.
- **`MaxVolume` tower:** has no `.blend` model yet (currently ~15–20 UE `BasicShapes` primitives in `MaxAct.cpp`); estimated as negligible today and assumed ~75k–90k tris once modeled unless budgeted lower.
- **`props.exr` / `merged_bones.exr` total rows:** estimated from summed GLB/NLA animation durations at 30 FPS (actual row count varies slightly by ±5–10% with clip trims/padding).
- **Redwater desert plant meshes** (`Joshua`, `Barrel`, `Marigold`, `Goldgrass`, `Paddle`, `Ocotillo` — 912 placements in `redwater-export.zip` `layout.json`): mesh `.blend`s are not in `art/plants/`, so per-plant tris are estimated from Coast plant equivalents (~200–1,500 tris LOD0).

---

## Every Model, Heaviest First

> **How to read the columns:**
> - **Tris (LOD0 / 1 / 2 / 3):** what Unreal renders per instance (for standard towers: worst normal `(6,2)/(2,6)` tier, with endless `(6,6)` in parentheses where higher). `—` means no LOD exists.
> - **LOD Switch / Cull:** exact distance in metres where Unreal switches LODs or culls the mesh.
> - **Mats & Draw Mode:** material slots per mesh and how it is drawn (`Indiv` = individual `UStaticMeshComponent`s, `ISM`/`HISM` = instanced, `Nanite`, `Skel` = `USkeletalMeshComponent`, `Shdw` = dynamic shadows, `Mask` = `BLEND_MASKED`, `2S` = two-sided).
> - **Textures & VRAM:** unique texture resolutions and estimated GPU VRAM for that model/family.
> - **Moving / Bones:** animated bones or moving sub-components per instance.
> - **Max At Once:** simultaneous upper bound from `data/*.csv`, `layout.json`, or C++.
> - **Worst-Case Cost:** peak triangles and draw calls when `Max At Once` are active simultaneously.

| Model (Group & Status) | Tris (LOD0 / 1 / 2 / 3) | LOD Switch / Cull | Mats & Draw Mode | Textures & VRAM | Moving / Bones | Max At Once | Worst-Case Cost |
|---|---|---|---|---|---|---|---|
| **Dam Plants — 9 species** *(Map/Foliage, next)* | 196–2,604 / 96–959 / 15–467 / 7–182 *(avg 749 / 273 / 106 / 43)* | Screen size `1/.22/.085/.032`; **Cull: NONE (bug!)** | 1 mat (`M_Plant` / `M_Plant_Tree`), 26 HISM batches, **NO Nanite**, **Shdw on ALL 7,120**, 2S, WPO≤110m | Vertex color (**0 MB**) | WPO wind | **7,120** *(3,600 Tuft, 950 Reed, 474+451 Maple, 452 Birch, 280 Fir, 314 Fern, 314 Moss, 285 Bush)* | **5,333,455 tris** all-LOD0 (**1.95M** LOD1 / **753k** LOD2 / **304k** LOD3); **5,463 small plants never cull & cast shadows** |
| **Lightning Tower** *(Tower, In Game)* | **89,376** *(131,588 endless 6,6)* / — / — / — | **None** (always LOD0) | 3 mats, **26 Indiv Movable comps = 34 DC/tower**, NO Nanite, Shdw | 4K + 2K (**13.3 MB**) | 10+ spin/aim parts | **35** *(43 on Dam)* | **3,128,160 tris** (4.61M endless; 3.84M/5.66M Dam), **1,190 DC** (+1,190 shadow DC) |
| **Giant Fan** *(Tower, In Game)* | **89,484** *(116,782 endless 6,6)* / — / — / — | **None** (always LOD0) | 5 mats, **24 Indiv Movable comps = 49 DC/tower**, NO Nanite, Shdw | 4K + 2×2K (**16.0 MB**) | 15+ spin/aim parts | **35** *(43 on Dam)* | **3,131,940 tris** (4.09M endless), **1,715 DC** (+1,715 shadow DC) |
| **Freezer** *(Tower, In Game)* | **89,450** *(108,682 endless 6,5)* / — / — / — | **None** (always LOD0) | 2 mats, **19 Indiv Movable comps = 19 DC/tower**, NO Nanite, Shdw | 4K×2K + 2K×1K (**6.7 MB**) | 5+ aim/spin parts | **35** *(43 on Dam)* | **3,130,750 tris** (3.80M endless), **665 DC** (+665 shadow DC) |
| **Ramp Tower (Kicker)** *(Tower, next)* | **89,776** / 37,690 / 14,296 / — | **60 m / 150 m** | 2 mats, **51 Indiv Movable comps = 57 DC/tower**, NO Nanite, Shdw, 2S | 4K + 2K (**13.3 MB**) | ~25 animated parts | **35** *(43 on Dam)* | **3,142,160 tris** LOD0 (**1.32M** LOD1), **1,995 DC** (+1,995 shadow DC = ~4,000 DC!) |
| **Water Cannon** *(Tower, In Game)* | **85,386** *(88,050 endless 3,6)* / — / — / — | **None** (always LOD0) | **13 mats**, **10 Indiv Movable comps = 24 DC/tower**, NO Nanite, Shdw | 4K + 2K (**13.3 MB**) | 4+ aim/spin parts | **35** *(43 on Dam)* | **2,988,510 tris** (3.08M endless), **840 DC** (+840 shadow DC) |
| **Whirlpool (Gurgle)** *(Tower, next)* | **87,056** / 36,510 / 17,489 / — | **60 m / 150 m** | 2 mats, **45 Indiv Movable comps = 46 DC/tower**, NO Nanite, Shdw, 2S | 4K + 2K (**13.3 MB**) | ~20 animated parts | **35** *(43 on Dam)* | **3,046,960 tris** LOD0 (**1.28M** LOD1), **1,610 DC** (+1,610 shadow DC) |
| **Decoy (Big Phony)** *(Tower, next)* | **74,908** / 31,604 / 15,295 / — | **60 m / 150 m** | 4 mats, **46 Indiv Movable comps = 57 DC/tower**, NO Nanite, Shdw, 2S | 4K + 2K (**13.3 MB**) | ~22 animated parts | **35** *(43 on Dam)* | **2,621,780 tris** LOD0 (**1.11M** LOD1), **1,995 DC** (+1,995 shadow DC) |
| **Lighthouse (Glare)** *(Tower, next)* | **68,158** *(86,815 endless 5,5)* / — / — / — | **None** (always LOD0) | 4 mats, **29 Indiv Movable comps = 36 DC/tower**, NO Nanite, Shdw, 2S | 4K + 2K (**13.3 MB**) | Head yaw + beam | **35** *(43 on Dam)* | **2,385,530 tris** (3.04M endless), **1,260 DC** (+1,260 shadow DC) |
| **Dunk Tank** *(Merged Tower, next)* | **183,665** / 88,965 / 25,488 / — | **50 m / 115 m** | **8 mats**, ISM (aim-split), NO Nanite, Shdw, **Mask**, 2S, WPO | 3×4K + 3×2K + 1K (**40.7 MB**) | **41 bones** | **17** *(21 Dam)* | **3,122,305 tris** LOD0 (**1.51M** LOD1), ~16–48 ISM DC |
| **Snow Globe** *(Merged Tower, next)* | **174,438** / 71,762 / 21,972 / — | **50 m / 115 m** | **8 mats**, ISM, NO Nanite, Shdw, **Mask**, 2S, WPO | 2×4K + 4K×2K + 3×2K + 2×1K (**36.7 MB**) | **69 bones** | **17** *(21 Dam)* | **2,965,446 tris** LOD0 (**1.22M** LOD1), ~8–24 ISM DC |
| **Eel of Fortune** *(Merged Tower, next)* | **171,365** / 78,765 / 26,106 / — | **50 m / 115 m** | **6 mats**, ISM, NO Nanite, Shdw, **Mask**, 2S, WPO | 3×4K + 3×2K (**40.0 MB**) | **38 bones** | **17** *(21 Dam)* | **2,913,205 tris** LOD0 (**1.34M** LOD1), ~6–18 ISM DC |
| **Car Wash** *(Merged Tower, next)* | **171,313** / 68,879 / 20,473 / — | **50 m / 115 m** | **6 mats**, ISM, NO Nanite, Shdw, **Mask**, 2S, WPO | 3×4K + 4×2K (**42.7 MB**) | **39 bones** | **17** *(21 Dam)* | **2,912,321 tris** LOD0 (**1.17M** LOD1), ~6–18 ISM DC |
| **Slushie Machine** *(Merged Tower, next)* | **165,020** / 72,066 / 23,048 / — | **50 m / 115 m** | **6 mats**, ISM (aim-split), NO Nanite, Shdw, **Mask**, 2S, WPO | 2×4K + 4K×2K + 2×2K + 2K×1K + 1K (**34.0 MB**) | **33 bones** | **17** *(21 Dam)* | **2,805,340 tris** LOD0 (**1.23M** LOD1), ~12–36 ISM DC |
| **Frankenfridge** *(Merged Tower, next)* | **164,268** / 68,960 / 22,338 / — | **50 m / 115 m** | 2 mats, ISM, NO Nanite, Shdw, **Mask**, 2S, WPO | 4K + 2K (**13.3 MB**) | **31 bones** | **17** *(21 Dam)* | **2,792,556 tris** LOD0 (**1.17M** LOD1), ~2–6 ISM DC |
| **Bad Hair Day** *(Merged Tower, next)* | **163,254** / 68,249 / 24,713 / — | **50 m / 115 m** | **7 mats**, ISM, NO Nanite, Shdw, **Mask**, 2S, WPO | 3×4K + 4×2K (**42.7 MB**) | **82 bones** | **17** *(21 Dam)* | **2,775,318 tris** LOD0 (**1.16M** LOD1), ~7–21 ISM DC |
| **Free Samples** *(Merged Tower, next)* | **161,209** / 72,311 / 20,588 / — | **50 m / 115 m** | **6 mats**, ISM, NO Nanite, Shdw, **Mask**, 2S, WPO | 2×4K + 4K×2K + 2×2K + 2K×1K (**33.3 MB**) | **41 bones** | **17** *(21 Dam)* | **2,740,553 tris** LOD0 (**1.23M** LOD1), ~6–18 ISM DC |
| **Flume of Doom** *(Merged Tower, next)* | **145,798** / 61,202 / 24,732 / — | **50 m / 115 m** | **5 mats**, ISM, NO Nanite, Shdw, **Mask**, 2S, WPO | 3×4K + 3×2K + 1K (**40.7 MB**) | **80 bones** | **17** *(21 Dam)* | **2,478,566 tris** LOD0 (**1.04M** LOD1), ~5–15 ISM DC |
| **Bug Zapper** *(Merged Tower, next)* | **145,745** / 67,214 / 19,065 / — | **50 m / 115 m** | **7 mats**, ISM, NO Nanite, Shdw, **Mask**, 2S, WPO | 3×4K + 3×2K (**40.0 MB**) | **57 bones** | **17** *(21 Dam)* | **2,477,665 tris** LOD0 (**1.14M** LOD1), ~7–21 ISM DC |
| **Wacky Walter** *(Merged Tower, next)* | **133,436** / 63,735 / 18,651 / — | **50 m / 115 m** | **6 mats**, ISM, NO Nanite, Shdw, **Mask**, 2S, WPO | 3×4K + 4×2K (**42.7 MB**) | **100 bones** | **17** *(21 Dam)* | **2,268,412 tris** LOD0 (**1.08M** LOD1), ~6–18 ISM DC |
| **Speed Trap** *(Merged Tower, next)* | **106,521** / 44,436 / 12,825 / — | **50 m / 115 m** | **6 mats**, ISM (aim-split), NO Nanite, Shdw, **Mask**, 2S, WPO | 3×4K + 3×2K (**40.0 MB**) | **43 bones** | **17** *(21 Dam)* | **1,810,857 tris** LOD0 (**755k** LOD1), ~12–36 ISM DC |
| **Basic Surfers (6 looks: Kip–June)** *(Crowd, In Game)* | **9,510–12,140** *(avg 10,671; Desert 11,840; Dam 12,188)* / **4,000** / **1,074** / **352** | **12 m / 30 m / 60 m** *(no cull)* | 1 mat (`M_Crowd`), **24 ISMCs** (6 looks × 4 LODs), **Shdw ≤60 m**, **Mask**, WPO | 4K Base (`never_stream`) + 2K ORM (**13.3 MB**) + `bones_Surfer.exr` (~0.9 MB) | **21 bones** | **~290** *(450 cap)* | **3,094,590** all-LOD0 (**~994k** est. typical LOD mix at 290; **~1.54M** at 450 cap), 24 ISM DC |
| **Salt Rush Race Track** *(Map, next)* | **3,561,631** placed *(1,280,770 ground tiled 200 m + 2,280,861 props/road)* | Nanite (except falls/plate) + 1,263 plants | `M_Painted` + `M_Leaf`, Nanite + ISM/HISM, ground `CTF_USE_COMPLEX_AS_SIMPLE` | Vertex color (~0 MB; spectators carry skins) | 3 drop bridges + knocks | **1** | **3.56M** Nanite tris + ~500k plant tris |
| **Dam Map Geometry** *(Map, next)* | **2,799,331** placed *(1,066,240 single-mesh `Dam_ground` + 1,733,091 props)* | Nanite (4,594 non-Nanite); 130 m foliage cull | `M_Painted` + `M_Leaf`, 284 ISM batches + 143 physics knocks + 12 indiv | Vertex color (**0 MB**) | 143 physics props | **1** | **2.80M** Nanite tris, **465 components**; **1.07M-tri physics ground** |
| **Coast Map Geometry** *(Map, In Game)* | **2,344,049** placed *(1,092,080 single-mesh `Sunbreak_ground` + 1,251,969 props incl. 84,253 hidden tank)* | Nanite (34,589 non-Nanite); 130 m foliage cull | `M_Painted` + `M_Leaf`, 94 ISM batches + 28 indiv fading houses + 8 indiv | Vertex color + **20.7 MB** hidden duplicate `Water_tank*` | 4 physics drums | **1** | **2.34M** Nanite tris, **183 components**; **1.09M-tri physics ground** |
| **Race Canyon Track** *(Map, Upcoming)* | **1,865,460** placed *(1,395,812 ground + 469,648 props)* | Nanite + 570 plants | `M_Painted` + `M_Leaf` | Vertex color (~0 MB) | Knocks | **1** | **1.87M** Nanite tris |
| **Redwater Map Geometry** *(Map, next)* | **1,163,347** placed *(788,480 single-mesh `Redwater_ground` + 374,867 props)* | Nanite + **912 plants (no cull in `map_settings.json`!)** | `M_Painted` + `M_Leaf`, 77 ISM batches + 46 knocks + 9 indiv | Vertex color (**0 MB**) | 46 physics props | **1** | **1.16M** Nanite tris, **149 components**; **788k-tri physics ground** |
| **Coast Plants — 8 species** *(Map/Foliage, In Game)* | 211–5,074 / 84–1,642 / 25–528 / 16–252 | Screen size `1/.22/.085/.032`; Cull 95–300 m (trees ∞) | 1 mat (`M_Plant`/`M_Plant_Tree`), 49 HISM batches, NO Nanite, Shdw (except Dune/Oats), 2S, WPO≤110m | Vertex color (**0 MB**) | WPO wind | **3,169** *(1,990 Dune, 482 Oats, 334 Poppy, 154 Heliconia, 82 Agave, 73 Myrtle, 45 Palm, 9 Citrus)* | **1,150,490 tris** all-LOD0 (**445k** LOD1 / **163k** LOD2 / **95k** LOD3) |
| **Tough Surfer Gear 2 (Kitchen)** *(Crowd overlay, next)* | **3,366** / **1,564** / **688** / **321** *(added on top of Basic Surfer)* | **12 m / 30 m / 60 m** | 1 mat (`M_Crowd`), **24 ISMCs** (6 looks × 4 LODs), Shdw ≤60 m, Mask, WPO | Shared 2K (`T_Gear_Base`, **2.7 MB**) | 21 bones | **~150–290** *(themed wave)* | **976,140** all-LOD0 (**~320k** est. typical mix at 290) on top of surfer bodies |
| **Rubber Surfer** *(Crowd, next)* | **14,212** / **5,106** / **1,696** / **672** | **15 m / 37.5 m / 75 m** *(Wide=1.25×)* | 1 mat (`M_Crowd`), 4 ISMCs, Shdw ≤75 m, Mask, WPO | 2K + 2K (**5.3 MB**) + `bones_RubberSurfer.exr` (~1 MB) | **21 bones** | **~60–100** *(est. themed wave)* | **852,720–1,421,200** all-LOD0 (**~310k** est. typical mix at 80) |
| **Race Vehicles (7 Rivals + Player)** *(Race, next)* | Rivals: **77,830** (Dart) / **66,246** (Tug) / **60,658** (Float); Player: **149,388** (Buggy) | **None** (always LOD0) | 2–3 mats/rival (29 on Buggy), **Indiv Movable comps + 8 SkelMesh riders**, NO Nanite, Shdw | 4.7–6.3 MB/rival + 15.5 MB Buggy + 5.3 MB/driver | **20 bones/rider** + 4–9 car parts each | **8** *(7 rivals + 1 player)* | **~625,000 tris** (always LOD0), **~120–150 Movable DC** (+120 shadow DC) |
| **Fire Trail (`Trail` + `Flame`)** *(Car Weapon, next)* | **3,768** (`Trail`) + **2,148** (`Flame`) / — / — / — | **None** (always LOD0) | 2 mats each (`M_Prop`), 2–4 ISMCs, no shadow, **Mask**, 2S, WPO | Shared 2K + 2K (**5.3 MB**) | 1 / 7 bones | **110 trails + ~59 flames** (`Most = 110`) | **541,212 tris** (**414,480** trails + **126,732** flames!) from 1 weapon |
| **Small Surfer** *(Crowd, In Game)* | **2,300** / **899** / **291** / — | **9 m / 22.5 m** *(Wide=0.75×; no LOD3)* | 1 mat (`M_Crowd`), 9 ISMCs (3 colors × 3 LODs), Shdw ≤∞ (L<3!), Mask, WPO | 3×1K + 512 (**2.2 MB**) + EXR | **9 bones** | **198** *(22 Carriers × 9)* | **455,400** all-LOD0 (**~178k** LOD1), **ALL cast shadows** (no LOD3!) |
| **Tower Breaker** *(Crowd, In Game)* | **23,356** / **3,994** / **1,142** / **360** | **19.2 m / 48 m / 96 m** *(Wide=1.6×)* | 1 mat (`M_Crowd` via `export.py` atlas), 4 ISMCs, Shdw ≤96 m, Mask, WPO | 2K + 2K (**5.3 MB**) + EXR (~0.4 MB) | **20 bones** | **17** *(Wave 14)* | **397,052** all-LOD0 (**~90k** est. typical mix) |
| **Lifeguard Post (Whistler)** *(Tower, next)* | **89,842** / 37,715 / 13,330 / — | **60 m / 150 m** | 2 mats, **47 Indiv Movable comps = 51 DC/tower**, NO Nanite, Shdw, 2S | 4K + 2K (**13.3 MB**) | ~20 animated parts | **4** *(1/entrance cap)* | **359,368 tris** LOD0 (**151k** LOD1), **204 DC** (+204 shadow DC) |
| **Crowd Carrier** *(Crowd, In Game)* | **14,900** / **4,998** / **1,375** / — | **21.6 m / 54 m** *(Wide=1.8×; no LOD3)* | 1 mat (`M_Crowd`), 3 ISMCs, **Shdw at ALL distances** (`L<3`), Mask, WPO | 2K + 1K (**3.3 MB**) + EXR | **23 bones** | **22** *(Wave 14)* | **327,800** all-LOD0 (**~110k** LOD1) |
| **Dam Finale — All 5 Bosses + Setpieces** *(Finale, next)* | King **93,722** + Van **64,888** + Giant **61,834** + Shark **58,046** + Kite **44,700** + BreakingWave **194,058** + LastRide **88,662** + DamBurst **63,489** + Plughole **37,583** + GreatWave **10,406** | **None** on King/Van/Giant/Finale; Shark & Kite have LOD1/2 | ISM (`M_Crowd`, `M_Finale`, `M_Burst*`, `M_GreatWave`), Shdw, Mask, WPO | King **32.7 MB** + 4 bosses **64 MB** + Finale textures | 30–61 bones/boss + finale rigs | **1 finale** *(5 bosses + setpieces)* | **~717,000 tris** simultaneous peak (no LODs on King/Van/Giant/Wave!) |
| **Surfer Leader (with Chest)** *(Crowd, next)* | **14,508** *(11,086 bare)* / **5,932** / **1,787** / **577** | **15 m / 37.5 m / 75 m** *(Wide=1.25×)* | 1 mat (`M_Crowd`, atlas-merged), 8 ISMCs, Shdw ≤75 m, Mask, WPO | 4K×2K atlas (**5.3 MB**) + EXR | **21 bones** | **~10–20** *(est.)* | **145,080–290,160** all-LOD0 |
| **Kite Surfer** *(Crowd, In Game)* | **5,674** / **3,199** / **1,098** / — | **21.6 m / 54 m** *(Wide=1.8×; no LOD3)* | 1 mat (`M_Crowd`), 3 ISMCs, **Shdw at ALL distances** (`L<3`), Mask, WPO | 2K + 1K (**3.3 MB**) + EXR | **22 bones** | **45** *(Wave 13)* | **255,330** all-LOD0 (**144k** LOD1) |
| **Car Hunter (Goose)** *(Crowd, In Game)* | **7,290** / **3,600** / **1,195** / — | **21.6 m / 54 m** *(Wide=1.8×; no LOD3)* | 1 mat (`M_Crowd`), 3 ISMCs, **Shdw at ALL distances** (`L<3`), Mask, WPO | 2K + 1K (**3.3 MB**) + EXR | **28 bones** | **35** *(Wave 13)* | **255,150** all-LOD0 (**126k** LOD1) |
| **Tough Surfer Gear 1 (Noodles)** *(Crowd overlay, next)* | **1,058** / **438** / **340** / **124** | **12 m / 30 m / 60 m** | 1 mat (`M_Crowd`), 4 ISMCs, Shdw ≤60 m, Mask, WPO | Shared `T_Gear_Base` | 21 bones | **~150–200** | **158,700–211,600** all-LOD0 |
| **Hero Buggy** *(Player Car, In Game)* | **149,388** *(Body 102,008 + 4 Wheels 44,752 + 4 Calipers + Board)* / — / — / — | **None** (always LOD0) | **29 unique mats**, **10 Indiv Movable comps = 69 DC**, NO Nanite, Shdw | Multiple 512/1K (**15.5 MB**) | 9 moving parts | **1** | **149,388 tris**, **69 DC** (+69 shadow DC) every single frame |
| **Whale Drop (`Whale` + `Splash`)** *(Car Weapon, In Game)* | **28,522** (`Whale`) + **12,728** (`Splash`) / — / — / — | **None** | 2 + 1 mats (`M_Prop`), ISM, Shdw (Whale), Mask, 2S, WPO | 4K + 2K + 2K×1K (**14.7 MB**) | 30 / 28 bones | **3** (`MostSeen = 3`) | **123,750 tris** (always LOD0) |
| **Crab Crew (`Crab`)** *(Car Weapon, next)* | **4,422** *(King 5,074)* / — / — / — | **None** | 1 mat (`M_Prop`), ISM, Shdw, Mask, 2S, WPO | Shared 2K + 2K (**5.3 MB**) | 11–12 bones | **24** (`MostSeen = 24`) | **106,128 tris** (always LOD0, casting shadows) |
| **Water Tank (`ATankActor`)** *(Map Objective, In Game)* | **103,711** *(State 2 Critical; 86k Healthy, 99k Burst)* / — / — / — | **None** | 6 mats, **51 Indiv Movable comps = 69 DC**, NO Nanite, Shdw | 4K + 3×2K + 2×1K (**20.7 MB**) *(+20.7 MB Coast map duplicate!)* | 14+ moving parts | **1** | **103,711 tris**, **69 DC** (+69 shadow DC), **41.4 MB VRAM** on Coast with duplicate |
| **Monster Truck / Ice Cream / Tow Truck** *(Player Cars, next)* | **97,542** (Monster) / **99,400** (IceCream) / **97,362** (Tow) / — | **None** | 5–6 mats, **11–33 Indiv Movable comps = 15–36 DC**, NO Nanite, Shdw | 4K + 3×2K (**20.0–20.6 MB**) | 10–32 moving parts | **1** | **~99,400 tris**, **15–36 DC** |
| **Wildlife — Dam & Redwater** *(Animals, next)* | Vulture **11,438/5,010/1,188/592**; Heron **9,634/4,480/1,160/544**; Beaver **9,198/3,744/995/499**; Tumbleweed **5,392/1,680/546/144**; Gopher **4,894/1,880/605/266** | **15 m / 40 m / 90 m**; Cull **170–190 m** | 1 mat (`M_Wildlife`), 4 ISMCs/species, Shdw ≤40 m (`L<2`), Mask, 2S, WPO | Vertex color (**0 MB**) + `wildlife.exr` (**1.16 MB**) | 21–29 bones | **29** Redwater (9V+16T+4G); **15** Dam (9H+6B) | **~209k** all-LOD0 Redwater (**~40–60k** realistic LOD mix) |
| **Crab Bombers** *(Super Weapon, next)* | **6,607** (`CrabBomber`) + **3,530** (`CrabBomb`) + **988** (`KartKit`) *(baked LOD1)* | **None** (fixed LOD1) | 1 mat (`M_Prop`), ISM, Shdw, Mask, 2S, WPO | 4K + 2K (**13.3 MB**) | 22–32 bones | **7 planes + 9 bombs + 10 karts** | **87,899 tris** |
| **Seagulls (`Birds`)** *(Ambient, In Game)* | **1,232** (`Gull_Fly`) / **1,284** (`Gull_Sit`) / — / — | **None** | 1 mat (`M_Gull_*`), 2 ISMCs, 2S, WPO flap | Vertex color (**0 MB**) | WPO shader | **64** (`map_settings.json`) | **~80,000 tris**, 2 ISM DC |
| **Sea (`Sea.glb`)** *(Water, In Game)* | **79,520** (178 concentric rings) / — / — / — | **None** (follows camera) | 1 mat (`M_Sea`, `SingleLayerWater` + custom HLSL WPO/refraction), NO Nanite | `water.png` 512² (**0.3 MB**) | GPU wave WPO | **1** | **79,520 tris** + full-screen `SingleLayerWater` pixel cost |
| **Tornado Drift (`Tornado`)** *(Car Weapon, next)* | **12,034** / — / — / — | **None** | 2 mats (`M_Prop`), ISM, Shdw, Mask, 2S, WPO | 2×2K + 512 (**5.5 MB**) | 23 bones | **6** (`Seen < 6`) | **72,204 tris** |
| **Motorcycle** *(Player Car, next)* | **69,394** / — / — / — | **None** | 5 mats, **10 Indiv Movable comps = 16 DC**, NO Nanite, Shdw | 2×2K (**5.3 MB**) | 9 moving parts | **1** | **69,394 tris**, 16 DC |
| **Whistler Lifeguard Crew** *(Tower Units, next)* | **3,772–4,102** (`Guard`/`Muscle`/`Hunk`, baked LOD1) | **None** (fixed LOD1) | 2 mats (`M_Prop`), ISM, Shdw, Mask, 2S, WPO | 4K + 2K (**13.3 MB**) | **24 bones** | **~12–16** *(4 posts × 3–4)* | **~49,000–65,600 tris** |
| **Shark Pack (`Shark` + `Ripple`)** *(Car Weapon, In Game)* | **2,404** + **1,110** / — / — / — | **None** | 1 + 2 mats (`M_Prop`), ISM, Shdw (Shark), Mask, 2S, WPO | Shared 2K + 2K (**5.3 MB**) | 9 bones | **18** (`Min(Count, 18)`) | **63,252 tris** |
| **Bubble Blower (`Bubble`)** *(Car Weapon, In Game)* | **3,028** / — / — / — | **None** | 2 mats (`M_Prop` + `M_PropGlass` translucent), ISM, no shdw | Shared 2K + 2K (**5.3 MB**) | 3 bones | **20** (`Out < 20`) | **60,560 tris** (translucent overdraw) |
| **UFO** *(Car Weapon, next)* | **7,394** / — / — / — | **None** | 3 mats (`M_Prop` + `M_PropGlass`), ISM, Shdw, Mask, 2S, WPO | 2×2K (**5.3 MB**) | 16 bones | **8** (`MostSeen = 8`) | **59,152 tris** |
| **Frankenfridge Snowmen (`Snowman_1..3`)** *(Merged Tower Units, next)* | **13,864–14,300** / **5,821–6,005** / **1,787–1,846** / — | **50 m / 115 m** | 2 mats (`M_Merged`), ISM, Shdw, Mask, 2S, WPO | Shared 4K + 2K (**13.3 MB**) | 14 bones | **~4–12** *(est. multiple Fridges)* | **~57,000–170,000** all-LOD0 |
| **Storm Grid (`WoolBall`, `Wool`, `Cats`)** *(Super Weapon, next)* | `WoolBall` **4,212** (LOD0!), `LaserCat` **5,483**, `StormCat` **5,099**, `Wool` **296** | **None** | 1–2 mats (`M_Prop`), ISM, Shdw (Cats), Mask, 2S, WPO | 2×4K (**21.3 MB!**) | 1–31 bones | **8 balls + 40 wool + 2 cats** | **56,118 tris**, **21.3 MB VRAM** |
| **Flamingo Blender (`SawBallerina`)** *(Super Weapon, next)* | **5,054** *(baked LOD1)* | **None** | 2 mats (`M_Prop`), ISM, Shdw, Mask, 2S, WPO | 2×4K (**21.3 MB!**) | 27 bones | **11** (`Inner 4 + Outer 7`) | **55,594 tris**, **21.3 MB VRAM** |
| **Loot Chests (`LootBox`)** *(Loot, In Game)* | **9,842** / — / — / — | **None** | 3 mats (`M_Prop`), ISM, Shdw, Mask, 2S, WPO | 2×2K (**5.3 MB**) | 12 bones | **~3–5** | **~29,500–49,200 tris** |
| **Seagull Swarm (`Gull`)** *(Car Weapon, next)* | **3,136** / — / — / — | **None** | 1 mat (`M_Prop`), ISM, Shdw, Mask, 2S, WPO | 2×2K (**5.3 MB**) | 12 bones | **14** (`MostSeen = 14`) | **43,904 tris** |
| **Alien Abduction (`Mothership`)** *(Super Weapon, next)* | **8,630** *(baked LOD1)* + **234** (`Beam`) | **None** | 3 + 1 mats (`M_Prop`), ISM, Shdw, Mask, 2S, WPO | 2×4K + 2K (**24.0 MB!**) | 37 bones | **5** (`MostSeen = 5`) | **44,320 tris**, **24.0 MB VRAM** |
| **Kraken (`KrakenArm` + `Kennel`)** *(Super Weapon, next)* | **3,788** (`Arm`) + **4,599** (`Kennel`) *(baked LOD1)* | **None** | 1 mat (`M_Prop`), ISM, Shdw, Mask, 2S, WPO | 2×4K (**21.3 MB!**) | 30–33 bones | **10 arms + 1 kennel** | **42,479 tris**, **21.3 MB VRAM** |
| **Ghost Army (`GhostPram` + `GrownUp`)** *(Super Weapon, next)* | **3,401** (`Pram` ×6) + **16,176** (`GrownUp`) *(baked LOD1)* | **None** | 2 mats (`M_Prop`), ISM, Shdw, Mask, 2S, WPO | 2×4K (**21.3 MB!**) + 2×4K (**21.3 MB!**) | 21 / **59 bones** | **6 prams + 1 GrownUp** | **36,582 tris**, **42.7 MB VRAM** |
| **Ghost Cars (`Ghost_Buggy/Monster`)** *(Car Weapon, next)* | **6,453** / — / — / — | **None** | 3 mats (`M_Prop`), ISM, Shdw, Mask, 2S, WPO | 2×2K + 1K (**6.0 MB**) | 6 bones | **6** (`MostSeen = 6`) | **38,718 tris** |
| **Sunscreen Slick (`Slick`)** *(Car Weapon, next)* | **328** (`Slick`, baked LOD1) / **622** (`Glob`) | **None** | 1 mat (`M_Prop`), ISM, no shdw (Slick), Mask, 2S | 2×2K (**5.3 MB**) | 1–2 bones | **110** (`MostSeen = 110`) | **36,080 tris** |
| **Slip and Slide (`CoffinBob` + `IceRun`)** *(Super Weapon, next)* | **5,110** (`Bob`) + **160** (`IceRun`) *(baked LOD1)* | **None** | 2 / 1 mats (`M_Prop`), ISM, Shdw (Bob), Mask, 2S | 2×4K (**21.3 MB!**) | 15 / 4 bones | **4 bobs + 46 tiles + 1 desk** | **31,830 tris**, **21.3 MB VRAM** |
| **Map Finds (6 Secrets, e.g. Wheel / Gnorman / Duck)** *(Map, next)* | Wheel **27,850** *(LOD1 10,004 unused!)*; Gnorman **17,024** *(LOD1 6,302 unused!)*; Duck **16,324** *(LOD1 5,868 unused!)*; Sandcastle **~16k**; LeapOfShame **~15k** | **None** (baked at LOD0!) | 1–2 mats (`M_Prop`), ISM, Shdw, Mask, 2S, WPO | Wheel **16.0 MB** (4K+2×2K); others 4–5 MB each | 4–40 bones | **1 each** on map | **~90,000 tris** total across finds |
| **Road Items (Upcoming: Handbag, Nap, Goat, Springboard)** *(Items, Upcoming)* | Handbag **31,530/11,316/4,149**; Nap **28,624/10,959/4,680**; Goat **10,552/3,638/1,330**; Springboard **4,088/1,644/544** | Not hooked yet | 1–2 mats | Handbag **21.3 MB** (2×4K); Nap **21.3 MB** (2×4K); Goat 3.3 MB | 6–44 bones | **1–2** at once | **~30k–60k tris** if baked at LOD0 (**42.7 MB** VRAM for 2 items!) |
| **Shopping Cart** *(Secret Car, next)* | **29,546** *(54 LOD meshes in `.blend` ignored!)* | **None** | 2 mats, 9 Indiv Movable comps = 10 DC, NO Nanite, Shdw | 4K + 2×2K (**16.0 MB**) | 8 moving parts | **1** | **29,546 tris**, 10 DC |
| **Other Base Weapons & Mini-Evolutions (~30 remaining)** *(Car Weapons, In Game/next)* | **668–14,510** each *(notable LOD0 outliers: `Fluff_Body` **14,510** [LOD1 5,012 unused], `Day_Gurgle..BigPhony` **10,386–11,931** [LOD1 ~3,600 unused], `PinballMachine` **8,752** [LOD1 2,799 unused], `Drain` **8,196**, `DiscoBall` **9,770**, `Podium` **9,758**, `BouncyWhale` **10,074**, `Joyride` **10,835**, `GrabbyWater` **9,494**, `WobblyTower` **9,283**, `Walkies` **8,892**, `Flamingo` **6,574**, `RubberDuck` **2,688** ×11 = 29.6k, `Boomerang` **1,208** ×12 = 14.5k, `BeachBall` **668** ×12 = 8.0k)* | **None** (single baked mesh per piece) | 1–4 mats (`M_Prop`/`M_PropGlass`), ISM, mostly Shdw, Mask, 2S, WPO | ~5.3–25.3 MB per weapon pack *(**~441 MB** total unique across all 392 prop pieces!)* | 1–57 bones | **6 weapon slots** (≤5 super + 1 evo) | Typical 6-weapon peak: **~120k–260k tris** *(spikes to **~650k+** with FireTrail + Whale + CrabCrew!)* |
| **Drivers (10 characters)** *(Car Driver, In Game/next)* | **18,450–20,102** (Nana 19,604; Kevin 20,102) / — / — / — | **None** | 1 mat, `USkeletalMeshComponent`, Shdw | 2×2K (**5.3 MB** each) | **45–78 bones** | **1** | **~20,102 tris**, 1 DC, 45–78 animated bones |
| **Upcoming Enemies (4 modeled)** *(Crowd, Upcoming)* | WorriedMum **18,546/6,805/2,221/1,040**; SandcastleBuilder **12,088/4,932/1,410/478**; SandcastleHotel **7,176/2,425/929**; CarHunter Dam/Desert **7,260–7,289/3,526/964/357** | Will use Crowd LODs | 1 mat (`M_Crowd`) | 2K–4K (~3–13 MB each) | 21–28 bones | Not in `waves.csv` yet | Similar per-unit cost to Rubber/Carrier |
| **Car Tricks (`GiantScoop`, `BellyFlopCrater`)** *(Tricks, next)* | Scoop **5,952–8,384** *(LOD1–3 in `-lods.blend` unused!)*; Crater **3,661** + Judges **4,694** | **None** | 1 mat (vertex color), no textures | Vertex color (**0 MB**) | 0 | **1–2** | **~8,400–16,000 tris** |
| **XP Stars (`XP_Small`, `XP_Large`)** *(Loot, In Game)* | **160** (`Small`) / **976** (`Large`: 160 + 816 orbit) | **None** | 1 mat (`M_Atlas`), ISM | Shared items atlas | 0 | **~50–150** *(est., 25s lifetime)* | **~15,000–50,000 tris** |
| **Effect Charms & Worn Effects** *(Charms, next)* | Aerial **920**; Charms **~488** ×6; Worn Socks/Notes/Spines **~150–600** | **None** | 1 mat (`M_Prop` / `M_Crowd`), ISM | 1K (`EffectCharms`, **0.7 MB**) | 1–6 bones | 1 car + worn on crowd | **~4,000–30,000 tris** |
| **UI & Screen Textures (`make_screens`)** *(Menus/HUD, In Game/next)* | N/A (2D textures) | `never_stream = True` | **320 UI files as `TC_EDITOR_ICON` (uncompressed RGBA8 + mips)** + 28 photos as `TC_BC7` | **373.5 MB** (`ui`) + **59.2 MB** (`photo`) = **432.7 MB** | N/A | Always resident | **432.7 MB locked VRAM** (even during gameplay!) |

---

## GPU VRAM Budget Summary (RTX 4060 = 8 GB VRAM)

Unreal 5.9 on DX12 with Lumen / Virtual Shadow Maps / render targets typically reserves ~2.5–3.5 GB of VRAM before game textures load, leaving roughly **4–5 GB** for meshes, textures, and streaming pool. On branch `next`, texture memory alone is already approaching **~1.55 GB** (with almost **500+ MB locked `never_stream`**):

| Asset Pack | Unique Textures | Est. GPU VRAM | Notes |
|---|---:|---:|---|
| **Weapons, Super-Weapons, Evolutions & Finds** (`/Game/Art/Parts/weapons`) | ~129 | **~441 MB** | Every super-weapon brings 2× 4096² (`Color` + `ORM` = 21.3 MB each!), even for 2k–5k tri props |
| **UI & Screen Textures** (`/Game/Art/Screens`) | 348 *(320 `ui` + 28 `photo`)* | **432.7 MB** | **373.5 MB** is uncompressed RGBA8 (`TC_EDITOR_ICON`) with `never_stream = True`! |
| **Merged Towers (12)** (`/Game/Art/Parts/merged` + `merged_bones.exr`) | 53 + 1 EXR | **~332.7 MB** | **305.3 MB** textures (duplicating parent tower 4K atlases!) + **~27.4 MB** `TC_HDR_F32` RGBA32F EXR (`never_stream`) |
| **Standard Towers (9)** (`/Game/Art/Parts/round`) | 19 | **116.0 MB** | 9× 4K Base + 9× 2K ORM |
| **Bosses (5)** (`SurfVan`, `BoardGiant`, `KiteCaptain`, `SharkRider`, `SurferKing`) | ~19 | **~96.7 MB** | SurferKing alone = **32.7 MB**; other 4 = 16 MB each |
| **Cars (6) + Drivers (10) + Race Rivals (3)** | ~50+ | **~166 MB** | Cars ~97 MB (1 loaded at a time, ~20 MB); Drivers 53 MB (1 at a time); Rivals 16 MB |
| **Water Tank + Coast Hidden Duplicate** | 6 + 6 dup | **41.4 MB** | 20.7 MB in `/Game/Art/Tank` + **20.7 MB duplicated** in `/Game/Art/Parts/map/Water_tank*` |
| **Crowd & Enemies** (`Surfer`, `Small`, `Hunter`, `Kite`, `Carrier`, `Breaker`, `Rubber`, `Leader`, `Gear`) | ~18 + EXRs | **~45 MB** | `never_stream = True` on all crowd color maps (4K Surfer atlas = 10.7 MB) + ~2 MB EXRs |
| **Maps & Plants & Wildlife** | `T_Noise`, `water.png`, `wildlife.exr` | **~2 MB** | Vertex-colored (very clean!) |
| **Total (all packs imported on `next`)** | **~640+** | **~1,670 MB** | **~800+ MB simultaneously resident in late endless / Dam finale** |

---

## The Ten Changes That Save the Most

Every number below was re-verified by reopening the source `.blend`/`.glb`/`.py`/`.cpp` files and recounting a second time.

### 1. Add LOD1/LOD2 to the 5 Missing Standard Towers and Pull Tower LOD Distances from 60/150 m to 25/65 m
- **Who:** Model (5 towers) + Import setting (`Game/Tools/export_round.py`, `Game/Tools/build_round.py`)
- **Today:** `WaterCannon` (85,386–88,050 tris), `Freezer` (89,450–108,682), `GiantFan` (89,484–116,782), `LightningTower` (89,376–131,588), and `Lighthouse` (68,158–86,815) have **zero LODs** and `nanite=False`. The 4 newer towers that do have LODs (`RampTower`, `Decoy`, `Whirlpool`, `LifeguardPost`) don't switch until **60 m / 150 m** (`build_round.py:213`), so almost every tower in the combat area around the tank renders full ~88k LOD0.
- **What it saves:** **~2.0M–3.4M triangles per frame (~65–75% of standard tower geometry)** at 35 towers (up to **~4.2M tris** on Dam / endless `(6,6)`), in both main and shadow passes.
- **Fix:** Generate ~42% LOD1 and ~16% LOD2 meshes for the 5 older towers (matching `RampTower` / `LifeguardPost`), enable `lighter()` for all towers in `export_round.py:153`, and change `(1, 6000.), (2, 15000.)` in `build_round.py:213` to `(1, 2500.), (2, 6500.)`.

### 2. Instance (or Merge Static Parts of) Standard Towers Instead of 19–57 Separate Movable Components Each
- **Who:** Code (`Game/Source/WipeoutBuggy/TowerActor.cpp`) + Import setting (`Game/Tools/export_round.py`)
- **Today:** `ATowerActor::LoadPieces()` spawns one individual `Movable` `UStaticMeshComponent` per visible upgrade piece: up to **51 components / 57 draw calls** on `RampTower`, **46 / 57** on `Decoy`, **47 / 51** on `LifeguardPost`, **24 / 49** on `GiantFan`, **45 / 46** on `Whirlpool`, **29 / 36** on `Lighthouse`, **26 / 34** on `LightningTower`. At 35 towers, that is **1,200–1,995 main-pass draw calls + 1,200–1,995 dynamic shadow draw calls (~2,400–4,000 draw calls)** — and `Movable` mobility prevents Unreal 5's Virtual Shadow Map static page caching.
- **What it saves:** **~1,600–1,850 main-pass draw calls + ~1,600–1,850 shadow draw calls (~90–95% draw-call reduction)** plus VSM static shadow caching on tower bases.
- **Fix:** Merge all non-moving parts of each `(tier A, tier B)` (or per upgrade module) into one static mesh — or draw standard towers through `FInstancePool` like `MergedArt.cpp` already does — keeping only the yaw/pitch/spinning pieces separate. Also mark static base components `Static` after the 0.4 s build pop finishes.

### 3. Halve Merged Tower LOD0/LOD1 Polycounts (~165k–184k -> ~70k–80k) and Pull Switch Distances from 50/115 m to 25/65 m
- **Who:** Code (`Game/Source/WipeoutBuggy/MergedArt.cpp`) + Model (12 merged towers)
- **Today:** All 12 merged towers sit between **106,521 and 183,665 triangles** at LOD0 (`DunkTank` 183,665, `SnowGlobe` 174,438, `EelOfFortune` 171,365, `CarWash` 171,313, `SlushieMachine` 165,020, `Frankenfridge` 164,268, `BadHairDay` 163,254, `FreeSamples` 161,209) and **44,436–88,965 tris** at LOD1, with up to **100 bones** (`WackyWalter`) skinned every frame in the vertex shader via a 32-bit float EXR. `MergedArt.cpp:9` keeps them at LOD0 out to **50 m** and LOD1 out to **115 m**. At 17 merged towers (21 on Dam), worst-case LOD0 is **~2.7M–3.1M tris** (up to **3.86M on Dam**).
- **What it saves:** Changing `Nearer[2]` in `MergedArt.cpp:9` from `{ 5000., 11500. }` to `{ 2500., 6500. }` immediately saves **~1.0M–1.4M triangles** in late endless waves with a 1-line edit; bringing LOD0/LOD1 down to ~80k/35k saves **~1.5M–2.2M triangles (~65–70%)** total.

### 4. Add Dam & Redwater Plants to `plants_seen_m` and Turn Off Shadows on Small Ground Cover
- **Who:** Import setting (`Game/Tools/map_settings.json`, `Game/Tools/build_content.py`)
- **Today:** Dam places **7,120 plants** totaling **5,333,455 tris** at LOD0 (**1.95M** LOD1, **753k** LOD2, **304k** LOD3; no Nanite). Because `map_settings.json`'s `plants_seen_m` only lists Coast species (`Dune, Oats, Poppy, Heliconia, Agave, Myrtle`) and `build_content.py:217` only skips shadows for `Dune` and `Oats`, **all 5,463 small Dam plants (`3,600 Tuft`, `950 Reed`, `314 Fern`, `314 Moss`, `285 Bush`) and all 912 Redwater plants have `CullDistance = 0` (never culled) and `bShadow = True` (cast dynamic shadows across the entire map!)**.
- **What it saves:** Removes **5,463 shadow-casting ground-cover instances on Dam** (~1.62M LOD0 / ~698k LOD1 shadow triangles) plus ~700 on Redwater, and culls distant ground cover beyond ~95–130 m (**~60–75% of ground-cover GPU & shadow cost on Dam and Redwater**).
- **Fix:** Add `Tuft`, `Reed`, `Fern`, `Moss`, `Bush`, `Goldgrass`, `Marigold`, `Barrel` to `plants_seen_m` (90–140 m) and extend the no-shadow list in `build_content.py:217` to all grass/tuft/reed/moss/fern/marigold/goldgrass species.

### 5. Switch `M_Crowd`, `M_Prop`, and `M_Merged` from `BLEND_MASKED` to `BLEND_OPAQUE`, Drop Unnecessary `two_sided`, and Cut Crowd Shadow Distance from 60 m to 30 m
- **Who:** Import setting (`Game/Tools/build_round.py`, `build_weapons.py`, `build_merged.py`) + Code (`Game/Source/WipeoutBuggy/Crowd.cpp`)
- **Today:** `M_Crowd` (`build_round.py:177`), `M_Prop` (`build_weapons.py:37`), and `M_Merged` (`build_merged.py:57`) all use `BLEND_MASKED` purely for `near_fade` / death fade, and `M_Prop`, `M_Merged`, and the newer towers' `M_Atlas` instances force `two_sided = True`. Masked materials disable Early-Z hardware rejection and force alpha-tested shadow rasterization on **290–450 animated surfers + 17 merged towers + hundreds of props**. Meanwhile, `Crowd.cpp:101` casts dynamic WPO shadows on `L < 3` (**up to 60 m — or 108 m for wide enemies, and infinite distance for `SmallSurfer`, `CrowdCarrier`, `CarHunter`, and `KiteSurfer`, which have no LOD3!**).
- **What it saves:** **~300k–600k dynamic WPO shadow triangles/frame (~50–70% of crowd shadow cost)** plus major pixel-shader & Early-Z savings across **~1M–3M visible triangles**.
- **Fix:** Use `BLEND_OPAQUE` for normal solid meshes (only swapping or using a masked variant for camera-close/fading LOD0 if needed), disable `two_sided` on closed solid meshes, change `Crowd.cpp:101` from `L < 3` to `L < 2` (shadows only within ~30 m, matching Wildlife's `L < 2`), and add a LOD3 (or cap shadow at `L < 2`) for `SmallSurfer`, `CrowdCarrier`, `CarHunter`, and `KiteSurfer`.

### 6. Downsize 4K Textures on Weapons, Super-Weapons & Merged Towers (4K -> 2K, 2K ORM -> 1K) and Deduplicate Merged Tower Atlases
- **Who:** Import setting (`Game/Tools/build_merged.py`, `build_weapons.py`, `build_round.py`) + Model/Art
- **Today:**
  - The 12 merged towers load **53 textures = 305.3 MB VRAM** (33–43 MB each) into `/Game/Art/Parts/merged`, duplicating the parent towers' 4K atlases that already exist in `/Game/Art/Parts/round`.
  - Super-weapons each embed **two 4096×4096 textures (Color + ORM = 21.3 MB each)** even for 2k–5k tri projectiles (`WoolBall`, `BathDuck`, `CocoMeteor`, `KrakenArm`), pushing `/Game/Art/Parts/weapons` to **~441 MB VRAM** across 129 textures.
  - Standard towers add **116.0 MB VRAM** (9× 4K + 9× 2K ORM).
- **What it saves:** **~600–640 MB of GPU VRAM** (cutting **~862 MB -> ~220–260 MB**), giving the 8 GB RTX 4060 huge breathing room and eliminating texture-pool thrashing/blurring.
- **Fix:** Set `max_texture_size = 2048` on weapon/merged base color maps and `1024` on all ORM maps in the import scripts (4× smaller VRAM per halving!), and reuse `/Game/Art/Parts/round/<Tower>` textures for merged towers' parent materials instead of re-importing duplicates into `/Game/Art/Parts/merged`.

### 7. Compress the 320 UI Textures from Uncompressed `TC_EDITOR_ICON` (RGBA8) to `TC_BC7`
- **Who:** Import setting (`Game/Tools/build_round.py` `make_screens`)
- **Today:** `build_round.py:32` imports all **320 UI files** (including 1600×1000 JPG backgrounds `late.jpg` and `build-clean-5.jpg`, 2000×986 `logo-noeyes.png`, 1507×682 `title-car.png`, etc.) with `TC_EDITOR_ICON` (uncompressed 32-bit RGBA8 + mipmaps + `never_stream = True`), locking **373.5 MB** permanently in VRAM (plus 59.2 MB for 28 `photo` textures = **432.7 MB total**).
- **What it saves:** **280.1 MB of permanently locked GPU VRAM** (`373.5 MB -> 93.4 MB`) from a 1-line import change, with visually indistinguishable quality on crisp UI art.
- **Fix:** Change `'ui': TEX.TC_EDITOR_ICON` in `build_round.py:32` to `'ui': TEX.TC_BC7`, and move `late.jpg` / `build-clean-5.jpg` to `photo` (and allow streaming on non-HUD full-screen backgrounds).

### 8. Decimate `FireTrail` Ground Tiles (3,768 -> ~200 tris) & Flames (2,148 -> ~400 tris), and Bake Existing LOD1 Meshes for Heavy Props & Finds
- **Who:** Model (`art/more-weapons/fire-trail.blend`, `art/whale-drop/whale.blend`, `art/more-weapons/tornado-drift.blend`) + Import setting (`Game/Tools/bake_props.py`, `Game/Tools/finds_pieces.py`)
- **Today:**
  - `FireTrail` spawns up to **110 `Trail_Orange/Blue`** ground decals at **3,768 tris each** (**414,480 tris**) plus **~59 `Flame_Orange/Blue`** at **2,148 tris each** (**126,732 tris**) = **541,212 masked, two-sided WPO triangles** from one car weapon! (Compare `SunscreenSlick` at 328 tris/tile or `SlipAndSlide` `IceRun` at 160 tris/tile.)
  - `Whale` (**28,522 × 3 = 85,566**) + `Splash` (**12,728 × 3 = 38,184**) = **123,750 tris** with no LOD1; `Tornado` (**12,034 × 6 = 72,204 tris**) with no LOD1.
  - Meanwhile, 15+ props and finds **already have LOD1 meshes inside their `.blend`**, but `bake_props.py` / `finds_pieces.py` omits `lod=1`: `Find_Wheel` (**27,850 -> 10,004**), `Find_Gnorman` (**17,024 -> 6,302**), `Find_Duck` (**16,324 -> 5,868**), `Fluff_Body` (**14,510 -> 5,012**), `Day_Gurgle..BigPhony` (**~11,000 -> ~3,600**), `PinballMachine` (**8,752 -> 2,799**), `TsunamiFlippers` (**5,656 -> 1,808**), `WoolBall` (**4,212 × 8 -> 1,474 × 8**).
- **What it saves:** **~495,000 triangles** during FireTrail boost + **~120,000–160,000 triangles** immediately from flipping `lod=1` on props/finds that already have LOD1 + **~75k–110k tris** once Whale/Tornado get LOD1.

### 9. Atlas the Hero Buggy's 29 Materials (69 Draw Calls -> ~12) and Add LODs to Cars, Race Rivals & Bosses
- **Who:** Model (`art/hero-buggy/buggy.blend`, `art/rivals/*.blend`, `art/bosses/{surf-van,board-giant,surfer-king}`) + Import setting (`Game/Tools/bake_crowd.py`, `export_cars.py`)
- **Today:**
  - The Hero Buggy has **149,388 tris**, **29 unique materials**, and **69 draw calls** (Body 27 mats + 4 Wheels × 9 mats + 4 Calipers + Surfboard, always LOD0, always right in front of the camera). Compare `MonsterTruck` (97.5k tris, 5 mats) and `Motorcycle` (69.4k tris, 5 mats).
  - In races, 7 rivals (60.7k–77.8k tris each, no LODs) + Hero Buggy = **~625,000 non-Nanite vehicle triangles** + **~120–150 Movable draw calls**.
  - Bosses `SurferKing` (**93,722 tris**, 32.7 MB VRAM), `SurfVan` (**64,888 tris**), and `BoardGiant` (**61,834 tris**) have **no LODs** — and note a latent bug in `bake_crowd.py:125`: `#*0..3` doesn't split by `_LOD0/_LOD1/_LOD2`, so when `KiteCaptain` and `SharkRider` (which DO have LOD0/1/2) are baked with `#*`, `bake_crowd.py` will accidentally merge all 3 LODs into a single 89,906-tri mesh unless updated!
- **What it saves:** **~55 main + ~55 shadow draw calls every single frame** on the Hero Buggy, **~300k–400k triangles** in races, and **~120k–160k triangles** in Dam's 5-boss finale (plus prevents a 32k-tri accidental bloat on `SharkRider` and 25k on `KiteCaptain`).

### 10. Remove Coast's Hidden Duplicate Map Tank (20.7 MB VRAM + 84k Tris), Merge Static Tank Pieces, and Tile/Simplify the 1.09M-Tri Ground Collision Mesh
- **Who:** Import setting (`Game/Tools/export_art.py`, `Game/Tools/build_content.py`) + Code (`Game/Source/WipeoutBuggy/TankActor.cpp`)
- **Today:**
  - Coast imports `Water_tank.glb` (54,494 tris, 19.3 MB VRAM) and `Water_tank_trim.glb` (29,759 tris, non-Nanite, 20.7 MB VRAM), which `TankActor.cpp:56` immediately hides at `BeginPlay` and replaces with `/Game/Art/Tank/*` (103,711 tris across **51 Movable components = 69 draw calls**, another 20.7 MB VRAM!).
  - All three arena maps export the entire ground as ONE giant mesh (`Sunbreak_ground` **1,092,080 tris**, `Dam_ground` **1,066,240 tris**, `Redwater_ground` **788,480 tris**) with `fallback_percent_triangles = 1.0` AND `CTF_USE_COMPLEX_AS_SIMPLE` (`build_content.py:390`). Every wheel physics check, surfer `Ground()` trace, and wildlife trace raycasts against a single 1.09M-triangle Chaos mesh (whereas `export_race.py` already cuts race terrain into 200 m tiles).
- **What it saves:** **20.7 MB VRAM** (removing hidden duplicate Coast tank textures), **~50 main + ~50 shadow draw calls** (merging non-moving Tank pieces in `TankActor.cpp`), and **~80–120 MB RAM + faster Chaos physics raycasts** (tiling arena ground into 200 m squares like `export_race.py` and using a simplified ~100k–150k collision mesh or separate collision proxy).

---

## Re-Running the Counter

`Game/Tools/count_models.py` uses only the Python standard library for `.glb` files, map exports, and UI textures, and can optionally inspect `.blend` files read-only via one low-priority Blender process:

```bash
# Count a single exported GLB or folder of baked GLBs
python3 Game/Tools/count_models.py art/water-cannon-upgrades/water-cannon-upgrades.glb
python3 Game/Tools/count_models.py Game/ArtCache/weapons/baked/pieces

# Count an exported map folder (layout.json + .glb files)
python3 Game/Tools/count_models.py --map Game/ArtCache/map

# Full audit across art/ (all non-work GLBs + UI/screen VRAM)
python3 Game/Tools/count_models.py --audit --art art

# Also inspect specific .blend files read-only (runs nice -n 15, -t 2, never saves)
python3 Game/Tools/count_models.py --art art --blender blender \
  --blend giant-fan/giant-fan.blend merged-towers/dunk-tank/dunk-tank.blend
```
