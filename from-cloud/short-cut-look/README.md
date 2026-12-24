# Short Cut's finished look, imported in the cloud

The code, the settings and the Blender files are in this branch as normal changes. This folder only holds the files Unreal made from them, so nobody has to import on the PC or the Mac. **Delete this folder once they are in the game.**

- **Built from:** `next` at `51664075` plus this branch's own commits
- **Engine:** 5.9.0, changelist 61469031. The branch name is `UE5`, because it's Epic's Linux container
- **Needs the corn field's finished look in the game first** (`from-cloud/corn-look`), because the race's corn is that map's

## Put it in

1. In `Game/Content`, delete the plain race's pieces listed in `short-cut-look-files-to-delete.txt`. Nothing uses them any more.
2. Unpack `short-cut-look.tar` in `Game/Content`. It replaces `Maps/ShortCut.umap` and what's in `Art/Race/Tracks/ShortCut` and `Art/Race/Materials/ShortCut`, adds `Art/Race/Plants/ShortCut`, see `short-cut-look-files.txt`, and touches nothing else.
3. Build the game. `RaceCorn` and `RaceCornPage` have changed.

Or import it yourself: `.\Import-Race.ps1 -Only track,map -Track ShortCut`.

## Checked in the cloud

- **It compiles,** and the import runs without errors
- **Nothing is missing.** `check_package.py` with this tar and this list, on the game's files from before the import: "Everything finds its pieces"
- **Nothing you drive on changed.** `art/race-corn/look/verify.py` compares the game's export of the plain race with this one: the same 462 markers, the same line and jumps, the same ground with the same grip, the same 6 solid shapes. `Track_solid`, the surface the cars drive on, is the same file as before
- **Ten races with eight cars:** nobody fell off. A rival got stuck twice, at 425 and at 1,600 m, as often as on the plain race. Nothing new is solid there. The average player won five of them and needed 161 seconds. In twelve earlier races on the plain one it was 157, with an older version of the rivals. Ten races are too few to say anything about the balance, which nothing here should touch
- **Pictures from the running game** show the painted road and ground, corn, gates, signs, farms and the airport in the right colours. The sky and the light can't be judged here
- **Kerbs look torn on a computer without Nanite,** like this one, because it only draws the road's rough stand-in. With Nanite switched off for the road, they are all there

## Measure this on the PC

See "Light enough?" in [the look's README](../../art/race-corn/look/README.md).
