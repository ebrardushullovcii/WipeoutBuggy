# Files imported in the cloud

Finished Unreal files for the PC and the Mac, one folder per piece: the cruise ship's map and the race Abandon Ship. Don't merge this branch. Fetch the files, then close the pull request and delete the branch.

- `<piece>.tar`: only the piece's own files, with their paths from `Content/` on. `<piece>.tar.sha256` is its checksum and `new-files.txt` its contents.
- `shared-files.txt`: files the level uses too, but that others share. They're **not** in the tar. All of them are in the game's content already (checked against `content-next`).
- `repo-files`: small text files the piece's own pull request doesn't have yet. They go to the same place in the repo.

Unpack in the game's folder: `tar -xf <piece>.tar -C Game`. No file of the game is overwritten.

**Tested that way:** both tars were unpacked into the game's real content (`content-next`) with the code of `after` at 96faec33. Test drives, robot rounds and races ran on it without a crash.

Imported with Unreal 5.9.0, changelist 61469031, and the game's own import scripts.
