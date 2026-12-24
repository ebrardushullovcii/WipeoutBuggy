# The five new maps and their five races, in one piece

Everything is in the game's repo and content already joined, so there's one merge and nothing to import.

| Opens after | The race | The map | Pull requests it holds |
| --- | --- | --- | --- |
| The dam | Down the Drain | `Ship`, the cruise ship | 173, 153 |
| The ship | Abandon Ship | `Corn`, the corn field | 178, 150 |
| The corn field | Short Cut | `Airport` | 171, 168 |
| The airport | Final Boarding Call | `Ski`, the ski valley | 181, 166 |
| The ski valley | Black Run | `Moon` | 177, 165 |

## Put it in

1. **Merge the commit c53d846ac2, not this branch.** `git fetch origin claude/project-thread-51aa8c`, then `git merge c53d846ac2`. It stands on `after` at 96faec33 plus PR 175 at f0f52bc6 and holds the code, tables and settings, but no Unreal files. Nothing else has to be merged or patched for the ten.
2. **Unpack the Unreal files,** from this branch: `git checkout origin/claude/project-thread-51aa8c -- from-cloud/new-maps`, then `python from-cloud/new-maps/unpack.py <the game's repo folder>`. It checks every tar against `SHA256SUMS` and only says what it would do. With `write` at the end it does it. All 1,327 files are new, and if one is there already and differs, it stops.
3. **Compile** with `Build.ps1`, which also copies the tables, then run `Game\Tools\Test-Tour.ps1`. It goes from the coast through every race into every map and says what's missing.
4. Take `from-cloud` out again before you commit (`git rm -r --cached from-cloud`), then close this pull request and delete the branch.

**If you merge `next` too:** three files clash with it at afd90ce2. We haven't compiled the two together.

- `docs/how-to-run.md` and the `#include` lines in `RoundGame.cpp`: keep both sides.
- `BuggyPawn.cpp`, because the camera is new in `next`: take the lines of `next`, and add the map's tricks to them. The distance gets `+ FMapTrick::BackFor()` behind `(State.bBoosting ? 0.5f : 0.f)`. At the end, instead of setting the camera with `(Look - Eye).Rotation()`:

```cpp
	FRotator Turned = (Look - Eye).Rotation();
	Turned.Roll += FMapTrick::RollFor(ViewDir);
	Camera->SetWorldLocationAndRotation(Eye, Turned);
```

## What we changed to join them

- The tables are in the order in which the maps open, and each race in `unlocks.csv` belongs to the map before it.
- **`ShipLean.h` and `.cpp` of PR 153 stay out,** because `ShipTrick.cpp` on `after` does the same. With both, the ship would lean twice.
- **The ship has a sun now.** Its `build.py` made none, and an import stops without one. The `.blend` has it too.
- **The airport's engine test lands earlier,** on level ground. PR 168 still has the old landing.
- **The ski valley's snow cannon drops you beside the tank now,** and the four jumps of Final Boarding Call are shorter, so slow cars get across. PRs 166 and 181 still have the old ones.
- **Belts that run against you are slower while you drive a slow car.** The F1 page "Race belts" can switch it off.
- `belts.patch`, `plane.patch`, `fading-gravity.patch` and `hooks.patch` are all in. Don't apply them again. The flood of Down the Drain is in too.
- New: `-MapTour` and `Test-Tour.ps1`.

## The tars

They hold only what belongs to the ten: the levels, their models and paints, and in `menu-pictures.tar` the maps' cards and small maps. What they share with other maps is in the game already. Imported with Unreal 5.9.0, changelist 61469031, and the game's own scripts.

## Checked in the cloud, without pictures

**The tour:** one run from the coast through all 7 races into all 8 maps, in the order in which they open, with the game's real content (`content-next`) and these tars. 0 things wrong: every level opens, the first wave comes, the rivals drive, every map has its small map, and winning opens the right race and nothing after it.

**Robot rounds with everything together,** 15 waves, Medium, one per map. One round says nothing about the balance, only that nothing breaks:

| Map | Result | Tank | Car stood still or was put back |
| --- | --- | ---: | --- |
| Ship, before everything was joined | won | 100% | never |
| Corn field | tank burst in wave 15 | 0% | never |
| Airport | won | 13% | stood still once |
| Ski valley, with the new cannon | won | 100% | never |
| Moon | tank burst in wave 12 | 0% | never |

**Robot races with everything together,** two per race with seven rivals and an average player: nobody got stuck for good and nothing crashed. The winners took 2:35 to 2:37 on Short Cut, 2:02 to 2:03 on Down the Drain, 2:16 to 2:20 on Final Boarding Call with its new jumps and 2:02 to 2:16 on Black Run. Abandon Ship had 8 races before everything was joined, and its winners took about 2:20.

The belts for slow cars came last. After them we compiled again and drove four races on Final Boarding Call, two with cars as slow as the slowest new one. All were played to the end. The tour ran just before that change.

**Every file is there:** Unreal finds everything the ten levels use, either in the tars or in the game's content. More test drives and races are in the pull requests of the single pieces: 197, 199, 200 and 201.

## Known, and not fixed here

- **The corn field, the airport, the ski valley and the moon have no fence at the outer edge.** Who drives over it gets put back.
- **The airport:** in one of three tries at the engine the car bounced on after landing and left the map, when nobody brakes. The robot sometimes gets wedged between the legs of the tank.
- **Final Boarding Call:** the slowest new cars still get stuck now and then, mostly around the belts, 1000 to 1200 m after the start. The game puts them back.
- **Short Cut:** rivals got stuck twice in 13 races.
- **The corn field, the airport, the ski valley and the moon use the common list of waves** (`Normal`). Only Redwater, the dam and the ship have their own.

## Look at this on the PC

- How it all looks and feels, and the frame rate. All of it is still plain gray.
- The Visual Studio build and packaging. The lists for packaging have all ten levels.
- The ship's lean, the flood, the belts' pull, the plane at the end of Final Boarding Call, and the moon's weak gravity.
