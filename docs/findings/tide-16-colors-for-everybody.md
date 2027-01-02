# Tower Defense Job 16: Colors for Everybody

**Branch:** `tide-jobs/16-colors-for-everybody-vm1`  
**Started from:** `1251a3018b51d65b575d153f14d64cf1d6fd642d` (`origin/claude/project-thread-u5ix0m`)  
**Tool:** `harness/tide/colors.py` (parses the live C++ source files directly, converts Unreal `FLinearColor` / `Sign::Hex` to linear RGB, simulates Deuteranopia, Protanopia, and Tritanopia via Viénot 1999 & Brettel 1997 with Machado 2009 cross-check, computes CIEDE2000 $\Delta E_{00}$ and WCAG 2.1 luminance contrast, and renders `tide-16-colors-swatches.png`).

Reproduce every number and regenerate the swatch sheet:
```bash
/usr/bin/python3 harness/tide/colors.py --png docs/findings/tide-16-colors-swatches.png
```

![Tower Defense color-blindness swatch comparison](tide-16-colors-swatches.png)

---

## Executive Summary

Measured against a strict threshold of **$\Delta E_{00} < 10$ = indistinguishable / very easily confused at a glance** and **$\Delta E_{00} = 10\text{--}15$ = risky in motion** (and WCAG 2.1 graphical contrast **$\ge 3.0:1$**):

1. **15 Tower Colors (`TideMarks.cpp:11-27`, stage `Plain` = `Color * 0.75`):**
   - **Normal:** 1 severe pair (`Norbert` vs `Clamantha`, $\Delta E_{00} = 7.53$; `Clamantha` is commented `"pearl"` but its linear RGB `{1.0, .55, .30}` renders as warm salmon-peach `#E1AC82` right beside `Norbert` `#D6A561`).
   - **Deuteranopia:** **14 severe pairs** ($\min \Delta E_{00} = 2.46$: `Lightning` vs `Ramp tower`) and 12 risky pairs. Six towers (`Lightning`, `Ramp tower`, `Lifeguard`, `Sublet`, `Tank Topps`, `Norbert`, `Clamantha`) collapse into one yellow-olive-tan band.
   - **Protanopia:** **8 severe pairs** ($\min \Delta E_{00} = 0.87$: `Tank Topps` vs `Norbert` — below the human JND of `1.0`, mathematically identical) and 10 risky pairs.
   - **Tritanopia:** **13 severe pairs** ($\min \Delta E_{00} = 2.52$: `Norbert` vs `Clamantha`) and 5 risky pairs.
   - **Fundamental math constraint:** Dichromatic color space is 2D (Lightness × one opponent axis). Packing 15 distinct colors into 2D space *cannot* keep every pair above $\Delta E_{00} \ge 15$ by color alone. Pairing an improved 15-color spread with **3 distinct stage rim shapes** (`Round`, `Notched`, `Striped` in `FTideMarks::Stage`) lifts the worst within-shape pair across **all 4 vision modes** from **$\Delta E_{00} = 0.87$ to $17.66$**.
2. **7 Signs (`TowerSignsDraw.cpp:17`, `TideCard.cpp:23`, `TideBook.cpp:24`, `TowerSquares.cpp:34`):**
   - **Deuteranopia:** `Crowds` (`#2B86DC`) ↔ `Far` (`#8D6BE8`) = **$\Delta E_{00} = 1.68$** (identical blue); `Strong` (`#F24A22`) ↔ `Flyers` (`#6CC24A`) = **$8.70$**.
   - **Protanopia:** `Strong` (`#F24A22`) ↔ `XP` (`#9A6410`) = **$\Delta E_{00} = 2.61$** (identical dark olive); `Crowds` ↔ `Far` = **$5.86$**.
   - **Tritanopia:** `Strong` (`#F24A22`) ↔ `Helper` (`#F05F8D`) = **$\Delta E_{00} = 5.69$**; `Slow` (`#17A7B8`) ↔ `Flyers` (`#6CC24A`) = **$10.09$** (Machado $8.67$).
   - **Cross-file mismatch:** `TowerSquares.cpp:34` uses hot pink `#F25CB4` for `Xp` instead of `#9A6410` from `TideCard.cpp:23` — colliding with `Helper` (`#F05F8D`) at **$\Delta E_{00} = 1.37$** under Tritanopia and **$8.97$** even in Normal vision.
   - **Low glyph contrast:** Four of the 7 signs (`Flyers` **1.95:1**, `Slow` **2.55:1**, `Helper` **2.75:1**, `XP` **2.89:1**) fail WCAG 3:1 graphical contrast between their inner glyph and disc, washing out at `R = 9 px` (`TideCard.cpp:40`).
   - **Proposed 7-sign palette:** Eliminates **every** severe pair ($\min \Delta E_{00}$ jumps from `1.68 / 2.61 / 5.69` to **`11.50 / 17.96 / 11.59`** across Deutan / Protan / Tritan), unifies `XP` to Mustard gold with dark `Ink` star, and raises every sign's WCAG contrast to **$\ge 3.44:1$** (3.99–13.46:1 for six of seven). Adding outer badge shapes + ground-ring patterns makes them readable even in monochrome.
