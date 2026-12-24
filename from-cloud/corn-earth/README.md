# The corn field's ground with warm brown earth

One file for the game, so nobody needs Blender for it. Unpack `corn-earth.tar` into `Game/`. It replaces `Content/Art/Maps/Corn/Meshes/Corn_field_ground.uasset` and nothing else. SHA-256 is in `corn-earth.tar.sha256`.

- **Built from** commit ada29862 (`art/map-corn/corn-look.blend`) with Unreal 5.9.0, CL 61469031, by the import functions of `Game/Tools/build_content.py`.
- **Same as before:** every point, triangle and normal, the split into grass and dirt, both materials and the collision. The Blender exports of both versions were compared, and only the vertex colours differ.
- **What to check:** a flattened lane in the shade should look like earth and not like a hole.

Don't merge this folder. Delete it once the file is in the game.
