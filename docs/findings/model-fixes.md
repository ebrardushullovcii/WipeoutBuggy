# Main Game Job #8: Five Model Fixes & Seven-Track Crossing-Road Audit

- **Branch:** `vm/model-fixes`
- **Base commit:** `66e7260bd` (`origin/next`)
- **Commits on branch:**
  - `7dbeac62f` (merged from `origin/vm/model-fixes`): `Game/Tools/fork_planks.py` + `export_race.py` / `stretch_race.py`, Down the Drain `Express Shipping • boardwalk` arrows (`art/race-drain/look/roads.py`, `drain-look.blend`), Ship deck compass (`art/map-ship/source/dress_deck.py`, `map-ship.blend`), Corn `Gate • Barn Dance` back lettering (`art/map-corn/look/county.py`, `corn-look.blend`).
  - `b5502c0a` (merged at `38592f530`): Direct lift of `Needle Pier • boardwalk` (and matching deck arrows/stringers in `Needle Pier • bents`) inside `art/race-coast/race-coast.blend` so the source `.blend` itself has zero crossing triangles against `Salt road • -037`, plus same-camera before/after renders.
  - This commit: Before/after same-camera renders for Down the Drain, Ship compass, and Corn gate, and the calculated 7-track crossing-roads report below.
- **Collision:** Untouched on every model. Only visible geometry was changed.

---

## 1. Before & After Pictures (Same Camera, Cycles + OpenImageDenoise)

### 1a. Salt Rush — `Needle Pier • boardwalk` vs `Salt road • -037` (`art/race-coast/race-coast.blend`)

At both ends of `Needle Pier • boardwalk` (fork `X = 124–135 m`, buried up to **39.4 cm**; join `X = 226–238 m`, buried up to **40.9 cm**), the banked outer edge of `Salt road • -037` rose above the flat shortcut planks. Lifting `Needle Pier • boardwalk` (and the deck-top arrows/stringers of `Needle Pier • bents`) with a smooth C2 envelope tapering to `0.000 m` at `X = 96 m` and `X = 265 m` (max grade 3.40%) raised every crossing plank to `>= +6.2 cm` (`+3.5 cm` target envelope) above the road and dropped BVH triangle overlaps from **96** to **0**. On exported/stretched long tracks, `Game/Tools/fork_planks.py` (from `7dbeac62f`) enforces the same `>= 3 cm` clearance automatically.

| Fork (`X ≈ 124–135 m`) — Before | Fork (`X ≈ 124–135 m`) — After |
|---|---|
| ![Salt Rush Needle Pier fork before](model-fixes/step1_salt_fork_before.jpg) | ![Salt Rush Needle Pier fork after](model-fixes/step1_salt_fork_after.jpg) |

| Join (`X ≈ 226–238 m`) — Before | Join (`X ≈ 226–238 m`) — After |
|---|---|
| ![Salt Rush Needle Pier join before](model-fixes/step1_salt_join_before.jpg) | ![Salt Rush Needle Pier join after](model-fixes/step1_salt_join_after.jpg) |

---

### 1b. Down the Drain — Container-Roof Arrows (`art/race-drain/look/drain-look.blend`, `roads.py`)

`Express Shipping • boardwalk` previously placed arrows starting at `a = 9 m` (on the flared entry/exit ramps where container widths fan out) using single long quads (`v0..v1`) at `h = 0.03 / 0.04 m`, which bent crookedly and cut through hops on the stretched track. In `7dbeac62f` (`roads.py:138–140`), arrows now run from `51 m` to `D1 - 51 m` (clear of the flared ends), are subdivided into `4 × 6` short quads along `vs = np.linspace(v0, v1, 5)`, and sit at `h = 0.045 / 0.065 m`.

| Before (`origin/next`) | After (`7dbeac62f`) |
|---|---|
| ![Down the Drain container arrows before](model-fixes/step3_drain_before.jpg) | ![Down the Drain container arrows after](model-fixes/step3_drain_after.jpg) |

---

### 1c. Ship Defense Map — Deck Compass (`art/map-ship/map-ship.blend`, `dress_deck.py`)

Around the tank plinth at `(0, 0)`, the 16 compass points previously began at radius `17.6 m` with narrow `0.6–0.9 m` bases and no inner ring, leaving thin disconnected splinters floating around the tank base. In `7dbeac62f` (`dress_deck.py:22–25`), an inner navy ring (`r = 17.1–17.8 m`, layer 2) anchors wider, color-coded compass points (`r = 24.3 / 22.6 / 20.2 m`, `w = 2.9 / 2.1 / 1.0 m`) reaching cleanly toward the outer teal ring.

| Before (`origin/next`) | After (`7dbeac62f`) |
|---|---|
| ![Ship compass before](model-fixes/step4_ship_compass_before.jpg) | ![Ship compass after](model-fixes/step4_ship_compass_after.jpg) |

---

### 1d. Corn Defense Map — Blank Red Sign (`art/map-corn/corn-look.blend`, `county.py`)

