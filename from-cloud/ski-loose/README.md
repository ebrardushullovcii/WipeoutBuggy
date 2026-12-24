# Small improvements to the ski valley, imported in the cloud

The code and the Blender files are normal changes in this branch, in the commit **"Fences and flags fly away in the ski valley, and nobody gets wedged above the snowman"**. This folder only holds the files Unreal made from them. **Delete this folder once they are in the game.** It's a commit of its own, so you can leave it out.

- **Engine:** 5.9.0, changelist 61469031
- **Made only from our own art.** No engine files, and none of the shared lists

## Put it in

1. Cherry-pick the commit. `how-to-run.patch` is the F1 menu's new line for `docs/how-to-run.md`, made for `after` at 9aa4541, because its neighbours there have changed.
2. Unpack `ski-loose.tar` in `Game/Content`. It replaces `Maps/Ski.umap` and five meshes in `Art/Maps/Ski/Meshes`: the ground, the snow and two mountains behind it, and the doormat. There's nothing to delete. `ski-loose.tar.sha256` has the checksum.
3. Build the game. `LooseThings` is new, `SkiTrick` has changed.

It goes on top of `from-cloud/ski-look`, which is in `after`. `Game/Tools/check_package.py` says: everything finds its pieces.

Or import it yourself: `.\Import-Art.ps1 -Map Ski`.
