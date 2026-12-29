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

## What a wave says

Since 28 December everything about waves is one small plate under the wave's counter, top left, with few signs and with every sign on. The big sign that dropped down when a wave started and the preview in the middle covered half the road.

- **One message at a time,** the most important one, and each goes by itself:

| When | What | How long |
|---|---|---|
| A wave starts | Its number and its line, or the road that opens. "Last wave!" is a bit bigger | 2.6 s |
| Then | The boss of this wave and what helps against him, a bit bigger | 3.5 s |
| Then | Somebody who is new, or a word about the car's own weapon | 7 s each |
| The rush at the end of a wave | How many more come | 4 s |
| Any time | "Dustin is here!" | 4.5 s |
| A wave is over | What got through and what helped most, in Endless how far it is to the record, who comes next or the next boss, and which towers hit flyers | 4.5, 3.5, 5 and 6 s |

- **With a short break they share the time,** so who comes next is always said.
- **Few words, big enough to read while driving:** a plate shows only the first sentence about a newcomer. A boss keeps his whole tip, because it says how to beat him. The rest is behind Tab.
- **The whole preview is where there's time:** behind Tab, before the first drive, on the building view's own board, and on the pause page under "What's coming".
- **Calls after a trick are smaller** (70%), and "8 riders ahead!" is at the lower edge instead of behind the car.
- F1, page **Signs**, switches back to the old place and size, changes how big the plate is and shows every kind of message.

The code is in `WaveNotes.cpp`. `-MenuTest=wavesigns` drives through the end of a wave and the start of the next and takes pictures, with `-WaveNotes=old` for the signs from before.

## In a round

| Sign | When it comes |
|---|---|
| Health | Always |
| Boost | While you use it, and when it's full again |
| Tank | When it's hit, and as long as it's leaking |
| Wave and how many are left | When a wave starts, for the last tenth of it, and between two waves with the seconds until the next |
| Next wave | See above. The big sign with the next boss comes with Tab |
| Boss | As long as he's there |
| Small map | From wave 3 on: when a wave starts, a road opens, a chest lands, or Dustin comes |
| Weapons | One row of pictures when something about them changes. Levels and effects are on every chest and with Tab |
| The two throws, the car's trick | From wave 2 on: when they're ready, and while you use them |
| XP and the build key | Between two waves, when you can afford something new, and when you stand still |
| Arrows | Up to two directions, plus the boss. Both HUD settings use the same rules |

So the first wave starts with your health, one line about the next wave and three keys. H shows all keys.

Arrows at the left edge now make room for words there, like "Dustin is here!", also with every sign on.

### Edge arrows

In rounds and races, turn the view toward the arrow. Look behind with X and the directions follow that picture too. A target within 6° of straight behind gets a smaller arrow below the car, and it stays there until the target is more than 15° to one side, so somebody who sways as they walk doesn't make it hop. When an arrow has to change its place, it glides there. The arrow goes away as soon as the target reaches the frame and only returns once the whole body clears it by another 1% of the screen.

Hills and towers don't change the direction to turn. A chest in the picture keeps its timer, or a small badge if only that fits. A boss who looks small, about 75 m away or more, gets a small face above his head when there's room and no carrier badge. It fades out as he comes closer. This helps find distant targets through scenery without asking you to turn past them. Chest carriers keep their own badge. Tags, badges and faces keep off every sign, such as the health sign, the map and the list of keys: they come out beside it. Only landed chests compete for the ordinary chest arrow. It stays with the same one until it leaves or another is 10% closer.

F1 → Signs → **Edge arrows follow the camera** switches back and forth while driving. Off restores the old arrows and the minimum boss distance on F1 → Round. On, a boss behind you can be close enough to hit you and still get an arrow. With several bosses, the arrow stays with the same one until you see him or he leaves. Looking back with X while one of them is in the picture, there is no arrow to another.

An attack on the tank gets one arrow with a count. A hit on a standing tower gets three seconds, and a sleeping tower gets a reminder while you can wake it. These take priority over a chest. A boss keeps a separate place even when two warnings are up.

A crowd crossing the map stays on the small map. After the last landing, with five or fewer left in an active wave, a second without company brings up one direction to the biggest remaining group. It goes as soon as you have company or another wave starts. F1 → Signs sets the count, distance, share nearby, tower warning time and chest colour. Both Few and Everything follow these rules.

Look for gold from the edge of the screen all the way to the chest. A rare chest has a larger diamond on the map and says “Rare” beside its timer.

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
