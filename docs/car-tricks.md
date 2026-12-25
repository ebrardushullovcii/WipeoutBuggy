# Three more car tricks: how to put them into the game

The motorcycle's wheelie, the tow truck's hammer throw and the ice cream truck's dropped scoop, as decided in [proposals.md](proposals.md) (B1, B3, B5). They use the trick button that crowd surfing and the belly flop already have.

**This code has never been compiled in Unreal.** A normal compiler read it together with the game's real headers and with the patch below, without a warning. The tricks also ran against a small hand-written stand-in for the engine and the crowd, with the real numbers from `data/car_extras.csv`. So the timing and the logic are checked. Nobody has seen any of it move, and Unreal may still complain in the first build.

## What's new

| File | What's in it |
|---|---|
| `Game/Source/WipeoutBuggy/CarTricksMore.cpp` | The three tricks and the F1 page "More tricks". Its new variables are listed at the top |
| `Game/Tools/export_tricks.py`, `build_tricks.py` | Import of the giant scoop. The export ran on the real art, the import into Unreal didn't |
| `docs/car-tricks/hooks.patch` | Every line for existing files |

Until the patch is in, `CarTricksMore.cpp` is empty for the compiler, so merging it alone changes nothing.

## Hook it in

1. Bring today's `main` into the branch, because the tricks' sounds are only there.
2. `git apply --3way docs/car-tricks/hooks.patch`. It fits `wip-trick` at `dfc5ff11`, also with today's `main` merged in.
3. Build. All three tricks can be tried from F1 now, on any car. The scoop is a stack of three simple shapes and there are no new sounds yet.
4. `Import-Weapons.ps1` brings in the scoop and the sounds.

If a file has moved on too far, these are the lines by hand. The exact text is in the patch.

| File | Where | What |
|---|---|---|
| `CarTrick.h` | top, public, private | `#define WB_MORE_TRICKS 1`, which switches the new file on, and the declarations |
| `CarTrick.cpp` | names, `IsReady`, `Title` | the three kinds |
| | `Reset` | `ForgetMore();` and `Value = R.Num("TrickValue");` |
| | `Press`, first line | a second press ends a wheelie |
| | `Press`, the check for `Rest` | a wheelie needs `WheelieFrom` m/s |
| | `Press`, `Left` | `Kind == Flop ? 3.f : Seconds * LengthScale` |
| | `Press`, before the belly flop's `else` | `StartWheelie`, `StartHammerThrow`, `StartDroppedScoop` |
| | `Stop` | the three `Stop…` calls, **before** `Left = 0.f`. They look at `Left` to see whether the trick ran its full time |
| | `Advance`, after `Exists()` | `AdvanceLeftovers(Round, Dt);` |
| | `Advance`, before `if (Kind != Surf) return;` | the three `Advance…` calls |
| | F1 page "Trick" | the three kinds in the list, and a name for the length that fits all of them |
| `BuggyPawn.h`, `.cpp` | next to `SetSurfing`, in `MoveParts` and `Pose` | `SetStunt(NoseUp, Turn)`: tilts and turns everything you see of the car. The physics never hears of it |
| `RoundGame.cpp` | `ResetTrick` | `Buggy->SetStunt(0.f, 0.f);` |
| | `CarCharge` | `+ Trick.FireRate()` |
| | `DrawLoot` | `Trick.Draw(*this, Art);` |
| `SoundBoard.cpp` | `Cues`, `Start`, `Loop` | the sounds, the scoop's two sizes in order, and the wheelie's tune that climbs |
| `build_round.py`, `Import-Weapons.ps1`, `DefaultGame.ini` | | import and packaging of the scoop, and the two loops |
| `how-to-run.md` | the F1 table and the keys | what's new there |

### By hand, not in the patch

- **`Ready` in `data/car_extras.csv`** is True for the motorcycle since 25 December, after its wheelie passed `-MenuTest=cartricks` and was looked at in its pictures, see [how-to-run.md](how-to-run.md). It stays False for the tow truck and the ice cream truck.
- **The camera sits a fifth closer on the motorcycle,** because it's so much smaller than the cars. It multiplies whatever distance and height you have set, and F1, page Camera, has its line. The same place at 100% and at 80%:

  ![The motorcycle from the player's camera at 100% and at 80%](car-tricks/motorcycle-camera.jpg)

- **The tow truck and the ice cream truck have their models since 25 December,** see [trucks.md](trucks.md). The crane, ears and tongue move with the hammer throw the way `hammer(t)` in `art/tow-truck/source/place.py` says, and t is `1.f - Charge()`.
- **Pulling surfers** play their attack again and again. `Surfer_Tug` from `art/road-items` is made for this. Once `ESurferClip` has it, change `Pull` near the top of the new file.

## How they work

| Trick | How it goes | Numbers from the table |
|---|---|---|
| **Wheelie** | The nose goes up and all weapons fire 50% faster. It wobbles more and more. Press again and he comes down. Hold it for 4 seconds and he falls on his back: 1.3 seconds of shame and half as much rest again | Every, Seconds, Value |
| **Hammer throw** | The 16 closest surfers within 11 m go onto the chain. Two and a half turns, and after 1.5 of the 2 seconds he lets go. Everybody within 11 m gets hit once, also bosses and whoever had no place on the chain | Every, Seconds, Radius, HealthShare, BossShare |
| **Dropped scoop** | It falls behind the truck for 1.1 seconds. Then everybody within 12 m runs to it. 14 pull, the others stand behind them and cheer. It shrinks twice, and after 5 seconds it bursts and everybody within 12 m falls over | Every, Seconds, Radius, HealthShare, BossShare |

Flyers in the air are left alone, like with the belly flop. Damage goes through `Share(S)` and counts as "Trick".

## Decided while writing

The plan left these open. They're easy to change, and most have a line in F1.

- **Falling over costs no health and no speed,** only the faster fire and a longer rest, because a trick must not change the driving.
- **"Spins on the spot"** is only how the truck looks. If it rolls, it keeps rolling and you can steer.
- **A wheelie needs 6 m/s,** like in the simulation. Below 3 m/s the front wheel comes down by itself.
- **The scoop stops no car,** as its README says. You drive through it and through whoever pulls at it.
- **Whoever is at the scoop or on the chain** forgets their tower and hits nobody, but towers and weapons still hit them.
- **If the round ends in the middle,** everybody is let go and nothing bursts.

## Test it

F1, pages **Trick** and **More tricks**. "On to the next part" skips ahead, and "A crowd ahead" brings surfers.

1. **First of all:** crowd surfing and the belly flop work as before, and `Test-Menus.ps1 -Tests tricks` passes.
2. **Driving:** a lap with a wheelie feels exactly like one without. The camera stays calm, also in the hammer throw.
3. **Wheelie on the motorcycle:** the rear wheel stays on the road, also while leaning. No part of the bike is in the ground, above all not while he lies on his back. The fire trail and other weapons fire faster, and stop doing so the moment he comes down.
4. **Hammer throw:** nobody jumps when the spin ends. Try it on a slope, on a bridge and beside a wall. Does it look good at that speed? If not, `TrickSeconds` makes it slower.
5. **Dropped scoop:** the flag looks at the camera. Try 5, 60 and 200 surfers. They run around it and not through it, and they move up when somebody in front is gone.
6. **In the middle of each one:** pause, switch cars, restart, lose. Nobody stays stuck, no scoop or chain stays behind, and the car stands straight again.
7. **F1:** every line works right away, shows its value, can be reset and is still there after a restart.
8. **Balance:** the scoop holds a whole crowd for 5 seconds. If that's too strong near the tank, make `TrickRadius` smaller.
