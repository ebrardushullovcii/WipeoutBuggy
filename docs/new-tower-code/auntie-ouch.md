# Auntie Ouch, the urchin nursery

Data name `UrchinNursery`. **Not compiled, no 3D model yet.** Files: `OuchAct.h`, `OuchAct.cpp`, `OuchPage.cpp`. Hooks: [auntie-ouch.patch](auntie-ouch.patch), after [five-towers-first.patch](five-towers-first.md). [Back to the overview](README.md)

She sends sleeping urchins to places where people will walk. Whoever steps on one is hurt and hops. She works before the wave too, so half of them already lie there when it starts.

## Hooks

| File | Where | What |
|---|---|---|
| `TowerAct.cpp` | Above and in `FTowerAct::For` | `MakeOuch` |
| `SoundBoard.cpp`, `TowerLooks.inl` | As for the others | Her cues and her card |
| The four tables in `data`, `data/README.md`, `docs/how-to-run.md` | New rows | From the design |

Nothing in the crowd or in the round changes for her.

## Test

1. Put her down between two waves. Urchins waddle out, lie down on the road and stop at half of what she may have.
2. Start the wave. More of them come, up to 24 at tier 0.
3. One step: everybody within 4 m gets 92 damage and hops for a second. Bosses are hurt but don't hop.
4. Drive past her within 14 m: eight of them ride along, three can be seen on the bumper. A trick drops all of them around you in yellow, drifting drops one after the other. The trick message says how many.
5. Playtime 3: whoever hops lands near the next urchin. Too far or too short? The speed is worked out in `Listen`, from gravity 1500 and the slide after it.
6. Playtime 5: some of them lie around the tank. Playtime 6: "Her best trick" sends 40 through the thickest crowd.
7. Sharp lessons 3: Big Sister wakes up at every step and goes back to sleep after 14 of them. From tier 4 on she grows.
8. Sharp lessons 6: a beanbag comes down on the strongest one, also on a boss, and pops after 3 seconds.
9. Knock her out. The ones who already lie there still work.
10. "Show where they lie down" on slopes, bridges and next to water. No urchin may float or lie in a wall.

## Good to know

- **Pieces:** `Urchin_Small`, `Urchin_Yellow`, `Urchin_Sister`, `Urchin_Beanbag`. Moves of the pieces: `Waddle`, `LieDown`, `Sleep`, `Stepped`, `Idle`, `Pop`.
- Hopping uses `HotFeet` from the crowd, and the usual rest after a stop.
- Kites in the air fly over them.
