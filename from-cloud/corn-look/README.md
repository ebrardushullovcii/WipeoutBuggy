# The corn field's finished look, imported in the cloud

The code, the settings and the Blender files are in this branch as normal changes. This folder only holds the files Unreal made from them, so nobody has to import on the PC or the Mac. **Delete this folder once they are in the game.**

- **Built from:** `next` at `035fe0eb` plus this branch's own commit. `next` has changed none of the files this needs since then
- **Engine:** 5.9.0, changelist 61469031. The branch name is `UE5`, because it's Epic's Linux container

## Put it in

1. In `Game/Content`, delete the plain map's pieces listed in `corn-look-files-to-delete.txt`. Nothing uses them any more.
2. Unpack `corn-look.tar` in `Game/Content`. It replaces `Maps/Corn.umap` and what's in `Art/Maps/Corn`, see `corn-look-files.txt`, and nothing else.
3. Build the game. `CornField` and `CornTrick` have changed.

Or import it yourself: `.\Import-Art.ps1 -Map Corn`.

The race Short Cut draws its corn from the same files, so it gets the new plants too. Nothing else about the race changes.

## Checked in the cloud

- **It compiles,** and the import runs without errors
- **Nothing you drive on changed.** `art/map-corn/look/verify.py` compares the game's export of the plain map with this one: the same 127 markers, the same ground with the same grip, the same 38 solid shapes
- **120 test drives:** the car never stood still. Only three careless ones left the map, over its open edge
- **Three whole robot rounds on Medium** ended in waves 21, 23 and 25, as rounds on the plain map do. The car stood still three times: at a tower and twice at the tank, never at anything new. Three rounds are too few to say anything about the balance, which nothing here should touch
- **Pictures from the running game** show the corn, the gates, the ship and the farms in the right colours. They also showed the ground looking through the barn roofs, which is fixed: `look/cover.py` finds no such place any more. The ground stays dark on this machine, on the dam too, so nobody has seen the painted ground, the sky or the light in Unreal yet

## Measure this on the PC

See "Light enough?" in [the look's README](../../art/map-corn/look/README.md).
