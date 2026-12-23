# Exported models, ready for Unreal

**Files to fetch, not to merge.** Everything here is made by the game's own export scripts from the `.blend` files in `art`, so the PC can import it without Blender. Once it's imported, this branch can go.

`ArtCache` has the same folders as `Game/ArtCache`, which Git ignores everywhere else.

## Fetch

From the top folder of the repo, in PowerShell. Nothing gets checked out or merged:

```
git fetch origin claude/project-thread-05kvdb
git archive -o Game\Saved\export.tar FETCH_HEAD game-export/ArtCache
tar -xf Game\Saved\export.tar -C Game --strip-components 1
Remove-Item Game\Saved\export.tar
```

For only one folder, name it in the second line, like `game-export/ArtCache/round/Whirlpool`.

## Import, without Blender

From `Game\Tools`:

```
.\Import-Weapons.ps1 -Step bake
.\Import-Art.ps1 -Only round -NoBlender
.\Import-Weapons.ps1 -Step import
```

The first line only needs Python. It puts Whistler's lifeguards into `props.exr` and the newer enemies into the surfers' movements, so it comes before the import. It builds on the files that are already in the PC's `ArtCache`: if it prints `missing`, that weapon hasn't been exported there yet.

Then set `Ready` to `True` in `data/towers.csv` for the towers that are in.

## What's in it

| Folder | What | From |
|---|---|---|
| `round/Whirlpool` | Gurgle: 102 parts with two lighter versions each, 306 GLB files | `next` |
| `round/Lighthouse` | Glare: 71 parts, 66 GLB files. She has no lighter versions in the game's export | `next` |
| `round/LifeguardPost` | Whistler: 78 parts with lighter versions, and 5 shapes to bump into | `next` |
| `weapons/glb/lifeguard….glb` | Whistler's three kinds of lifeguards with all their moves | `next` |
| `enemies` | Rubber surfer, leader with and without his chest, chain, and the gear of the tough surfers on the coast and in the desert | `next` |

The moves of Gurgle and Whistler aren't here: the import reads them from `moves.json` in `art`. Glare's moves are in `GlareAct.cpp`.

Made with Blender 5.3.1 from `next` at `d19a2e9e`, scripts included.

## Checked

Every GLB of the three towers was loaded back in and compared with its `.blend`:

- Same size, same materials and same UV maps for every part, and the pictures are identical.
- Put together again from `pieces.json`, every joint sits where it does in the art.
- Every part that a move needs is there.
- A few of the lighter versions have 1 to 30 triangles less. Those were doubles, lying exactly on another one.
- The lifeguards went through `bake_props.py` with every move the game plays.

**Not checked:** the import in Unreal.
