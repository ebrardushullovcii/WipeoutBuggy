# The ski valley, imported in the cloud

**Files to fetch, not to merge.** The map from PR 166, imported into Unreal, so nobody has to do it on the PC or the Mac.

- **Built from:** `after` at `96faec33`, then PR 175 at `f0f52bc6`, PR 166 at `260681ff` and PR 181 at `abe6ae3c`, with the two patches named below
- **Engine:** 5.9.0, changelist 61469031. The branch name is `UE5`, because it's Epic's Linux container

## Put it in

1. **Code first:** PR 175 and PR 166. Both merge without conflicts.
2. **What PR 166 still lacks,** from the top folder: `git -c core.autocrlf=false apply --3way --ignore-whitespace from-cloud/ski-valley/rows-and-test-drives.patch`. It also has the rows of Final Boarding Call. Other new maps add rows at the end of the same tables. If they clash, keep all rows.
3. **The imported files:** unpack `ski-valley.tar` in `Game`. Its paths start with `Content/`. It only holds new files, see `ski-valley-new-files.txt`, so nothing gets overwritten.
4. **The changed map files:** copy what's in `changed-files` over the top folder. It holds the .blend, its scripts, `launch.json`, `Ski.json` and the README, newer than in PR 166.
5. **The tables:** copy `data/*.csv` and `data/ground-ski.bin.gz` to `Game/Content/Data`.

It uses files the game already has, like the coast's water tank and the shared materials. `ski-valley-shared-files.txt` lists them. They aren't in here.

## What's in the patch

- `Game/Tools/maps/Ski.json`, the import settings: plain colours, no sea, and the snow cannon's speed and target
- The map's rows in the tables, with the name `Ski` and the title Off-Piste
- **A `Race_Ski` row in `unlocks.csv`. Here the map opens after the dam,** because the airport isn't in this pull request. In the joined package, PR 198, it opens after the airport
- The ground for the walking grid. `grid.py` knows the ski valley now: no place is too steep, and the grid is the one from PR 166, apart from the cannon's legs. `ground-checked.json` knows the new .blend
- 134 test drives in `Game/Tests/drives-Ski.json`, and `make_drives_ski.py`, which makes them

## Checked in the cloud, without pictures

- **A fresh start:** all 37 models have as many triangles as in Blender, and nothing lacks its paint
- **134 test drives:** 36 with the new cannon, and before that change roads, garage, race gate, all six slopes down and up, the way up the rim from eight sides, the rink and the igloos. All fine. Twelve minutes of random driving: two roll-overs, and the car never got stuck
- **Four whole rounds played by the robot,** 15 waves each, on Medium, two of them with the game's real content, all before the cannon changed. All four won, no crash, and the car never got stuck
- **The map's trick works:** the snow slides down when you land on it, and the snowman's head comes in wave 10, rolls surfers up (21 at most, none in two of three rounds) and bursts

## The snow cannon lands somewhere else now

It used to drop you at 222, -99, and in the game the car then rolled up the rim and left the map, in every test shot. Now it drops you at 75, 36, on the Red run beside the tank. It flies 266 m in 7.5 s, 63 m high, and you roll out up the road.

- **Tested in the game:** 127 shots from twelve sides, braking, rolling or with full gas. Nobody left the map, rolled over or hit one of the cannon's legs. The furthest came to the foot of the rim
- **What changed:** the target in `design.py`, the direction of the cannon's three legs and the landing mark. The ground is the same. In the walking grid only the cells around the legs changed

## Look at this on the PC

1. How it feels: the slopes, surfing on an avalanche, the rink, the snowman's head.
2. **Avalanches hardly hit anyone.** Of 15 in three rounds, 11 hit nobody and the best one hit 10. The robot sets them off by chance, not on purpose, so see if they're worth it when you aim.
3. **You can drive or fly over the rim.** That happened once in the test drives and once in the four rounds, each time without the cannon. The game puts you back.
4. The Visual Studio build, frame rate and packaging.