3. **Health Bars, Card Meters, Placement & Warning Rings (`TidePaint.cpp`, `TideWorld.cpp`, `TideCard.cpp`, `TideWheel.cpp`):**
   - `Boss Soft/Dazed HP` (`Mustard`, `TidePaint.cpp:876`) vs `Boss Grit Interrupt Bar` (`Mustard`, `TidePaint.cpp:879`) = **$\Delta E_{00} = 0.0$** (identical color stacked 4 px apart with no label or stripe).
   - `Boss Warning Ring` (`Red`, `TideWorld.cpp:142`) on Coast Grass (`#4d9a3e`) / Desert Dirt (`#c98a55`) = **$\Delta E_{00} = 9.0$ / $7.8$** under Deuteranopia (danger zone blends into the island!).
   - `Surfer/Tank HP` (`Green`) vs `Boss HP` (`Red`) = **$\Delta E_{00} = 8.7$** under Deuteranopia; `Surfer HP` (`Green`) on Coast Grass = **$11.6\text{--}12.2$** in all modes.
   - `Surfer Normal HP` (`Green`) vs `Slowed HP` (`WaterLight`, `TideWorld.cpp:134`, `TidePaint.cpp:485`) drops from `53.2` to **`16.1`** under Tritanopia on a 6 px bar with no ice tick/border.
   - `Card Upgrade Gain` (`Mustard`) vs `Loss` (`Red`, `TideCard.cpp:48`) drops from `35.1` to **`16.2`** under Deuteranopia with no hatch or `▲`/`▼` cue.

---

## 1. The 15 Tower Colors (`Game/Source/WipeoutBuggy/TideMarks.cpp:11-27`)

`FTideMarks::Towers[15]` stores **linear RGB** values (`FLinearColor`). On the 3D stage (`FTideMarks::Plain`, `TideMarks.cpp:78`), each color is multiplied by `0.75f` before lighting/tone-mapping, and `FTideMarks::Mix` (`TideMarks.cpp:236`) blends the tower's own mesh paint 74% toward it (`Strong = 0.74, Bright = 0.85`).

### Worst Confused Pairs (Current Stage Colors `Color * 0.75`)

