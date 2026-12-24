# Down the Drain's finished look, imported in the cloud

The code, the settings and the Blender files are normal changes in this branch, in the commit **"Down the Drain gets its finished look"**. This folder only holds the files Unreal made from them, so nobody has to import on the PC or the Mac. **Delete this folder once they are in the game.** It's a commit of its own, so you can leave it out.

- **Engine:** 5.9.0, changelist 61469031. The branch name is `UE5`, because it's Epic's Linux container
- **Made only from our own art.** No engine files, and none of the shared lists

## Put it in

1. Cherry-pick the look's commit onto `after`. It needs what Black Run and Final Boarding Call brought: `look.sky_top` and `Kind` in the export. `git diff --stat` shows what it touches outside `art/race-drain`.
2. In `Game/Content`, delete the three pieces of the plain race listed in `drain-look-files-to-delete.txt`. Nothing uses them any more.
3. Unpack `drain-look.tar` in `Game/Content`. It replaces `Maps/DownTheDrain.umap` and what's in the folders `DownTheDrain` under `Art/Race/Tracks`, `Materials` and `Plants`. `drain-look-files.txt` has the list, `drain-look.tar.sha256` the checksum.
4. Build the game. `DrainFlood` and four lines in `BuggyPawn.cpp` have changed.

`Game/Tools/check_package.py` says: everything finds its pieces.

Or import it yourself: `.\Import-Race.ps1 -Track DownTheDrain`. It took half an hour on a cloud machine, most of it ground.

## Checked in the cloud

- **It compiles,** and the import runs without errors
- **Nothing you drive on changed.** `art/race-drain/look/check.py` compares the plain race with this one: ground and grip, solid shapes, 398 markers, loads, the floating finish and the places of 267 trees
- **Five robot races** with eight cars each, 1:59 to 2:10 for the winner. Two or three cars fall off the road per race, as you'd expect with the flood
- **Pictures from the running game** show the flood with its foam, the painted ground, the plants and the signs

## Look at this on the PC first

- **Kerbs.** A cloud machine has no Nanite and draws a coarser road, so they look torn there. On the PC they should be whole
- **The sea at the horizon.** In the cloud it has patches of green and blue noise. It's the coast's own sea, which this look didn't touch, so it's probably the cloud's graphics
- **How bright it is.** The cloud can't show the final colours. `look` in `Game/Tools/races/DownTheDrain.json` changes it
- **The three toys in the drain.** The ferry, the piano and the boots should ride on the water all the way round

What to measure is under "Is it light enough?" in [the look's README](../../art/race-drain/look/README.md).
