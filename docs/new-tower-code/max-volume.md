# Max Volume, the speaker

Data name `MaxVolume`. **Not compiled, and he has no 3D model yet.** Files: `MaxAct.h`, `MaxAct.cpp`, `MaxPage.cpp`. Hooks: [max-volume.patch](max-volume.patch), after Whistler's. The design is `docs/max-volume.md` on `main`. [Back to the overview](README.md)

Until his model is there he's a plain figure out of Unreal's own shapes: a blue V with a loudspeaker for a mouth, and a flip chart with his sayings. When his parts are in the import, the plain figure stays away by itself. `Ready` is `False`, so he's only on the F1 page.

## The three corrections from the towers agent

1. **The Mega Battery** gives away what it saved up, so a boost would have gained nothing. `StormTowers.cpp` divides what it subtracts by the boost now.
2. **A tape's faster fire:** `FMax::Advance` calls `LinkTowers()` in the step a tape starts and in the step it ends.
3. **He has no `Range`:** `FMax::Reach` gives his `PepRadius` for the circles, `FMax::Worth` picks squares for the automatic players, and the building screen says "Max Volume: +20% for 3 towers" instead of lighting up a road.

Tapes and the boost of your own weapons belong to the round (`FStage` in `MaxAct.cpp`), and everything points at towers with `TWeakObjectPtr`.

## Hooks

| File | Where | What |
|---|---|---|
| `TowerAct.cpp` | Above and in `FTowerAct::For` | `MakeMax` |
| `Crowd.cpp` | Start of `ACrowd::Hurt` | `FMax::Boost(*Round, From)`. The only place where damage goes up |
| `StormTowers.cpp` | Mega Battery | `/ FMax::Boost(*Round, Me)` |
| `RoundGame.cpp` | `SurferHurt`, after `T->Feed(Share)` | `FMax::Paid`, his 35% of the XP |
| `RoundGame.cpp` | End of `LinkTowers` | `FMax::Link` |
| `RoundGame.cpp` | `Fight`, after `TowersHelpCar` | `FMax::Advance` |
| `RoundScreens.cpp` | The two circles, and `Reach` | `FMax::Reach`, `FMax::Preview`, `FMax::Promise`. The label is a small function now, because two places need it |
| `RoundTest.cpp`, `RoundTest.h` | `PickSite`, and four lists | `FMax::Worth`. He's the tenth tower, and the lists had nine places |
| `SoundBoard.cpp`, `TowerLooks.inl` | As for the others | His cues and his card |
| `tower_stats.csv`, `tower_upgrades.csv`, `towers.csv`, `unlocks.csv` | New rows | From the design. The two merged towers are left out |

**His sounds are only on `main`.** Until it's merged into `towers`, he's silent. His card picture (`max-0` and so on) doesn't exist yet either.

## Test

1. Build two water cannons, then F1, **Max Volume:** put him between them. Both put on a sweatband with a snap, and he turns to each of them.
2. Look at the sweatband on every tower, also at tier 6. "How high" and "How wide" on the F1 page move them all. The places are in `Places` at the top of `MaxAct.cpp`.
3. Compare damage with "Boost for towers near him" at 0% and at 500%.
4. Knock him out. The bands come off at once. Repair him and they come back.
5. Pass him during a wave. A tape flies onto your roof. Pass a tower he can't reach: it gets the tape and the band, and the tape is gone from the roof.
6. Audiobook 2: that tower fires 25% faster for exactly as long as the tape plays.
7. Two of him next to one tower: only the better boost counts. "Boosts add up" on the F1 page changes that.
8. Big Talk 6: "Turn him all the way up". The boost starts when the needle hits MAX, 1.15 seconds in, and then lasts the whole 6 seconds.
9. A charged Mega Battery with and without him. With him it has to do more damage in all.
10. Pause, a new wave, replacing him and a restart. No tape and no band may stay behind.

## Good to know

- `CarPep` counts for weapons. Ramming (`Ram`) and tricks (`Trick`) are left out.
- **What the model needs:** moves with the names from the design (`Idle`, `Point`, `Flip`, `TapeThrow`, `Keynote`, `OnAir`, `KnockedOut`, `Revive`), and one line each in `Import-Art.ps1` and `TOWERS`. Turning his waist to a neighbour, the sheets and the needle need code once the part names are known. The angle is already in `Facing`.
- Not done: his baby for the roof tower, the two merged towers, and a sign on the screen that your weapons are boosted.