The back face (`local -X`, visible when looking back toward `Gate • Barn Dance` at `(205, 179, 8.82)`) of the red Barn Dance gate had no lettering. In `7dbeac62f` (`county.py:81`), `NO BARN BACK HERE` was added in cream `BowlbyOne-Regular` across the red barn gable.

| Before (`origin/next`) | After (`7dbeac62f`) |
|---|---|
| ![Corn red gate before](model-fixes/step5_corn_gate_before.jpg) | ![Corn red gate after](model-fixes/step5_corn_gate_after.jpg) |

---

## 2. Calculated Crossing Road Surfaces Across All Seven Long Tracks

Computed directly from the `.blend` meshes using Blender `BVHTree.overlap` (triangulated world-space meshes across collection `02` drivable surfaces plus drivable bridges/decks in `04`) paired with a `1.0 m × 1.0 m` vertical ray-cast grid within `|dz| < 1.5 m` (filtering out stacked bridges separated by `>= 1.5 m` vertically).

Coordinates are Blender world metres (`X`, `Y`, `Z`).

| Track & File | Surface A <-> Surface B | BVH Overlap Tris | `dz = A.z - B.z` (m) | Crossing / Penetration Region (`X`, `Y`, `Z`) | Notes |
|---|---|---:|---|---|---|
| **1. Salt Rush** (`art/race-coast/race-coast.blend`) | `Salt road • -037` <-> `Needle Pier • boardwalk` *(BEFORE fix)* | 96 | `[-0.244, +0.409]` | Fork: `X=[124,135]`, `Y=[-9.7,-3.0]`, `Z≈8.8` (boardwalk `-39.4 cm`); Join: `X=[226,238]`, `Y=[-9.7,-3.5]`, `Z≈8.8` (boardwalk `-40.9 cm`) | **FIXED** in `b5502c0a` (`0` overlap tris, min clearance `+6.2 cm` at crossings) & covered by `fork_planks.py` on stretch/export. |
| **1. Salt Rush** *(AFTER fix)* | *(all 12 surfaces in `02`)* | **0** | — | None | Clean (`Flume Nine • boardwalk` also has 0 crossings). |
| **2. Redwater / Pipe Dream** (`art/race-canyon/race-canyon.blend`) | *(all 15 surfaces in `02`)* | **0** | — | None | Clean. |
| **3. Down the Drain** (`race-drain.blend` & `look/drain-look.blend`) | `Carpool Lane • boardwalk` <-> `Flood • 0311` | 561 (look) / 633 (base) | `[-1.390, +1.466]` (look) | `X=[351.4,570.4]`, `Y=[-56.9,-11.9]`, `Z≈63.0–64.5` | Slip-road shortcut emerging through main road edge (`fork_planks.py` keeps overlap tidy on export/stretch). |
| **3. Down the Drain** (`drain-look.blend` & `race-drain.blend`) | `Express Shipping • boardwalk` <-> `Packed sand • 1507` | 91 (look) / 52 (base) | `[-0.262, +0.009]` (look) | `X=[1012.0,1224.0]`, `Y=[124.5,168.5]`, `Z≈7.7–7.9` | Slip-road shortcut tucked below main road at both flares, emerging at the kerb (`fork_planks.py` handles export/stretch). |
| **3. Down the Drain** (`drain-look.blend` & `race-drain.blend`) | `Aqueduct • bricks` / `Aqueduct • rim` <-> `Flood • 0793` | 281 (bricks) / 652 (rim) | `[-0.935, +0.088]` (bricks) / `[-0.176, +0.878]` (rim) | `X=[759.6,848.8]`, `Y=[119.7,211.0]`, `Z≈42.0–42.8` | Aqueduct masonry/rims intersect edge of the flood sheet along the aqueduct span (4 brick grid cells poke up to `+8.8 cm`). |
| **4. Abandon Ship** (`art/race-ship/race-ship.blend`) | `Packed road • 0000` <-> `Room Service • boardwalk` | 151 | `[-0.250, +1.260]` | `X=[109.0,228.0]`, `Y=[-10.0,4.0]`, `Z≈28.4–29.3` (road rises up to `+1.26 m` over boardwalk; boardwalk rises `+25 cm` at `X=[78,261]`) | **Real road-vs-shortcut crossing** (handled on export/stretch by `fork_planks.py`). |
| **4. Abandon Ship** (`art/race-ship/race-ship.blend`) | `Packed road • 0362` <-> `Adjoining Rooms • boardwalk` | 239 | `[-0.136, +0.888]` | `X=[209.0,338.0]`, `Y=[-220.0,-200.0]`, `Z≈25.7–25.9` (road rises up to `+88.8 cm` over boardwalk) | **Real road-vs-shortcut crossing** (handled on export/stretch by `fork_planks.py`). |
| **4. Abandon Ship** (`art/race-ship/race-ship.blend`) | `Packed road • 0000` <-> `Upper decks • floor 1` & `floor 2` | 205 / 335 | `[-0.138, +1.464]` / `[-0.073, +0.638]` | `X=[107.0,231.0]`, `Y=[-34.8,11.2]`, `Z≈27.2–28.1` | Road edges dip `7–14 cm` below deck floor panels at 22 grid cells (`Runout 2 • wings` also dips `-2.7 cm` at `X=[144,151], Y=-237`). |
| **4. Abandon Ship** (`art/race-ship/race-ship.blend`) | `Packed road • 0362` <-> `Upper decks • floor 2` & `floor 3` | 229 / 175 | `[-0.178, +1.089]` / `[-0.123, +1.104]` | `X=[205.0,313.0]`, `Y=[-198.5,-182.5]`, `Z≈24.2–24.5` | Road edges dip `12–18 cm` below deck floor panels at 27 grid cells. |
| **5. Short Cut** (`art/race-corn/race-corn-look.blend`) | `Packed sand • 0000` <-> `Straight Through • boardwalk` | 481 | `[-0.130, +0.060]` | `X=[244.7,403.7]`, `Y=[-11.0,11.0]`, `Z≈15.70` | **Real road-vs-shortcut crossing** (`-13.0 cm` to `+6.0 cm` at fork/join; `fork_planks.py` handles export/stretch). |
| **5. Short Cut** (`art/race-corn/race-corn-look.blend`) | `Packed sand • 0000` <-> `Over the Barn • boardwalk` | 477 | `[-0.107, +0.082]` | `X=[276.5,389.5]`, `Y=[122.6,235.6]`, `Z≈16.30` | **Real road-vs-shortcut crossing** (`-10.7 cm` to `+8.2 cm` at fork/join; `fork_planks.py` handles export/stretch). |
| **5. Short Cut** (`art/race-corn/race-corn-look.blend`) | `Packed sand • 0000` <-> `Packed sand • 1164` | 412 | `[-0.057, +0.031]` | `X=[83.0,115.0]`, `Y=[-9.7,10.3]`, `Z≈14.92` | **Same-level road-on-road intersection** (two passes of the figure-8 course cross at the same height, `dz = -5.7 to +3.1 cm`). |
| **5. Short Cut** (`art/race-corn/race-corn-look.blend`) | `Packed sand • 0950` <-> `Packed sand • 2218` | 585 | `[-0.076, +0.053]` | `X=[84.5,111.5]`, `Y=[234.3,253.3]`, `Z≈11.00` | **Same-level road-on-road intersection** (second figure-8 crossing, `dz = -7.6 to +5.3 cm`). |
| **6. Airport** (`race-airport/look/look.blend` & `race-airport.blend`) | `Packed sand • road 00a/00b/02b/02c` <-> `Duty Free` & `Jet Bridge • boardwalk` | 43 / 66 / 14 / 50 (look); 0 (base) | `[-0.005, +0.286]` | `X=[110,311], Y=[-12,11]` and `X=[912,1119], Y=[28.5,102.5]` | Clean slip-road tuck: boardwalk stays below main road everywhere except `<= 5 mm` seam-edge touches. |
| **7. Black Run** (`art/race-black-run/race-black-run.blend`) | `Packed snow • 0575` <-> `Ice bridge` | 78 | `[-0.010, +0.548]` | `X=[408.3,496.3]`, `Y=[344.3,385.3]`, `Z≈76.91` | Clean: snow lies on top of the ice bridge with `<= 1.0 cm` edge-seam contact (`0` crossings between road segments). |