| Vision | Pair | Stage sRGB | $\Delta E_{00}$ (Viénot/Brettel) | $\Delta E_{00}$ (Machado) | What happens |
|---|---|---|---:|---:|---|
| **Normal** | Norbert ↔ Clamantha | `#D6A561` ↔ `#E1AC82` | **7.53** | 7.53 | Both look warm sand/tan ("pearl" is actually peach) |
| **Deuteranopia** | Lightning ↔ Ramp tower | `#E1BD15` ↔ `#82D621` | **2.46** | 2.37 | Identical vivid yellow |
| **Deuteranopia** | Water cannon ↔ Whirlpool | `#2161E1` ↔ `#7130D1` | **3.84** | 3.75 | Identical cobalt blue |
| **Deuteranopia** | Sublet ↔ Tank Topps | `#E16C55` ↔ `#4DB661` | **3.86** | 3.68 | Identical olive |
| **Deuteranopia** | Norbert ↔ Clamantha | `#D6A561` ↔ `#E1AC82` | **5.44** | 5.25 | Identical khaki |
| **Deuteranopia** | Tank Topps ↔ Norbert | `#4DB661` ↔ `#D6A561` | **7.63** | 7.66 | Same olive-tan cluster |
| **Deuteranopia** | Ramp tower ↔ Norbert | `#82D621` ↔ `#D6A561` | **7.93** | 7.60 | Same yellow-khaki cluster |
| **Deuteranopia** | Sublet ↔ Norbert | `#E16C55` ↔ `#D6A561` | **7.94** | 7.87 | Same olive-tan cluster |
| **Deuteranopia** | Ramp tower ↔ Lifeguard | `#82D621` ↔ `#E18215` | **8.09** | 7.95 | Same yellow-ochre cluster |
| **Deuteranopia** | Giant fan ↔ Decoy | `#21C0A5` ↔ `#E1458E` | **8.42** | 8.20 | Both collapse to neutral mid-grey |
| **Deuteranopia** | Tank Topps ↔ Clamantha | `#4DB661` ↔ `#E1AC82` | **8.44** | 8.51 | Same olive-khaki cluster |
| **Protanopia** | Tank Topps ↔ Norbert | `#4DB661` ↔ `#D6A561` | **0.87** | 0.25 | **Below JND (1.0): literally identical olive** |
| **Protanopia** | Lightning ↔ Ramp tower | `#E1BD15` ↔ `#82D621` | **3.42** | 3.07 | Identical bright yellow |
| **Protanopia** | Whirlpool ↔ Max Volume | `#7130D1` ↔ `#C621CB` | **5.06** | 4.48 | Identical deep blue |
| **Protanopia** | Water cannon ↔ Max Volume | `#2161E1` ↔ `#C621CB` | **5.52** | 4.78 | Identical blue |
| **Protanopia** | Norbert ↔ Clamantha | `#D6A561` ↔ `#E1AC82` | **6.04** | 6.33 | Identical khaki |
| **Protanopia** | Tank Topps ↔ Clamantha | `#4DB661` ↔ `#E1AC82` | **6.35** | 6.47 | Identical khaki |
| **Protanopia** | Giant fan ↔ Clamantha | `#21C0A5` ↔ `#E1AC82` | **9.35** | 10.08 | Both pale grey-khaki |
| **Protanopia** | Water cannon ↔ Whirlpool | `#2161E1` ↔ `#7130D1` | **9.93** | 8.43 | Deep blue cluster |
| **Tritanopia** | Norbert ↔ Clamantha | `#D6A561` ↔ `#E1AC82` | **2.52** | 2.87 | Identical pale pink |
| **Tritanopia** | Lifeguard ↔ Sublet | `#E18215` ↔ `#E16C55` | **4.15** | 4.40 | Identical salmon-red |
| **Tritanopia** | Decoy ↔ Sublet | `#E1458E` ↔ `#E16C55` | **5.14** | 5.96 | Identical coral-rose |
| **Tritanopia** | Giant fan ↔ Tank Topps | `#21C0A5` ↔ `#4DB661` | **5.44** | 5.24 | Identical sea-cyan |
| **Tritanopia** | Freezer ↔ Ramp tower | `#82D1E1` ↔ `#82D621` | **5.51** | 9.39 | Both bright sky-cyan |
| **Tritanopia** | Decoy ↔ Max Volume | `#E1458E` ↔ `#C621CB` | **7.29** | 10.67 | Same crimson-rose |
| **Tritanopia** | Freezer ↔ Giant fan | `#82D1E1` ↔ `#21C0A5` | **7.74** | 7.30 | Same light cyan |

### Worst Tower-vs-Island-Ground Blends (`TideLooks.cpp`)
Because the 3D stage already has a dark `TideInk` outer rim (`TideMarks.cpp:134`) and `TideCream`/`TideGold` step (`TideMarks.cpp:136`), the rim helps separate the stage silhouette — but the dyed tower meshes themselves blend into matching islands:
- `Sublet` on Desert/Dirt (`#c98a55`): **$\Delta E_{00} = 1.68$** (Deutan)
- `Auntie Ouch` on King's Stage (`#8a80c0`): **$\Delta E_{00} = 2.40\text{--}2.82$** (all 4 vision types)
- `Tank Topps` on Desert/Dirt (**$3.65$** Deutan) and Lagoon Grass (**$5.63\text{--}5.82$** all modes)
- `Lifeguard` on Coast Grass (**$4.04$** Protan)
- `Norbert` on Lagoon Grass (**$4.85$** Protan) and Coast Grass (**$7.85$** Protan)
- `Clamantha` on Sandcastle (**$5.57\text{--}7.56$** all modes)

