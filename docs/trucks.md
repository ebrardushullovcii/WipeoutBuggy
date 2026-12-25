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

**Lighter versions** further away come from the same tool as for all other cars, see [speed-models.md](speed-models.md). All moving parts together, in triangles: tow truck 97,000 up close, then 56,000 from 6 m, 27,000 from 26 m, 19,000 from 64 m and 15,000 from 154 m. Ice cream truck 99,000, then 54,000, 29,000, 20,000 and 16,000.

## How it was checked

All of it on 25 December, on a computer without a graphics card. So the driving is measured, but nobody has felt it yet, and the paint still needs a look on the PC.

| What | Result |
|---|---|
| **Robot drives**, the same routes for every car. In brackets: seconds stuck, and how often the car had to be put back | Coast: buggy and monster truck 24 of 30 routes finished (0, 0), tow truck 23 (0, 0), ice cream truck 24 (0, 0). Redwater: buggy 13 of 19 (10, 0), monster truck 17 (5, 0), tow truck 17 (6, 1), ice cream truck 15 (13, 0) |
| **Whole rounds in Unreal**, the robot's five waves on the coast, on Medium | Buggy: 0 of 9 won. Monster truck and tow truck: 0 of 3 each. Ice cream truck: 3 of 9 won, and it got rid of more surfers in most of the lost ones too. It's stronger than the buggy, so have a look at `LureSeconds`, `LureRadius` and `TowerBonusValue` when the cars get balanced |
| **The tricks**, each in a crowd of 30 (`-MenuTest=trucks`) | Both hit all 30 |
| **The growing chain**, with room for 15 and a crowd on both sides of the road | 8 to 11 surfers towed within a few seconds. At the weapon's last level, where the dog ties them into a parcel, 5 to 10 more hold on to it |
| **The music** | All 30 surfers leave their road for it. After a few seconds the first eight stood at the truck and the rest were on their way |
| **Weapons** | All 5,627,180 sets of six have room on both trucks, together with all fifteen drivers |
| **Menus** | Both show up in the garage with their picture, prices and upgrades, and every line of their F1 pages answers to the mouse |

**Try it:** open F1, page "Tow Truck" or "Ice Cream Truck", and press Enter on "Drive it now". For the picture above: `art/five-more-cars/source/armed.py tow-truck,ice-cream-truck`.
