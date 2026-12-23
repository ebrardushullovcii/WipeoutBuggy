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

**The bigger enemies become cars too,** each in his own way: the tower breaker is a muscle car, the goose a dragster that takes its brake parachute along, the kite surfer lets his manta pull him, the small one is a wind-up toy, and the crowd carrier is the family car with nine children and two steering wheels.

![All five on the coast road](renders/kart-race.jpg)

| Tower breaker | Car hunter | Kite surfer | Small surfer | Crowd carrier |
|---|---|---|---|---|
| ![Muscle car](renders/kart-tower-breaker.jpg) | ![Dragster](renders/kart-car-hunter.jpg) | ![Kite buggy](renders/kart-kite-surfer.jpg) | ![Wind-up toy](renders/kart-small-surfer.jpg) | ![Family car](renders/kart-crowd-carrier.jpg) |

And nobody is too heavy. Four giant wheels and a wing fit every boss:

![Boss parts, and on all five bosses](renders/boss-parts-on.jpg)

The gull before and now, in its lightest version, at the size a 1920 pixel wide screen shows it:

![Gull from 45 to 100 m](renders/gull-from-far.jpg)

Next to Sharknado, same camera and light:

![Crab bombers and Sharknado](renders/next-to-sharknado.jpg)

## Pieces

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. All clips run at 30 fps and stay in place. Loops end on a copy of frame 1, so a loop of 24 has 25 keys.

| Piece | What | Size, x × y × z | Triangles, full / LOD1 / LOD2 | Bones |
|---|---|---|---:|---:|
| `CrabBomber` | `CrabBomber_Mesh`: gull, pilot, rod, fry | 8.8 × 7.5 × 6.7 m | 19,440 / 6,608 / 2,300 | 32 |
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

## Karts for the five other enemies

`enemy-karts.blend`. Each kart is a mesh on a small skeleton of its own. Its driver keeps his skeleton and gets three new clips. Nothing in the driver's files changes.

| Driver | Kart mesh and skeleton | Size of the kart, x × y × z | Triangles, full / LOD1 | Bones | Speed at which the wheels don't slip |
|---|---|---|---:|---:|---:|
| `tower-breaker` | `Kart_tower-breaker`, `KartRig_tower-breaker` | 2.9 × 3.5 × 3.1 m | 6,006 / 1,870 | 7 | 7.8 m/s |
| `car-hunter` | `Kart_car-hunter`, … | 2.8 × 6.4 × 3.0 m with parachute | 4,974 / 1,556 | 9 | 10.1 m/s |
| `kite-surfer` | `Kart_kite-surfer`, … | 2.3 × 3.4 × 2.4 m | 3,252 / 1,136 | 7 | 6.1 m/s |
| `small-surfer` | `Kart_small-surfer`, … | 1.6 × 2.3 × 2.2 m | 3,652 / 1,230 | 8 | 4.9 m/s |
| `crowd-carrier` | `Kart_crowd-carrier`, … | 3.7 × 5.9 × 4.2 m | 5,742 / 2,000 | 10 | 8.2 m/s |

Driver and kart have clips with the same names and lengths:

| Clip | Frames | What happens |
|---|---|---|
| `Kart` | 16, loop | Races along. One turn of the wheels per loop |
| `KartWheelie` | 24, loop | The front is up in the air, the back wheels turn twice |
| `KartPitStop` | 24, loop | On the jack while the wheels go on. The jack is part of the mesh and only shows in this clip |

**How to use them:** put the kart on exactly the same spot as its driver, with the same turn and scale, and start both clips on the same frame. That's all, there is no bone to attach it to. In the .blend, driver and kart stand on the same spot too. The drivers in it are only light previews in one colour. The clips go on the finished characters.

- **They fit the body, not one outfit.** The coast, desert and dam versions of all five share their bones to the millimetre, and all fifteen were looked at in their kart. New outfits on the same skeletons need nothing.
- **The crowd's skeleton keeps its kart** from `surfer-crab.blend`. The newer enemies that share this skeleton should fit it as well, which isn't tested.
- **The kite surfer has to come down first.** Lower him to the ground before the clip starts, his `Fall` is there for that. The manta then pulls him from the front.
- `karts.py` writes `glb/kart-<name>.glb`, `glb/kart-<name>-lod1.glb` and `glb/driver-<name>.glb`, not in Git.

![Wheelie and pit stop](renders/kart-moves.jpg)

Desert above, dam below:

![In the desert and at the dam](renders/kart-outfits.jpg)

## Parts for bosses

Five meshes without a skeleton in `enemy-karts.blend`: `BossKart_Wheel_FL`, `_FR`, `_RL`, `_RR` and `BossKart_Wing`, each with a `_LOD1`. L is his left, +X. Together they are `glb/boss-kart.glb`.