### Suggested Fix for the 15 Towers (Improved Colors + 3 Stage Shapes)

**1. Spread the 15 colors across the full lightness range** (fix `Clamantha` to true pearl `#F5EFE0`, deepen `Sublet` to dark burgundy `#6E1828`, deepen `Tank Topps` to forest green `#156B2E`, deepen `Norbert` to rich signboard brown `#8A5622`, brighten `Auntie Ouch` to `#9C8CFF`).  
**2. Add 3 distinct stage rim shapes in `FTideMarks::Stage` (`TideMarks.cpp:131-149`)** using the 4 basic shapes `FTideMarks` already pools (`Cylinder`, `Sphere`, `Cube`, `Cone`) — zero new meshes needed:
- **Round (smooth drum):** `Freezer`, `Giant fan`, `Lightning`, `Max Volume`, `Tank Topps`
- **Notched (6 cream rim pips around the stage edge):** `Decoy`, `Whirlpool`, `Ramp tower`, `Norbert`, `Clamantha`
- **Striped (4 dark `TideInk` collar bands / ribs across the rim):** `Water cannon`, `Lighthouse`, `Lifeguard`, `Auntie Ouch`, `Sublet`

**Proven separation within every stage shape (color + shape combined, stage `Color * 0.75`):**

| Stage Shape | Towers (5 each) | Normal min $\Delta E_{00}$ | Deutan min $\Delta E_{00}$ | Protan min $\Delta E_{00}$ | Tritan min $\Delta E_{00}$ |
|---|---|---:|---:|---:|---:|
| **Round** | Freezer, Giant fan, Lightning, Max Volume, Tank Topps | **22.0** | **23.6** | **22.9** | **19.3** |
| **Notched** | Decoy, Whirlpool, Ramp tower, Norbert, Clamantha | **28.5** | **20.3** | **24.9** | **20.6** |
| **Striped** | Water cannon, Lighthouse, Lifeguard, Auntie Ouch, Sublet | **21.0** | **17.7** | **18.3** | **17.8** |

Every single pair within the same shape stays at **$\Delta E_{00} \ge 17.7$** across **all 4 vision modes**!

Drop-in replacement for `FTideMarks::Towers` (`Game/Source/WipeoutBuggy/TideMarks.cpp:11-27`):
```cpp
const FLinearColor FTideMarks::Towers[Tide::Kinds] = {
	{ .003f, .045f, .552f }, // water cannon: deep royal blue  [Striped]
	{ .254f, .807f, 1.00f }, // freezer: pale ice cyan         [Round]
	{ .000f, .381f, .262f }, // giant fan: sea teal            [Round]
	{ 1.00f, .753f, .010f }, // lightning: lemon yellow        [Round]
	{ 1.00f, .107f, .392f }, // decoy: bright rose pink        [Notched]
	{ .070f, .012f, .342f }, // whirlpool: deep indigo         [Notched]
	{ .198f, .745f, .009f }, // ramp: bright lime              [Notched]
	{ .658f, .011f, .011f }, // lighthouse: signal red         [Striped]
	{ 1.00f, .198f, .000f }, // lifeguard: safety orange       [Striped]
	{ .479f, .022f, .672f }, // Max Volume: vivid magenta      [Round]
	{ .332f, .262f, 1.00f }, // Auntie Ouch: light periwinkle  [Striped]
	{ .156f, .009f, .021f }, // Sublet: dark burgundy          [Striped]
	{ .007f, .147f, .027f }, // Tank Topps: forest green       [Round]
	{ .254f, .093f, .016f }, // Norbert: signboard brown       [Notched]
	{ .913f, .863f, .745f }  // Clamantha: true pearl white    [Notched]
};
```
And in `FTideMarks::Stage` (`TideMarks.cpp:137`), add a shape lookup (`enum { Round, Notched, Striped }`) that places 6 `TideCream` spheres (`Radius = 75`) around the rim for `Notched`, or 4 radial `TideInk` cubes (`Width = Wide * 0.96, Thick = 85`) across the rim for `Striped` (optional F1 switch `"Distinct stage shapes for colour blindness"` right inside `FTideMarks::Tuning`, `TideMarks.cpp:322`).

---

## 2. The 7 Signs (`TowerSignsDraw.cpp`, `TideCard.cpp`, `TideBook.cpp`, `TowerSquares.cpp`)

