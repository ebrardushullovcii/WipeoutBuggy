# What the five newest towers share

For Auntie Ouch, Sublet, Tank Topps, Norbert and Clamantha. **Not compiled.** Files: `ShoreKit.h`, `ShoreKit.cpp`, `ShoreTry.h`, `ShorePage.cpp`. Hooks: [five-towers-first.patch](five-towers-first.patch), after Max Volume's and before the five. [Back to the overview](README.md)

The design is `docs/new-towers.md` on `main`, and the numbers are its rows without changes. All five have models now, and none has a sound of its own yet.

## Hooks

| File | Where | What |
|---|---|---|
| `RoundGame.cpp` | `Fight`, after `FMax::Advance` | `FShore::Advance`. Moves what is in the air, and what goes on while a tower is knocked out |
| `RoundGame.cpp` | `TowerBeside` | `FShore::Beside` instead of `Site->Near`, because Sublet isn't always on his square |
| `Arsenal.cpp` | After `FWhistler::Draw` | `FShore::Draw`. All loose pieces |
| `RoundScreens.cpp` | The circle of the tower you picked | `FShore::Middle` instead of its location |
| `RoundTest.cpp`, `RoundTest.h` | Four lists | 15 towers instead of 10 |

## Until the models are there

**This part is history once [finished-models.patch](finished-models.md) is in.** It takes the stand-ins of Sublet, Tank Topps, Norbert and Clamantha out again.

- **Figures:** each tower builds itself out of Unreal's own shapes, and its upgrades add shapes. When its parts are in the import, that stays away by itself (`IsPlain()`).
- **Loose pieces:** `FToy::Put` draws the real piece as soon as `props.json` has its name, and a few shapes until then. The names are the ones from the model brief. Where the brief has none, the guide of that tower says which name I chose.
- **Moves** have the names from the brief. A move that doesn't exist is skipped quietly.
- **Sounds** are existing ones from the game, chosen in `SoundBoard.cpp`. Only the file names there have to change later.
- **Import:** add each tower to `Import-Art.ps1`, `TOWERS` in `build_round.py` and `export_round.py` when its model is there. That isn't in the patches, because an export of a missing file would stop.
- **Pictures** for the cards are called `ouch-0`, `sublet-0`, `topps-0`, `norbert-0`, `clamantha-0` and so on.

## Surfers who walk freely

`FShore::Ways` is the one place that says where people walk. It knows the open roads, and it learns wherever somebody walks off them. When walking everywhere is in, let it ask your new paths. `CanStand`, `Straight` and `FindWay` look at the ground itself, so they work anywhere on the map.

## Test

1. F1, **New towers:** "Put all five on the closest squares".
2. "Its best trick" with each of them close to you. That needs tier 6, and a wave that's running.
3. Set "How hard all five hit" to 0% and to 500%, and look at the tower report.
4. Knock out and repair each one, during its best trick too.
5. Look at 200 surfers with all five at tier 6: does it stay smooth? `FindWay` and `FShore::Draw` are the first places to measure.
6. Restart, and leave to the menu in the middle of a wave. Nothing may stay behind.