| Part | Size | Triangles, full / LOD1 | Its origin |
|---|---|---:|---|
| Front wheel | 3.2 m high, 1.25 m wide | 1,048 / 246 | Middle of the wheel, axle along X. A bolt reaches 1.9 m into the boss |
| Rear wheel | 3.6 m high, 1.45 m wide | 1,048 / 246 | The same |
| Wing with two exhausts | 6.3 × 3.2 × 2.9 m | 1,076 / 278 | Where it stands on his back |

These places were tried on each boss at full health, standing still. Left and right mirror each other. The height of a wheel is its radius, 1.5 m in front and 1.7 m behind, times its scale.

| Boss | Wheels: scale | Front x, y | Rear x, y | Wing: scale | Wing x, y, z | Bones |
|---|---:|---|---|---:|---|---|
| `surf-van` | 1.0 | 3.0, −3.43 | 3.0, 3.43 | 1.0 | 0, 4.6, 7.4 | `chassis`. They go over his own wheels |
| `board-giant` | 0.8 | 3.45, −1.95 | 3.45, 1.0 | 1.35 | 0, 2.5, 7.3 | `foot_L`, `foot_R` like roller skates, wing on `chest` |
| `shark-rider` | 0.85 | 2.9, −2.6 | 2.7, 2.6 | 1.0 | 0, 3.0, 4.2 | `body` |
| `kite-captain` | 0.45 | 1.0, −0.85 | 1.0, 0.85 | 0.5 | 0, 0.75, 2.5 | `comb`, wing on `chest` |
| `surfer-king` | 1.9 | 8.9, −3.6 | 8.9, 4.2 | 1.9 | 0, 4.6, 10.6 | `wave` |

- Let each part pop in with a bounce, from scale 0 to 1.2 to 1 in a quarter of a second, when a crab hits. Turn the wheels about X while he races.
- **The bosses' own clips weren't tried with the parts on.** The giant's wheels follow his feet, so he should stand or slide while he races, not walk.

The .blend holds the lighter meshes as `<piece>_LOD1` and `_LOD2`, on the same skeleton. `package.py` also writes `crab-bombers.glb`, `-lod1.glb` and `-lod2.glb`, `surfers_crab.py` writes `surfer-crab.glb`, and `karts.py` the folder `glb`. They are not in Git, because they can be made again in seconds.

## In the game

- `CrabBombers_1` drops six crabs every 1.5 seconds. Suggestion: three gulls in the air, each drops two per round.
- Fly the attack **from far away towards the car**, 7 to 12 m up and at about 8 m/s, so their faces are visible. Over the car they deliver the tips: show `CrabBomber_Tips` once the first surfers are caught. Turn faces roughly towards the camera.
- Scale `CrabBomb` evenly by `Radius` ÷ 3.5 when it lands. The ring marks exactly the reach of the hit.
- **Caught surfers:** everyone in the ring plays `Surfer_PitStop` with `Extra_KartKit` and `Extra_Jack` while the crab whirls (frames 7 to 32). On GO! switch to `Surfer_Kart` or `Surfer_KartWheelie`, let them race off to all sides at 5 to 8 m/s and remove them after 1.5 to 2 seconds. Hide the board, it is the wing now. The kit follows the surfer's own pose, like `Extra_Shampoo` in `super-weapons`. It fits all six looks.
- **The other five enemies** do the same with `KartPitStop`, `Kart` and `KartWheelie`, see above.
- **For the F1 menu:** a line "Turn everybody into race cars" that puts every enemy in reach into his kart, a choice between the three clips, and one that puts the five parts on the boss one after the other.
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
- On the rear bumper the airport touches neither Nana nor any part of the first ten weapons, on any frame. `fit_sets.py` sweeps it through its clips in all five places and tries every set of six weapons with the airport among them, all finished super weapons included: 153,235 sets, and all of them fit.
- `verify_karts.py`: all fifteen kart clips close their loop, tyres stay within 5 cm of the ground, and hands and feet stay at their wheels. The GLBs match the .blend bone by bone. All ten desert and dam versions have the same bones as the coast ones.
- Every clip was looked at as a row of pictures, and every lighter version up close.

**Not done:** Unreal is not tested, and there are no collision shapes. For a third of each wing beat the fry swings in front of the gull's forehead. In the dam outfit a corner of the tower breaker's pillows sticks out of the front tyres. The bomber has more triangles than Sharknado (19,440 against 16,038).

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
python source/karts.py                                  # enemy-karts.blend and its GLBs
python source/verify_karts.py
python source/kart_pictures.py car-hunter:desert        # one enemy or boss, or: parts
python source/kart_pictures.py bake && python source/shared.py shot.py kart-race 100 24
python source/shared.py icon.py crab-bombers && python source/shared.py finish_icon.py crab-bombers
```

`shot.py` also needs `openvdb`, which comes with Blender. With the module it lies in `bpy/5.3/python/lib/python3.13/site-packages`. The scripts read `super-weapons/`, `more-weapons/`, `bosses/`, `map-coast/`, `surfers/`, `hero-buggy/`, `big-enemy-moves/`, `more-enemies*/` and `car-hunters/`.