The 7 signs (`Tide::Sign`: `Crowds`, `Strong`, `Slow`, `Flyers`, `Far`, `Helper`, `XP`) already have **7 distinct inner silhouettes**, which is a great foundation — *when drawn large*. However:
1. At `R = 9 px` (`TideCard.cpp:40`) and `R = 13–14 px` (`TideCard.cpp:557`, `TidePaint.cpp:707`), players rely heavily on **disc color** AND **glyph-to-disc contrast**.
2. On 3D special squares (`TowerSquares.cpp:133`), `DrawGround` paints **only a colored ring** with no inner shape when the floating sign isn't shown.
3. `TowerSquares.cpp:34` paints `Xp` hot pink (`#F25CB4`), contradicting `TideCard.cpp:23` and `TideBook.cpp:24` (`#9A6410` brown + Mustard star).

### Confused Sign Pairs (Current vs Proposed)

| Vision | Current worst pairs ($\Delta E_{00}$) | Proposed worst pairs ($\Delta E_{00}$) |
|---|---|---|
| **Normal** | Min `21.03` (0 fails); **but** `TowerSquares::Xp` (`#F25CB4`) ↔ `Helper` (`#F05F8D`) = **`8.97` FAIL** | Min **`29.77`** (0 fails, 0 warnings; XP unified!) |
| **Deuteranopia** | **`Crowds` ↔ `Far` = `1.68` FAIL**, **`Strong` ↔ `Flyers` = `8.70` FAIL**, `Strong` ↔ `XP` = `11.82`, `Crowds` ↔ `Slow` = `13.41`, `Slow` ↔ `Far` = `13.81` | **0 fails!** Tightest pair: `Strong` ↔ `Flyers` = **`11.50`** |
| **Protanopia** | **`Strong` ↔ `XP` = `2.61` FAIL**, **`Crowds` ↔ `Far` = `5.86` FAIL**, `Slow` ↔ `Helper` = `12.39` | **0 fails, 0 warnings!** Tightest pair: `Crowds` ↔ `Helper` = **`17.96`** |
| **Tritanopia** | **`Strong` ↔ `Helper` = `5.69` FAIL**, `Slow` ↔ `Flyers` = `10.09` (Machado `8.67`), **`TowerSquares::Xp` ↔ `Helper` = `1.37` FAIL** | **0 fails!** Tightest pair: `Helper` ↔ `XP` = **`11.59`** |

### Foreground-to-Disc Contrast (WCAG 2.1, Minimum 3.0:1 for Graphical Icons)

| Sign | Current Disc + Glyph | Current min WCAG | Proposed Disc + Glyph | Proposed min WCAG |
|---|---|---:|---|---:|
| **Crowds** | `#2B86DC` + Cream | 3.04:1 | `#1A6ED8` + Cream | **3.99:1** |
| **Strong** | `#F24A22` + Cream | **2.76:1** (Deut) | `#B82218` + Cream | **4.87:1** |
| **Slow** | `#17A7B8` + Cream | **2.26:1** (Prot) | `#5CE8FF` + **Ink** | **10.70:1** |
| **Flyers** | `#6CC24A` + Cream | **1.78:1** (Prot) | `#1C8A4B` + Cream | **3.44:1** |
| **Far** | `#8D6BE8` + Cream | 3.36:1 | `#321B6B` + Cream | **13.46:1** |
| **Helper** | `#F05F8D` + Cream | **2.45:1** (Deut) | `#E678A8` + **Ink** | **5.05:1** |
| **XP** | `#9A6410` + Mustard (`#F25CB4` sq.) | **2.83:1** (Trit) | `#FDB92A` + **Ink** | **9.08:1** |

### Exact Suggested Code Changes for the 7 Signs (with Outer Shape Upgrades)

- **`Game/Source/WipeoutBuggy/TowerSignsDraw.cpp:15-19`:**
  ```cpp
  FLinearColor Color(int32 Kind)
  {
      static const FLinearColor Colors[] = { Hex(0x1A6ED8), Hex(0xB82218), Hex(0x5CE8FF), Hex(0x1C8A4B), Hex(0x321B6B) };
      return Kind >= 0 && Kind < Count ? Colors[Kind] : NavyLight;
  }
  ```
  And in `TowerSigns::Draw` (`TowerSignsDraw.cpp:25-72`), use `const FLinearColor Glyph = Kind == Slow ? Ink : Cream;` so the snowflake on bright ice cyan (`#5CE8FF`) jumps from **2.26:1** to **10.70:1** contrast!
