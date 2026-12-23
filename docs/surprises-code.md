# The runaway chest and the tank's hats: how to put them into the game

The chest with legs and the nine hats, as planned in [more-surprises.md](more-surprises.md). What they look like, every clip and the places they sit in come with the [chest's](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/149) and the [hats'](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/140) models.

**This code has never been compiled in Unreal, and nobody has played it.** It was written without Unreal at hand. A normal compiler read the new files and the changed ones together with the game's real headers, with a hand-written stand-in for the engine, so expect a few things to fix in the first build. The chase was tried out in a small simulation on the real walking grids of the coast, Redwater and the dam.

## What's new

| File | What's in it |
|---|---|
| `Surprises.h`, `Surprises.cpp` | What they share, and the few questions the rest of the game asks |
| `RunawayChest.h`, `RunawayChest.cpp` | The chest: sits, notices, runs, skids, trips, digs itself in |
| `TankHats.h`, `TankHats.cpp` | The hats: which ones you have, how you win them, where they sit, the bounce |
| `MenuHats.cpp` | The sign in the garage where you pick a hat |
| `SurprisesPage.cpp` | The F1 page "Surprises" |
| `SurprisesCues.inl` | Their sounds |
| `data/surprises.csv` | Every number |
| `data/tank_hats.csv` | The nine hats and what each one wants from you |

## Hook it in

No existing code is changed yet. The new files compile without the patch, but then nothing happens. All the lines are in one patch, made on top of `5af304e4`:

```
git apply --3way docs/surprises/hooks.patch
```

On Windows, `git -c core.autocrlf=false apply --3way --ignore-whitespace docs/surprises/hooks.patch`.

