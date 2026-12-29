# The tow truck and the ice cream truck in the game

Fetch and Sundae Driver were the last two of the first ten cars without a model in the game. Now they have one, with everything the other cars have: import, seats for all drivers, weapon places, lighter versions further away, sounds, garage pictures and an F1 page each. Both are **for sale since 26 December**: the owner decided that friends can buy them, so `Ready` is True in `data/car_extras.csv`. The tow truck costs 2,400 garage points and the ice cream truck 3,000. Their F1 pages still let you drive them at once.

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

## Towing a tower

`MoveTower` in `car_extras.csv` was only a line of text until 25 December. Now it works:

1. **Hook it up.** Stop next to a tower and press the trick button. The sign on the button says "Hook up the tower". With five or more surfers around the truck, the button stays with the hammer throw.
2. **Drive.** A small copy of the tower swings on the hook. Light shows the free special squares, and the sign says whether the tower can stand where the truck is, or why not.
3. **Set it down.** Press the button again wherever a tower may stand. It comes down there as soon as the truck has left. Close to a free special square or its old place, it goes onto that.

- **It keeps everything:** upgrades, its savings, its goal, a waiting free upgrade, health, how long until its big attacks come again, and what it's worth in endless mode.
- **It's switched off on the hook.** It doesn't shoot or help other towers. Nobody can hurt, upgrade, merge or sell it by accident. That's the price: there is no XP to pay and no wait.
- **Its old place stays taken until it's set down.** So the round always knows where it belongs. A saved round has it there, and it goes home by itself when the round ends or you change cars. The end of a wave changes nothing.
- **Merged towers are too heavy,** and a knocked out one has to be fixed first.
- **Anywhere a tower may stand,** since the old squares are ordinary ground. The truck has to be 9.5 m away before it comes down, and past 30 m the hook keeps it.

How it works: `AEndless::Place` already moved towers between waves in endless mode, by building the same one anew. The truck uses it twice. Hooking up builds the tower anew on its own square and hides it, which ends whatever it was doing to anybody. Setting down builds it anew on the other one. In between it counts as knocked out for everybody else (`IsKnockedOut`), and only repairs ask `IsBroken` instead.

## The code

| File | What's in it |
|---|---|
| `Trucks.h`, `.cpp` | Shape, wheels, driver's seat and steering feel. The growing chain, the music and the queue |
| `TruckLooks.cpp` | The moving parts: crane, ram, hook, ears, tongue and counter. Organ, scoops, banana and number |
| `TruckPages.cpp` | The two F1 pages |
| `TowTower.h`, `.cpp` | Towing a tower |
| `CarTricksMore.cpp` | The two tricks. They were there already and now start at the real hook |

Changed a little: `CarModels`, `NewCarLooks`, `NewCars`, `BuggyPawn` (one exhaust instead of two), `Crowd` (the queue), `ArsenalWeapons` (how long the dogs hold on), `SoundBoard`, `MenuPrep` (the signs in the garage) and `MenuTest`.

**Lighter versions** further away come from the same tool as for all other cars, see [speed-models.md](speed-models.md). All moving parts together, in triangles: tow truck 97,000 up close, then 56,000 from 6 m, 27,000 from 26 m, 19,000 from 64 m and 15,000 from 154 m. Ice cream truck 99,000, then 54,000, 29,000, 20,000 and 16,000.

## How it was checked

All of it on 25 December, on a computer without a graphics card. So the driving is measured, but nobody has felt it yet, and the paint still needs a look on the PC.

| What | Result |
|---|---|
| **Robot drives**, the same routes for every car. In brackets: seconds stuck, and how often the car had to be put back | Coast: buggy and monster truck 24 of 30 routes finished (0, 0), tow truck 23 (0, 0), ice cream truck 24 (0, 0). Redwater: buggy 13 of 19 (10, 0), monster truck 17 (5, 0), tow truck 17 (6, 1), ice cream truck 15 (13, 0) |
| **Whole rounds in Unreal**, the robot's five waves on the coast, on Medium, 20 rounds per car with the same 20 seeds | Ice cream truck: 5 won and 583 surfers beaten on average. Buggy: 1 and 521. Without any music the truck also won 5, with 609 beaten |
| **Whole rounds in the [harness](harness.md)**, 15 waves on the coast, on Hard, new cars, 60 rounds each (`harness/scenarios/ice-cream-truck.txt`) | Ice cream truck: 57 won. Without music: 53. With the buggy's first weapon: 47. Buggy: 52. Buggy with the truck's Loud Speakers: 56 |
| **The tricks**, each in a crowd of 30 (`-MenuTest=trucks`) | Both hit all 30 |
| **The growing chain**, with room for 15 and a crowd on both sides of the road | 8 to 11 surfers towed within a few seconds. At the weapon's last level with its effect, where the dog ties them into a parcel, everybody in the parcel counts too: 45 to 55 in 14 seconds in the harness, about as many as one level lower. Until 26 December the number at the back left the parcel out |
| **Towing a tower** (`-MenuTest=towing`) | 22 checks: every kind of tower, a tower built and upgraded, the build view, the end of a wave, a taken square, a truck that stands on a special square, open ground and simply driving on, shooting again afterwards, another car, a saved round, merged towers and a lost round |
| **The music** | All 30 surfers leave their road for it. After a few seconds the first eight stood at the truck and the rest were on their way |
| **Weapons** | All 5,627,180 sets of six have room on both trucks, together with all fifteen drivers |
| **Menus** | Both show up in the garage with their picture, prices and upgrades, and every line of their F1 pages answers to the mouse |

**On 26 December, when both went on sale,** again without a graphics card: the harness's tests of both tricks and of towing pass (`mechanics`, `risk`), and in 8 rounds each of 15 waves on the coast, on Medium, the buggy won 8, the tow truck 8 and the ice cream truck 7. The PC runs `-MenuTest=trucks`, `towing` and `cartricks` before the change is merged, and somebody still has to feel how they drive.

**The ice cream truck itself isn't too strong, its first weapon is good.** Whoever starts with the Loud Speakers won 166 of 180 rounds in the harness, and whoever starts with the buggy's Personal Wave 99 of 120. The car makes no clear difference, and neither does the music. So the truck's numbers stay, and the Loud Speakers are something for the next balancing of the weapons.

**Try it:** buy one on the page that picks a car, or open F1, page "Tow Truck" or "Ice Cream Truck", and press Enter on "Drive it now". For the picture above: `art/five-more-cars/source/armed.py tow-truck,ice-cream-truck`.
