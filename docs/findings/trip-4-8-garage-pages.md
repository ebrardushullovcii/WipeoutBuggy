# Road Trip List 4, Job 8: Every Page of the Garage

- **Branch:** `trip-jobs/4-8-garage-pages`
- **Start commit:** `18c58f3a4` (`origin/claude/project-thread-9mcjwf` when this job started)
- **Scope:** Full automated layout, first-paint latency, input reachability, and screenshot UX audit of all 16 Road Trip garage pages across all filters, 3 player progression states (`newcomer`, `middle`, `all_open`), and 4 resolutions (`1280x720`, `1440x1080`, `1920x1080`, `2560x1080`).

> Note on upstream movement: while this job ran, `origin/claude/project-thread-9mcjwf` moved forward by 84 commits (including `5331b02f0` touching `TripRoutePage.cpp` and `0799dfff9`). To stay within machine-time limits and avoid a 15–20 minute full rebuild of unrelated modes, all fixes on this branch remain small, isolated one-commit patches on `18c58f3a4` ready to cherry-pick.

---

## 1. Summary of Bugs Found & Fixed

Every bug below was reproduced by `harness/TripGaragePagesTests.cpp` (`./build/play tripmore .. garagepages`) and fixed in its own minimal commit.

| # | Bug | Files | Before | After | Commit |
|---|---|---|---|---|---|
| 1 | **Routes page overflows into 3rd row:** `Columns()` was hardcoded to `5` while `TripRoutes::All()` has 10 routes + `Surprise me` (11 cards), pushing the 11th card off-row into `How hard?` / screen edge (`24` offscreen hits, `66` box overflows, `12` mouse-click failures) and letting completion stars overflow narrow cards on `1440x1080`. | `TripScreens.cpp`, `TripRoutePage.cpp` | 24 offscreen, 66 box_overflow, 12 Routes mouse fails | **0** offscreen, **0** box_overflow, **0** Routes mouse fails | `893f4c797` |
| 2 | **Mouse wheel stops one row short on partial final rows:** `MouseScrollDown` checked `Selected + Wide < N` instead of `Selected / Wide < (N - 1) / Wide`, making the last partial row unreachable by mouse scroll on `Weapons`, `Shop`, `Home`, `Album`, `Secrets`, `Scrapbook`, `Goals`, and `Ranks`. | `TripScreens.cpp` | 113 mouse+scroll reachability failures | **0** failures | `853992e67` |
| 3 | **Filter hotkey leaves scroll stale:** Pressing `F` or Gamepad `X` reset `Selected = 0` but forgot `FirstRow = 0` (unlike clicking a filter tab in `TripGarageLook.cpp:200`), leaving scroll offset stale when switching to a shorter filtered list. | `TripScreens.cpp` | 96 filter-toggle scroll failures | **0** failures | `b6e3f26e2` |
| 4 | **Escape on saved-trip waiting screen leaves garage open:** `FTripPages::Leave()` called `OpenLevel` without clearing `bOpen` and `bWaiting`, so `IsOpen()` remained `true` after pressing Escape or Gamepad `B` on the waiting screen. | `TripStop.cpp` | 1 Escape failure (`waiting_screen`) | **0** failures | `f775ae45e` |
| 5 | **First paint over 2 ms on 17/48 `(state, page)` combinations:** Up to `4.956 ms` (`newcomer/Album`) caused by O(N) linear scans in `FTripBook::HowToOpen`, redundant `Tiles(Filter)` builds in `Paint` + `PaintTiles`, cold CSV reads during first paint, full-array allocations in `PaintTabs`, and `TripAlbum` re-reading `trip_zones.csv` and building 200+ `FTripTile` structs inside `TripAlbum::Count()`. | `TripBook.h/.cpp`, `TripScreens.cpp`, `TripTiles.cpp`, `TripShop.cpp`, `TripGarageLook.cpp`, `TripSecrets.cpp`, `TripAlbum.cpp` | 17/48 > 2 ms (worst **4.956 ms**) | **0/48 > 2 ms** (worst **1.273 ms**) | `9dc141d72`, `ec4db547d` |
| 6 | **Text squeezed below 18 px at 1080p/2560p & ultrawide spring aliasing:** Drive tab subtitles (`"The coast road"`, `"New every day"`), long 7-column shelf titles (`"Boomerang surfboard"`, `"Toasted marshmallow"`, `"Cracked windshield"`, `"Packed the night before"`), and Goals cards (`G.Opens` / `G.What`) shrank to `15.39–17.88 px` at `1920x1080` and `2560x1080`; `Lifts = 48` aliased tile hover springs when > 48 tiles were visible on `2560x1080`. | `TripGarageLook.cpp` | `1920x1080`: 179 hits; `2560x1080`: 21 hits; `1440x1080`: 2,171 hits; min `10.26 px` | `1920x1080`: **0**; `2560x1080`: **0**; `1440x1080`: 1,956; min `12.33 px` | `83287f722` |

