# Glare, the lighthouse

Data name `Lighthouse`. **Not compiled.** Files: `GlareAct.h`, `GlareAct.cpp`, `GlarePage.cpp`. Hooks: [glare.patch](glare.patch), after Gurgle's. [Back to the overview](README.md)

## What she does

| Tier | Searchlight | Lookout |
|---|---|---|
| Built | Her beam goes round and sets surfers on fire. Towers nearby reach farther | |
| 1 | Burns hotter | They reach even farther |
| 2 | The beam follows your car | Helps towers farther away |
| 3 | One very hot spot | Lit surfers take more damage from everything |
| 4 | Fire spreads | Your weapons cover more ground near her |
| 5 | One beam follows you, the other goes round | The foghorn: every tower nearby shoots again at once |
| 6 | High Noon: everybody around burns | Every tower on the map reaches farther |

## Hooks

| File | Where | What |
|---|---|---|
| `TowerAct.cpp` | Above and in `FTowerAct::For` | `MakeGlare` |
| `TowerActor.h` | After `Every` | `Hurry(Seconds)` for the foghorn. **Her file needs it to compile** |
| `Arsenal.cpp` | `const float Area = 1.f + P.Area` | `+ FGlare::CarArea(Now())` for High beams |
| `SoundBoard.cpp` | Before `"Build"`, and in `Quiet` | Her cues |
| `TowerLooks.inl` | End | Her card |
| `Import-Art.ps1` | `$pieces` | `tower:Lighthouse` |
| `build_round.py` | `TOWERS`, `make_moves`, `make_round`, `make_sounds` | She has no `moves.json`, and five joints without a shape |
| `export_round.py` | `when()` and `todo` | Reads her tier table and exports her empty joints |
| `tower_stats.csv`, `tower_upgrades.csv`, `towers.csv` | Her rows | From `package-c`. `Ready` is `True` |

**Weapons that count their area themselves** don't get High beams yet: `Arsenal.cpp` around 462 and 509, and `ArsenalWeapons.cpp` around 245, 1143 and 1350.

## Test

1. F1, **Glare:** tier 0 and 25 surfers. The beam turns once in 6 seconds and only burns whoever it touches.
2. The beam has to leave her eye and end on the ground, on flat ground and on a hill.
3. Searchlight 2: drive around her. Head and beam follow you without jumping when you pass behind her.
4. Searchlight 5: two beams, one on you and one going round.
5. Searchlight 6: "High Noon" on the F1 page. Look at the frame rate with a full road, it lights everybody at once.
6. Lookout 5 with three towers next to her: all shoot at the same moment.
7. Knock her out and repair her. Her head drops and comes up again, and no light stays on.

## Good to know

- All her moves are in code (`FMood` and the lists above `Face`), because the art came without a moves file.
- At most 16 burning shorts are drawn. That's a number on her F1 page.
