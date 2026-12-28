# The six finds: how to put them into the game

The four shrines, the shopping cart and Gnorman, as decided in [proposals.md](proposals.md) (D1 to D6). What they look like, every clip and the timing of Gnorman's big moment are in [art/finds/README.md](../art/finds/README.md).

**This code has never been compiled.** It was written without Unreal at hand. Every engine call and every function of the game was checked against how the project uses it, and a normal compiler read the five new files together with the game's real headers. The engine itself was only a hand-written stand-in for that, so expect a few things to fix in the first build. None of the art went through the import either.

## What's new

| File | What's in it |
|---|---|
| `Finds.h`, `Finds.cpp` | What they all share, the Golden Duck, the sandcastle, the leap, the cart's lost wheels |
| `FindsWheel.cpp` | The Wheel of Misfortune and what its twelve fields do to the car |
| `FindsGnorman.cpp` | Finding him, his tower, and the boss on his hook |
| `FindsPage.cpp` | The F1 page "Finds" |
| `FindsCues.inl` | Their sounds |
| `CarCart.h`, `CarCart.cpp` | The shopping cart as a car |
| `Game/Tools/finds_pieces.py`, `export_finds.py`, `build_finds.py` | Import of the art |
| `data/finds.csv` | Every number |
| `data/find_spots.csv`, `duck_places.csv`, `wheel_fields.csv`, `secret_towers.csv`, `secret_cars.csv` | Places, the duck's seat on each car, the wheel's fields, Gnorman, the cart |

## Hook it in

No existing code is changed yet. All the lines are in one patch, made on top of `09a8704f`:

```
git apply --3way docs/finds/hooks.patch
```

If a file has moved on too far, these are the lines by hand. Each of the files marked with a star also needs `#include "Finds.h"`.

| File | Where | Line |
|---|---|---|
| `RoundGame.cpp` * | `BeginPlay`, after `Chests->Setup(this);` | `GetWorld()->SpawnActor<AFinds>()->Setup(this);` |
| | `Restart`, after `Kinds.SetNum(KindsInPlay);` | `AFinds::AddKinds(this, Kinds);` |
| | `Fight`, after `Chests->Advance(Dt);` | `if (AFinds* F = AFinds::Of(this)) F->Advance(Dt);` |
| | `DrawLoot`, after `Chests->Draw(Art, Dt);` | `if (AFinds* F = AFinds::Of(this)) F->Draw(Art, Dt);` |
| `GameData.cpp` * | `Load`, at the end of the list of tables | `TEXT("finds"), TEXT("wheel_fields"), TEXT("find_spots"), TEXT("duck_places"), TEXT("secret_towers"), TEXT("secret_cars")` |
| | `Load`, right before the last `return` | `AFinds::AddData(Files, Towers);` |
| `BuggyPawn.cpp` * | `ReadInput`, before `Used = Now;` | `AFinds::Steer(this, Now);` |
| `Crowd.cpp` * | `Move`, the condition for chasing the car | `FMath::Max(Round->Rule("AggroLeash"), AFinds::CallRadius) * 100.f` instead of only the rule |
| | `Draw`, after `FVector At = S.Pos;` | `if (S.Tilt != 0.f) Turn = Turn * FQuat(FVector::RightVector, FMath::DegreesToRadians(S.Tilt));` |
| `Loadout.cpp` * | `AddUp`, before the loop over `Effects` | `for (const TPair<FName, float>& B : AFinds::Blessings) Add(B.Key, B.Value);` |
| `TowerActor.cpp` | `CanUpgrade`, first line | also `false` for `Info->Name == "Gnorman"` |
| | `Think`, before `Cooldown` goes down | `if (Info->Name == "Gnorman") return;` |
| `SoundBoard.cpp` * | the map of sounds, before `"Win"` | `#include "FindsCues.inl"` |
| | end of `Play` | `if (AFinds::IsBig(Event)) DuckTime = 3.f;` |
| | `Start`, before `S->Last = Pick;` | `if (const int32 Step = AFinds::StepOf(Name); Step >= 0) Pick = FMath::Min(Step, S->Files.Num() - 1);` |
| | `Music`, first in `Duck` | `AFinds::bHush ? 0.f :` |
| `CarModels.cpp` | `All()`, and `#include "CarCart.h"` on top | `MakeShoppingCart()` at the end of the list |

The rest of the patch is for the import scripts: `Import-Art.ps1`, `Import-Weapons.ps1`, `bake_props.py`, `build_content.py`, `build_round.py`, `export_cars.py` and `export_weapons.py`.

`Finds.h` has no other needs. Until the art is imported, each find shows up as simple shapes of light, so the code can be tried on its own first. The hill, the duck's step and the wheel's turntable aren't solid until then.

### The art

1. `Import-Art.ps1 -Only cars` brings in the cart.
2. `Import-Weapons.ps1` brings in everything else, the solid shapes and the sounds.

### By hand, not in the patch