- **Outer badge shapes (so even monochrome / tiny `R = 9` icons read without relying on hue):**
  - `Crowds`: Circle (current)
  - `Strong`: Rounded square / shield (flat top, pointed bottom)
  - `Slow`: Rotated diamond / 6-point hex
  - `Flyers`: Circle with twin notch or upward chevron ring
  - `Far`: Double-ring target disc (outer `Cream` ring inside `Ink` rim)
  - `Helper`: Rounded square (`#E678A8`) with `Ink` plus `+`
  - `XP`: Circle (`#FDB92A` Mustard) with `Ink` 5-point star
- **`Game/Source/WipeoutBuggy/TideCard.cpp:23-25` (locked — owner to apply) and `TideBook.cpp:24-27`:**
  Replace:
  ```cpp
  P.Circle(C,R,Kind == Tide::ForXp ? Hex(0x9A6410) : Hex(0xF05F8D),FMath::Max(1.7f,R*.15f),Ink);
  if (Kind == Tide::ForXp) { P.Star(C,R*.68f,Mustard); return; }
  P.Fill(C-FVector2f(R*.58f,R*.19f),{R*1.16f,R*.38f},Cream,2); P.Fill(C-FVector2f(R*.19f,R*.58f),{R*.38f,R*1.16f},Cream,2);
  ```
  With:
  ```cpp
  const float Rim = FMath::Max(1.7f, R * .15f);
  if (Kind == Tide::ForXp) { P.Circle(C, R, Mustard, Rim, Ink); P.Star(C, R * .68f, Ink); return; }
  P.Outlined(C - FVector2f(R, R) * .92f, FVector2f(R, R) * 1.84f, Hex(0xE678A8), R * .35f, Rim, Ink);
  P.Fill(C - FVector2f(R * .58f, R * .19f), { R * 1.16f, R * .38f }, Ink, 2); P.Fill(C - FVector2f(R * .19f, R * .58f), { R * .38f, R * 1.16f }, Ink, 2);
  ```
- **`Game/Source/WipeoutBuggy/TideCard.cpp:233` (locked — owner to apply):**
  Change `Hex(0xF05F8D)` to `Kind == Tide::ForXp ? Mustard : Hex(0xE678A8)`.
- **`Game/Source/WipeoutBuggy/TowerSquares.cpp:34-43`:**
  Change `Color(Xp)` from `Sign::Hex(0xF25CB4)` to `Sign::Mustard` (unifying XP across cards, book, and special squares!), and in `DrawGround` (`TowerSquares.cpp:133`), add a second inner pattern cue (e.g. concentric inner ring for `Far`, bright diamond/star pulse for `Xp`) so ground discs aren't color-only.

---

## 3. Health Bars, Card Meters & Warning/Placement Rings

