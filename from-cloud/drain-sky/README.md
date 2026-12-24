# The sky and the quay of Down the Drain, imported in the cloud

The code, the settings and the Blender files are normal changes in this branch, in the commit **"Down the Drain gets an autumn sky, and rock faces at the quay"**. This folder only holds the files Unreal made from them. **Delete this folder once they are in the game.** It's a commit of its own, so you can leave it out.

- **Engine:** 5.9.0, changelist 61469031
- **Made only from our own art.** No engine files, and none of the shared lists

## Put it in

1. Cherry-pick the commit.
2. Unpack `drain-sky.tar` in `Game/Content`. It brings the level, its sky, four clouds with their paint, three pieces of rock and 13 newly painted pieces of the ground at the harbour. There's nothing to delete. `drain-sky.tar.sha256` has the checksum.
3. Build the game. `DrainSky.cpp` is new.

`Game/Tools/check_package.py` says: everything finds its pieces.

Or import it yourself: `.\Import-Race.ps1` for DownTheDrain, with the stages `track,map`.
