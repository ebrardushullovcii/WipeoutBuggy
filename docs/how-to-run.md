# How to run it

**Just play:** double-click **Wipeout Buggy** on the PC's desktop. It opens on the title. Press Enter four times and you're driving with what you picked last time. Alt+F4 closes it, Alt+Enter switches between full screen and a window.

## Controls

| | Keyboard | Gamepad |
|---|---|---|
| Gas, brake and reverse | W, S | RT, LT |
| Steer | A, D | Left stick |
| Boost | Shift | A |
| Brake, and drift with steering | Space | B, X or RB |
| Flip, in the air | Hold W for forward, S for backward | Hold RT or LT |
| Steer a little, in the air | A, D | Left stick |
| Back on track | R | D-pad up |
| Start the wave | Enter | View |
| Build and upgrade towers | B | Y |
| Pause, settings, start over, leave | Esc | Menu |
| Show or hide controls | H | |
| Menu for trying things out | F1 | |
| Next setup | F2 | |

The arrow keys work too. Landing flips and holding drifts fill the boost bar. A drift also slows you down, so you can brake into a bend with it. Keep Space held and steer the other way to swing from one drift into the next.

Hold W or S over a big jump and the car flips by itself, also when you were holding it since the ground. It only starts a turn it can finish, so small hops stay level and holding W never ends on the roof. Let go and it straightens out. The other key stops the turn. Space does nothing in the air. To swap the direction of the flips, set `bGasFlipsForward=False` in `Game\Config\DefaultBuggy.ini`.

You can change the buttons in the settings.

## Menus

Arrows, W A S D, the D-pad, the left stick and the mouse all move the duck. Enter or A picks, Esc or B goes back, and Q and E or LB and RB switch pages. When the duck sits on something you've already picked, Enter moves on.

- **Before a round:** map and difficulty, driver and car, four towers.
- **Garage:** spend points on engine, suspension, tires and armor. It counts from the next round on.
- **Points:** every cleared wave pays, also when you lose, leave the round or close the game. The first win on each difficulty pays extra.
- **Soon** or **Coming soon** means it's planned, but not in the game yet.

## Your saved game

It's in `%LOCALAPPDATA%\WipeoutBuggy\Saved`, outside the game's folder, so a new version never touches it.

| File | What's in it |
|---|---|
| `Profile.json` | Points, garage, unlocks, records and your last picks |
| `Settings.json` | Settings and buttons |
| `*.copy.json` | The same save once more. Used if the first one breaks |
| `*.previous.json`, `*.older-1.json` to `*.older-3.json` | The save before, and copies from three earlier days |

If a file is broken, the game goes back to the newest good one, keeps the broken one beside it, and tells you on the title.

## A round

Surfers come off the ships and walk to the water tank. Keep it from bursting for 5 waves. More roads open in waves 3, 4 and 5.

- **Start each wave yourself** with Enter, when you're ready.
- **Your buggy** sends out a wave of its own whenever surfers are close. Driving into them works too, but it slows you down and hurts a little.
- **Towers:** B stops time and lifts the camera. Pick a square, then a tower. Every tower has two paths with 6 upgrades. Only one path can go past 2.
- **Two ways to upgrade:** pay with XP, or wait until the tower has filled its own bar by fighting. Paying empties that bar.
- **Damaged buggy:** drive into the garage under the tank. It takes a few seconds.
- **Knocked-out tower:** park next to it, or pay.
- **Kicker, the ramp tower:** drive between her sneakers and hold the gas for a flip. The better your jump, the higher her score, and every flip makes her kid shoot faster for a few seconds.

The short list of 5 waves only has normal surfers. Switch to all 15 waves on the Round page of the F1 menu to meet the rest:

- **Small surfers:** quick and weak.
- **Tower breakers:** head for the tank and smash the towers they come close to on the way.
- **Car hunters:** only want you. Your car is faster, so one alone is harmless, but they come in packs and cut off your way.
- **Kite surfers:** fly straight to the tank. Jump into them, or let the giant fan blow them down.
- **Crowd carriers:** nine small surfers in one coat. They all jump out when you beat it.
- **Surf van:** the boss halfway. It stops to let surfers out, and it rams you. When it stops turning, get out of its way.
- **Board giant:** the last boss. His board takes most of the damage from the front. Ram him from behind to stun him.