- **A fifth card while building.** Gnorman joins the four towers you brought, and each card in `RoundScreens.cpp` is 422 px wide, so five don't fit on a 1920 screen. The easy way: give each card `min(422, room / number of cards)`.
- **Gnorman's look on that card:** a row in `TowerLooks.inl` and the picture `art/finds/icons/tower-gnorman.png`. His panel shouldn't offer the two upgrade paths, because he has none.

### The cart, done since 26 December

- **Its tile** stands beside the buggy on the page where you pick your car, and in the book. Both show it only to somebody who owns it (`UProfile::IsSecret`), so nobody learns about it too early. With this sixteenth car the page has six tiles in a row.
- **The fourth wheel** lies in the Salt Rush, on the shortcut Flume Nine. `RaceCartWheel.cpp` draws it and gives it to the player, never to a rival. Its place is the row `SaltRush_Cart` in `find_spots.csv`, and a row for another race works the same way.
- **The moment you get the cart:** big words say that it's unlocked and where it stands, for six seconds instead of two, and the race's result says it again. It's saved right away, also if you leave the race.
- **A save can own the cart without any wheels,** for example after "unlock everything" in the F1 menu. The wheels still lie there then, and the counter starts at 0.

## How they work

| Find | How it goes | What you win |
|---|---|---|
| **Golden Duck** | Drive to her nest and she's on your roof. Everybody within 80 m comes after you until she's in her pond. Hard landings offend her | A chest with three epic choices |
| **Wheel of Misfortune** | Stop on the turntable. The first spin brings a blessing. The second also stops on a blessing, then he shoves it one field further | The blessing stays for the round, the curse for two waves, and mirrored steering for one. A small plate at the left edge and the pause menu say what is on and for how long |
| **King of the Sandcastle** | Stay on the flat top for 30 seconds while they shove. The four flags are the clock. Pushed off? Try again | A free upgrade for any one tower |
| **Leap of Shame** | Five hoops in one jump, made for a car with 66 km/h. Miss one and the gulls laugh. Try as often as you like | One of your weapons goes to its highest level |
| **Shopping cart** | Find four wheels: coast, Redwater, dam and race track | The cart. It squeaks and pulls to the left |
| **Gnorman** | Hides in one of three gardens per map, another one each round | From the next round on he's a tower for 1 XP. He does nothing, until a boss walks past |

A shrine starts only during a wave and pays once per round. What you find is kept in the player's file.

**Places:** a marker in the level wins. The dam has markers for the shrines and its cart wheel. The other maps use `find_spots.csv`, in the metres of the map project. Where they stand on the five newer maps, and how those places were chosen, is in [new-maps-gaps.md](new-maps-gaps.md#where-the-shrines-are).

## Test it

F1, page **Finds**. "Go there" puts the car in front of any of them, and "A column of light on every place" shows where they are. For quick tries, turn on "Shrines start any time and as often as you like".

1. **First of all:** the game starts, no table is reported missing, and a normal round plays as before.
2. **Every place, on each map:** is it on the ground, free of trees and houses, and easy to reach? The coast's hills are being changed, so its leap needs a look most of all.
3. **Duck:** all surfers around come and give up again once she's in the pond. She sits well on all cars, also in a flip. All three choices are epic.
4. **Wheel:** the finger points at the field you get, before and after he cheats. Try all twelve fields with "next blessing" and "next curse" and Enter. Double jump is the drift button in the air.
5. **Sandcastle:** can you be shoved off, and can you also stay on? If not, change "how hard they shove". The free upgrade is used up by one tower, and all others keep their savings. Towers with a goal go on buying steps meanwhile, and that doesn't use it up.
6. **Leap:** jump at about 66 km/h. The buggy, the bike and the truck should all have a fair chance at their own speeds.
7. **Cart:** set the wheels found to 4, drive it, listen to the squeak. Correcting to the right should always be enough to go straight.
8. **Gnorman:** "fish for a boss now", once with each boss. The van hangs by its bumper. The boss comes back at the start of his road with a third less health and can still be beaten. Music stops for the silence and comes back.
9. **Knocked out, sold or restarted in the middle of it:** nothing stays behind, no music stays off, no boss hangs in the sky.
10. **Old saved file:** loads as before. "Until the game closes" lines never write to it.

## Decided while writing

The plan left these open. They're the simplest choice each time, and all numbers are in the tables or in the F1 menu.

- **Blessings:** double jump, magnet, lucky, armor, repair, boost. **Curses:** square wheels, banana, hiccups, ten tons, mirrored steering, thieving gulls. The art shows these twelve, what each does is ours.
- **The duck's reward** is a normal chest with so much luck that everything in it is epic.
- **No weapon left to raise, or no tower to upgrade?** Then the shrine opens a chest instead.
- **Between waves** the sandcastle's clock waits, because nobody is there to push. With [nonstop waves](nonstop-waves.md) that's only a few seconds.
- **Gnorman takes a third of the health the boss still has,** once per round, and never the last bit. He's an extra card and doesn't use up one of your four towers.
- **The cart drives like a light buggy** and starts with the buggy's weapon.
- **Places on the coast, on Redwater and on the race track** come from the maps' height data. Nobody has driven there yet.
