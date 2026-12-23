# A round that waits: how to put it into the game

A round takes about 20 minutes. Until now, leaving it ended it. With this, the round is saved between waves, and the title offers "Continue".

**This code has never been compiled in Unreal.** A normal compiler read it together with the game's real headers and with the patch below, on `main` and on `main` with `car-export` merged in. It also ran outside Unreal: the real code of the round, towers, loot, weapons list, garage and menus, with the real tables, on hand-written stand-ins for the engine, the crowd, the weapons in action and the drawing. So saving, loading, paying and the menu's steps are checked. Nobody has seen it on a screen, and Unreal may still complain in the first build.

## How it works

- **Saved:** map, difficulty, wave, tank, XP, the four picked towers, every tower with place, tiers, bar and health, weapons and effects with their levels, car and driver, garage levels from the start of the round, the car's health, chests, stars on the ground, a chest that is open with the same three signs, and the numbers for the end of the round. Endless rounds too.
- **When:** as soon as a wave is cleared, whenever the world stops or goes on between waves (building, pausing, picking), and right before the next wave. The first save comes after wave 1.
- **In the middle of a wave** nothing is saved. Whoever leaves there starts that wave again, and the question before leaving says so. This also means that quitting right before a loss replays the wave. Closing that hole would mean throwing away the round of everybody whose game crashes.
- **One round.** A new round asks first if another one waits, and then pays the garage points for the waves it cleared.
- **Gone** when the round is won or lost, with "Start over", with a restart from F1 and with a fresh start. A copy of an old file that turns up again doesn't count, because the number of finished rounds doesn't fit any more.
- **Points:** "Save and leave" pays nothing yet. The round pays once, when it ends or when another one takes its place.
- **The file** is `Round.json` beside `Profile.json`, with the same copies and the same care for broken files. Writing it happens a few times per wave, never while you fight.
- **After an update** that no longer has the round's map, car or waves, the title says so and pays its points. A tower whose square or kind is gone gives its XP back.

## What's new

| File | What's in it |
|---|---|
| `Game/Source/WipeoutBuggy/RoundSave.h`, `RoundSave.cpp` | What's saved, when, and putting it back |
| `Game/Source/WipeoutBuggy/MenuContinue.cpp` | "Continue", "New round", "Save and leave", and the F1 page "Saved round" |
| `docs/round-save/hooks.patch` | Every line for existing files |

Until the patch is in, both `.cpp` files are empty for the compiler, so merging them alone changes nothing.

## Hook it in

1. `git -c core.autocrlf=false apply --3way --ignore-whitespace docs/round-save/hooks.patch`. It fits `main` at `e6bdd6eb`, and also `main` with `car-export` at `77f03e82` merged in, without a conflict.
2. Build. Nothing has to be imported.

If a file has moved on too far, these are the lines by hand. The exact text is in the patch.

| File | Where | What |
|---|---|---|
| `RoundGame.h` | below the includes | `#define WB_ROUND_SAVE 1`, which switches the new files on |
| | first lines after `private:` | `friend class FRoundSave;` and `FName PlayedMode = Mode;` |
| `RoundGame.cpp` | `Restart`, before `Waves =` | `PlayedMode = Mode;` |
| | `StartWave`, after the first line | `FRoundSave::Get().BeforeWave(*this);` |
| `LootField.h` | after `private:` | `friend class FRoundSave;` |
| `MenuScreens.h` | public, and below `LeaveRound` | the declarations of the new functions |
| `MenuScreens.cpp` | `Watch`, after `else bPaidOut = false;` | `WatchSave(RealDt);`. It has to come after the pay |
| | `Open`, title | the duck starts on "Continue" when a round waits |
| | `Title` | `ContinuePlanks` instead of "Play", and Credits and Quit share a row so that everything fits |
| | the red "can't save" sign | also for this file |
| `MenuPrep.cpp` | `Next`, towers page | `NewRound()` instead of `StartRound()` |
| | `StartRound`, first line | `DropSaved();` |
| | above `StartRound` | `MapTitle`, the map's name on its card |
| `MenuResults.cpp` | `LeaveRound`, after the pay | `FRoundSave::Get().Forget();` |
| | `SaveUnfinished`, second line | `if (KeepForLater()) return;`, so closing the game keeps the round |
| | `Pause`, last plank | "Save and leave" when the round can wait |
| `Profile.cpp` | `StartFresh` | forgets the round |
| `MenuTest.h`, `.cpp` | | the new test `continue`. In `tour`, the stop `loot_left` now ends on the title and not in the garage |
| `docs/how-to-run.md` | Menus, saved game, F1 | what's new for players and testers |

**New things in a round** have to be added to `FRoundSave::Picture` and `FRoundSave::Load`, one line each. The F1 line "Save, load and compare" only finds what `Picture` knows.

**Towers anywhere:** each tower's exact place is in the file already. Loading still looks for the square closest to it, because `ATowerActor` needs one. When towers no longer need squares, change those lines in `Load`.

## What to test

`.\Test-Menus.ps1 -Tests continue,tour` goes through most of it by itself. `continue` isn't in the list of tests that run without `-Tests` yet. Please add it to the first line of `Test-Menus.ps1`. It's left out of the patch because `car-export` changes the same line.

By hand, with F1, page "Saved round":

1. Start a round. "Something to save" jumps to wave 4 with four towers, weapons, a chest and some damage.
2. "Save, load and compare" should say "All of it came back". Look at the towers: same places, same shapes, one knocked out.
3. Pause, "Save and leave". The title says "Continue" with map and wave. Close the game, start it, press Enter: you're back before wave 4.
4. Start the wave, close the game in the middle of it, start it again: the wave begins from the start.
5. Leave once more and pick "New round". After the towers page it asks, and then the points of the old round are in the garage.
6. Lose a round. "Continue" is gone, also after starting the game again.
7. Win, stay for endless, clear a wave, leave, continue.
8. Open a chest between two waves and leave: the same three signs are there again.
9. Look at the title at 1280×720 and 1920×1080: five rows of planks, nothing under the "Honk" key, and the words on "Continue" fit.

| F1 line | What it does |
|---|---|
| Rounds can wait | On from the start. Off: leaving and closing pay right away, as before |
| Save now | Shows what's saved and how long the last writing took |
| Something to save | Wave 4 with towers, weapons, a chest and damage |
| Save, load and compare | Names everything that came back different |
| Save and leave, Continue | The same as in the menus |
| Throw the saved round away | Without points |
