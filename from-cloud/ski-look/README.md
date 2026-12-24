# The ski valley's finished look, imported in the cloud

The code, the settings and the Blender files are normal changes in this branch, in the commit **"The ski valley gets its finished look"**. This folder only holds the files Unreal made from them, so nobody has to import on the PC or the Mac. **Delete this folder once they are in the game.** It's a commit of its own, so you can leave it out.

- **Engine:** 5.9.0, changelist 61469031. The branch name is `UE5`, because it's Epic's Linux container
- **Made only from our own art.** No engine files, and none of the shared lists

## Put it in

1. Cherry-pick the look's commit. `git diff --stat` shows what it touches outside `art/map-ski`.
2. In `Game/Content`, delete the plain map's pieces listed in `ski-look-files-to-delete.txt`. Nothing uses them any more.
3. Unpack `ski-look.tar` in `Game/Content`. It replaces `Maps/Ski.umap` and what's in `Art/Maps/Ski`, and brings two materials to `Art/Materials`. `ski-look-files.txt` has the list, `ski-look.tar.sha256` the checksum.
4. Build the game. `SnowLook` is new, `SkiTrick`, `BuggyPawn` and `PlayLog` have changed.

`Game/Tools/check_package.py` says: everything finds its pieces.

Or import it yourself: `.\Import-Art.ps1 -Map Ski`. The stages are `paint,plants,meshes,map`, in this order. It took 15 minutes on a cloud machine.

## Checked in the cloud

- **It compiles,** and the import runs without errors
- **Nothing you drive on changed.** `art/map-ski/look/check.py` compares the game's export of the plain map with this one: the same ground with the same grip, the same solid shapes, 133 markers, 44 lift chairs and 35 tower squares
- **134 test drives** end like those on the plain map
- **Four whole robot rounds on Medium:** waves 21, 30, 15 and 30, two of them won. On the plain map the same four ended in waves 28, 13, 19 and 30, with an older version of the towers. The car never got stuck
- **Pictures from the running game** show snow, pistes, models, sunlight and shadows, and the snowman's own head rolling down the valley

## Look at this on the PC first

- **The ground.** A cloud machine can't draw a painted mesh of this size, so its pictures were taken with the ground cut into 40 pieces. The real one is in one piece. If the snow is plain orange, the paint doesn't arrive, please say so
- **How bright and how blue the snow is.** The cloud can't show the final colours. `sky_light_color`, `sky_light` and `sun` in `Game/Tools/maps/Ski.json` change it, and F1 has a page "Snow"

What to measure is under "Is it light enough?" in [the look's README](../../art/map-ski/look/README.md).
