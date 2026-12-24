# Golden corn and straw without squares

Two files for the game. Unpack `corn-gold.tar` into `Game/`. It replaces `Corn_LOD0` and `CornFlat_LOD0` in `Content/Art/Maps/Corn/Plants` and nothing else. The race Short Cut uses the same corn. SHA-256 is in `corn-gold.tar.sha256`.

- **Built from** commit d11a879f (`art/map-corn/look/plants/Corn.blend`) with Unreal 5.9.0, CL 61469031, by the import functions of `Game/Tools/build_content.py`.
- **Triangles:** standing corn as before, 324, 72 and 12 a patch. Flat straw 106 near and 10 far, before 68 and 2.
- **What to check:** no line about 35 m and 110 m from the car where the corn changes, and no squares or dark seams in a flattened lane.

Don't merge this folder. Delete it once the files are in the game.
