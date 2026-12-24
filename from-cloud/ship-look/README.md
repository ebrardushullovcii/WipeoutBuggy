# The cruise ship's finished look, imported in the cloud

The code, the settings and the Blender files are in this branch as normal changes. This folder only holds the files Unreal made from them, so nobody has to import on the PC or the Mac. **Delete this folder once they are in the game.**

- **Built from:** `next` at `5166407` plus commit `33596b9a82` of this branch
- **Engine:** 5.9.0, changelist 61469031. The branch name is `UE5`, because it's Epic's Linux container
- **Size:** 92 files, 23 MB

## Put it in

1. In `Game/Content`, delete the files listed in `ship-look-files-to-delete.txt`. They are the plain ship's 86 tower square pieces, its gray and a few more. Nothing else uses them, the race Abandon Ship neither.
2. Unpack `ship-look.tar` in `Game`, because its paths start with `Content/`. It replaces `Maps/Ship.umap` and what's in `Art/Maps/Ship`, and adds `M_Deck`, `M_Deck_Paint` and `MI_Ship_cloth_Both` to `Art/Materials`. The list is `ship-look-files.txt`. `shared-files.txt` names what the level borrows and what has to be there already.
3. Build the game. `DeckPage.cpp` is new.

`check_package.py` says "Everything finds its pieces" for these two steps.

Or import it yourself with the stages `paint,plants,meshes,map`: `.\Import-Art.ps1 -Map Ship`.

## Checked in the cloud

- **It compiles,** and the import runs without errors.
- **Nothing you drive on changed.** `art/map-ship/source/same.py` compares the game's export of the plain ship with this one: the same 768,000 triangles of ground with the same grip, the same solid pieces and markers. Only the tank with its trim and guide logs moved, which is the fix from PR 218.
- **150 test drives** ran to the end.
- **Robot rounds on Medium with the ship's own waves:** one whole round won all 30 waves. Five short rounds with a weak car ended in waves 8, 9, 9, 10 and 23, and on the plain ship with the same seeds in waves 8, 8, 9, 15 and 16.
- **Pictures from the running game,** with sunlight and shadows. The tone correction was off, because it turns everything purple on the cloud's software card.

## Measure this on the PC

See "What to measure on the PC" in [the ship's README](../../art/map-ship/README.md).
