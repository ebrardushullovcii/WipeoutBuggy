# Big Phony export list

For the export thread: every model piece, move file, baked prop, crowd clip, menu picture and sound that Big Phony's C++ code asks for by name, plus the changes to the export/import tools (also committed on this branch).

## 1. Tower pieces: `ArtCache/round/Decoy/`

Export from `art/decoy-tower/decoy-tower.blend` (which pulls `decoy-tower-lod1.blend` and `decoy-tower-lod2.blend` automatically):

```sh
blender -b art/decoy-tower/decoy-tower.blend --python-exit-code 1 -P Game/Tools/export_round.py -- tower:Decoy Game/ArtCache
```

- `export_round.py` already handles `Decoy` (`when()` reads `art/decoy-tower/parts.json`, `lighter()` reads `-lod1.blend` and `-lod2.blend`).
- `build_round.py` already has `'Decoy': 'decoy-tower'` in `TOWERS` and imports into `/Game/Art/Towers/Decoy/<Piece>` and `Content/Data/tower_parts.json`.
- `Game/Tools/Import-Art.ps1` was missing `'tower:Decoy' = 'decoy-tower\decoy-tower.blend'` in `$pieces` (added on this branch).
- Collision uses `T.SetBlock(340.f)` (3.4 m cylinder; no `_Col_` meshes; `A2_Carpet` stays non-colliding).

### Materials (from `pieces.json`)
`M_Phony_Paint`, `M_Phony_Glow`, `M_Phony_Glass`, `M_Phony_Beam` (one 4096 colour map + one 2048 roughness/metal map).

### Pieces (all 87, each `<Name>.glb`, `<Name>_LOD1.glb`, `<Name>_LOD2.glb`)

**Base (`BP_*`, 22):**
`BP_Ground`, `BP_Body`, `BP_Legs`, `BP_Props`, `BP_Sign`, `BP_Lifebuoy`, `BP_Duck`, `BP_Mouth`, `BP_Mouth_Wow`, `BP_Eye_L`, `BP_Eye_R`, `BP_Lid_L`, `BP_Lid_R`, `BP_Brow_L`, `BP_Brow_R`, `BP_Upper_L`, `BP_Upper_R`, `BP_Fore_L`, `BP_Fore_R`, `BP_Hand_L`, `BP_Hand_R`, `BP_FX_Sweat`

**Superstar path (`A1_*`–`A6_*`, 40):**
`A1_Brackets`, `A1_Lamp_L`, `A1_Lamp_R`, `A1_FX_Beam_L`, `A1_FX_Beam_R`, `A2_Carpet`, `A2_Pen`, `A2_Photo`, `A3_Glasses`, `A3_Boa`, `A3_Star`, `A3_Booms`, `A3_Cam_1`, `A3_Cam_2`, `A3_Cam_3`, `A3_Cam_4`, `A3_FX_Flash_1`, `A3_FX_Flash_2`, `A3_FX_Flash_3`, `A3_FX_Flash_4`, `A4_Balloon`, `A4_Rope`, `A5_Shop`, `A6_Marquee`, `A6_Bulbs_A`, `A6_Bulbs_B`, `A6_Fan`, `A6_Curtains`, `A6_Statue`, `A6_Helmet`, `A6_Upper_L`, `A6_Upper_R`, `A6_Fore_L`, `A6_Fore_R`, `A6_Hand_L`, `A6_Hand_R`, `A6_Spring_L`, `A6_Spring_R`, `A6_Glove_L`, `A6_Glove_R`

**Stuntman path (`S1_*`–`S6_*`, 20):**
`S1_Spring_L`, `S1_Spring_R`, `S1_Glove_L`, `S1_Glove_R`, `S2_Helmet`, `S2_Strap`, `S2_Mattress`, `S3_Ball`, `S4_Weight`, `S4_Chains`, `S5_Shorts`, `S5_Rockets`, `S5_FX_Fuses`, `S6_Rocket`, `S6_Cape`, `S6_Goggles`, `S6_Pad`, `S6_FX_Fuse`, `S6_FX_Flame`, `S6_FX_Smoke`

