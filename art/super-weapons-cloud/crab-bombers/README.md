# Wipeout Buggy · Crab bombers

The super weapon of the seagull swarm and the crab crew, built with Blender in a cloud session. It follows the rules of [`super-weapons`](../../super-weapons/README.md) and uses its tools, light and coast map.

**The joke:** the crab crew found out how to fly a seagull. You hang a fry on a fishing rod in front of its beak, and it follows. They call it *fry by wire*. The pit crew now has an air force: Crab Airways. Over a crowd the crabs jump, each wearing the tail end of a bomb as a helmet. Where they land there is a pit stop. Wheels and nuts fly, the board says GO!, and every surfer in reach leaves as a racing car on four wheels, with headlights, a flag, two exhausts and his own board as a rear wing: TOO FAST. The gulls bring the XP home in a bucket marked TIPS. At the end a gull finally catches the fry, and since nobody is steering any more, it tumbles out of the picture. On the car sits the airport, on the crew's old toolbox: a fry box as control tower (DO NOT FEED THE PLANES), the crew chief with a headset and a fry as microphone, and a runway that slides out of the drawer.

![Crab bombers over the coast road](renders/crab-bombers.jpg)

| Bomber | Pilot and plane | Finally! |
|---|---|---|
| ![Bomber](renders/bomber.jpg) | ![Pilot](renders/pilot.jpg) | ![The gull gets the fry](renders/snack.jpg) |

| Jumping | Landing | Pit stop done |
|---|---|---|
| ![Jumping](renders/jump.jpg) | ![Landing](renders/landing.jpg) | ![GO!](renders/pit-stop.jpg) |

| Caught surfer | From behind | On the jack |
|---|---|---|
| ![Racing surfer](renders/racing-surfer.jpg) | ![From behind](renders/racing-surfer-back.jpg) | ![On the jack](renders/surfer-pit-stop.jpg) |

| Airport | On the buggy, with the parts of the first ten weapons |
|---|---|
| ![Airport](renders/airport.jpg) | ![On the buggy](renders/on-the-buggy.jpg) |

Next to Sharknado, same camera and light:

![Crab bombers and Sharknado](renders/next-to-sharknado.jpg)

## Pieces

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. All clips run at 30 fps and stay in place. Loops end on a copy of frame 1, so a loop of 24 has 25 keys.

| Piece | What | Size, x × y × z | Triangles, full / LOD1 / LOD2 | Bones |
|---|---|---|---:|---:|
| `CrabBomber` | `CrabBomber_Mesh`: gull, pilot, rod, fry | 8.8 × 7.5 × 5.3 m | 19,440 / 6,607 / 2,330 | 32 |
| | `CrabBomber_Tips`: the bucket of XP, same skeleton. Show it only when that gull brings XP | 1.3 × 1.3 × 1.9 m | 1,388 / 471 / 166 | |
| `CrabBomb` | `CrabBomb_Mesh`: a jumping crab with everything he brings along | 3.1 × 2.0 × 2.7 m, ring 7 m across | 11,036 / 3,530 / 956 | 22 |
| `CrabTower` | Car part, `CrabTower_Mesh` | 0.67 × 0.83 × 1.44 m | 7,506 / 2,551 / 811 | 18 |
| | `CrabTower_HitchArms`, only for its places on the bumpers | 0.35 × 0.83 × 0.16 m | 496 / 198 / 98 | – |
| `surfer-crab` | Three clips for caught surfers, on the shared skeleton of 20 bones | about 2 × 2.6 × 2.7 m with flag | | 20 |
| | `Extra_KartKit`: wheels, wing, lights, exhausts, flag | | 3,554 / 988 | |
| | `Extra_Jack`: only for `Surfer_PitStop` | | 450 / 310 | |

| Root | Where it is |
|---|---|
| `CrabBomber` | Middle of the gull's body. The bucket ends 3 m below it |
| `CrabBomb` | On the ground under him |
| `CrabTower` | Middle of the foot plate, on the bumper. The chief looks towards +Y, at the player |
| Surfer | On the ground, between the wheels |

| Clip | Frames | What happens |
|---|---|---|
| `Bomber_Fly` | 24, loop | The gull stares at the fry, the pilot waves his spanner, the tin propellers turn |
| `Bomber_Drop` | 1 to 25, once | A dip and a hop. The feet let go on **frame 8**: spawn the crab there, at the bone `load` or the empty `Bomb_Hook` |
| `Bomber_Snack` | 1 to 49, once | For the end of the attack. The beak snaps shut on frame 16, the plane tumbles and is gone on 49 |
| `Bomb_Hang` | 48, loop | A passenger hanging under the gull, if wanted |
| `Bomb_Fall` | 16, loop | Swims through the air. The game moves the root down |
| `Bomb_Land` | 1 to 60, once | **Frame 1 is the hit and deals the damage.** The helmet flies off on 3, wheels and nuts whirl from 7 to 31, GO! from 32 to 50, gone on 60 |
| `Tower_Idle` | 72, loop | The chief talks into his fry. The plane waits on the runway |
| `Tower_Launch` | 1 to 33, once or as a loop | WAIT turns to GO! on 6, the plane takes off from 9 to 16. Spawn the real bomber on **frame 16** |
| `Surfer_Kart` | 16, loop | One turn of the wheels is 2.7 m of road, so 5 m/s at normal speed |
| `Surfer_KartWheelie` | 24, loop | The same on two wheels |
| `Surfer_PitStop` | 24, loop | On the jack while the wheels go on, with `Extra_Jack` |

