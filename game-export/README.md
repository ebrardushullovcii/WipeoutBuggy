# Exported models, ready for Unreal

**Files to fetch, not to merge.** Everything here is made by the game's own export scripts from the `.blend` files in `art`, so the PC can import it without Blender. Once it's imported, this branch can go.

There are three packages. Each has an `ArtCache` with the folders of `Game/ArtCache`, which Git ignores everywhere else, so you can take them one after the other.

| Package | What | Size |
|---|---|---:|
| `ArtCache` | Gurgle, Glare, Whistler with his lifeguards, and the newer surfers | 213 MB |
| `max-volume/ArtCache` | Max Volume. **Apply his patch before the import** | 34 MB |
| `merged-towers/ArtCache` | All twelve merged towers, already baked | 695 MB |

Nothing here starts Blender. The import lines start Unreal.

## 1. Gurgle, Glare, Whistler and the newer surfers

From the top folder of the repo, in PowerShell. Nothing gets checked out or merged:

```
git fetch origin claude/project-thread-05kvdb
git archive -o Game\Saved\export.tar FETCH_HEAD game-export/ArtCache
tar -xf Game\Saved\export.tar -C Game --strip-components 1
Remove-Item Game\Saved\export.tar
```

Then from `Game\Tools`:

```
.\Import-Weapons.ps1 -Step bake
.\Import-Art.ps1 -Only round -NoBlender
.\Import-Weapons.ps1 -Step import
```

The first line only needs Python. It puts Whistler's lifeguards into `props.exr` and the newer enemies into the surfers' movements, so it comes before the import. It builds on the files that are already in the PC's `ArtCache`: if it prints `missing`, that weapon hasn't been exported there yet.

Then set `Ready` to `True` in `data/towers.csv` for the towers that are in.

## 2. Max Volume

```
git fetch origin claude/project-thread-05kvdb
git archive -o Game\Saved\export.tar FETCH_HEAD game-export/max-volume
tar -xf Game\Saved\export.tar -C Game\Saved --strip-components 1
git -c core.autocrlf=false apply --3way --ignore-whitespace Game\Saved\max-volume\import.patch
Copy-Item Game\Saved\max-volume\ArtCache\* Game\ArtCache -Recurse -Force
```

- **Merge PR 137 first.** The import reads his moves from `art/speaker-tower/moves.json`.
- **Without the patch he lands in the folder for items.** It adds him to `export_round.py`, `Import-Art.ps1` and `TOWERS` in `build_round.py`, the lines his guide asks for. It also gives his moves the names `MaxAct.cpp` uses, like `TapeThrow` for `tape_throw`.
- Then `.\Import-Art.ps1 -Only round -NoBlender`.
- **For the code:** his cassette, his sweatband and the drop of sweat are pieces that no tier shows: `X_Cassette` with two reels, `X_Band` and `X_Sweat`. All ten sheets of the flip chart show at once until the code picks one. From Big Talk 5 on, `MV_Legs` and `B3_Sign` go 4 m up.

## 3. Merged towers

```
git fetch origin claude/project-thread-05kvdb
git archive -o Game\Saved\export.tar FETCH_HEAD game-export/merged-towers
tar -xf Game\Saved\export.tar -C Game\Saved --strip-components 1
git -c core.autocrlf=false apply --3way --ignore-whitespace Game\Saved\merged-towers\lighter-versions.patch
Copy-Item Game\Saved\merged-towers\ArtCache\* Game\ArtCache -Recurse -Force
```

- Then `.\Import-Merged.ps1 -Step import`. **Not `-Step bake` or `all`:** that would throw the finished files away and needs GLB files that only Blender writes.
- **The patch fixes a mistake in `bake_merged.py`:** the lighter versions of the Frankenfridge had their parts up to 2.8 m away from where they belong, and those of Flume of Doom 14 cm. The files here are already right. The patch keeps it right the next time.
- **Free Samples:** `BagReady` and `BagThrow` only move the drawer and its door. Played on the whole tower, they also show the ice and the sign SOLD OUT. His README says how to layer them. Nothing plays them yet.

## What's in the first package

| Folder | What | From |
|---|---|---|
| `round/Whirlpool` | Gurgle: 102 parts with two lighter versions each, 306 GLB files | `next` |
| `round/Lighthouse` | Glare: 71 parts, 66 GLB files. She has no lighter versions in the game's export | `next` |
| `round/LifeguardPost` | Whistler: 78 parts with lighter versions, and 5 shapes to bump into | `next` |
| `weapons/glb/lifeguard….glb` | Whistler's three kinds of lifeguards with all their moves | `next` |
| `enemies` | Rubber surfer, leader with and without his chest, chain, and the gear of the tough surfers on the coast and in the desert | `next` |

The moves of Gurgle and Whistler aren't here: the import reads them from `moves.json` in `art`. Glare's moves are in `GlareAct.cpp`.

Made with Blender 5.3.1 from `next` at `5be26f86`, scripts included, and Max Volume from PR 137.

## Checked

Everything was loaded back in and compared with its `.blend`:

- **The four towers:** same size, materials, UV maps and pictures for every part. Put together again from `pieces.json`, every joint sits where it does in the art. Every part that a move needs is there. A few lighter versions lost triangles that lay exactly on another one.
- **The merged towers:** all models with all their pieces, compared in 1 to 3 frames of every move. Size, surface and place match to 2.3 mm. The lighter versions follow the full ones. The two bag moves of Free Samples were left out of that.
- **The lifeguards** went through `bake_props.py` with every move the game plays.

**Not checked:** the import in Unreal, and the newer surfers next to their art.
