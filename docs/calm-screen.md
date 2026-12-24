# A calm screen while driving

After his first full round on 24 December 2026 the owner said the signs on the screen were too much, also at 80% size: the small map, how far along a race is, all of it together. He also felt overwhelmed from the first minutes on. This is what the game does about it. Which sign comes when, and all numbers, are agents' choices.

![The same moment with every sign, and with few](calm-screen/before-and-after.jpg)

The signs are cut out of the running game, on design pictures as background. The two races aren't the same one.

## How it works

- **Few signs are the default.** Your health stays on the screen. Every other sign comes when it changes, stays 4 seconds and fades out.
- **Smaller, and in the corners.** Signs are 65% as big as before. The HUD size in the settings still counts on top, and now in races too. There it did nothing before.
- **Tab shows everything** as long as you hold it. On a gamepad it's left on the D-pad. If you gave that key to something else, it does that instead.
- **Settings, Comfort, "Signs while driving"** brings back the old screen: "Everything".
- **F1, page "Signs"** changes the size, the seconds, how many arrows there are, and for every sign: when it matters, always, or only with Tab.

## In a round

| Sign | When it comes |
|---|---|
| Health | Always |
| Boost | While you use it, and when it's full again |
| Tank | When it's hit, and as long as it's leaking |
| Wave and how many are left | When a wave starts, and for the last tenth of it |
| Next wave | One slim line between two waves. The big sign with the next boss comes when you stand still for 2.5 seconds, or with Tab |
| Boss | As long as he's there |
| Small map | From wave 3 on: when a wave starts, a road opens, a chest lands, or Dustin comes |
| Weapons | One row of pictures when something about them changes. Levels and effects are on every chest and with Tab |
| The two throws, the car's trick | From wave 2 on: when they're ready, and while you use them |
| XP and the build key | Between two waves, when you can afford something new, and when you stand still |
| Arrows | Two at most instead of three. The one to the surfers only comes when hardly anybody is around you: to the biggest crowd, with how many are in it |

So the first wave starts with your health, one line about the next wave and three keys. H shows all keys.

The sign that drops down when a wave starts is about half as big. Arrows at the left edge now make room for words there, like "Dustin is here!", also with every sign on.

### The arrow to the biggest crowd

On big maps there can be hundreds of surfers and still nobody near the car, only empty hills. After one second without company, a small arrow points to the biggest crowd and says how many are in it. It fades out as soon as enough surfers are within 60 m.

- **It counts where surfers really are,** not where roads run. A crowd is whoever fits into a circle of 40 m around its middle.
- **A straggler doesn't hide it.** Enough means a quarter of the biggest crowd, at least 1 and at most 8. So early on two surfers hide the arrow to a group of 5, and late in a round it takes 8. A boss is always enough.
- **It stays with its crowd** and only turns to another one that's 30% bigger. Of crowds about as big as each other, the closer one wins.
- **It comes before chests,** and after a boss or a tank under attack, if there are more arrows than places.
- **F1, page "Signs":** switch it off, and say how close surfers have to be for it to go and how big a part of the crowd that takes. At 0% a single surfer is enough. With "Everything", the old arrows for each side of the tank are there instead.

## In a race

| Sign | When it comes |
|---|---|
| Your place, health | Always |
| Boost | While you use it, and when it's full again |
| How far it is | Before the start, after every quarter, on the last 300 m, and when you go the wrong way |
| Style points | When you get some |
| What just happened | The last two things instead of three |
| Your item | When you have one |
| Arrows | Two at most, and whatever is about to hit you first |

## How much is left

A robot played 11 minutes on the coast map. This is how long each sign was on the screen, where before it was all of the time:

| Health | XP and the build key | Boost | Small map | Wave | Weapons | Tank |
|---|---|---|---|---|---|---|
| 100% | 34% | 27% | 16% | 6% | 6% | 2% |

The two throws and the trick came to less than 1%, because the robot didn't use them. The build key was only there before when something could be built.

## In the code

`CalmScreen.h` has the rules, `RoundCalm.cpp` paints a round and `RaceScreens.cpp` a race. `CrowdArrow.cpp` finds the biggest crowd. A new sign gets a line in `FCalmScreen::EPiece`, says when it's wanted, and is painted as strongly as `Shown()` says. Add it to `SignsPage.cpp` too.

For pictures: `-AllSigns` on the command line shows everything in a robot's round, which has no settings of its own. `-PeekSigns` holds Tab.
