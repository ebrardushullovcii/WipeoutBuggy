# Tower Defense — Browser by Clicks (Job 10)

- **Branch:** `tide-jobs/10-browser-by-clicks-vm7` (from `9ecd36d3fc97d6db4b5ae91fb151c026e141418d`, merged newest `origin/claude/project-thread-u5ix0m` at `befa6b4a`)
- **Final code commit:** `f6033164` (this report follows in its own commit)
- **Tools used:** `harness/tideweb/audit.py` (new Playwright 6-viewport click-through & layout audit), `harness/tide/check.sh`, Emscripten 3.1.6, Pillow 13.0.0, fontTools + brotli, ffmpeg 6.1.1, Playwright Chromium
- **Viewports tested (all 6):**
  1. `1280×720` (desktop 16:9)
  2. `1920×1080` (desktop 16:9 Full HD)
  3. `2560×1080` (desktop ultrawide 21:9)
  4. `1024×768` (desktop 4:3)
  5. `844×390` (phone landscape, touch / `isMobile: true`, `dpr: 2`)
  6. `390×844` (phone portrait / upright rotated canvas, touch / `isMobile: true`, `dpr: 2`)

## 1. What Was Wrong & What Changed (One Commit per Finding)

| Commit | File(s) | What was wrong | What changed & proof |
|---|---|---|---|
| `d17b5577` | `harness/engine/Engine.{h,cpp}`, `harness/tideweb/{Makefile,TideWeb.cpp}` | `harness/tideweb` failed to build and load on Ubuntu 24.04's Emscripten 3.1.6 / Clang 15 (`std::unordered_map` missing include, structured-binding lambda capture, `-sSTACK_SIZE` vs `-sTOTAL_STACK`, `stringToNewUTF8` undefined at runtime). | Added `#include <unordered_map>`, plain local `Id` copy, auto-detected stack flag, and portable `_malloc` + `lengthBytesUTF8` + `stringToUTF8`. `out/tide.html` builds cleanly and loads with 0 `pageerror`s. |
| `06682144` | `harness/tideweb/TideScene.h`, `harness/tideweb/page.js` | **Cactus Crossing top-right special square `{1164, 198}` unreachable:** the 30 m mesa at `{1180, 170}` lifted `Spot({1164, 198})` to `Y = 100.2`, half under `Start wave 1` (`Y = 19..97`) and outside the `Island` click rect (`Y >= 113`) on all 6 viewports (`under == ""`). | Compute `Drop = max(0, min(64, 148 - minSquareY))` during play (`0` on the other 11 islands, `+47.8px` on Cactus Crossing), apply identically to `Spot()`, `Flat()`, `Under()`, and the island backdrop, and mirror-extend the narrow top strip in `page.js:93`. Square moves to `Y = 148.0`, `under == "Island"`, and real clicks/taps place towers directly onto it on all 6 viewports (`badSq = 0`). |
| `5bcd336a` | `harness/tideweb/page.js:116` | **Right-click hero drive broken in browser:** hero card tells desktop players `"Right click: drive there"` and `TideBoard::Press` handles `EKeys::RightMouseButton`, but `page.js` mapped `e.button === 2` to `Escape`. | Move cursor to click point and send `RightMouseButton` (`TideBoard::Press` drives the hero when no tool/merge is active and cancels otherwise). |
| `cdaac886` | `harness/tideweb/page.js:133` | **Digit keys `5`–`0` ignored in browser:** bottom HUD says `"1 to 0 Tower"` and `TideBoard::Press` reads `EKeys::One..Zero`, but `KEYS` only mapped `1`–`4`. | Added `5: 'Five'` through `0: 'Zero'` to `KEYS`. Verified key `5` picks Decoy and `Escape` cancels without exiting. |
| `eb6343a2` | `harness/tideweb/page.js:93` | **Hard vertical seams at `2560×1080`:** island backdrops are `2340×1080`, leaving 110 px flat `#2B66A8` bars on left and right edges at `Wide = 2560`. | Mirror-extend horizontal backdrop strips when `x > 0`, removing seams without shifting any projection coordinates. |
| `4d265b48` | `harness/engine/CoreMath.h:145` | `c1a49324` on `claude/project-thread-u5ix0m` called `FBox2f::IsInsideOrOn()` in `TideBoard.h:267`, which `harness/engine/CoreMath.h` did not define, breaking `harness/tideweb` compilation. | Added `FBox2f::IsInsideOrOn()`. |
| `6d77f93e` | `harness/tideweb/page.html:17-18`, `harness/tideweb/page.js:66` | **Upright phone (`390×844`) F1 button & panel rotated 90° wrong:** when `turned = true` rotates the canvas 90° clockwise, `#gear` stayed unrotated at top-right (the game's top-left corner over `Back`) and `#try` opened sideways. | Toggle `body.turned` in `fit()` and rotate `#gear` and `#try` 90° clockwise into the game's top-right corner (`f1 = [8..382, 506..836]` on `390×844`, verified visually and by click). |
| `ea214a90` | `Game/Source/WipeoutBuggy/TideRules.cpp:53, 67` | **Missing prize icons (`Giant slayer` & `Wanted poster`):** `"crown"` and `"cowboy-hat"` do not exist anywhere in `art/screens/`, so both prizes rendered as blank dark blue circles on the prize picker and top-left HUD bar. | Switched to existing `art/screens/img/icons/giant-mode.png` and `enemy-boss.png`; all 24 prizes now render valid icons (`311 -> 312` bundled pictures). |
| `bd53f9e7`, `f6033164` | `harness/tideweb/audit.py` | Reusable Playwright audit across all 6 viewports, all 12 islands' special squares, all subpages, real click placement on Cactus Crossing `{1164, 198}`, tower merging, and full games. | Added `harness/tideweb/audit.py`. |

## 2. Findings in Untouched Files (per Rule 7 — Do Not Edit)

Per Rule 7, `TideBoard`, `TideCard`, `TidePaint`, `TideShelf`, `MenuTide`, `GameModes`, `MenuScreens`, and `TideLand` were **not edited**. Every visual/layout bug found there during click-through across all 6 viewports is documented below with exact file, line (on `befa6b4a`), and proposed fix:

1. **Tower/Hero card double-adds horizontal centering offset `X` on wide viewports (`2560×1080`, `844×390`, `390×844`) — covers `Undo` button and top-left Prize icons!**
   - **Where:** `Game/Source/WipeoutBuggy/TideCard.cpp:295`
   - **Current code:**
     ```cpp
     const FVector2f Foot = (Eye ? Eye->Spot(T.Pos) : FVector2f(T.Pos.X,T.Pos.Y))+FVector2f(X,0);
     ```
   - **What goes wrong:** In the browser (`Eye != nullptr && bThrough == true`), `FTideScene::Spot()` already adds `Wide * .5f`, which already includes `X = (M.W - 1920) * .5f`. Adding `+ FVector2f(X, 0)` a second time shifts `Foot.X` right by `+320px` on `2560×1080` and `+208px` on `844×390` / `390×844`, causing the card to flip to the left edge and overlap the `Undo` button (`TidePaint.cpp:775`) and top-left Prize icons (`TidePaint.cpp:888`), while pointing its arrow at empty space.
   - **Suggested new text (`TideCard.cpp:295`):**
     ```cpp
     const FVector2f Foot = Eye ? Eye->Spot(T.Pos) : FVector2f(T.Pos.X + X, T.Pos.Y);
     ```

2. **Hover tooltip for towers on the right side of the island gets cut off behind the right-hand `Towers` panel**
   - **Where:** `Game/Source/WipeoutBuggy/TideCard.cpp:564`
   - **Current code:**
     ```cpp
     const FVector2f At(FMath::Clamp(Foot.X-Wide*.5f,14.f,FMath::Max(14.f,SheetWide-Wide-14)),Foot.Y+62 > Rim-200 ? Foot.Y-250 : Foot.Y+62);
     ```
   - **What goes wrong:** When `!Below()` (browser and flat board), the right-hand `Towers` panel starts at `(SheetWide - 1920) * .5f + 1484`. Clamping against `SheetWide - Wide - 14` lets the tooltip extend right under the `Towers` panel (observed immediately when hovering a tower placed on Cactus Crossing's `{1164, 198}` square).
   - **Suggested new text (`TideCard.cpp:564`):**
     ```cpp
     const float LeftEdge = Below() ? 14.f : (SheetWide - 1920.f) * .5f + 14.f;
     const float RightEdge = Below() ? SheetWide - 14.f : (SheetWide - 1920.f) * .5f + 1470.f;
     const FVector2f At(FMath::Clamp(Foot.X - Wide * .5f, LeftEdge, FMath::Max(LeftEdge, RightEdge - Wide)), Foot.Y + 62 > Rim - 200 ? Foot.Y - 250 : Foot.Y + 62);
     ```

3. **Heroes panel subtitle `"Who drives for you today?"` clipped by `Hero0` (`Nana Nitro`) top plate border**
   - **Where:** `Game/Source/WipeoutBuggy/TidePaint.cpp:673-678`
   - **What goes wrong:** `"Who drives for you today?"` sits at `Y = 86` (`Px = 25`), and `Hero0`'s plate at `Pos.Y = 126` draws its outer bevel/shadow `26px` upward (`Y = 100`), clipping the descenders of `y` (`"Who drives for vou todav?"`).
   - **Suggested new text (`TidePaint.cpp:673-678`):**
     ```cpp
     P.Text(TEXT("Heroes"),{Left+210,22},EFont::Sign,45,Mustard,EAlign::Center);
     P.Text(Game.Wave ? TEXT("Yours is out there already") : TEXT("Who drives for you today?"),{Left+210,72},EFont::Bold,22,Cream,EAlign::Center);
     for (int I = 0; I < Tide::Heroes; ++I)
     {
         const Tide::Hero& H = Tide::Cast[I];
         const FVector2f Pos(Left+21,122+I*88), Size(377,80);
     ```

4. **Hero card trick title `"What's in that bag?"` touches/overflows the right inner plate border**
   - **Where:** `Game/Source/WipeoutBuggy/TideCard.cpp:336`
   - **Current code:** `Fitted(P,UTF8_TO_TCHAR(Trick.Name),Pos+FVector2f(130,12),236,EFont::Sign,27,C);`
   - **Suggested new text:** `Fitted(P,UTF8_TO_TCHAR(Trick.Name),Pos+FVector2f(130,12),220,EFont::Sign,25,C);`

5. **Hero card prints `"Right click: drive there"` even on touch phones (`bTouch == true`)**
   - **Where:** `Game/Source/WipeoutBuggy/TideCard.cpp:437`
   - **Current code:** `if (bHero) Fitted(P,TEXT("Right click: drive there"),At+FVector2f(433,Down+16),236,EFont::ExtraBold,20,Cream);`
   - **Suggested new text:** `if (bHero) Fitted(P,bTouch ? TEXT("Tap ground: drive there") : TEXT("Right click: drive there"),At+FVector2f(433,Down+16),236,EFont::ExtraBold,20,Cream);`

6. **Brrnard's second trick ability button references non-existent `"ski-snowman-head"` icon**
   - **Where:** `Game/Source/WipeoutBuggy/TidePaint.cpp:861`
   - **Current code:** `static const TCHAR* Seconds[] = { TEXT("home-run"), TEXT("loud-speakers"), TEXT("seagull-swarm"), TEXT("personal-wave"), TEXT("crab-crew"), TEXT("ski-snowman-head"), TEXT("ghost-army"), TEXT("tsunami") };`
   - **What goes wrong:** `ski-snowman-head.png` does not exist in `art/screens/`, leaving Brrnard's level-8 ability button blank in the browser (and missing in Unreal).
   - **Suggested new text:** Replace `TEXT("ski-snowman-head")` with `TEXT("snowball")` (`art/screens/img/icons/snowball.png`) or `TEXT("snow-globe")`.

7. **Tight horizontal text margins on tower tray (`"Water cannon"`) and `"Aims at the first [T]"` button**
   - **Where:** `Game/Source/WipeoutBuggy/TidePaint.cpp:706` (`156` -> `144` max width) and `Game/Source/WipeoutBuggy/TideCard.cpp:436` (`{280,54}` -> `{294,54}`, `Px 22 -> 20`, shifting `Sell` on line 438 from `312` to `322`, `{231,54}`).

## 3. How It Was Proven

### Commands run
```sh
cd harness/tideweb && EM_CONFIG=~/.emscripten make -j4 && python3 pack.py
python3 harness/tideweb/audit.py harness/tideweb/out/tide.html /tmp/tide10-verified
bash harness/tide/check.sh
```

### 6-viewport Playwright results (`harness/tideweb/audit.py` on `f6033164`)

| Viewport | `pageerror` | Cut-off texts | `#gear` hits | Unreachable buttons | Bad special squares (all 12 islands) | Cactus Crossing `{1164, 198}` click-placed | Full 20-wave game by clicks/taps | Remaining canvas overlaps (all from untouched Rule 7 files) |
|---|---|---|---|---|---|---|---|---|
| `1280×720` | `0` | `0` | `0` | `0` | `0` (was `1`) | **Yes** | **WON** (wave 20, 30 lives, 548 popped) | `1` (tower level badge `3` behind semi-transparent prize modal subtitle) |
| `1920×1080` | `0` | `0` | `0` | `0` | `0` (was `1`) | **Yes** | **WON** (wave 20, 30 lives, 548 popped) | `0` |
| `2560×1080` | `0` | `0` | `0` | `0` | `0` (was `1`) | **Yes** | **WON** (wave 20, 30 lives, 548 popped) | `2` (Rule 7 `TideCard.cpp:295` double-`X` shift overlaps tower badge) |
| `1024×768` | `0` | `0` | `0` | `0` | `0` (was `1`) | **Yes** | **WON** (wave 20, 30 lives, 548 popped) | `0` |
| `844×390` (phone land) | `0` | `0` | `0` | `0` | `0` (was `1`) | **Yes** | **WON** (wave 20, 30 lives, 548 popped, **merged** `Eel of Fortune`) | `4` (Rule 7 `TideCard.cpp:295` double-`X` shift covers `Undo` / badge) |
| `390×844` (phone port) | `0` | `0` | `0` | `0` | `0` (was `1`) | **Yes** | **WON** (wave 20, 30 lives, 548 popped, **merged** `Eel of Fortune`) | `4` (Rule 7 `TideCard.cpp:295` double-`X` shift covers `Undo` / badge) |

- Also verified **LOST end screen** (`Sunscreen Bay` Storm, 0 towers, lost wave 3 -> `Retry`, `Again`, `Islands` buttons all reachable and clean) and visually inspected screenshots of all screens including rotated `F1` button/panel on `390×844`, `2560×1080` mirror-filled sea edges, and `Cactus Crossing` `{1164, 198}` before & after click placement.

### `bash harness/tide/check.sh` (passed before push)
```text
good  towers
good  merges
good  fuzz
good  level 1: the average robot wins 80% (should be 68 to 92)
good  level 2: the average robot wins 56% (should be 48 to 76)
good  level 3: the average robot wins 18% (should be 4 to 30)
```

## 4. What Stays Unproven
- Real physical mobile devices (Safari iOS / Chrome Android) and real audio playback (tested headless in Playwright Chromium with `?quiet` and emulated touch/mobile contexts).
- Unreal Editor viewport rendering of the Rule 7 proposed changes (`TideCard`, `TidePaint` were not edited).
- Gamepad navigation inside the browser (focused on mouse clicks, touch taps, and keyboard shortcuts).
