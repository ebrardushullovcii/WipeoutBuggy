# Auntie Ouch, the urchin nursery

Data name `UrchinNursery`. **Not compiled.** Her model is in `art/urchin-tower` ([PR 144](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/144)), and **that folder has to be on `towers` before you import.** Files: `OuchAct.h`, `OuchAct.cpp`, `OuchPage.cpp`. Hooks: [auntie-ouch.patch](auntie-ouch.patch), after [five-towers-first.patch](five-towers-first.md). [Back to the overview](README.md)

She sends sleeping urchins to places where people will walk. Whoever steps on one is hurt and hops. She works before the wave too, so half of them already lie there when it starts.

## Hooks

| File | Where | What |
|---|---|---|
| `TowerAct.cpp` | Above and in `FTowerAct::For` | `MakeOuch` |
| `SoundBoard.cpp`, `TowerLooks.inl` | As for the others | Her cues and her card |
| The four tables in `data`, `data/README.md`, `docs/how-to-run.md` | New rows | From the design, except `LiftCount`: 3 instead of 8 |
| `TowerActor.h`, `TowerActor.cpp` | `SetSolid` | A third argument, `Up`: her chair stops the car up there when the climbing frame carries it. **Her file needs it to compile** |
| `Crowd.h`, `Crowd.cpp` | `ESurferClip`, `ClipNames` | `Hop`, at the end. **Her file needs it to compile** |
| `Import-Art.ps1`, `export_round.py`, `build_round.py` | As for the others | Her model. A move with a second version for the throne becomes `idle_throne` and so on |
| `Import-Weapons.ps1`, `bake_props.py` | After Whistler's lifeguards, `PIECES`, `LOOPS` | Her children, Big Sister, the beanbag and the seat belt |
| `bake_reactions.py` | `MORE`, `KEEPS_BOARD` | `Surfer_Hop`, for whoever stepped on one |

**`Ready` is still `False`** in `towers.csv`. Set it to `True` when she works in the game.

## Three on the bumper, not eight

The design has eight children on your bumper. Only three fit without hiding the car's face, so it's three everywhere here: the number in `tower_stats.csv`, the F1 line and what drops off when you land. The code never takes more than there are seats (`Seats` in `OuchAct.cpp`), so a higher number in the table does nothing. `docs/new-towers.md` on `main` still says eight.

Fewer children per lift make her car part weaker. `LiftEvery` in `OuchAct.cpp`, 12 seconds now, is the easiest number to change if that shows.

## Test

1. Put her down between two waves. A child gets a kiss and is gone 0.9 s later, right where the real one starts walking. The urchins waddle out, lie down on the road and stop at half of what she may have.
2. Start the wave. More of them come, up to 24 at tier 0.
3. One step: everybody within 4 m gets 92 damage and hops for a second. Bosses are hurt but don't hop.
4. Drive past her within 14 m: three of them ride on your bumper with seat belts. A trick drops all three around you in yellow, drifting drops one after the other. The trick message says how many.
5. Playtime 3: whoever hops lands near the next urchin. Too far or too short? The speed is worked out in `Listen`, from gravity 1500 and the slide after it.
6. Playtime 5: some of them lie around the tank. Playtime 6: "Her best trick" sends 40 through the thickest crowd.
7. Sharp lessons 3: Big Sister wakes up at every step and goes back to sleep after 14 of them. From tier 4 on she grows.
8. Sharp lessons 6: a beanbag comes down on the strongest one, also on a boss, and pops after 3 seconds.
9. Knock her out. The ones who already lie there still work.
10. Playtime 3: her chair goes up 7.2 m, and children take the spiral slide. Playtime 6: she sits on the school and waves. Sharp lessons 6: the desks lift her 6.7 m and she rocks on her throne. Drive into each of them.
11. "Play one of her moves": all seven, at tier 0 and on the throne. After "Knocked out" play "Back on her feet".
12. "Everybody near me hops": they hold one foot, with the board next to them. Breakers use their old clip.
13. The lift with **every car.** Only the buggy has measured seats. On the others they go by the car's length, height and `PartSize`, which is a guess.
14. "Show where they lie down" on slopes, bridges and next to water. No urchin may float or lie in a wall.

## Good to know

- **No stand-in any more.** Without the import she and her children can't be seen, but everything still works.
- **Yellow caps** are the ones from your car. They don't count for how many may lie there.
- `props.exr` gets about 560 rows taller, on top of Whistler's 2,500. It has to stay under 8192.
- Weapons on the front bumper sit in the same place as the children. Nothing makes room yet.
- `asleep` is her move for when a lullaby singer gets her. Those enemies aren't in the game yet, so only the F1 page plays it. Her children keep working meanwhile, like when she is knocked out.
- Max Volume's sweatband fits her (`Places` in `MaxAct.cpp`). The numbers are from her model's README, I haven't rendered it.
- Hopping keeps the usual rest after a stop.
- Kites in the air fly over them.
