# The tow truck and the ice cream truck in the game

Fetch and Sundae Driver were the last two of the first ten cars without a model in the game. Now they have one, with everything the other cars have: import, seats for all drivers, weapon places, lighter versions further away, sounds, garage pictures and an F1 page each. Both stay **switched off**: `Ready` is False in `data/car_extras.csv` until somebody has driven them on the PC. Until then you try them from their F1 pages.

![Both trucks with six weapons](trucks/trucks.jpg)

## What only they do

| Truck | What | Numbers |
|---|---|---|
| **Tow truck** | **The chain grows.** Whoever comes close to somebody on the harpoon chain grabs hold and comes along, until it's full. They hang on each other's feet and take the weapon's hit when they let go. Everybody hangs on it longer than on other cars | `DragMost`, `DragGrab`, `DragTime` in `cars.csv`, more of them in `garage_stats.csv` |
| | **Hammer throw:** the crane swings out, the hook leads the chains, the ears fly and the tongue hangs out | `HammerThrow` in `car_extras.csv` |
| | A counter at the back shows how many surfers it has towed | |
| **Ice cream truck** | **The music always plays.** Everybody on foot who hears it comes to the truck, queues up behind it for a while, and then has had enough of it for some time. Tower breakers, car hunters, kite surfers and bosses don't care | `LureRadius`, `LureSeconds` in `cars.csv`, `LureRestSeconds` in `rules.csv` |
| | **The queue:** towers do 25% more damage to whoever stands in it | `TowerBonusValue` in `car_extras.csv` |
| | **Dropped scoop:** every scoop on the organ jumps with it. NOW SERVING at the back counts the queue | `DroppedScoop` in `car_extras.csv` |

The chain and the music were in the simulation and in the garage's upgrades from the start, but the game itself never had them. So those garage levels do something now.

**Still missing: towing a tower.** `MoveTower`, the tow truck's bonus for towers, says "Can tow a tower to another square with all its upgrades". Nothing in the game does that yet. It needs its own buttons and its own rules for building, so it's a job for itself. Build it, or give the truck another bonus, before it's switched on. The garage promises it.

## The code

| File | What's in it |
|---|---|
| `Trucks.h`, `.cpp` | Shape, wheels, driver's seat and steering feel. The growing chain, the music and the queue |
| `TruckLooks.cpp` | The moving parts: crane, ram, hook, ears, tongue and counter. Organ, scoops, banana and number |
| `TruckPages.cpp` | The two F1 pages |
| `CarTricksMore.cpp` | The two tricks. They were there already and now start at the real hook |

Changed a little: `CarModels`, `NewCarLooks`, `NewCars`, `BuggyPawn` (one exhaust instead of two), `Crowd` (the queue), `ArsenalWeapons` (how long the dogs hold on), `SoundBoard`, `MenuPrep` (the signs in the garage) and `MenuTest`.

**Two files per model:** `tow-truck.blend` and `ice-cream-truck.blend` are as they were. `tow-truck-lighter.blend` and `ice-cream-truck-lighter.blend` next to them have the lighter versions in them, and the import takes those. `art/tow-truck/source/lighter.py` makes them.

| | Close by | From about 20 m | From about 45 m |
|---|---|---|---|
| Tow truck | 97,358 triangles | 33,300 | 10,077 |
| Ice cream truck | 99,400 | 33,767 | 9,367 |