---

## 2. Layout Audit Across All 4 Resolutions (Before vs After)

Measured by `harness/TripGaragePagesTests.cpp` (`./build/play tripmore .. garagepages`, refined in `5b00194ff`) across `newcomer`, `middle`, and `all_open` states, all 16 pages, every filter tab, and both top and bottom scroll positions:

| Resolution | Scale (`TripHud` × DPI) | `small (<18px)` Before -> After | `offscreen` Before -> After | `box_overflow` Before -> After | `text_overlap` | `covered` |
|---|---:|---:|---:|---:|---:|---:|
| `1280x720` | `0.6667` (DPI) | 12,349 -> 12,261 | 6 -> **0** | 16 -> **0** | 0 | 0 |
| `1440x1080` | `0.7826` (`1440/1840`) | 2,171 -> 1,956 | 6 -> **0** | 18 -> **0** | 0 | 0 |
| `1920x1080` | `1.0000` | 179 -> **0** | 6 -> **0** | 16 -> **0** | 0 | 0 |
| `2560x1080` | `1.0000` | 21 -> **0** | 6 -> **0** | 16 -> **0** | 0 | 0 |

Smallest rendered text across the entire matrix improved from **`10.26 px`** (`all_open 1280x720 Goals[All]#last "The hardest level and weapons that come and go and no stopping. Last 10 minutes"`) to **`12.33 px`** (`newcomer 1280x720 Weapons[default] "Boomerang"`).

### Why `< 18 px` Remains on `1440x1080` and `1280x720` (and Proposed Fix)

`TripHud.cpp` is on the do-not-edit list for this job, so the global scale factor could not be changed directly:

1. **`1440x1080` (1,956 hits, min ~14.48 px):** `TripHud.cpp:86` sets `const float K = R.Pages.Smaller = FMath::Min(1.f, W / 1840.f);`, scaling the entire garage down by `1440 / 1840 = 0.7826`. Any text designed at `18.5–22.9 px` (Drive tab subtitles, 7-column tile names, filter pills, Goals descriptions, Rank tags) becomes `14.5–17.9 px` on screen.
   - **Proposed change (`TripHud.cpp:86`):** Only scale down below `1680` (or keep `K = 1.f` at `1440` and let `ShelfWide` drop one column, since `TripGarage::Shelf` already computes `Columns()` from `ShelfWide`), OR enforce a minimum screen-pixel floor `FMath::Max(Px, 18.f / Scale)` inside `SignKit.cpp` / `MenuKit::Fitted`.
