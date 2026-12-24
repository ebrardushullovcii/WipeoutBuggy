# The ski valley, imported in the cloud

**Files to fetch, not to merge.** The map from PR 166, imported into Unreal, so nobody has to do it on the PC or the Mac.

- **Built from:** `after` at `96faec33`, then PR 175 at `f0f52bc6`, PR 166 at `260681ff` and PR 181 at `abe6ae3c`, with the two patches named below
- **Engine:** 5.9.0, changelist 61469031. The branch name is `UE5`, because it's Epic's Linux container

## Put it in

1. **Code first:** PR 175 and PR 166. Both merge without conflicts.
2. **What PR 166 still lacks,** from the top folder: `git -c core.autocrlf=false apply --3way --ignore-whitespace from-cloud/ski-valley/rows-and-test-drives.patch`. It also has the rows of Final Boarding Call. Other new maps add rows at the end of the same tables. If they clash, keep all rows.
3. **The imported files:** unpack `ski-valley.tar` in `Game`. Its paths start with `Content/`. It only holds new files, see `ski-valley-new-files.txt`, so nothing gets overwritten.
4. **The tables:** copy `data/*.csv` and `data/ground-ski.bin.gz` to `Game/Content/Data`.

It uses files the game already has, like the coast's water tank and the shared materials. `ski-valley-shared-files.txt` lists them. They aren't in here.

## What's in the patch

- `Game/Tools/maps/Ski.json`, the import settings: plain colours, no sea, and the snow cannon's speed from `launch.json`
- The map's rows in the tables, with the name `Ski` and the title Off-Piste
- **A `Race_Ski` row in `unlocks.csv`. The map opens after the dam for now,** because the airport isn't in the game yet. Later it should be the airport
- The ground for the walking grid. `grid.py` knows the ski valley now: no place is too steep, and the grid is the same as in PR 166
- 101 test drives in `Game/Tests/drives-Ski.json`, and `make_drives_ski.py`, which makes them

## Checked in the cloud, without pictures

- **A fresh start:** all 37 models have as many triangles as in Blender, and nothing lacks its paint
- **101 test drives:** roads, garage, race gate, all six slopes down and up, the way up the rim from eight sides, the rink and the igloos. All fine. Twelve minutes of random driving: two roll-overs, and the car never got stuck
- **Four whole rounds played by the robot,** 15 waves each, on Medium, two of them with the game's real content. All four won, no crash, and the car never got stuck
- **The map's trick works:** the snow slides down when you land on it, and the snowman's head comes in wave 10, rolls surfers up (21 at most, none in two of three rounds) and bursts

## Please fix: the snow cannon throws you out of the valley

It lands you at 222, -99, just as planned. But the car still does 52 m/s (190 km/h) there, rolls up the rim and leaves the map at x = 334. The game then puts it back. That happened in all three test shots, once even with the brakes on. PR 166 only checked the flight, not the landing.

A target about 100 m closer, or a slower and steeper shot, should do. The speed is `geyser_launch_mps` in `Ski.json`, and `Launch` on the `Geyser` in the level. Neither has been tried yet.

## Look at this on the PC

1. How it feels: the slopes, surfing on an avalanche, the rink, the snowman's head.
2. **Avalanches hardly hit anyone.** Of 15 in three rounds, 11 hit nobody and the best one hit 10. The robot sets them off by chance, not on purpose, so see if they're worth it when you aim.
3. **You can drive or fly over the rim.** That happened once in the test drives and once in the four rounds, each time without the cannon. The game puts you back.
4. The Visual Studio build, frame rate and packaging.
