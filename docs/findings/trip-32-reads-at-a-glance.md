# Road Trip — Job 32: Does It Read at a Glance? (Blocked: Missing Web Page Art & Build Artifacts)

- **Branch:** `trip-jobs/32-reads-at-a-glance`
- **Start commit:** `18c58f3a47e722a68b59737e2c6fde0ecd2ed057` (`origin/claude/project-thread-9mcjwf`, newer than `aec8ecca6`)
- **Status:** **Stopped per coordinator instruction** (*"With the page in `harness/web` (stop if the art is missing)"*).

---

## What Is Present vs. What Is Missing

As documented in `docs/harness.md` lines 103–109 and required by `harness/web/pack.py` and `harness/web/page.js`, the browser page (`harness/web/page.html` + `page.js` + `shoot.js`) requires compiled WebAssembly and baked 3D/2D assets in `harness/web/out/` that stay out of Git.

### Present in Git (`harness/web/out/` at `18c58f3a4`)
- `harness/web/out/palm.json` (153,679 B)
- `harness/web/out/scenery.bin` (6,412,272 B)
- `harness/web/out/scenery.json` (13,208 B)

### Missing from the Repository and This VM
1. **Baked 3D crowd, bosses, and weapon art** (`harness/web/out/models.bin`, `harness/web/out/models.json`):
   - `harness/web/art/models.py` requires the baked `<crowd>` and `<weapons>` folders produced by `bake_crowd.py`, `bake_reactions.py`, `bake_enemies.py`, and `bake_props.py` (EXR + GLB outputs). None of those baked folders exist on this VM.
2. **Exported car models** (`harness/web/out/car-*.glb`, including `car-Buggy.glb`):
   - Generated via Blender (`harness/web/art/cars.py`); not present in `harness/web/out/`.
3. **Packed HUD/screen/icon/sound/photo bundles** (`icons.json`, `sounds.bin`, `sounds.json`, `screens.bin`, `screens.json`, `photos.bin`, `photos.json`).
4. **Compiled WebAssembly game module & JS bundle** (`harness/web/out/trip.js`, `harness/web/out/trip.wasm`, `road-trip.html`):
   - `harness/web/Makefile` requires Emscripten (`emcc`/`em++`), which is not installed on this VM (`which emcc em++` returns nothing).
   - `harness/web/pack.py` also requires a `node_modules` folder containing `three` and `esbuild`, which is not installed on this VM (`which esbuild` returns nothing).

---

## Why No Pictures Were Measured

Without `trip.wasm`, `models.bin`, `car-*.glb`, `screens.bin`, and `icons.json`, the Three.js browser page in `harness/web` cannot render the car outline, crowd/boss silhouettes, player weapon effects, ground danger markers, or HUD text overlays. Per the job instructions (*"stop if the art is missing"*), no synthetic or placeholder captures were fabricated.

## What Is Needed to Run Job 32

Run Job 32 on a machine that already has the built `harness/web/out/` bundle (or Emscripten + `three`/`esbuild` + the baked crowd/weapons folders from the importer), then capture the 300 frames via Playwright/Chrome (`harness/web/shoot.js`) across all routes at minutes 1, 5, 10, 15, 19, and endless.

### What Remains Unproven
- All 300 browser screenshots, the four readability metrics (car outline coverage, player effect coverage, ground danger contrast, text overlap), the 30 worst frames, and before/after fixes remain unmeasured due to the missing web art and Emscripten/bundle artifacts above.
