# Road Trip: where it stands

Paused on 31 December. This is what works, what doesn't, and where to start again.

The mode is on the branch `claude/project-thread-9mcjwf`. The land, the Unreal test drives and the film are on `claude/project-thread-qo0ew1`, which has everything from here up to `d42b7e21`. Neither is merged into `next`.

## Broken: the browser build freezes at a chest

Not fixed, and the cause isn't known yet.

- A player reported it twice, early in a trip on the beach, on picking up a chest or something like it. The picture stops, the whole HUD is gone and no cards show.
- Four trips by the robot, 7 to 10 minutes each, ran without an error or a freeze. The robot picks its cards at once, so that says nothing about a reward screen a player has to answer.
- `harness/web/chest.js` drives without the robot and answers the cards by key. It is a first draft and hasn't shown the freeze.

Two places to look at first, both only suspected:

1. The loop at the end of `harness/web/page.js` asks for the next frame only after the current one is done. One error while painting stops the page for good, which fits a HUD that is gone. The next frame should be asked for first, and an error caught and shown.
2. `FTripDeck::Watch` shows nothing when a chest is open but has no cards, while the trip waits for a choice. A trip should drive on by itself in that case.

Then try the same chest in Unreal, because the second one would be in the game too.

## Also open

- Sharknado's pale streaks wash out the picture in a late fight.
- The surfer king is so tall that his head is above the picture or behind his health bar.
- Trees don't make room for the camera like houses do.
- The end of a trip on phones gets slow with a thousand surfers.
- Balance from test drives without upgrades: a good driver won 2 of 6 trips, an average one 1 of 8 and lasted about 13 minutes. Nobody has checked it against a real player yet.

## How to check it

`harness/build/play tripkeys ..` tests the keys and screens, and `play trips .. <random|player|good> <seeds> <seconds>` plays whole trips. The commit `d42b7e21` passed the first one, and rounds and races came out the same as before the mode.
