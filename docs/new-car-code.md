# Five new cars: how to put them into the game

The lawnmower, bumper car, swan pedal boat, dragster and stretch limo from [new-cars.md](new-cars.md), with their driving, tricks, tower bonuses, favorite grounds and an F1 page each. The monster truck and the tow truck also get a ground that the maps really have.

**This code has never been compiled in Unreal.** A normal compiler read all of it with the game's real headers and hand-written stand-ins for the engine, with the patch below in place. The new files have no errors or warnings, and the patch adds no errors to the changed files. The five tricks and tower bonuses also ran in a small test world with the real numbers. Nobody has seen any of it move yet, and Unreal may still complain in the first build.

**Where it stands:** the first three patches are already in `next`. What's left is the small [fourth patch](#fourth-patch-sounds-and-garage-pictures) below, and importing the new sounds and pictures.

**All five cars are on for players since 25 December,** after each was seen driving on the PC with its paint and its weapons, and its trick passed `-MenuTest=cartricks`: `Ready` is True in `data/car_extras.csv`, so the garage sells them. The driving of the older cars doesn't change.

## What's new

| File | What's in it |
|---|---|
| `CarsNew.h`, `.cpp` | Shape, wheels, driver's seat and steering feel of the five cars |
| `NewCarLooks.h`, `.cpp` | Their moving parts, and plain shapes for a car without a model |
| `NewCars.h`, `.cpp` | Tower bonuses, favorite grounds, and what is always on: the bumper car's bounce, the limo's sweep, the swan's glide |
| `NewCarTricks.cpp` | The five tricks |
| `NewCarPages.cpp` | The five F1 pages |
| `docs/new-car-code/hooks.patch` | Every line for existing files, already in |
| `docs/new-car-code/baled-and-afloat.patch` | The second patch, already in |
| `docs/new-car-code/dragster.patch` | The third patch, already in |
| `docs/new-car-code/sounds-and-pictures.patch` | The fourth patch, see below |
| `data` and `sim` | The numbers, already in the tables. The simulation knows the new tricks and bonuses |

The code files are in `Game/Source/WipeoutBuggy`. Until the patch is in, they're empty for the compiler. So merging this alone changes nothing you can feel.

## Hook it in

1. `git -c core.autocrlf=false apply --3way --ignore-whitespace docs/new-car-code/hooks.patch`. It fits `next` at `48379817`.
2. Run `node sim/check-data.mjs`. Without the patch it misses 25 sounds, with it everything fits.
3. Build. All five cars drive from their F1 pages now, as plain shapes.
4. Import the four finished models. Their export lines, surfboards, ghosts, hay bale and racks are in the import scripts already.
5. When a car is good, set `Ready` to True in `cars.csv` and `car_extras.csv`.

If a file has moved on too far, these are the lines by hand. The exact text is in the patch.

| File | Where | What |
|---|---|---|
| `CarModels.h`, `.cpp` | top, `FCarModel`, `All()` | `#define WB_NEW_CARS 1`, which switches the new files on, `bFloats`, and the five cars in the list |
| `BuggySim.h`, `.cpp` | top speed and push | `Pace`, which is 1 unless a trick asks for more |
| `BuggyPawn.h`, `.cpp` | `SetAir` | a third number for the height of the glide. The giant fan keeps its own |
| | `HitBody` | `if (Bounce(Away)) return;`, which only does something in the bumper car |
| | `WearShape`, `MoveParts` | the moving parts and plain shapes |
| `CarTrick.h`, `.cpp` | everywhere a trick starts, runs, hits, lands and stops | the same calls go to `New` when the trick is one of the five |
| | F1 page "Trick" | the five tricks in the list |
| `CarTricksMore.cpp` | `HurryUp` | "On to the next part" works for them too |
| `RoundGame.cpp` | start, `ResetTrick`, tick, `DrawLoot`, XP, landing, links | one `FNewCars::…` call each |
| `Arsenal.h`, `.cpp` | places, and after they're given out | shows the racks a weapon stands on |
| `MenuPrep.cpp` | the car tiles | five more cars and a second row. A new car only shows up once it's `Ready` |
| `WaterSkin.cpp` | `Tick`, `Draw` | a boat floats at any speed and needs no board. F1 can hold a board in place |
| `WeaponSawWheels.cpp`, `WeaponBubbleWrap.cpp`, `WeaponGhostCars.cpp` | sizes and the ghost's name | the new cars |
| `SoundBoard.cpp` | `Cues` | sounds borrowed from other things |
| `how-to-run.md` | the F1 table | the five pages |

## Second patch: the finished swan and limo

`git -c core.autocrlf=false apply --3way --ignore-whitespace docs/new-car-code/baled-and-afloat.patch`

The new files work with and without it. With it:

| File | What changes |
|---|---|
| `CarModels.h` | `WB_NEW_CARS` is 2, and boats have a `Draft` |
| `WaterSkin.cpp` | The swan floats with its hull in the water, wheels 50 cm deep. F1 can put it on its lily pad instead |
| `Crowd.h`, `Crowd.cpp` | The move `Baled`, for the clip `Surfer_Baled`. A tied surfer rolls along with his hay bale |
| `finale_cars.csv` | How high the swan and the limo stand on their surfboards |
| `how-to-run.md` | The new F1 lines |

