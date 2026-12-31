# The three cameras for driving

In a round and in a race you can pick how the camera looks at the car while you drive. The owner asked for this because they often want to see their projectiles jump through a crowd, but turning the car towards it means taking damage.

| Camera | What it does |
|---|---|
| **Behind the car** | The camera follows and nothing else turns it |
| **Free look** | **How a new game comes** since 28 December. The mouse or the right stick turns the view around the car, while the car goes on where you steer it. After 1.5 seconds without a touch it swings back. In the settings you can change that, up to "never" |
| **Watch the crowd** | The view turns by itself, so the car and the biggest group nearby are both in the picture. Only in rounds: in a race it is the same as "Behind the car" |

**Switching:** C, or down on the D-pad, goes to the next camera. **Holding V**, or pressing the left stick in, watches the crowd for as long as you hold it, whichever camera is on. Both can be changed on the page with the buttons.

## How far away

**13.2 m behind the buggy and 8.4 m above it,** the values the owner set for himself in F1. Version 13 came with 10.4 and 5.8, and before 28 December it was 8.4 and 4.7. Other cars keep their own share of that: the motorcycle is seen from closer, the trucks from farther. The width of the view stays 90 degrees.

Whoever changed the distance in F1 keeps their own. F1's **Camera** page has both older ones as ready-made views.

## Looking behind

**Hold X, the mouse wheel, or X on the gamepad,** in rounds and races. The view is there at once and back at once, with no swing in between.

- **The camera sits over the car's tail and looks straight back,** 2.9 m above the car. So whoever hangs on the bumper is in the picture, and the car with everything on its roof is behind the lens.
- **Steering stays as it is.** Left is the car's left.
- **What you throw goes where you look:** the ring in a round, and the water balloon in a race, which then looks for somebody behind you. The banana board lands behind you anyway, the mini wave keeps rolling ahead, and the seagull finds its own way.
- **The arrows at the edge of a race** point the way things are in the picture.
- **Afterwards free look starts behind the car again.**
- X on the gamepad used to drift as a second button. B still does, and RB in a race. Between waves, X at the open race gate takes the race.
- A hint comes once, in the first race, when somebody is close behind. `Settings.json` remembers it.

## Who gets which camera

A new game comes with free look, 40% for the mouse, 100% for the stick, back after 1.5 seconds and 90 degrees. **A settings file that exists keeps its camera,** because the file always held every setting, so nobody can tell a choice from what the game came with. The stick has its own speed now. In an older file it takes over the one that counted for both.

## What never changes

- **Steering doesn't know about the camera.** Left is always the car's left, and nothing in the driving was touched.
- **All three start from the same distance, height, speed and width,** each car's own, from the F1 menu. With nobody touching the mouse, free look is exactly "Behind the car". The one exception is the middle of a thick crowd, see below.
- **The garage and the finale keep their own cameras**, and so do every menu and the two flights of a race.
- **While you aim an item**, the mouse and the right stick move its ring, and free look waits. The ring starts where the camera looks, so with the crowd camera it lands on the crowd you're watching.
- **The clear view, the arrows on the screen and the weapons** follow whichever camera is on.
- **Towers have no wall for the camera,** or 45 of them would push it about all round long. A tower the camera sits in, or looks through from close by, turns see-through instead, with the dots that trees and houses have, and comes back when the camera is past (`InTheWay.cpp`, a look 20 times a second). That goes for all of its parts, joined and merged towers and a crown on top. While the player builds, every tower is solid. Its paints come from `Import-TowerFade.ps1`, and without them it gets small, as before. Only its picture changes: it reaches and hits as always.
- **Big map pieces without a wall turn see-through like houses,** such as a parked plane's tail or a line of pennants. They never push the camera, because a jump through them only takes a moment. `InTheWay.cpp` picks them when a level opens: pieces of 6 to 60 m that nothing bumps into and that stand alone, with the paint a house has. The log names them in a line that starts with `In the way:`. Both have a switch on F1's **Camera** page.

## How free look behaves

- **A bumped mouse turns nothing.** Straight ahead it needs 3 degrees at once, and then nothing of the movement is lost.
- **It holds still while the car turns below it, but only when you look to the side,** from 20 degrees on. Looking nearly ahead goes along with the car, or the view would leave the road in every bend.
- **Taking the mouse again while it swings home** goes on from where the view is.
- **Beside a wall it goes up,** 15 or 30 degrees, when there's more room higher up. In a tunnel it stays down.
- **The left and right mouse button** throw in a round, and use your item in a race.

All of it is on the F1 page "Look around", which is there in races too.

## How the crowd camera decides

- Five times a second it counts who stands close together, up to 65 m away. Closer groups count more, and so does a boss. It goes through all enemies once each time, so more of them hardly cost anything extra.
- It stays with a group while that moves and shrinks. It changes only when the group is nearly gone, or when another one has been at least 60% better for a moment, and never within three seconds.
- It turns only as far as needed. A group that is already in the picture doesn't move the view at all.
- When it looks to the side or back, it goes a little higher and farther away and moves ahead with the car, so some of the road ahead stays in the picture.
- Where a hill or a rock would push the camera into the car, it turns less.

All these numbers are on the F1 page "Look around". While its key is held, the crowd camera turns almost twice as fast, for a quick look.

## In a thick crowd

Late in a round the car can sit in the middle of a hundred surfers. Then the camera was inside the crowd, and one surfer's pole filled the picture. So every camera now lifts and pulls back with the number of surfers right around the car:

