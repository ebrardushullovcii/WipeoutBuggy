# Sublet, the hermit crab

Data name `HermitCrab`. **Not compiled.** This guide is about the first version, with a stand-in. The real parts and moves come with [finished-models.md](finished-models.md). Files: `SubletAct.h`, `SubletAct.cpp`, `SubletPage.cpp`. Hooks: [sublet.patch](sublet.patch), after Auntie Ouch's. [Back to the overview](README.md)

The first tower that leaves its square. **He really moves:** the actor walks, and `Site` stays his square. So whatever asks for his location gets the place where he is, and building, replacing and the pads on the map still use the square.

## Hooks

| File | Where | What |
|---|---|---|
| `TowerAct.cpp` | Above and in `FTowerAct::For` | `MakeSublet` |
| `SoundBoard.cpp`, `TowerLooks.inl` | As for the others | His cues and his card |
| The four tables in `data`, `data/README.md`, `docs/how-to-run.md` | New rows | From the design |

The places that have to know he moves are in [five-towers-first.patch](five-towers-first.md): his circle and `TowerBeside`.

## Test

1. Put him down and start a wave. He stands up, a sign stays on his square, he walks to a crowd within 60 m and hits it every 2 seconds. When nobody is left he goes home and sits down.
2. **Drive under him.** He may not stop the car while he stands or walks, but he does while he sits at home.
3. "Show his way" on every map: around houses, over bridges, along the water. Where there's no way, he picks somebody else. He looks for a way in at most 1,400 squares of 3 m.
4. Drive under him: he follows you for 12 seconds. "Send him home" ends it.
5. Two of him: they don't go for the same crowd.
6. A tower that helps others, for example Glare: the help comes and goes as he walks in and out of its circle.
7. Property ladder 4: flowerpots, also at kites. Property ladder 6: 30 guests go in, can't be seen, and come out at the top after 3 seconds, one after the other.
8. Always moving 3: he runs people over. Tier 5: three flatmates. Tier 6: he sinks into the ground and comes up under the thickest crowd.
9. Knock him out while he's away. He lies down right there, attackers and your car find him there, and he works on after the repair. Also with guests inside, and halfway through a delivery.
10. Replace him while he's away. The new tower stands on the square.

## Good to know

- **The gate under him** is only height so far: he stands about 7 m up and has no shape to bump into. The model needs 6 × 4.5 m of room.
- **Pieces whose names I chose:** `Sublet_Sign`, `Flowerpot`, `Flatmate`, `Sublet_Mound`. Moves of a flatmate: `Idle`, `Walk`, `Pinch`.
- Besides the moves from the brief there's a loop `Stand`, for when he waits somewhere. Without it he's in his rest pose there.
- He walks into the middle of a crowd, so tower breakers find him more often than others.
- A turn of his whole body takes up to a second. With his model it may look better if the body turns first and the legs follow.