It also applies cleanly after `game-export/tools.patch` of [PR 142](https://github.com/ebrardushullovcii/WipeoutBuggy/pull/142), which has the import lines for the models. If a file has moved on too far, these are the lines by hand.

| File | Where | Line |
|---|---|---|
| `GameData.cpp` | `Load`, in the list of tables | `TEXT("surprises"), TEXT("tank_hats")` |
| `RoundGame.cpp` | top | `#include "Surprises.h"` |
| | `BeginPlay`, with the other `SpawnActor` lines | `GetWorld()->SpawnActor<ASurprises>()->Setup(this);` |
| | `Fight`, after the finds' `Advance` | `if (ASurprises* S = ASurprises::Of(this)) S->Advance(Dt);` |
| | `DrawLoot`, after the finds' `Draw` | `if (ASurprises* S = ASurprises::Of(this)) S->Draw(Art);` |
| `LootField.cpp` | top | `#include "Surprises.h"` |
| | `Advance`, after `if (!Car) return;` | `ASurprises::Watch(Round, Boxes);` |
| | `Close`, the last line | `ASurprises::PickDone(Round);` |
| `LootScreen.cpp` | `Paint` | Another title, less blur and no second chest when it was the runaway one. Five small changes, see the patch |
| `RoundSave.cpp` | top | `#include "Surprises.h"` |
| | `Picture` | `O->SetObjectField(TEXT("surprises"), ASurprises::Picture(R));` |
| | `Load` | `ASurprises::Load(R, Part(O, TEXT("surprises")));` |
| `RoundScreens.cpp` | top | `#include "Surprises.h"` |
| | `Edges`, with the other arrows | The arrow that's off by default, see the patch |
| `TankActor.cpp` | top | `#include "TankHats.h"` |
| | `Animate`, once `Face` and `Look` are known | `FTankHats::Face = Face; FTankHats::Look = Look;` |
| `Wildlife.cpp` | top | `#include "TankHats.h"` |
| | `Tumble`, where the car bumps one | `++FTankHats::Bumped;` |
| `MenuScreens.h` | before the class | `#define WB_HAT_SIGN 1`, which switches `MenuHats.cpp` on |
| | in the class | `void HatSign(Sign::FPainter& P, FVector2f At);`, `int32 ShownHat = -1;`, `FName HatSeen;` |
| `MenuPrep.cpp` | end of `GaragePage` | `HatSign(P, Off + FVector2f(28, 858));` |
| `MenuResults.cpp` | `ResultWon`, the list of what opened | It starts with the hats from `FTankHats::NewLines()`, see the patch |
| `Profile.cpp` | top | `#include "TankHats.h"` |
| | `StartFresh` | `FTankHats::ForgetAll();` |
| `SoundBoard.cpp` | in the list of cues | `#include "SurprisesCues.inl"` |
| `Game/Tools/build_round.py` | `make_screens`, the list of pictures | `glob.glob(ART + '/tank-hats/icons/*.png')` |

### By hand, not in the patch

- **The models.** Import `runaway-chest` and `tank-hats` with the usual import of the round, after PR 142's lines are in. Until then the chest stays an ordinary chest and the tank stays bare. Nothing else changes.
- **Once it runs,** take "Not hooked in yet" out of the line "Surprises" in [how-to-run.md](how-to-run.md).
- **Sounds.** None of these moments has its own sound yet, so they borrow from others. When there are real ones, put their names into `SurprisesCues.inl`.

## How it works

**The chest.** Once per round, from wave 6 on, one of the normal chests is not one. It keeps the same light and the same marks, so nothing gives it away. It notices you from 18 m, or 1.6 seconds before you'd arrive if you're fast. Then it leaves the list of chests and runs. Several times per second it looks in 24 directions and takes the one with the most room and the biggest gap to where your car is about to be. So it runs while you're far away and jumps to the side when you're close. It gets tired, and looks around less often towards the end. In the simulation a car that steers straight for it caught it after about 3 to 8 seconds.

**Caught.** The game pauses for the choice as soon as the car touches it, as with every chest. Behind the cards it still trips and spills everything. You pick twice, "GOT IT! PICK ONE!" and "AND ONE MORE!".

**Got away.** After 20 seconds it digs itself in, waves with one foot and leaves 30 XP.

**Where it won't show up:** waves with a boss or moving water, and spots it can't run from, like roofs and small islands. That's four of the twelve spots on the coast, two in Redwater and two at the dam.

**Saved rounds.** The save knows whether it already came, whether one is sitting there, and how many picks you still get. A chest that was running when you saved goes on running from the same place, with the seconds it had left.

**The hats.** You win each one for one silly thing in one round, and only once. The ones you get for winning a round need at least 10 waves. The first hat goes on the tank right away, and new ones show up in the results. In the garage, a small sign lets you pick one, or none. The hat sits on the bend of the right pipe, slips over the eye when the tank gets worried, and falls to the ground when it bursts. Every hit bounces it. The collection has its own file, `Hats.json`, so it doesn't touch the profile.

| Hat | How you win it | Works now |
|---|---|---|
| Sun hat | Win on the coast without a hit on the tank before wave 5 | Yes |
| Ice cream cone | Land ten flips in one round on the coast | Yes |
| Moon cheese | Get 10 points from the Big Cheese | **No,** the Big Cheese isn't in the game yet |
| Cowboy hat | Bump 25 tumbleweeds in one round in Redwater | Yes |
| Cactus | Win in Redwater with the Cactus hug on level 3 | Yes |
| Shark fin | Beat Joanie in Redwater without being wrecked once | Yes |
| Hard hat | Beat 20 surfers while they queue for the inspection | **No,** the inspection isn't in the game yet |
| Shower cap | Get spat out by the Plughole five times in one round | Yes |
| King Kelvin's crown | Beat King Kelvin at the dam | Yes |

The two that can't be won yet stay hidden in the garage. When their part is in the game, `Count` in `TankHats.cpp` needs a line for the goal, and `Ready` in the table becomes True.

## Test it

F1, page **Surprises**.

1. **First of all:** the game starts, no table is reported missing, and a normal round plays as before, also without the models.
2. **The chest:** "put one 30 m ahead", then drive at it. Does it look like any other chest until it gets up? Do its feet touch the ground, also on slopes? Do they slide?
3. **The chase:** is it fun, and can you catch it? "Seconds to catch it", "speed" and "slower when it's tired" are the ones to try first.
4. **Caught:** two picks one after the other, and the round goes on after the second one. Also when all your slots are full.
5. **Got away:** wait 20 seconds. The foot waves, then the 30 XP are there.
6. **Saving:** quit while it runs, while it sits there, and between the two picks. Continue each time.
7. **Every clip:** "show this in front of the car".
8. **Hats:** "try one on", through all nine, with every state of the tank. Is the hat on the pipe, over the eye, on the ground? Does it turn along with the face?
9. **Bounce:** let something hit the tank, and with a big crowd too.
10. **Winning one:** "have this one, or give it back" for the sign in the garage. For real, the crown and the cowboy hat are the quickest.
11. **Garage:** the sign fits, also in a narrow window, with mouse, keys and gamepad.

## Decided while writing

The plan left these open. They're the simplest choice each time, and the numbers are in the table.

- **It comes in one of the waves 6 to 9.** With a fixed wave everybody would know after two rounds.
- **A fast car is noticed earlier.** At 18 m a car at full boost would be there before the chest is on its feet.
- **No arrow,** as the plan says. The F1 menu has a switch for it.
- **Shots and towers go through it,** and surfers ignore it.
- **It throws sand in the color of the coast,** on all maps. The other colors need a second model.
- **The F1 menu's "End this round: win" counts as winning,** so it can bring a hat too.

## Not in here

- **The golden hat** for the twelfth star.
- **The six small surprises.** Their models are being made now. The code follows once they're there.