2. **`1280x720` (12,261 hits, min 12.33 px):** Unreal's 1080p-based DPI curve scales the whole viewport by `720 / 1080 = 0.6667`, so EVERY design font below `27.0 px` renders under `18` actual screen pixels — affecting nearly all subtitles (`24–25 px`), tile labels (`18.5–25 px`), body descriptions (`22–26 px`), and filter tabs (`26 px`).
   - **Proposed change:** Either raise minimum body/tile design sizes from `22–26 px` to `27 px` (using 2-line wrap on tiles and wider spacing) or add a low-resolution readability floor in `TripHud.cpp:86` (`R.Pages.Smaller`) / `SignKit.cpp` for `<= 720p` viewports.

---

## 3. First-Paint Latency (< 2 ms Target)

Measured cold-opened per `(state, page)` across all 48 combinations (16 pages × 3 states):

- **Before (`a088797f2`):** 17/48 exceeded 2 ms; worst **`4.956 ms`** (`newcomer/Album`).
- **After (`ec4db547d` + Bug 6):** **0/48 exceeded 2 ms**; worst **`1.273 ms`** (`middle/Vacation`).

Top slowest pages before vs after:

| State / Page | Before (ms) | After (ms) | Speedup |
|---|---:|---:|---:|
| `newcomer/Album` | 4.956 | 1.068 | 4.6× |
| `all_open/Album` | 4.532 | 0.878 | 5.2× |
| `middle/Album` | 3.868 | 1.260 | 3.1× |
| `newcomer/Goals` | 3.535 | 0.925 | 3.8× |
| `newcomer/Scrapbook` | 3.322 | 0.589 | 5.6× |
| `middle/Goals` | 2.488 | 0.759 | 3.3× |
| `all_open/Goals` | 2.400 | 0.586 | 4.1× |
| `all_open/Secrets` | 2.394 | 0.325 | 7.4× |
| `middle/Scrapbook` | 2.365 | 0.648 | 3.6× |
| `newcomer/Secrets` | 2.254 | 0.382 | 5.9× |
| `newcomer/Daily` | 2.243 | 0.445 | 5.0× |
| `newcomer/Records` | 2.145 | 0.363 | 5.9× |
| `all_open/Scrapbook` | 2.136 | 0.710 | 3.0× |
| `newcomer/Shop` | 2.085 | 0.628 | 3.3× |
| `middle/Secrets` | 2.015 | 0.385 | 5.2× |
| `all_open/Records` | 2.010 | 0.273 | 7.4× |
| `newcomer/Weapons` | 2.002 | 0.622 | 3.2× |

---

## 4. Input & Navigation Audit

Tested across all 3 player states (`newcomer`, `middle`, `all_open`), all 4 resolutions, all 16 pages, and every filter:

| Check | Before | After |
|---|---:|---:|
| Arrow keys (`Left`/`Right`/`Up`/`Down`) reach every tile | 0 failures | **0 failures** |
| Gamepad (`DPad`, `LB`/`RB`, `X`, `B`) reaches every tile and page | 0 failures | **0 failures** |
| Mouse hover/click + `MouseScrollDown`/`MouseScrollUp` reach every tile | 125 failures (12 Routes + 113 partial-row scroll) | **0 failures** |
| Filter toggle (`F` / Gamepad `X`) cycles filters and resets `FirstRow = 0` | 96 failures | **0 failures** |
| `Escape` / Gamepad `B` closes every page including saved-trip waiting screen | 1 failure (`waiting_screen`) | **0 failures** |

---

## 5. Visual Inspection & Newcomer UX Review (`trip_screens.py`)

All 36 garage screenshots (`1920x1080`, `1440x1080`, `2560x1080`) were rendered via `tripscreens` + Playwright and inspected visually. Below are the places where a newcomer would hesitate or not know what to do:

