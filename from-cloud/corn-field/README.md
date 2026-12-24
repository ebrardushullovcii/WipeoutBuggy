# The corn field, imported in the cloud

**Files to fetch, not to merge.** The map from PR 150, imported into Unreal, so nobody has to do it on the PC or the Mac.

- **Built from:** `after` at `96faec33`, which already has PR 175, then PR 150 at `c9053bc5` and PR 171 at `2483d415`
- **Engine:** 5.9.0, changelist 61469031. The branch name is `UE5`, because it's Epic's Linux container

## Put it in

1. **The code** is already in `after`. PR 150 only adds `art/map-corn`. The C++ files in its `game` folder are older than PR 175's, so leave them out of the build.
2. **Settings, tables, ground and test drives,** from the top folder: `git -c core.autocrlf=false apply --3way --ignore-whitespace from-cloud/corn-field/for-the-game.patch`. Other new maps add rows at the end of the same tables. If they clash, keep all rows.
3. **The imported files:** unpack `corn-field.tar` in `Game/Content`. It only holds new files, see `corn-field-new-files.txt`, so nothing gets overwritten.

The map also uses files the game already has, such as the coast's tank and the shared materials. They're listed in `corn-field-shared-files.txt` and aren't in here.

## What's in the patch

- PR 150's own files at the places where the game reads them: `Corn.json`, `ground-corn.bin.gz` and the rows for the five `map` tables
- New: `make_drives_corn.py` and the 120 test drives it writes, `drives-Corn.json`
- **Not in it: a `Race` row in `unlocks.csv`.** It belongs to the race that opens the corn field, Abandon Ship (PR 178)

## Checked in the cloud, without pictures

- **It compiles** without errors
- **120 test drives:** the car never stood still and rolled over once. 7 careless ones drove off the outer edge and were put back, because nothing stops a car there. The silo throws the car 373 to 376 m far and lands it 4 to 5 m from the plan. One of three drives at it missed the silo
- **Four robot rounds with 5 waves on Medium,** with the game's real content: two won, two lost because the tank burst, in waves 4 and 5. No crash, nobody got stuck. Four rounds are too few to judge the balance
- **These packed files** were unpacked over the game's content and played again

## Look at this on the PC

1. How it looks and feels, above all the standing corn and the silo flight. The camera jumps up to 2.4 m next to the silo's legs.
2. The outer edge: should something stop the car there?
3. The Visual Studio build, frame rate and packaging.