*(Note: on Down the Drain, the 6 decorative `Floating roof` / `Floating roof • tiles` props intentionally sit partially submerged in `Flood • 0311` / `Flood • 0793`; `Floating roof` at `X=[368,378], Y=[-46,-39]` also clips the underside of `Carpool Lane • boardwalk` by up to `41.8 cm` in the base blend / `101 cm` in the look blend.)*

---

## 3. Verification & What Stays Unproven

- **Proven:**
  - `art/race-coast/race-coast.blend`: BVH overlap between `Needle Pier • boardwalk` and `Salt road • -037` reduced from `96` triangles (`-39.4 cm` / `-40.9 cm`) to **`0` triangles** (min crossing clearance `+6.2 cm`, max grade `3.40%`), cleaned with `art/privacy.py clean`.
  - All four visual model fixes verified side-by-side in Cycles (`bpy 5.3.1` + `OPENIMAGEDENOISE`) from identical cameras before (`origin/next`) and after (`vm/model-fixes`), with all 10 JPGs under 135 KB.
  - All 7 long tracks scanned geometrically with `BVHTree.overlap` + 1.0 m dense vertical ray-casts.
  - Pre-commit and pre-push privacy hooks (`art/privacy.py`) passed cleanly (`problems: 0`).
- **Unproven:**
  - Live Unreal Engine 5.9 re-import, lighting, and test-drive of the updated `.blend` files and `Game/Tools/fork_planks.py` stretched `.glb` outputs (not run in Unreal on this machine).
