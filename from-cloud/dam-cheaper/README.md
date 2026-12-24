# The dam's imported files

The level with fewer shadows, and the ground with its level gap. Built from commit e50487aa with engine 5.9.0 CL 61469031.

1. Cherry-pick e50487aa. It sits on `after` at 96e0e3a4.
2. Delete in `Game/Content`: `Maps/Dam.umap` and `Art/Maps/Dam/Meshes/Dam_ground.uasset`. The tar brings both back.
3. Check `dam-cheaper.tar.sha256` and unpack the tar in `Game`. Its paths start with `Content/`.
4. Copy `data/ground-dam.bin.gz` to `Game/Content/Data`. It belongs to the new ground.

Nothing shared is in the tar. This folder stays out of `next`.
