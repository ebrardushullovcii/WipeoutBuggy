# Whistler, the lifeguard post

Data name `LifeguardPost`. **Not compiled.** Files: `WhistlerAct.h`, `WhistlerAct.cpp`, `WhistlerPage.cpp`. Hooks: [whistler.patch](whistler.patch), after Glare's. [Back to the overview](README.md)

**ebrar's two decisions are in:** the rescue at Rescue 6 works by itself when your car dies, with a long wait, and there can be at most as many lifeguard posts as the map has entrances for enemies.

## What he does

| Tier | Beach Patrol | Rescue |
|---|---|---|
| Built | Two lifeguards block the road and he throws rings. He also repairs towers nearby that were knocked out | |
| 1 | A third one, and they carry surfers off | Repairs faster and heals |
| 2 | They last longer | Drive past and two hop on your roof |
| 3 | Strong enough for the big ones | Drive past and he patches your car up. Bigger rings |
| 4 | They arrive with a belly flop | Towers nearby take half the damage |
| 5 | On every road nearby | A helicopter brings rings and repairs everywhere |
| 6 | The Big Hunk carries a whole armful and wrestles bosses | Wrecked? The helicopter brings you back |

## Hooks

| File | Where | What |
|---|---|---|
| `TowerAct.cpp` | `FTowerAct::For`, `TowerFit::Stand` | `MakeWhistler`. He faces the road like Kicker, because cars drive through him |
| `RoundGame.cpp` | Where `Lose(true)` is called | `if (Health <= 0.f && !FWhistler::Rescue(*this))` |
| `RoundGame.cpp` | `Fits` | `FWhistler::Room(*this, Type) &&` for the limit |
| `TowerActor.cpp` | `HurtTower` | `* FWhistler::Jackets(*this)` |
| `Crowd.h`, `Crowd.cpp` | `FSurfer`, `Beat` | `bWhole`: a crowd carrier that is carried off doesn't burst. **His file needs it to compile** |
| `Arsenal.cpp` | After `DrawLoot` | `FWhistler::Draw(*Round, Props)` |
| `SoundBoard.cpp`, `TowerLooks.inl` | As for the others | His cues and his card |
| `Import-Art.ps1`, `Import-Weapons.ps1` | `$pieces`, and after the export | The tower, and his lifeguards from `lifeguards.blend` |
| `bake_props.py` | `PIECES`, and the new `clips` | `Guard`, `GuardCap`, `GuardMuscle`, `GuardHunk`, only with the moves the game plays |
| `build_round.py`, `export_round.py` | As for the others | |
| `tower_stats.csv`, `tower_upgrades.csv`, `towers.csv` | His rows | From `package-c`. `Ready` is `True` |
| `rules.csv` | New row | `LifeguardsPerEntrance`, 1 |

## Test

1. F1, **Whistler:** tier 0 and 25 surfers. Two lifeguards jump onto the road and surfers stop at them. When one has had enough he walks home.
2. Drive through him, slowly and fast. The sides are solid, the way through is free.
3. Beach Patrol 1: the carried surfer has to lie on his shoulder.
4. Beach Patrol 6: 25 surfers, then a boss. The Big Hunk holds it and throws out whoever comes close.
5. Rescue 2: two lifeguards lie on your roof, and jump off at the next group. Try it with every car, their roofs differ.
6. **Rescue 6, the riskiest part:** "Wreck my car" on the F1 page during a wave. You hang under the helicopter for about 3.6 seconds, land on the closest road with a splash and keep driving. The round must not end.
7. Wreck the car again right away. This time the round has to be lost.
8. Build as many as the map has entrances. The next square turns red.
9. Knock him out while lifeguards carry somebody. They let go and walk home.

## Good to know

- `props.exr` gets about 2,500 rows taller. Look at the height that `bake_props.py` prints, it has to stay under 8192.
- At the limit the preview only turns red. A line that says why would help.
- Surfers have moves for being carried in `surfers-carried.blend`. The game doesn't have them in `ESurferClip` yet, so they use `Dragged` and `Dropped`.
- He posts his lifeguards on roads. With surfers who walk freely they need another place, see `Post` and `SendGuards`.
- Riders and a weapon can want the same place on the roof.