The swan and the limo now have the sizes, wheels, springs, seats and moving parts of their finished models. Each moving part was compared with the code in `art/swan-boat/source/place.py` and with the limits in the limo's README, in ten poses: they agree to less than a tenth of a millimetre.

The red carpet itself is still made of flat pieces, because they bend with the ground and the model `Carpet` is stiff. The roll with everybody in it is the real `CarpetBurrito`.

## Third patch: the finished dragster

`git -c core.autocrlf=false apply --3way --ignore-whitespace docs/new-car-code/dragster.patch`

The new files work with and without it. With it:

| File | What changes |
|---|---|
| `CarModels.h` | `WB_NEW_CARS` is 3, and a car can have several pipes on each side |
| `BuggyPawn.cpp` | Flames come out of all eight pipes. The nose comes up on boost, up to 8°. An axle now tilts by the width of its own wheels, which only matters for cars that are wider at the back. Nothing changes in how any car drives |
| `BuggyPawn.h` | `LiftNose` |
| `finale_cars.csv` | How high the dragster stands on its water ski |
| `how-to-run.md` | The new F1 lines |

**What the import has to bring:** the parts by their names in `art/dragster`, and the umbrella in seven poses, because shape keys don't come along. All seven hang where `Umbrella` does:

| Mesh | `Open` | `Halfway` | `InsideOut` |
|---|---|---|---|
| `Umbrella` | 0 | 0 | 0 |
| `Umbrella_1` | 0.25 | 0.75 | 0 |
| `Umbrella_2` | 0.5 | 1 | 0 |
| `Umbrella_3` | 0.75 | 0.75 | 0 |
| `Umbrella_Open` | 1 | 0 | 0 |
| `Umbrella_Blown` | 1 | 0 | 0.5 |
| `Umbrella_InsideOut` | 1 | 0 | 1 |

If they're missing, the umbrella stays closed and everything else works.

**Checked:** each moving part agrees with `pose()` in `art/dragster/source/place.py`, and all springs and links hang at the right points. In 120,000 random frames the engine, mouth and hat stayed inside their limits. **The wheels have little room:** at 12 cm up, the back axle touches the engine. So the springs stop at 7 cm, and with the 4 cm the game adds on hard landings nothing touches.

## Fourth patch: sounds and garage pictures

1. `git -c core.autocrlf=false apply --3way --ignore-whitespace docs/new-car-code/sounds-and-pictures.patch`
2. Build.
3. `.\Import-Art.ps1 -Only screens` brings the new sounds and pictures in.

Do both together: with only the patch, the garage of these five cars has no picture and nine sounds are missing. Nothing changes for the older cars either way.

| File | What changes |
|---|---|
| `CarVoice.h`, `.cpp` | Reads the new last column `Gears` of `engines.csv` |
| `BuggyPawn.cpp` | One line: cars with 0 gears have an engine that just follows the speed. All other cars keep their three and sound as before. Only the sound, not the driving |
| `SoundBoard.cpp` | Nine sounds of the five tricks that were borrowed until now |
| `MenuPrep.cpp` | Garage and driver page show the five cars, with the lines from the four signs ending on the right parts. Each car says hello in its own way, `pick_car` has 10 versions now |
| `build_round.py`, `count_models.py` | The five cars are in the list of pictures to import |
| `how-to-run.md` | The new F1 lines |

**The engines**, all made in code in `art/sound/source/newcars.py`:

| Car | Files start with | Engine | When you let go of the gas | The trick |
|---|---|---|---|---|
| Lawnmower | `lawnmower_` | One small, rattling cylinder. The knives hum along | It coughs | The knives speed up. The grass bag burps |
| Bumper car | `bumper_car_` | Electric hum with crackles from the pole. No gears | Bzzt | Ding ding, and a rubber boing with every bump, also without the trick |
| Swan boat | `swan_boat_` | No engine: squeaking pedals and splashing. No gears | A short, annoyed honk | A long, much too deep honk, and big wings |
| Dragster | `dragster_` | Huge and uneven, shakes even standing still | Fire bangs out of the pipes | The umbrella pops open and the tires squeal |
| Stretch limo | `stretch_limo_` | Deep, soft, almost quiet. A party behind closed windows. No gears | Glasses clink on the bar | The carpet flops out, cameras click, and later it rolls up |

**Listen without the game:** `art/sound/demo/demo_newcars.wav` is the same short drive with all five.

**Check:** drive each car from standing to boost. The engine must not drown the music, the swan must not get on your nerves, and the dragster should be the loudest of all cars. In the garage, each line should end on the car. Turn the cars on for this with `Ready`, or the garage won't show them.

## The numbers

Everything is in the tables, so nothing here needs a build to change. The top speed is without upgrades.

