# Gurgle, the whirlpool

Data name `Whirlpool`. **Not compiled.** Files: `GurgleAct.h`, `GurgleAct.cpp`, `GurglePage.cpp`. Hooks: [gurgle.patch](gurgle.patch). [Back to the overview](README.md)

## What he does

| Tier | Spin Cycle | Plughole |
|---|---|---|
| Built | Opens a whirlpool in the biggest group. It holds light surfers, turns them round and hurts them | |
| 1 | Bigger, and whoever comes out takes more damage | Hurts more |
| 2 | Drift within 20 m and it spins faster and wider | Everybody comes out wet |
| 3 | Two whirlpools at once | Surfers who are nearly beaten go down the drain |
| 4 | Dizzy surfers hit each other | Swallows the strongest surfer nearby |
| 5 | Holds the big ones too and washes their armor off | Whoever goes down comes back up as a geyser |
| 6 | Maelstrom over the whole road | Flushes even a boss back 90 m |

## Hooks

| File | Where | What |
|---|---|---|
| `TowerAct.cpp` | Above and in `FTowerAct::For` | `MakeGurgle` |
| `SoundBoard.cpp` | Before `"Build"`, and in `Quiet` | His cues. The music steps back for the maelstrom and the Royal Flush |
| `TowerLooks.inl` | End | His card |
| `Import-Art.ps1` | `$pieces` | `tower:Whirlpool` |
| `build_round.py` | `TOWERS`, `make_moves`, `make_sounds` | His folder. Moves can have a `size` track now, and don't need `support` and `ball_radius` |
| `export_round.py` | `when()` and the lighter versions | Like Decoy |
| `tower_stats.csv`, `tower_upgrades.csv`, `towers.csv` | His rows | From the branch `package-c`, plus `StirReach` and `BigSlow`. `Ready` is `True` |

## Test

1. F1, **Gurgle:** put him down at tier 0, then "25 surfers". A whirlpool opens, they turn clockwise and come out alive or thrown.
2. Spin Cycle 2: drift beside a whirlpool. It gets wider and faster, and stops doing that when you stop.
3. Spin Cycle 6 on a bridge and on a slope. The water has to lie along the road and not stick out.
4. Plughole 4: the swallowed surfer has to fly into his mouth, not beside it.
5. Plughole 6 with a boss. It sinks, comes up 90 m further back and walks on from there. **This is the riskiest part.**
6. Replace him while a whirlpool is open, and restart the round. Nothing may stay behind.

## Good to know

- There are no `Swirled` and `Flushed` moves for surfers in `ESurferClip` yet, so they use `Spun` and `Dropped`.
- The rim glass (`X_Whirl_Rim`) uses the see-through material. Look at it in front of water.