You lose when the tank is empty or the buggy is wrecked.

In the building view, the mouse, the arrow keys or the left stick pick things. Enter or A confirms, Esc or B goes back. Drag, W A S D or the right stick move the view, and the mouse wheel or the triggers zoom.

## The F1 menu

F1 opens a menu for trying things out while you play. Changes work right away.

**With the mouse:** click a page, a line or a value. Numbers have a slider to drag, and − and + that keep going while you hold them. The wheel scrolls, or changes the value it's over. The round arrow resets a line, and "Reset this page" the whole page. The game keeps running and you keep driving with the keyboard.

**With the keys:**

| Key | What it does |
|---|---|
| Tab | Next page |
| Up, Down | Pick a line |
| Left, Right | Change it |
| Enter | Do it, on lines like "Jump to a place" |
| Delete | Reset this line |
| Backspace | Reset everything |
| F2 | Switch between your three saved setups, also while the menu is closed |

Blue lines differ from the default.

| Page | What's on it |
|---|---|
| Maps | Go to any map right away. A map whose level isn't built yet says so |
| Desert | Only on Redwater: ripples in the sand, cracks in the hard ground, the layers in the rock, sunlight and haze |
| World | Height of the waves, how clear the water is, wind in the plants, how many seagulls there are and how shy they are |
| Driving | Which car you drive, new, today's or fully upgraded, three setups for each car, speed, grip, drifts, jumps, flips and springs |
| Camera | Distance, height, how quickly it follows, width of the view, shake, how see-through houses get when they stand in the way |
| Playground | Jump to a place, slow motion, endless boost, a jump meter with your records |
| Round | Endless health, skip to a wave, 5 or 15 waves, drop in any enemy or boss, free towers at any tier, how many kinds of towers there are, XP, the speed of surfers, whether everybody hits the car and how hard, what counts as fast and what that does to small surfers and the monster truck, how fast geese are, the lit road while building, the two lines after a wave |
| Kicker | The ramp tower at any tier, a shortcut to her ramp, the score of your last jump, how hard the ramp throws you, how long you hang in the air, how much she helps you aim, how far her boots shoot out |
| Gurgle | The whirlpool at any tier, everything he can do right now, 25 surfers for him, how hard his whirlpools pull, how fast surfers go round, how often he burps |
| Glare | The lighthouse at any tier, High Noon and the foghorn right now, 25 surfers for her, how fast she turns her head, how many burning shorts you see |
| Whistler | The lifeguard post at any tier, everything he can do right now, 25 surfers for him, wrecking your car to see the helicopter, how fast his lifeguards run, how far they throw surfers |
| Max Volume | The speaker at any tier, a tape for you, a tape for every tower, all the way up, how strong his boosts are, how far he reaches, how long tapes play, how often and how close you have to pass, whether boosts add up, who wears a sweatband and where it sits, lines to everybody he reaches, how loud he talks, and how much of the damage came from him |
| New towers | For Auntie Ouch, Sublet, Tank Topps, Norbert and Clamantha: all five for free, the best trick of the closest one, knock it out, repair it, how hard they hit, how often they do things, how far they reach |
| Auntie Ouch | The urchins at any tier, fill or clear the ground, three on your bumper, any of her moves, an urchin, Big Sister or the beanbag in front of you, everybody near you hops, her best trick right now, 25 surfers for her, how many lie there, how long they sleep, how long people hop, and circles where they lie down |
| Sublet | The hermit crab at any tier, follow me, go home, his best trick right now, 25 surfers for him, how far he goes, how fast he walks, how long he follows you, and a line along his way |
| Tank Topps | The shirt cannon at any tier, a shirt for everyone near you, his best trick right now, 25 surfers for him, how many are on the team, how long a shirt lasts, how hard the team hits, how many on the whole map, and one team member who never changes back |
| Norbert | The signpost at any tier, point where your car looks, one bus now, his best trick right now, 25 surfers for him, how far they walk, how many follow a sign, how often one surfer believes him, and lines where the detours go |
| Clamantha | The bank at any tier, fill the vault, pay out, send the shark, her best trick right now, 50 XP next to her, 25 surfers for her, interest, how much fits into the vault, credit on or off, and how much XP she saved in this round |
| Weapons | Every weapon at any level, and the super weapons. 0 takes it off the car |
| Effects | Every effect at any level |
| Loot | A chest right in front of the car or on every spot, six weapons at once, one pick away from a super weapon, how many chests there are and how long they stay, damage, firing speed and shaking |
| Weapon habits | Old and new side by side: whether every weapon picks its own targets, surfers who knock others over, ducks that burst when somebody hits you, and how fast the beach ball grows |
| Drivers | Anybody behind the wheel right now, their bonuses, a new driver's entrance, one step before a challenge is done, locking everybody again |
| Progress | Garage points, any number of stars, staying for endless, unlocking everything, winning the map, single garage levels, ending a round, starting fresh |
| Sound | How loud the engine, music and everything else is |