The .blend holds the lighter meshes as `<piece>_LOD1` and `_LOD2`, on the same skeleton. `package.py` also writes `crab-bombers.glb`, `-lod1.glb` and `-lod2.glb`, and `surfers_crab.py` writes `surfer-crab.glb`. They are not in Git, because they can be made again in seconds.

## In the game

- `CrabBombers_1` drops six crabs every 1.5 seconds. Suggestion: three gulls in the air, each drops two per round.
- Fly the attack **from far away towards the car**, 7 to 12 m up and at about 8 m/s, so their faces are visible. Over the car they deliver the tips: show `CrabBomber_Tips` once the first surfers are caught. Turn faces roughly towards the camera.
- Scale `CrabBomb` evenly by `Radius` ÷ 3.5 when it lands. The ring marks exactly the reach of the hit.
- **Caught surfers:** everyone in the ring plays `Surfer_PitStop` with `Extra_KartKit` and `Extra_Jack` while the crab whirls (frames 7 to 32). On GO! switch to `Surfer_Kart` or `Surfer_KartWheelie`, let them race off to all sides at 5 to 8 m/s and remove them after 1.5 to 2 seconds. Hide the board, it is the wing now. The kit follows the surfer's own pose, like `Extra_Shampoo` in `super-weapons`. It fits all six looks.
- **How many at once:** one full bomber, two LOD1, two full crabs, four LOD1 and twelve karts, four of them full, are about 90,000 triangles without the surfers. That is a suggestion, not measured in Unreal. The car part is always LOD1 while driving.

| Place of `CrabTower` | x | y | z | Turn about Z | Arms |
|---|---:|---:|---:|---:|---|
| Rear bumper, best, at the player's side | 0 | 2.42 | 0.50 | 0° | `CrabTower_HitchArms` |
| Rear wing, middle | 0 | 1.62 | 1.505 | 0° | – |
| Front bumper | 0 | −2.30 | 0.60 | 180° | `CrabTower_HitchArms` |
| Left running board | 1.50 | −0.02 | 0.42 | −90° | – |
| Hood, middle | 0 | −1.07 | 1.045 | 180° | – |

It takes the places of `FryBox` and `Toolbox`.

## Materials

`M_Crab_Paint` and `M_Crab_Glow` share one 4096 colour map and one 2048 roughness/metal map (green is roughness, blue is metal), both in `source/maps/`. The kart kit uses them too. `M_Surfer` is the surfers' own material. There is no glass and no water.

## Checks

- Each GLB was imported again. Triangles, materials, weights, skeletons and every clip match the .blend, with 0.000 m difference.
- On the rear bumper the airport touches neither Nana nor any part of the first ten weapons, on any frame. `fit_sets.py` sweeps it through its clips in all five places and tries every set of six weapons with the airport among them, all finished super weapons included: 105,575 sets, and all of them fit.
- Every clip was looked at as a row of pictures, and every lighter version up close.

**Not done:** Unreal is not tested, and there are no collision shapes. The tower breaker, car hunter, kite surfer, small surfers and crowd carrier have other skeletons and need karts of their own. The bomber has more triangles than Sharknado (19,440 against 16,038).

## Rebuild

Everything runs without a graphics card, with Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1). Run from this folder. `shared.py` runs a tool of `super-weapons/source` on this folder.

```sh
python source/paint.py                                  # both maps
python source/shared.py package.py crab-bombers         # crab-bombers .blend and three .glb files
python source/surfers_crab.py                           # surfer-crab
python source/shared.py verify.py none crab-bombers
python source/verify_surfers.py
python source/shared.py mount.py check crab-bombers     # or: picture crab-bombers 150 24 work
python source/fit_sets.py                               # every set of six weapons with the airport, half a minute
python source/shared.py shot.py crab-bombers 100 24     # BACK=12.6 UP=6.6 LOOK=2.9 shows the airport on the car too
python source/closeups.py all 80 24                     # each piece on its own
python source/shared.py icon.py crab-bombers && python source/shared.py finish_icon.py crab-bombers
```

`shot.py` also needs `openvdb`, which comes with Blender. With the module it lies in `bpy/5.3/python/lib/python3.13/site-packages`. The scripts read `super-weapons/`, `more-weapons/`, `bosses/`, `map-coast/`, `surfers/` and `hero-buggy/`.