**Extras (`X_*`, 5 — `when: []`, shown by moves or spawned via `Copy()`):**
`X_Mark`, `X_Shadow`, `X_Parachute`, `X_Tomato`, `X_Splat`

---

## 2. Tower moves: `Content/Data/tower_moves.json` (`build_round.py`)

Big Phony's moves come from **two** files at different frame rates:
1. `art/decoy-tower/moves.json` — **15 fps**, 14 clips + `support` (8 ground points) + `ball_radius` (3.8 m).
2. `art/road-items/phony-bag-moves.json` — **30 fps**, 8 bag-throwing clips + `bag` grip/release metadata.

### What `build_round.py` (`make_moves()`) needs for `Decoy`
Updated on this branch:
- Unifies `Decoy` in `tower_moves.json` at **30 fps**: resamples the 14 clips from `art/decoy-tower/moves.json` (including `loc`, `rot`, `size`, and `tilt`) from 15 fps to 30 fps.
- Merges the 8 clips from `art/road-items/phony-bag-moves.json` (already 30 fps) into `done['Decoy']['moves']`.
- Converts each bag clip's `bag` block into Unreal axes and cm (`x*100, -y*100, z*100` and `(-x, y, -z, w)`):
  - `bag.on` (`"BP_Body"` or `"BP_Ground"`)
  - `bag.starts` (seconds)
  - `bag.let_go` (seconds, omitted if `null`)
  - `bag.tracks[BagName]` (`loc`, `rot`, `size` at 30 fps starting at `bag.starts`)
  - `bag.flight[BagName]` (`root` in Unreal cm relative to tower origin, `fly_frame` integer start frame in `<Bag>_Fly`)

### Exact move names our code asks for (22 total)
- From `art/decoy-tower/moves.json` (14): `Idle`, `Wave`, `Throw`, `Sweat`, `Topple`, `KnockedOut`, `Revive`, `Punch`, `Trophy`, `BlastLaunch`, `BlastFall`, `BlastLand`, `BlastHome`, `BlastArrive`
- From `art/road-items/phony-bag-moves.json` (8): `BagTake`, `BagHold`, `BagThrow`, `PurseTake`, `PurseHold`, `PurseThrow`, `BagPunch`, `BagShop`

---

## 3. Baked props: `ArtCache/weapons/glb/nanas-handbag.glb` → `props.json` / `props.exr`

Source: `art/road-items/nanas-handbag.blend` (exported to `ArtCache/weapons/glb/nanas-handbag.glb` by `export_weapons.py`, baked into `/Game/Art/Props/<Name>` and `Content/Data/props.json` by `bake_props.py`).