| Element & Location | Pair Compared | Norm | Deut | Prot | Trit | Problem & Concrete Fix |
|---|---|---:|---:|---:|---:|---|
| **Boss Soft/Dazed HP vs Grit Bar** (`TidePaint.cpp:876-879`) | `Mustard` vs `Mustard` | **0.0** | **0.0** | **0.0** | **0.0** | **Identical color 4 px apart!** Add diagonal `Ink` stripes or a `"DAZED"` tag on the boss HP bar when `U.Soft > 0` (`TidePaint.cpp:876`), and give the Grit wind-up bar (`TidePaint.cpp:879`) bright `WaterLight` (`#57B4F5`) or `Cream` fill + a tiny `"STOP"` / shield tick on the left. |
| **Boss Warning Circle vs Grass / Dirt** (`TideWorld.cpp:142-144`) | `Red` vs `#4d9a3e` / `#c98a55` | 62.1 / 18.7 | **9.0 / 7.8** | **13.8 / 13.9** | 48.0 / 14.1 | **Danger ring vanishes into grass & dirt for red-green color blindness!** Add a high-contrast dashed or inner `Cream` (`#FBF0D0`) ring next to the `Ink` outline (`TideWorld.cpp:144`) and an `X`/exclamation pulse at the center (`FTideMarks::Bang` already draws one above the boss, but the ground zone itself is red-only). |
| **Surfer/Tank HP vs Boss HP** (`TidePaint.cpp:262,485,876`, `TideWorld.cpp:119,134`) | `Green` vs `Red` | 65.6 | **8.7** | 25.4 | 50.7 | Same muddy olive under Deuteranopia (partly mitigated by screen position & size). Deepening Boss HP to crimson `#D92626` + keeping a bright `Cream` border on the Boss bar separates them cleanly. |
| **Surfer HP vs Coast Grass** (`TideWorld.cpp:134`) | `Green` vs `#4d9a3e` | **12.1** | **12.2** | **11.9** | **11.6** | Tiny 6 px green bar on green grass blends in once damaged. Add a 1 px `Ink` border padding (already drawn as background, extend by 1.5 px around the fill) and shift healthy bar to brighter `#35D66A` or `#2EB85C` with a 1 px `Cream` top edge when over grass. |
| **Surfer Normal HP vs Slowed HP** (`TidePaint.cpp:485`, `TideWorld.cpp:134`) | `Green` vs `WaterLight` | 53.2 | 57.1 | 56.0 | **16.1** | Drops sharply under **Tritanopia** on a 6 px bar with no shape cue. Add a tiny ice-diamond/chevron (`5×6 px`, `Foam`/`#5CE1FF`) immediately right of the bar whenever `U.Slow > 0`! |
| **Card Upgrade Gain vs Loss** (`TideCard.cpp:48`) | `Mustard` vs `Red` | 35.1 | **16.2** | 27.9 | 21.9 | On 14 px ticks, Deutan players can hesitate on whether a path switch gains or loses a stat. Add a `1 px` diagonal hatch or small `-` / `▼` notch on lost ticks (`Then < Was`) and deepen loss to `#C91D38` (crimson). |
| **3D Placement Valid vs Invalid** (`TideWorld.cpp:111`) | `#53FFCE` vs `Red` | 71.5 | 30.3 | 39.1 | 75.7 | Color contrast is already good (`>= 30`), **but** invalid placement is still a solid ring just like valid placement: drawing the invalid ring **dashed** (skipping every second segment in `TideWorld.cpp:113` and `TidePaint.cpp:272`) makes blocked ground unmistakable even in monochrome. |
| **Tank Health Bar** (`TideWorld.cpp:119`, `TidePaint.cpp:262`) | Always `Green` | — | — | — | — | Add a crisp numeric life label (`18 / 20`) beside or inside the tank bar (and switch fill to striped crimson below 30% life) so low-life urgency never depends on noticing the tank's facial expression. |

### Exact Drop-In Snippets for Locked UI Files (Owner to Apply)

1. **`Game/Source/WipeoutBuggy/TidePaint.cpp:485`** (slowed surfer bar — add ice diamond cue):
   ```cpp
   if (!U.Boss() && U.Health < U.Max && U.Down <= 0)
   {
       const FVector2f BarAt = At + FVector2f(-Size * .44f, -Size * .68f - 11 - Lift);
       P.Bar(BarAt, { Size * .88f, 9 }, U.Health / U.Max, U.Slow > 0 ? Hex(0x5CE1FF) : Green, 4, false);
       if (U.Slow > 0) P.Shape({ BarAt + FVector2f(Size * .88f + 3, 4.5f), BarAt + FVector2f(Size * .88f + 7, 0.f), BarAt + FVector2f(Size * .88f + 11, 4.5f), BarAt + FVector2f(Size * .88f + 7, 9.f) }, Foam);
   }
   ```
   *(Apply the same ice diamond to `Game/Source/WipeoutBuggy/TideWorld.cpp:134`.)*
2. **`Game/Source/WipeoutBuggy/TidePaint.cpp:876-879`** (boss soft/dazed bar vs grit interrupt bar):
   ```cpp
   P.Bar({ L, 148 }, { Long, 22 }, U.Health / U.Max, U.Soft > 0 ? Mustard : Hex(0xD92626), 8);
   if (U.Soft > 0) P.Hazard({ L + 4, 150 }, { FMath::Max(0.f, Long * (U.Health / U.Max) - 8.f), 18 });
   P.Text(UTF8_TO_TCHAR(Tide::Visitors[U.Type].Name), { L + Long * .5f, 112 }, EFont::Sign, Bosses < 2 ? 30 : 26, Cream, EAlign::Center, 5);
   if (U.Plan > 0 && U.GritFull > 0 && U.GritFull < 1e8f) P.Bar({ L + Long * .19f, 174 }, { Long * .62f, 14 }, FMath::Clamp(U.Grit / U.GritFull, 0.f, 1.f), WaterLight, 6);
   ```
   *(Reuses `Sign::FPainter::Hazard` stripes that already exist in `SignKit.cpp:528`!)*