1. **`daily.png` — Two competing start buttons:** The side card shows a bright teal `Drive this one [Enter]` button directly above the mustard `Drive off (The coast road, medium) [Space]` button. A newcomer can easily press `Space` expecting to launch the selected daily challenge and accidentally start a normal Coast Road trip instead.
2. **`routes.png` — Nine blank locked rectangles & unexplained exits:** On a newcomer save, 9 of 11 route cards are identical blank blue-grey lock boxes until hovered, and the unlock line (`"Take an exit to Popcorn County"`) never explains *when* or *where* exits appear (at the end of a stretch after beating a boss). Showing a dimmed land thumbnail or brief one-line hint about exits would orient new players immediately.
3. **`weapons.png` — Unclear unlock condition (`"Teach it its trick in a trip"`):** Every locked starting weapon says `"Teach it its trick in a trip"` with an empty progress bar, without explaining that a weapon's trick is unlocked by leveling it to 5 and pairing it with its matching effect card during a run.
4. **`badges.png` — Unexplained set mechanic:** Locked badges show `"Wear it and start every trip with one card of this set"` and a progress requirement (`"Fill the ... set"`), but never tell a newcomer what a "set" is or where to see which cards belong to each set.
5. **`shop.png` — Refund button buried at the bottom of 63 tiles:** `"Give it all back"` (full refund) sits as the very last tile of the 63-item `All` grid. A newcomer browsing the top 24 upgrades has no idea purchases are freely refundable until they scroll all the way down.
6. **`goals.png` — Unexplained Garage feature rewards:** Rewards like `"Garage: Fine print"`, `"Garage: Overtime tip jar"`, `"Garage: Insider tip"`, and `"Garage: Trophy shelf"` do not say what those garage upgrades actually do until after the player unlocks them.
7. **`scrapbook.png` — 59 identical `"???"` portraits & hidden tabs:** The default `Letters` view fills the screen with 59 `"???"` cards showing repeated character portraits (four identical Nana Nitro silhouettes in a row), while `License plates` and `Recipes` sit behind the `F` filter bar with no preview on the main tab.
8. **Missing artwork / placeholder squares in `tripscreens`:** Eleven icon names log `Screens: no picture <name>` and render as plain solid-color squares in `tripscreens`: `jerry-can`, `roof-rack`, `nitro-sticker`, `fortune-cookie`, `shop-toolbox`, `racing-stripes`, `bumper-sticker`, `dash-cam`, `crystal-ball`, `keep-postcard`, `paper-crown`.
9. **`square-routes.png` — `Surprise me` sunburst clips outside narrow 4:3 card:** On `1440x1080`, the orange `P.Fan` rays behind the `Surprise me` cube use the card's vertical height as radius and extend past the left and right edges of the narrow 4:3 card (`TripRoutePage.cpp`).

---

## 6. How It Was Proven & What Stays Unproven

### Commands Run & Results
- `./build/play tripmore .. garagepages` -> **`0 failed`** (48/48 first paints under 2 ms, worst `1.273 ms`; 0 offscreen, 0 box_overflow, 0 text_overlap, 0 covered; 0 `< 18 px` at `1920x1080` and `2560x1080`; 0 navigation/input failures across arrows, gamepad, mouse+scroll, filter toggle, and Escape).
- `./build/play tripkeys ..` -> **`0 failed`** (verified after all fixes).
- `./build/play foes ..` -> **`0 failed`** (verified after all fixes).
- `python3 harness/names.py` -> empty output (zero Windows MSVC shadowing warnings).
- Screenshots rendered with `tripscreens` + Playwright and inspected visually before and after fixes.

### What Stays Unproven
- Live Unreal Engine Slate rendering, true Unreal DPI curve at `1280x720`, and real GPU/asset texture loading (tested only in the Linux C++ harness using exact TTF metrics from `art/screens/fonts/`).
- Real physical gamepad hardware and Windows MSVC compilation (checked statically via `names.py` and compiled with Linux clang++).
- Compatibility with the newest 84 commits landed on `origin/claude/project-thread-9mcjwf` after `18c58f3a4` (not merged here to conserve daily machine time; `TripRoutePage.cpp` changed in `5331b02f0`).
