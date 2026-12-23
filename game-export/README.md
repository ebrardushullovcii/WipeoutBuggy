# Exported models, ready for Unreal

**Files to fetch, not to merge.** Everything here is made by the game's own export scripts from the `.blend` files in `art`, so the PC can import it without Blender. Once it's imported, this branch can go.

Each package has an `ArtCache` with the folders of `Game/ArtCache`, which Git ignores everywhere else, so you can take them one after the other.

| Package | What | Size |
|---|---|---:|
| `ArtCache` | Gurgle, Glare, Whistler with his lifeguards, and the newer surfers | 213 MB |
| `max-volume/ArtCache` | Max Volume. **Apply his patch before the import** | 34 MB |
| `merged-towers/ArtCache` | All twelve merged towers, already baked | 695 MB |
| `weapons/ArtCache` | The evolutions, weapon merges, effect charms, enemy karts, finds, the giant scoop, and weapons 5 to 8. **Apply the patch before you bake** | 642 MB |
| `enemies/ArtCache` | The ten newest enemies, with everything they throw, build and lose | 264 MB |
| `auntie-ouch/ArtCache` | Auntie Ouch, her children, Big Sister, the beanbag and the hop | 66 MB |
| `animals/ArtCache` | Vulture, heron, beaver, tumbleweed and gopher, already baked | 6 MB |
| `finale` | `finale-baked.zip`, the same file as in the Library | 67 MB |
| `surprises/ArtCache` | The runaway chest and the nine hats for the water tank. **Apply the patch before you bake** | 14 MB |

**The patches build on `next` and on each other. Apply them in this order,** and leave out what's already in: `max-volume/import.patch`, `merged-towers/lighter-versions.patch`, `weapons/smaller-picture.patch`, `enemies/import.patch`, `auntie-ouch/import.patch`, `surprises/import.patch`.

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

## 4. Evolutions, merges, effects, karts, finds and tricks

```
git fetch origin claude/project-thread-05kvdb
git archive -o Game\Saved\export.tar FETCH_HEAD game-export/weapons
tar -xf Game\Saved\export.tar -C Game\Saved --strip-components 1
git -c core.autocrlf=false apply --3way --ignore-whitespace Game\Saved\weapons\smaller-picture.patch
Copy-Item Game\Saved\weapons\ArtCache\* Game\ArtCache -Recurse -Force
```

Then from `Game\Tools`:

```
.\Import-Weapons.ps1 -Step bake
.\Import-Weapons.ps1 -Step import
```

- **Without the patch the bake makes a picture that no graphics card takes.** All movements lie in `props.exr`, one row for each frame. With everything in, that's 40,932 rows, and 16,384 is the most. The patch puts the pieces beside each other and keeps equal movements only once: 288 x 7,999. The shader and the C++ stay as they are, because `props.json` still says where each clip starts and the bones in the meshes are counted from the left edge.
- **The 29 older weapon files aren't here,** because the PC exported them itself before 23 December, 19:14, and their art hasn't changed since. If the bake prints `missing` for one of them, say so and it gets added: `weapons`, `items`, `tornado-drift`, `bubble-blower`, `meteor-landing`, `fire-trail`, `loud-speakers`, `disco-ball`, `harpoon-chain`, `giant-octopus`, `inflatable-flamingo`, `surfer-actions`, `breaker-actions`, `ufo`, `crab-crew`, `whale`, `squashed-surfer`, `marks`, `splash`, `whale-signal`, `pinball`, `tsunami`, `surfer-super`, `ghost-cars`, `lightning-link`, `roof-tower`, `sunscreen-slick`, `saw-wheels`, `tower-babies`.
- **The picture strips** for splashes, fire and lightning never need Blender: `.\Import-Art.ps1 -Only effects`.

## 5. The ten newest enemies

**First merge the newest commits of PR 108,** which know the tire roller and the balloon seller, and the art from PRs 127, 128, 130, 141 and 147. The hitchhiker's places on the cars come from there.

```
git fetch origin claude/project-thread-05kvdb
git archive -o Game\Saved\export.tar FETCH_HEAD game-export/enemies
tar -xf Game\Saved\export.tar -C Game\Saved --strip-components 1
git -c core.autocrlf=false apply --3way --ignore-whitespace Game\Saved\enemies\import.patch
Copy-Item Game\Saved\enemies\ArtCache\* Game\ArtCache -Recurse -Force
```

- The patch adds two lines to `bake_props.py`, for the loose tire and the bursting balloons. PR 108 has them in `hooks.patch`, but that no longer fits `next` there.
- Then `.\Import-Weapons.ps1 -Step bake`, which bakes the enemies too, and `.\Import-Enemies.ps1 -Step import`. Apply `smaller-picture.patch` before that, or the picture gets too high.

## 6. Auntie Ouch

**First merge PR 144,** because the import reads her moves from `art/urchin-tower`, and her code from PR 122.