- Four times a second it counts the surfers within 14 m of the car.
- Below 12 nothing changes. From there it lifts, and at 60 it's all the way: 19% farther away and 31% higher. For the usual buggy that's 15.7 m behind and 11 m up instead of 13.2 and 8.4.
- It moves softly, over a bit more than a second, so one group running past doesn't make the picture bob.

**The car always stays in the picture.** Whoever stands between the lens and the car shrinks to 30% of their size, with everything they wear and carry, and grows back softly once they're out of the way (`SeeCar.h`). They stay solid and where they are, so you still see who is at your back. The corridor is as wide as the car at the car and narrows towards the lens. Nobody beside or ahead of the car changes. For a boss the camera makes way instead: when he really covers the car, it takes the smallest step that shows it again, up to 18 degrees up, up to 18 aside, or a bit of both. While it's up it doesn't look down as much more, so the road ahead and the horizon stay in the picture. How big he is comes from his model. The view stays where it is as long as it works, and it only goes back after he's been out of the way for a moment, so it doesn't swing. Where a step isn't enough, it slips in between him and the car. Only when he leaves no room at all he isn't drawn, and a round sign with his face shows where he stands. Looking behind, only those right in front of the lens shrink. With more than two of them in the way, every camera rises, half as far as in a thick crowd. The building view shows everybody as they are, and nothing in play knows about any of it. F1's page **Camera** has the lines.

All six numbers are on the F1 page "Look around", with the count and how far it has lifted right now. It was built without a screen, like the cameras above, so the numbers are a first guess.

## In a race

A round's camera sits high, to look over a crowd. From up there a race looks slower than it is, so in races, and only there, this changes (`RaceFeel.h`):

- **The camera sits lower and closer:** a share of the height and distance you've chosen, so your own setting still counts.
- **The view opens with speed,** measured against the car's own top speed, and clearly more with boost.
- **The picture bends a little towards its edges,** like through a wide lens, the more the wider the view is. Unreal calls this Panini projection.
- **The camera leans into bends** at speed.
- **Motion blur** is as long as at 30 pictures a second, however many there are. The less the car's picture moves on the screen, the sharper it stays. While the view turns, the blur gets shorter.
- **Streaks** at the edges of the picture, **specks** that fly past beside the road, a light **shake** and more **wind**.
- **Marks on the road** (`RaceMarks.h`): a worn dashed line, tire tracks and groups of bars across the road, so something rushes by between the kerbs too. They're only a picture and aren't on wood, belts, gaps or loose ground.
- **A rival right in front of the lens gets smaller,** like the surfers in a thick crowd, so nobody right behind the car covers the road. They grow back as they pull up beside it.

Free look and looking behind work as before. Every part has a line on the F1 page "Race feel", and one line turns all of it up or down. At 0% a race looks as it did before. All numbers are the agents' choice.

**Faster races** is an F1 switch, on from the start. It counts from the next time a race loads, and only on tracks that are ready for it, so far Salt Rush. A new car starts 60% of the way to a fully upgraded one, and every car gets another 20% on top. So a new buggy's top speed goes from 50 to 82 km/h, and a fully upgraded one's from 79 to 95. Rivals come along, because they copy the player's car. Salt Rush gets 30% longer the next time it loads (`RaceStretch.cpp`): everything on it moves apart and grows by the same share, jumps and landings too, and small things keep their size. The longer track keeps a best time of its own, next to the old one, and only with the numbers it comes with. The old time shows again when the switch is off.

**Rounds don't change.** The test `rounds_have_no_race_feel` in [`harness/Mechanics.cpp`](../harness/Mechanics.cpp) drives a round with everything off and with everything turned up, and compares camera, view, wind and top speed.

Studies don't agree that blur makes a game feel faster ([more here](research/driving-and-races.md)). That's why it's only one part of several, and can be switched off on its own.

## What to watch out for

- The makers of Wheels of Destruction gave up on a camera that turns with the right stick, because people looked sideways and drove into walls ([more here](road-items.md#nobody-can-stop-to-aim)). That's why free look swings back by itself, and why the crowd can also be watched with a held key. If the crowd camera turns too far when it's always on, lower "Crowd: turns at most" in the F1 menu.
- When the view looks back, left on the screen is the car's right. For a quick look that's fine, for a long drive it takes getting used to.
- **The owner has felt free look** and wants it as the standard, a bit farther out. Nobody has felt the crowd camera or looking behind yet.

## Testing

| What | How |
|---|---|
| Keys, mouse, stick, swinging back, looking behind, aiming, menus and the crowd in the picture | `-MenuTest=cameras -MenuTag=name` |
| A robot's round with one of the cameras | Add `-DriveCamera=look` or `-DriveCamera=crowd` to any `-RoundTest`. With `-DriveCameraStick=0.5` free look turns all the time |

| Pictures of the same moment from several distances, for several cars with big weapons, and one looking behind | `-MenuTest=views -ViewCars=Buggy+MonsterTruck -Views=8.4:4.7+10.4:5.8` |
| The same in a race | `Test-Race.ps1 -Races 1 -Shots 30+60 -Views 8.4:4.7+10.4:5.8` |
| A hundred surfers around the car, with that rule and without | `-MenuTest=crowded -Around=100`, and what it costs with `-SpeedTest=crowd_1000 -SpeedOwnCamera -SpeedCompare=CarHidden` |
| How often and for how long the car is hidden in a race, by what, and a picture each time | `-RaceTest=1 -RaceSight`, then `RaceSight:` in the log |
| Looking behind during some seconds of a race | `Test-Race.ps1 -Behind 29-31` |

The code is in `DriveCamera.h`, `DriveCamera.cpp` and `DriveCameraPage.cpp`. `ABuggyPawn::MoveCamera` asks it how far to turn.