### What `export_weapons.py` and `bake_props.py` need
Updated on this branch:
- `export_weapons.py`: add `'nanas-handbag': 'road-items/nanas-handbag'` to `FILES`.
- `bake_props.py`: add `'nanas-handbag'` to `PIECES` (with `lod=1`, splitting `_Stuff` into its own `clips=[<Bag>_Burst]` piece so it isn't drawn when hidden):
  ```python
  'nanas-handbag': dict(
      HandbagBig=dict(but=['HandbagBig_Stuff'], lod=1),
      HandbagBig_Stuff=dict(root='HandbagBig', only=['HandbagBig_Stuff'], clips=['HandbagBig_Burst'], lod=1, shadow=0),
      HandbagSmall=dict(but=['HandbagSmall_Stuff'], lod=1),
      HandbagSmall_Stuff=dict(root='HandbagSmall', only=['HandbagSmall_Stuff'], clips=['HandbagSmall_Burst'], lod=1, shadow=0),
      Purse=dict(but=['Purse_Stuff'], lod=1),
      Purse_Stuff=dict(root='Purse', only=['Purse_Stuff'], clips=['Purse_Burst'], lod=1, shadow=0),
      Teeth=dict(lod=1),
  )
  ```
- `bake_props.py` `LOOPS` regex: add `_Held$|_Tug$|^Teeth_Chatter$` (`_Fly`, `_Idle`, `_Strain` already match; `_Land`, `_PopOut`, `_Burst`, `Teeth_PopOut`, `Teeth_Gone` play once).

### Exact prop piece & clip names our code asks for
| Piece | Clips (`~` = loops) |
|---|---|
| `HandbagBig` | `HandbagBig_Held`~, `HandbagBig_Fly`~, `HandbagBig_Land`, `HandbagBig_Idle`~, `HandbagBig_Tug`~, `HandbagBig_Strain`~, `HandbagBig_Burst` |
| `HandbagBig_Stuff` | `HandbagBig_Burst` |
| `HandbagSmall` | `HandbagSmall_Held`~, `HandbagSmall_Fly`~, `HandbagSmall_Land`, `HandbagSmall_PopOut`, `HandbagSmall_Idle`~, `HandbagSmall_Tug`~, `HandbagSmall_Strain`~, `HandbagSmall_Burst` |
| `HandbagSmall_Stuff` | `HandbagSmall_Burst` |
| `Purse` | `Purse_Held`~, `Purse_Fly`~, `Purse_Land`, `Purse_PopOut`, `Purse_Idle`~, `Purse_Tug`~, `Purse_Strain`~, `Purse_Burst` |
| `Purse_Stuff` | `Purse_Burst` |
| `Teeth` | `Teeth_PopOut`, `Teeth_Chatter`~, `Teeth_Gone` |

---

## 4. Surfer reaction clip: `ArtCache/weapons/glb/surfer-tug.glb` → `crowd.json`

Source: `art/road-items/surfer-tug.blend` (20-bone shared surfer skeleton).

### What `export_weapons.py` and `bake_reactions.py` need
Updated on this branch:
- `export_weapons.py`: add `'surfer-tug': 'road-items/surfer-tug'` to `FILES`.
- `bake_reactions.py`: append `'surfer-tug'` to `MORE['Surfer']`.
- Clip name added to `Surfer` in `crowd.json`: **`Surfer_Tug`** (30 fps, loops, board hidden).

---

## 5. Menu pictures, merged towers and sounds

- **Menu pictures:** `art/screens/unreal/towers/decoy-0.png`, `decoy-a1.png`–`decoy-a6.png`, `decoy-a6-full.png`, `decoy-b1.png`–`decoy-b6.png`, `decoy-b6-full.png` — already picked up by `build_round.py` `make_screens()`.
- **Merged towers:** `bake_merged.py` already exports the `bag` spot on `DunkTank`, `WackyWalter`, `BugZapper` and `FreeSamples` (and `BagWait` loop on `BugZapper`). No changes needed in `bake_merged.py` or `build_merged.py`.
- **Sounds:** all already exist in `art/sound/effects/` and `art/sound/sounds.csv`; `make_sounds()` picks them up automatically from string literals in C++:
  - Tower: `decoy_wave`, `decoy_throw`, `decoy_tomato`, `decoy_sweat`, `decoy_punch`, `decoy_topple`, `decoy_flash`, `decoy_premiere`, `decoy_rocket`, `decoy_rocket_land`, `decoy_fireworks`, `decoy_death`, `decoy_bag_take`, `decoy_bag_throw`, `decoy_purse_throw`, `decoy_bag_punch`, `decoy_bag_shop`
  - Bag & teeth: `bag_flies`, `bag_lands`, `bag_fight_loop`, `bag_strains_loop`, `bag_bursts`, `bag_pops_out`, `bag_teeth_out`, `bag_teeth_loop`, `bag_teeth_gone`
  - Merged bag throws: `dunk_bag`, `walter_bag`, `zapper_bag`, `samples_bag`
