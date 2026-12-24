# Black Run, imported in the cloud

**Files to fetch, not to merge.** The race from PR 177, imported into Unreal, so nobody has to do it on the PC or the Mac.

- **Built from:** T3's branch `after` at `96faec33`, which already has PR 175, then PR 177 at `6017f159` with its `fading-gravity.patch`, and PR 165. The files were imported on `next` at `4dfb11a4`
- **Engine:** 5.9.0, changelist 61469031. The branch name is `UE5`, because it's Epic's Linux container

## Put it in

1. **First** `after`, then PR 177 with `fading-gravity.patch`. PR 177 has one conflict in `docs/how-to-run.md`: keep the newer lines and add the one about Black Run.
2. **The table rows** come with `from-cloud/moon-map/for-the-game.patch`, together with the moon's.
3. **The imported files:** unpack `black-run.tar` in `Game/Content`. It only holds new files, see `black-run-new-files.txt`, so nothing gets overwritten.

It uses the shared materials in `Art/Materials`, which the game already has. They aren't in here.

## Checked in the cloud, without pictures

- **It compiles** without errors, and `FadingAir.cpp` has no name that hides another one
- **Four races with the seven rivals and a simulated average player, two with only the rivals, and two alone.** Nobody ever got stuck. The winners took 2:05 to 2:16, and alone the car took 2:00 and 2:03
- **Two more races on `after` with the game's real content** ran through as well, both won in 2:13
- **The gravity fades as planned.** In three races with it and three without, flights on the climb lasted 1.9 s instead of 1.2 s on average, the longest 5.8 s instead of 2.9 s

## Look at this on the PC

1. **More falls on the climb:** 6 of 151 flights ended in a fall with fading gravity, none of 149 without it. Three races are few, but watch for it. "Gravity left at the top" on the F1 page Black Run changes it.
2. **There may be a sea below the race.** Every race counts as the coast for `UWaterStarter` in `MovingWater.cpp`, so a race without a sea of its own gets the coast's, at a height of 0 m. Black Run's road is at 13 m or higher. Pipe Dream should have the same. To fix it, stop there when the level has an `ARaceTrack`.
3. How it looks and feels, the Visual Studio build, frame rate and packaging.