New and fully upgraded cars have fixed numbers from `data/cars.csv`. Only today's version of a car can be changed, except for the camera, which counts for all three.

Everything is saved by itself in `%LOCALAPPDATA%\WipeoutBuggy\Saved\DrivingTune.json`. That's outside the game's folder, so a new version never touches it. Test drives ignore the file.

**Adding a page or a line:** see the example at the top of `Game/Source/WipeoutBuggy/TuneMenu.h`. A page can live in any .cpp file.

## What you need to build it

- Unreal Engine 5.9 (on this PC: `D:\Epic Games\UE_5.9`)
- Visual Studio 2022 Build Tools with the C++ workload, and a Windows 11 SDK
- Blender 5.3

If Unreal is somewhere else, set `UE_ROOT` to its folder.

## Build it

All of these are in `Game\Tools`. Run them in PowerShell.

| Do this | With |
|---|---|
| First time, or when the art changes | `.\Build.ps1`, then `.\Import-Art.ps1` |
| Only the map changed | `.\Import-Art.ps1 -Only map` |
| Only the cars changed | `.\Import-Art.ps1 -Only cars` |
| New drivers | `.\Import-Art.ps1 -Only drivers` |
| New pictures for screens and menus, or new sounds | `.\Import-Art.ps1 -Only screens` |
| Only the plants changed | `.\Import-Art.ps1 -Only plants` |
| Changed light or colors in `map_settings.json` | `.\Import-Art.ps1 -Only look` |
| Changed the code | `.\Build.ps1` |
| Make the playable game and the desktop shortcut | `.\Build.ps1 -Package` |
| Make it, but try it before it replaces the desktop version | `.\Build.ps1 -Package -NoSwap`, then `.\Build.ps1 -Swap` |
| Open the editor | `Game\WipeoutBuggy.uproject` |

Importing never edits the `art` folder. It exports from Blender into `Game\ArtCache`, then rebuilds `Game\Content`. Git ignores both folders because the import makes them. Don't edit anything in `Content` by hand, since the next import replaces it.

If scripts are blocked, start them with `powershell -ExecutionPolicy Bypass -File .\Build.ps1`.

## Tune the driving

Every number is in `Game\Config\DefaultBuggy.ini`, with names and defaults in `BuggyTuning.h`: speed, grip, each kind of ground, suspension, tricks, boost and camera. Changes work after a restart, without compiling. For the desktop version, run `.\Build.ps1 -Package` again.

## Test the menus

`.\Test-Menus.ps1` goes through every menu with keys and gamepad buttons, checks saving, breaks a saved game on purpose, and puts a picture of every page in `Game\Saved\MenuTests`. It never touches your own saved game. `.\Test-Menus.ps1 -Tests film -Video D:\menus.mp4` films the way from the title into a round, and back to the garage.

## Test the driving

`.\Test-Drive.ps1` drives every jump, road and way out of the gorge, plus some careless random driving, and prints what happened. No window needed. `.\Test-Drive.ps1 -Runs 'show_*' -Video D:\drive.mp4` films it. `-Runs 'water_*' -Shots 1.5` saves pictures of the beach, the gorge and the open sea.
