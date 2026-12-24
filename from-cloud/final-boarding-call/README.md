# Final Boarding Call, imported in the cloud

**Files to fetch, not to merge.** The race from PR 181, imported into Unreal, so nobody has to do it on the PC or the Mac.

- **Built from:** `after` at `96faec33`, then PR 175 at `f0f52bc6`, PR 166 at `260681ff` and PR 181 at `abe6ae3c`, with the two patches named below
- **Engine:** 5.9.0, changelist 61469031. The branch name is `UE5`, because it's Epic's Linux container

## Put it in

1. **Code first:** PR 175, then PR 181. It has one conflict in `docs/how-to-run.md`: keep both sides.
2. **The belts and the rolling plane,** from the top folder: `git -c core.autocrlf=false apply --3way --ignore-whitespace from-cloud/final-boarding-call/race-code.patch`. **It replaces `belts.patch` and `plane.patch`** from `art/race-airport/game`. `plane.patch` no longer fits, because the race code has changed since. The lines in `RaceRival.h` are the same as in Black Run's `fading-gravity.patch`, so they're needed only once.
3. **The table rows** come with `from-cloud/ski-valley/rows-and-test-drives.patch`.
4. **The imported files:** unpack `final-boarding-call.tar` in `Game`. Its paths start with `Content/`. It only holds new files, see `final-boarding-call-new-files.txt`, so nothing gets overwritten.

It uses shared materials the game already has, listed in `final-boarding-call-shared-files.txt`. They aren't in here.

## Checked in the cloud, without pictures

- **It compiles** without errors. No name in the race's code hides another one in a way that stops Visual Studio
- **A fresh start:** all 136 models have as many triangles as in Blender, and nothing lacks its paint
- **15 races, all played to the end.** 14 with a simulated player, who won 10, and one in which the player just stood there. With normal cars the winners took 2:05 to 2:24
- **The rolling plane works.** In six races we watched it until the door closed: all eight got aboard every time. 41 of 48 drove up the ramp to their seats, five were still rolling when the door closed and hopped into theirs, and two passed beside the door and were flown in
- **Missing it works.** With the player standing still, the door closed, the plane left and the race ended. Rivals who are late miss it too

## Please look at this: two jumps are far for a slow car

Three races ran with weaker cars (`-RaceCar=0.79`, like a new car without upgrades). About ten times per race somebody fell short, 14 times at the last jump (station 1915) and 12 times at jump 2, oversize baggage (847). With normal cars it's four times in ten races. Salt Rush has the same trouble with weak cars, but half as much: 16 times in three races, against 29 here.

PR 181's own simulated car always got across at that speed, so the real one flies less far. A shorter gap or a slightly higher lip at both should help. Not tried yet.

## Look at this on the PC

1. How it looks and feels: the ramp into the plane, the camera in the hold, and whether the monster truck fits its seat.
2. The Visual Studio build, frame rate and packaging.
