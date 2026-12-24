# Final Boarding Call, imported in the cloud

**Files to fetch, not to merge.** The race from PR 181, imported into Unreal, so nobody has to do it on the PC or the Mac.

- **Built from:** `after` at `96faec33`, then PR 175 at `f0f52bc6`, PR 166 at `260681ff` and PR 181 at `abe6ae3c`, with the two patches named below
- **Engine:** 5.9.0, changelist 61469031. The branch name is `UE5`, because it's Epic's Linux container

## Put it in

1. **Code first:** PR 175, then PR 181. It has one conflict in `docs/how-to-run.md`: keep both sides.
2. **The belts and the rolling plane,** from the top folder: `git -c core.autocrlf=false apply --3way --ignore-whitespace from-cloud/final-boarding-call/race-code.patch`. **It replaces `belts.patch` and `plane.patch`** from `art/race-airport/game`. `plane.patch` no longer fits, because the race code has changed since. The lines in `RaceRival.h` are the same as in Black Run's `fading-gravity.patch`, so they're needed only once.
3. **Easier belts for slow cars:** apply `belts-for-slow-cars.patch` the same way. It changes `RaceBelts.cpp`, `RaceBelts.h` and one line in `docs/how-to-run.md`.
4. **The table rows** come with `from-cloud/ski-valley/rows-and-test-drives.patch`.
5. **The imported files:** unpack `final-boarding-call.tar` in `Game`. Its paths start with `Content/`. It only holds new files, see `final-boarding-call-new-files.txt`, so nothing gets overwritten.
6. **The changed race files:** copy what's in `changed-files` over the top folder.

It uses shared materials the game already has, listed in `final-boarding-call-shared-files.txt`. They aren't in here.

## What changed since the first version of these files

`changed-files` holds the race's new .blend, `recovery.json`, `drive-results.json`, two scripts and the README, newer than in PR 181. In the archive, the four `Landing_edge_…` and four `Packed_sand_…` files have new numbers in their names. **If you already unpacked the first version, delete the old eight:** 0503, 0871, 1653 and 1940. The table rows and `race-code.patch` are the same as before.

## Checked in the cloud, without pictures

- **It compiles** without errors. No name in the race's code hides another one in a way that stops Visual Studio
- **A fresh start:** all 136 models have as many triangles as in Blender, and nothing lacks its paint
- **15 races before the jumps changed, all played to the end.** 14 with a simulated player, who won 10, and one in which the player just stood there. With normal cars the winners took 2:05 to 2:24
- **The rolling plane works.** In six races we watched it until the door closed: all eight got aboard every time. 41 of 48 drove up the ramp to their seats, five were still rolling when the door closed and hopped into theirs, and two passed beside the door and were flown in
- **Missing it works.** With the player standing still, the door closed, the plane left and the race ended. Rivals who are late miss it too

## The jumps are shorter now

The gaps of all four jumps went from 16 to 26 m down to 8.5 to 9 m, because slow cars fell in, and brand new cars get slower still. The slopes are the same, so a fast car flies just as far as before and lands farther down the same slope.

| Everyone in a car like the slowest new one (`-RaceCar=0.52`, about 11 m/s) | Races | Missed jumps |
| --- | ---: | ---: |
| Final Boarding Call | 4 | 0 |
| Salt Rush | 2 | 29 |

With normal cars nobody missed a jump in four races either, and all eight got aboard the plane each time. The numbers of the new cars aren't final yet.

## Belts are easier on slow cars

A belt that runs against you at 5 m/s is a lot for a car that does 11. Now such belts get slower while you drive a slow car, down to half. From a top speed of 21 m/s on, the buggy with two thirds of its upgrades, nothing changes. The rivals get the same belts as you. You can switch it off in the F1 menu, on the page "Race belts".

In cars like the slowest new one, somebody got stuck on a belt twice in eight races. Before, it was six times in four. Away from the belts, slow cars still get stuck now and then, 12 times in those eight races, and the game puts them back.

## Look at this on the PC

1. How it looks and feels: the ramp into the plane, the camera in the hold, and whether the monster truck fits its seat.
2. The Visual Studio build, frame rate and packaging.