```
git fetch origin claude/project-thread-05kvdb
git archive -o Game\Saved\export.tar FETCH_HEAD game-export/auntie-ouch
tar -xf Game\Saved\export.tar -C Game\Saved --strip-components 1
git -c core.autocrlf=false apply --3way --ignore-whitespace Game\Saved\auntie-ouch\import.patch
Copy-Item Game\Saved\auntie-ouch\ArtCache\* Game\ArtCache -Recurse -Force
```

- **This patch replaces the `Game/Tools` part of `docs/new-tower-code/auntie-ouch.patch`,** which conflicts with `next` in five files. Apply that one with `--exclude='Game/Tools/*'`.
- Then `.\Import-Weapons.ps1 -Step bake`, `.\Import-Art.ps1 -Only round -NoBlender` and `.\Import-Weapons.ps1 -Step import`.

## 7. Animals and the dam's finale

```
git fetch origin claude/project-thread-05kvdb
git archive -o Game\Saved\export.tar FETCH_HEAD game-export/animals/ArtCache game-export/finale
tar -xf Game\Saved\export.tar -C Game\Saved --strip-components 1
Copy-Item Game\Saved\animals\ArtCache\* Game\ArtCache -Recurse -Force
cd Game\Tools
.\Import-Wildlife.ps1 -Step import
.\Import-Finale.ps1 -Baked ..\Saved\finale\finale-baked.zip
```

## 8. The runaway chest and the tank hats

```
git fetch origin claude/project-thread-05kvdb
git archive -o Game\Saved\export.tar FETCH_HEAD game-export/surprises
tar -xf Game\Saved\export.tar -C Game\Saved --strip-components 1
git -c core.autocrlf=false apply --3way --ignore-whitespace Game\Saved\surprises\import.patch
Copy-Item Game\Saved\surprises\ArtCache\* Game\ArtCache -Recurse -Force
```

- Then `.\Import-Weapons.ps1 -Step bake` and `.\Import-Weapons.ps1 -Step import`, once for this and the weapons together.
- **The patch adds 12 pieces** to `export_weapons.py` and `bake_props.py`: `RunawayChest`, `Spill` and `Sand`, and `Hat_SunHat`, `Hat_IceCreamCone`, `Hat_MoonCheese`, `Hat_CowboyHat`, `Hat_Cactus`, `Hat_SharkFin`, `Hat_HardHat`, `Hat_ShowerCap` and `Hat_Crown`. The code draws them like the normal chest, `LootBox`.
- **They're at size 1.** The chest needs 1.7, like the normal one. Where a hat goes on the tank is in `art/tank-hats/places.json`, PR 140.
- **Nothing shows them yet.** Their code is still being written.

## What's in the first package

| Folder | What | From |
|---|---|---|
| `round/Whirlpool` | Gurgle: 102 parts with two lighter versions each, 306 GLB files | `next` |
| `round/Lighthouse` | Glare: 71 parts, 66 GLB files. She has no lighter versions in the game's export | `next` |
| `round/LifeguardPost` | Whistler: 78 parts with lighter versions, and 5 shapes to bump into | `next` |
| `weapons/glb/lifeguard….glb` | Whistler's three kinds of lifeguards with all their moves | `next` |
| `enemies` | Rubber surfer, leader with and without his chest, chain, and the gear of the tough surfers on the coast and in the desert | `next` |

The moves of Gurgle and Whistler aren't here: the import reads them from `moves.json` in `art`. Glare's moves are in `GlareAct.cpp`.

Made with Blender 5.3.1 and the scripts of `next`: packages 1 to 3 at `5be26f86`, the others at `2e21c4d9`. The chest is from PR 149 at `7efd3700`, the hats from PR 140 at `7b5d7a99`. Max Volume is from PR 137, Auntie Ouch from PR 144, the ten newest enemies from `next`, PRs 127, 128, 130, 141 and 147, with the export lines of PR 108 at `769fe440`.

## Checked

Everything was loaded back in and compared with its `.blend`:

- **The towers:** same size, materials, UV maps and pictures for every part. Put together again from `pieces.json`, every joint sits where it does in the art. Every part that a move needs is there. A few lighter versions lost triangles that lay exactly on another one.
- **The merged towers:** all models with all their pieces, compared in 1 to 3 frames of every move. Size, surface and place match to 2.3 mm. The lighter versions follow the full ones. The two bag moves of Free Samples were left out of that.
- **The lifeguards** went through `bake_props.py` with every move the game plays.

- **Weapons, enemies and animals:** 131 GLB files, every mesh in two frames of every clip. The full versions match to less than 0.1 mm. In a few fast clips that were made with 24 frames a second, up to 8 cm, because the game plays 30.
- **The bake ran through** with all of it: weapons, reactions, what surfers wear, all enemies, animals. With the patch for the smaller picture, all 469 pieces move exactly as without it.
- **The finale:** exported and baked again from today's art, every file in the zip came out the same.
- **The chest and the hats:** every mesh in several frames of every clip, no difference. With them in the bake, `props.exr` is 291 x 7,999 and the other pieces move exactly as before.
- **All six patches** apply one after the other on a clean `next`.

**Not checked:** the import in Unreal, and the PowerShell lines on Windows.