3. **`Game/Source/WipeoutBuggy/TideCard.cpp:48`** (upgrade comparison meter — distinguish loss from gain by shape + crimson):
   ```cpp
   if (High > .04f)
   {
       const bool bLoss = Then < Was;
       const float W = FMath::Max(Wide * High, 3.f);
       P.Fill(A, { W, 14 }, bLoss ? Hex(0xC91D38) : Mustard, 3);
       if (bLoss && W >= 6.f) P.Line({ A + FVector2f(2, 12), A + FVector2f(W - 2, 2) }, Ink, 2.f);
   }
   ```
4. **`Game/Source/WipeoutBuggy/TideWorld.cpp:144`** (boss warning ring — add bright `Cream` inner rim so it reads on grass/dirt under Deutan/Protan):
   ```cpp
   P.Line(Edge, Ink.CopyWithNewOpacity(.85f), 11);
   P.Line(Edge, Cream.CopyWithNewOpacity(.9f), 7);
   P.Line(Edge, Sign::Red, 4);
   ```

---

## 4. Bonus Finding: The 14 Merged Tower Colors (`TideMarks.cpp:34-37` & `TideCard.cpp:565`)

Because `FTideMarks::Merged[14]` mirrors `FTideBoard::Shade`, we ran it through `colors.py` as well:
- **Normal:** 2 severe pairs already (`Merge5` `#7C5ECD` ↔ `Merge12` `#6C4DE1`, $\Delta E_{00} = 6.06$; `Merge11` `#3C58C2` ↔ `Merge12`, $9.74$).
- **Protanopia:** **8 severe pairs**, worst **`Merge7` ↔ `Merge11` = `1.83`** (Machado `2.08`), `Merge5` ↔ `Merge7` = `3.67`, `Merge11` ↔ `Merge12` = `4.23`.
- **Deuteranopia:** **7 severe pairs**, worst `Merge11` ↔ `Merge12` = `4.77`, `Merge5` ↔ `Merge7` = `5.24`.
- **Tritanopia:** **6 severe pairs**, worst `Merge11` ↔ `Merge12` = `5.37`, `Merge2` ↔ `Merge10` = `6.21`.
- **Mitigation already in the game:** Merged towers show their one enlarged silhouette (`bOneThing`) AND stand on a two-color stage (`Color` on top, `Mate` color on the lower rim in `TideMarks.cpp:138`). Shifting `Merge12` from blue-violet to bright turquoise/gold or deepening `Merge11` removes the Normal/Protan blue-purple cluster.

---

## How It Was Proven

- **Color audit tool:** `/usr/bin/python3 harness/tide/colors.py --png docs/findings/tide-16-colors-swatches.png` — parses the live C++ arrays directly from `Game/Source/WipeoutBuggy/` and computes exact Viénot (1999) / Brettel (1997) + Machado (2009) CIEDE2000 distances and WCAG 2.1 contrast ratios for every pair.
- **Visual inspection:** `docs/findings/tide-16-colors-swatches.png` rendered and visually inspected.
- **Tower Defense regression check:** `bash harness/tide/check.sh` passed cleanly (no game rules changed):
  - `good  towers`, `good  merges`, `good  legends`, `good  talents`, `good  fuzz`
  - `level 1: 89%`, `level 2: 68%`, `level 3: 24%`

## What Stays Unproven

- In-engine Unreal 5.9 lighting, sunset/evening warmth (`TideLooks` time-of-day shift), and ACES filmic tone-mapping on the dyed tower meshes (linear-to-sRGB matches UI/stage flat brightness, while ACES desaturates highlights slightly in 3D).
- Testing with actual color-blind human players in motion during dense waves.
- Applying the suggested changes to locked UI files (`TideCard.cpp`, `TidePaint.cpp`) and `TideMarks.cpp`/`TowerSignsDraw.cpp` (intentionally left as exact drop-in proposals per the job brief and file locks).
