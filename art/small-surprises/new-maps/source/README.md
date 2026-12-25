# Building the new surprises

Each model guide links to its scene, GLB, paint and generator. The two pictures in each guide show the built meshes at their intended size alongside Sunskipper 05 and the existing crowd. They use simple Blender sets, a camera 4.7 m high and a 90° horizontal field of view. The sketches one level up are the earlier concept art. Play timings and touch radii are proposed starting values.

## Import

1. Copy the supplied GLB into the weapon export folder, keeping its filename. Add the guide’s `PIECES` entry to the prop baker. The game code owns that registration and the event clock. To export from the scene instead, register the relative path in `export_weapons.py`, for example `FILES['crater-mice'] = 'small-surprises/new-maps/crater-mice/crater-mice'`. Keep all three detail levels in the export.
2. Use just one level at a time. Every piece has `_LOD0`, `_LOD1` and `_LOD2`. The table names are the runtime keys. For a rig, leave its root name alone and set `lod=1` or `lod=2` in the spec for a lighter bake. For a still, use `root='MouseBurrow_LOD1', lod=1` or the corresponding mesh name. A separate runtime key for each distance allows live swaps. Keep the clip time on a swap.
3. Blender uses metres, Z up and −Y forward unless the guide says otherwise. The GLB uses glTF’s Y up. Let the prop baker convert axes. Use the map’s usual metre-to-centimetre conversion on positions once. All local offsets in the guides are Blender metres. A moving piece with its own origin is placed by game code. Pieces share an origin unless the guide gives an offset. In Blender the pieces can overlap at rest. Select a named piece to inspect it.
4. Each file has one opaque material and one packed 512 × 512 sRGB paint map. The adjacent PNG is the same image. All detail levels use it. Meshes are closed solids with no alpha cutouts. Use swept overlaps, never physical blocking collision. End an event cleanly on wave end or map unload. Restore any temporarily borrowed map or crowd pieces, with no missed-touch penalty.

## Rebuild

From the repository root with Blender 5.3 and Python with NumPy, for example

```sh
blender -b --factory-startup --python-exit-code 1 -P art/small-surprises/new-maps/source/crater_mice.py
python3 art/small-surprises/new-maps/source/verify.py crater-mice
```

The first command writes a compressed scene, GLB and paint without rendering. Change the script name to the one in a model guide. The second command takes the hyphenated folder name. Omit the name to check all exports. The builder checks manifold edges, positive triangle areas and descending triangle counts. The verifier reads back the GLB through `Game/Tools/bake_props.py`, checks the embedded paint, normals, UV range, bounds and all three bakes, and checks that clips move and loops close.

On a rig, unmute one NLA track at a time. Clips run at 30 fps, start on frame 1 and include the end frame. Loop names follow the baker’s existing rules. No new shader is required.