| Car | Top speed | Health | Price | First weapon | Trick | Tower bonus | Ground |
|---|---|---|---|---|---|---|---|
| Lawnmower | 13 m/s | 100 | 2500 | Saw wheels | Fresh cut | A hay bale that rolls into a tower repairs 3% | Grass |
| Bumper car | 15.5 m/s | 110 | 3500 | Lightning link | Ding ding | A tower you touch bounces surfers back for 8 seconds | Sand |
| Swan boat | 15.5 m/s | 95 | 4500 | Rubber duck army | Ugly takeoff | Towers within 35 m reach 20% farther | Water |
| Dragster | 21.5 m/s | 70 | 6000 | Ghost cars | Parasol brake | Tire marks near towers slow surfers by 30% | Dirt |
| Stretch limo | 16.5 m/s | 125 | 7000 | Disco ball | Red carpet | The nearest tower's wins give 50% more XP | Dirt |

**The two older cars:** mud is almost nowhere on the maps, and the driving code has no rock. The monster truck now has **sand, for jumps and flips only**, and the tow truck has **dirt roads, for drifts only**. Both fill 60% more boost instead of 40%, because only one kind of stunt counts. The new column `FavoriteFor` says which. So the bumper car and the monster truck share sand but not the way to use it, and so do the tow truck and the two dirt road cars.

No car's favorite ground did anything in the game before this. Now they work, but only for the five new cars at first. For the older ones, turn on "Favorite grounds also count for the older cars" in F1, because that changes how fast their boost fills.

## How the tricks work

| Trick | How it goes |
|---|---|
| **Fresh cut** | For 3 seconds the mower sucks in small surfers in front of it. Each comes out of the side as a hay bale that rolls over others and breaks open. If the trick is cut short, everybody gets out |
| **Ding ding** | For 4 seconds every bump rings the bell and makes the car faster and its hits harder, up to 50% faster. Then it's back to normal |
| **Ugly takeoff** | The swan flaps, climbs a little and glides low over the crowd, which is blown to both sides. It lands on its belly and slides |
| **Parasol brake** | A beach umbrella opens and the car stops and turns around within a second. Then it shoots back and burns everyone who was in front of it |
| **Red carpet** | A carpet rolls out ahead and bends with the ground. Whoever steps on it stops for a photo and gets rolled up. The limo drives faster on it. It refuses at a cliff |

## Test it

Each car has an F1 page: **Lawnmower**, **Bumper car**, **Swan boat**, **Dragster**, **Stretch limo**. There you drive it right away, try its trick on any car, call a crowd, change every number of its trick, bonus and ground, and hold each moving part where you want to look at it. Top speed, grip and steering are on the page "Driving" while you sit in the car.

1. **Older cars first:** a lap in the buggy feels exactly like before, and the giant fan flies as high as before.
2. **Each new car:** drive, drift, flip, boost, turn over, recover. Boost goes where the nose points. All four wheels touch the ground.
3. **Bumper car:** walls, towers and big enemies at 5, 10 and 20 m/s. It bounces and never gets stuck or flies off.
4. **Swan:** wings open and fold without cutting into anything. Into the water slowly and fast, stop there, and drive out again. The hull is in the water, not the driver. Glide over a cliff, against a wall and into the sea.
5. **Dragster:** the brake on a slope, on a bridge and beside a wall. It must not tip over.
6. **Limo:** the carpet over a hilltop, at a cliff and at the water.
7. **In the middle of each trick:** pause, switch cars, restart, lose. Nobody stays stuck on a carpet or in a bale.
8. **Car choice:** with no new car on it looks as before. With all on, the second row fits.

## Still needed

**Models.** All five are finished. Moving parts are found by name, and the names are at the top of each car in `NewCarLooks.cpp`. Shape keys don't come along in the import: the flags and the tub water only turn, and the bumper car's ring and the grass bag are squeezed instead.

**Weapon places.** All five cars use their own `places.json`, and the racks under a weapon show by themselves. Weapons on the bumper car's canopy don't sway with the pole yet.

**The disco ball** isn't in the game yet, so the limo starts without a weapon.

## Decided while writing

- **The bumper car keeps 90% of its speed** when it bounces, only from 2.5 m/s on, and never twice within a moment. The number is in F1.
- **The swan floats at any speed.** It comes up by itself from up to 1.5 m below the surface. Water that's less than half a metre deep counts as ground for it.
- **Tricks spare flyers in the air,** like the belly flop does.
- **Nobody is ever kept.** Whoever is in a bale or a carpet is let go when the round ends, the car changes or the trick is cut short.
- **A landing's text** shows the boost without the extra from the favorite ground.

## Checked, and not checked

- **Simulator:** 15 rounds on Hard for each car, so give or take 10. The new cars win between 47% and 93%, the older ones between 80% and 87%. The dragster is the weakest with 47%. On Medium all new cars win at least half. Nothing was balanced after that, as decided.
- **Grounds:** only the coast and Redwater have a ground map in `sim`. The dam wasn't measured.
- **Not checked:** the build in Unreal, how anything looks, sounds and feels, and the speed with all five tricks' shapes on screen.
