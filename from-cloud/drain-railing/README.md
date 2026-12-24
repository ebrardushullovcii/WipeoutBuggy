# The railing on Down the Drain's aqueduct, imported in the cloud

The code, the settings and the Blender files are normal changes in this branch, in the commit **"Down the Drain has a railing on the aqueduct"**. This folder only holds the files Unreal made from them. **Delete this folder once they are in the game.** It's a commit of its own, so you can leave it out.

- **Engine:** 5.9.0, changelist 61469031
- **Made only from our own art.** No engine files, and none of the shared lists

## Put it in

1. Cherry-pick the commit.
2. Unpack `drain-railing.tar` in `Game/Content`. It brings the level, the railing and its two boards. There's nothing to delete. `drain-railing.tar.sha256` has the checksum.
3. Build the game. `DrainSky.cpp` changed.

`Game/Tools/check_package.py` says: everything finds its pieces.

Or import it yourself: `.\Import-Race.ps1` for DownTheDrain, with the stages `track,map`.
