# The three cameras for driving

In a round you can pick how the camera looks at the car while you drive. The owner asked for this because they often want to see their projectiles jump through a crowd, but turning the car towards it means taking damage.

| Camera | What it does |
|---|---|
| **Behind the car** | The camera as it always was. Still the default |
| **Free look** | The mouse or the right stick turns the view around the car, while the car goes on where you steer it. After 1.5 seconds without a touch it swings back. In the settings you can change that, up to "never" |
| **Watch the crowd** | The view turns by itself, so the car and the biggest group nearby are both in the picture |

**Switching:** C, or down on the D-pad, goes to the next camera. **Holding V**, or pressing the left stick in, watches the crowd for as long as you hold it, whichever camera is on. Both can be changed on the page with the buttons.

## What never changes

- **Steering doesn't know about the camera.** Left is always the car's left, and nothing in the driving was touched.
- **"Behind the car" is exactly the old camera**, to the last digit, with each car's own distance, height, speed and width from the F1 menu. The other two start from the same values. The one exception is the middle of a thick crowd, see below.
- **Races, the garage and the finale keep their own cameras**, and so does every menu.
- **While you aim an item**, the mouse and the right stick move its ring, and free look waits. The ring starts where the camera looks, so with the crowd camera it lands on the crowd you're watching.
- **The clear view, the arrows on the screen and the weapons** follow whichever camera is on.
- **Towers have no wall for the camera,** or 45 of them would push it about all round long. A tower the camera sits in, or looks through from close by, gets small instead and grows back when the camera is past (`InTheWay.cpp`, a look a few times a second). Only its picture shrinks: it reaches and hits as always.
- **Big map pieces without a wall turn see-through like houses,** such as a parked plane's tail or a line of pennants. They never push the camera, because a jump through them only takes a moment. `InTheWay.cpp` picks them when a level opens: pieces of 6 to 60 m that nothing bumps into and that stand alone, with the paint a house has. The log names them in a line that starts with `In the way:`. Both have a switch on F1's **Camera** page.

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
- Below 12 nothing changes. From there it lifts, and at 60 it's all the way: 30% farther away and 55% higher. For the usual buggy that's 11 m behind and 7 m up instead of 8.4 and 4.7.
- It moves softly, over a bit more than a second, so one group running past doesn't make the picture bob.

All six numbers are on the F1 page "Look around", with the count and how far it has lifted right now. It was built without a screen, like the cameras above, so the numbers are a first guess.

## What to watch out for

- The makers of Wheels of Destruction gave up on a camera that turns with the right stick, because people looked sideways and drove into walls ([more here](road-items.md#nobody-can-stop-to-aim)). That's why free look swings back by itself, and why the crowd can also be watched with a held key. If the crowd camera turns too far when it's always on, lower "Crowd: turns at most" in the F1 menu.
- When the view looks back, left on the screen is the car's right. For a quick look that's fine, for a long drive it takes getting used to.
- **Nobody has felt these cameras yet.** They were built and measured on a computer without a screen. The default stays "Behind the car" until the owner has tried them out.

## Testing

| What | How |
|---|---|
| Keys, mouse, stick, swinging back, aiming, menus and the crowd in the picture | `-MenuTest=cameras -MenuTag=name` |
| A robot's round with one of the cameras | Add `-DriveCamera=look` or `-DriveCamera=crowd` to any `-RoundTest`. With `-DriveCameraStick=0.5` free look turns all the time |

The code is in `DriveCamera.h`, `DriveCamera.cpp` and `DriveCameraPage.cpp`. `ABuggyPawn::MoveCamera` asks it how far to turn.
