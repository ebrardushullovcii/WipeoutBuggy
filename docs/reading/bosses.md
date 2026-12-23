# Reading review: boss pull requests #183 and #185

Remaining items that can only be verified in Unreal on the combined branch `read-bosses-2` (all certain findings from the first pass are fixed as commits on `read-bosses-2`).

## Still to check in Unreal

1. **`Game/Source/WipeoutBuggy/BossMoves.cpp:397-402` and `Game/Source/WipeoutBuggy/Crowd.cpp:580` — Kite Captain takeoff height transition depends on how `Take_Off` is authored**
   - **What goes wrong and when:** During `Fall`, `Crash`, `Down`, and `TakeOff`, `S.Lift` stays `0.f` and `S.Pos.Z` sits on the ground. When `TakeOff` finishes, `EndAct(S)` sets `S.DownUntil = Now`, and on the next frame `ACrowd::Move()` interpolates `S.Lift` from `0.f` back to `430.f` (`CaptainHeight`) at rate `1.8f` (~2 s). If the `Take_Off` clip already lifts the mesh from ground level up to 4.3 m (the inverse of `WipeoutA`, which starts up in the air while standing on the ground), he will snap 4.3 m down to the ground on the frame `TakeOff` switches to `Run` and then float slowly back up.
   - **Certainty:** Uncertain until `kite-captain.glb`'s `Take_Off` clip end height is seen in Unreal.

2. **`Game/Source/WipeoutBuggy/BossMoves.cpp:434,445,509` and `Game/Source/WipeoutBuggy/Bosses.cpp:191` — `LaneRoom` (400 cm) gate on narrow Dam and Redwater roads**
   - **What goes wrong and when:** Shark Rider refuses to dive when `Room(S.Road, S.Along) < 400 cm`, and `FindWayUp()` skips towers and landing spots with `Room < 400 cm`; Surf Van also keeps its doors shut below `400 cm`. If long stretches of Redwater's canyon or the Dam's roads measure under 4 m half-width in `MeasureRoads()`, Shark Rider may rarely dive and Surf Van may hold its doors shut along those stretches.
   - **Certainty:** Uncertain until the real `MeasureRoads()` widths are seen in Unreal on Redwater and Dam.
