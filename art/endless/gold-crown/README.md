# Wipeout Buggy · The gold crown

For a tower with **both upgrade paths finished** in [endless mode](../../../docs/endless.md). The tower keeps the shape of the path that was finished first and gets this crown on top. Built with Blender in a cloud session.

Its points are five surfboards. Between them, five golden waves break around a pearl. Where a real crown has fur, this one has sea foam. KING OF THE WHOLE BEACH runs all the way round the band. Somebody wanted it a bit too much: a golden surfer is stuck in the velvet cushion head first, still kicking, with one flip-flop left.

| In the game | From above |
|---|---|
| ![In the game](renders/in-the-game.jpg) | ![From above](renders/in-the-game-from-above.jpg) |

| Front | Back | Top |
|---|---|---|
| ![Front](renders/close-up-crown.jpg) | ![Back](renders/close-up-back.jpg) | ![Top](renders/close-up-top.jpg) |

| The surfer | Jewel | Wave |
|---|---|---|
| ![Surfer](renders/close-up-surfer.jpg) | ![Jewel](renders/close-up-jewel.jpg) | ![Wave](renders/close-up-wave.jpg) |

All the way round:

![Words](renders/close-up-words.jpg)

## On all nine towers

![All 18 towers](renders/all-18-towers.jpg)

![All 18 heads](renders/all-18-heads.jpg)

A tower has two shapes, one for each path that can be finished first, so there are **18 places**. They are all in [`places.json`](places.json), with exact numbers relative to the part the crown hangs on. The crown turns, nods and spins with that part.

The place here is in metres, measured from the middle of the tower's foot with the tower at rest.

| Tower | Finished first | `ShowTiers` | Hangs on | Place x, y, z | Size | Sits |
|---|---|---|---|---|---:|---|
| Riptide, water cannon | Flood | 6, 2 | `RT_Tilt_X` | 0, 0.25, 23.5 | 135 % | On the trident |
| Riptide, water cannon | Pressure | 2, 6 | `RT_Tilt_X` | 0, 0.04, 23.4 | 115 % | Hovers over the solar furnace |
| Brain Freeze, freezer | Blizzard | 6, 2 | `Core_Penguin_Yaw` | 0, −1.25, 22.1 | 100 % | On the frozen planet, which turns under it |
| Brain Freeze, freezer | Ice Beam | 2, 6 | `Core_Penguin_Yaw` | 0, −0.2, 16.1 | 100 % | On the two ice bombs |
| Gusto, giant fan | Hurricane | 6, 2 | `GF_H6_Hurricane` | 0, 0.35, 20.9 | 120 % | On the hurricane cloud, spins with it |
| Gusto, giant fan | Tailwind | 2, 6 | `GF_T6_Carousel` | 0, 0.6, 19.75 | 100 % | On top of the circus tent, spins with it. **No legs** |
| Livewire, lightning tower | Storm | 6, 2 | `LW_Head` | 0, 0, 24.1 | 105 % | Hovers above the star and its rings |
| Livewire, lightning tower | Overcharge | 2, 6 | `LW_Head` | 0.85, 0, 19.6 | 95 % | On the lightning bolt |
| Big Phony, decoy | Superstar | 6, 2 | `A6_Statue` | 0, −0.5, 24.35 | 110 % | On the helmet of his statue |
| Big Phony, decoy | Stuntman | 2, 6 | `BP_Body` | 0, −0.1, 13.7 | 115 % | On his stunt helmet |
| Kicker, ramp tower | Stunt show | 6, 2 | `KK_Head` | 0, −0.15, 15.7 | 66 % | On her helmet, between the ears |
| Kicker, ramp tower | Kickboxer | 2, 6 | `KK_Head` | 0, −0.15, 15.7 | 66 % | On her headband, between the ears |
| Glare, lighthouse | Searchlight | 6, 2 | `S6_SmallHat` | 0, 0, 24.2 | 85 % | On the hat of the small lighthouse |
| Glare, lighthouse | Lookout | 2, 6 | `GL_Yaw` | 0, 0.35, 23.6 | 105 % | Hovers above the flying eye |
| Gurgle, whirlpool | Spin cycle | 6, 2 | `GU_Body` | 0, 0.2, 17.9 | 110 % | Dances on the waterspout |
| Gurgle, whirlpool | Plughole | 2, 6 | `GU_Lid` | 0, 0.45, 16.45 | 85 % | On top of his own crown, tips back with the lid |
| Whistler, lifeguard post | Beach patrol | 6, 2 | `R2_TaxiSign` | 0, 1.75, 17.9 | 110 % | On the taxi sign |
| Whistler, lifeguard post | Rescue | 2, 6 | `R6_Heli` | 0, −0.08, 22.62 | 100 % | On the hub of the helicopter, doesn't spin |

## Pieces

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. At size 1 the crown is 4.4 × 4.4 × 3.8 m.

| Mesh | Pivot | Triangles, full / LOD1 / LOD2 |
|---|---|---:|
| `GC_Crown`: band, boards, waves, foam | Middle of the lower edge. The root | 7,418 / 3,114 / 1,261 |
| `GC_Cushion` | Same place | 558 / 234 / 94 |
| `GC_Leg_L` | His hip, 1.44 m up | 832 / 348 / 141 |
| `GC_Leg_R` | His hip, 1.44 m up | 916 / 384 / 154 |
| Together | | 9,724 / 4,080 / 1,650 |

The cushion and the legs are children of `GC_Crown`. The lighter meshes are in the same file as `<mesh>_LOD1` and `_LOD2`:

![Lighter versions](renders/close-up-lighter.jpg)

The scripts also write `gold-crown.glb`, `gold-crown-lod1.glb` and `gold-crown-lod2.glb`. They are not in Git.

## Clips

30 fps. No skeleton, the pieces move themselves.

| Clip | Frames | What moves |
|---|---:|---|
| `GC_Land` | 1–51 | `GC_Crown` drops from 9 m, hits on **frame 13**, bounces twice and rolls to a stop. Ends exactly at rest |
| `GC_Hover` | loop 72, 73 keys | `GC_Crown` floats up and down and sways, for the places that hover |
| `GC_Kick` | loop 24, 25 keys | Both legs kick |

![Landing, frames 9, 13, 18, 25 and 51](renders/close-up-landing.jpg)

## In the game

- **When:** `ATowerActor::Upgrade` in endless. The rule says both paths finished, while the code note in `docs/endless.md` says above 6+2. This folder fits both, because the tower shows the same 6+2 shape either way. My pick: the crown lands with the last upgrade, so it stays something to work for.
- **Where:** find the row by `tower` (the name in `data/towers.csv`) and `show_tiers`, which is also what goes into `ShowTiers`. Attach `GC_Crown` to the part named in `parent`, then use `loc`, `rot` (x, y, z, w) and `scale`. The numbers use the axes of the .blend, so convert them like the towers' own parts.
- **The clips move `GC_Crown` around its own rest position.** Put an empty component at the place from the table and hang the crown under it. Otherwise the clip overwrites the place.
- **Landing:** play `GC_Land` once. On frame 13: a clang, a puff of sand and a short nod of the tower. After that, `GC_Kick` runs all the time, and `GC_Hover` too where `hover` is true.
- **`hide`:** the Flying Circus fan has its own flagpole in the middle, which goes up through the cushion. Both legs stay hidden there.
- **Sell, move or undo:** the crown goes with the tower, and it doesn't land again when a tower only moves.
- **Far away:** LOD1 from about 60 m, LOD2 from about 150 m. Stop the kicking there.
- **F1 menu, page Endless:** crown on every tower: off, size of the crown: 100%, play the landing now, kicking legs: on.

## Materials

One material, `M_GoldCrown`, with one 2048 colour map and one 2048 occlusion/roughness/metal map in `source/maps/`. Nothing is see-through and nothing glows.

## Checks

- Each GLB was imported again. Triangles, maps, all three clips and all 18 places match the .blend and the real towers.
- `clearance.py` turned every spinning part all the way round and moved every head to its limits, with the crown on. On Riptide's Pressure, Livewire's Storm, Glare's Lookout and Whistler's Rescue it touches nothing. Everywhere else it only sinks into the thing it sits on, except for the spots below.

**Weak spots:**

- **Kicker** has little room between her ears, so her crown is the smallest. It touches her brows, and her ears brush the foam when they turn 25° or more.
- **Gurgle's Royal Flush** already wears a crown, so he gets a second one on top. When his lid opens all the way (20°), the new one goes into the throne and the cards behind him.
- **Big Phony's Stuntman:** the cushion hides the duck on his helmet.
- **The surfer** only shows well from above or close up. From the road you mostly see his feet.
- **The words** are for close-ups. From the road you see gold, red and green. In the lighter versions the letters bend a little.

### In the game since 26 December

`export_weapons.py` and `bake_props.py` make four pieces: `GoldCrown`, `GoldCrown_NoLegs` for the Flying Circus fan, `GoldCrown_Far` and `GoldCrown_Tiny`. `AEndless::DrawRealCrown` in `EndlessReactions.cpp` draws them, with the 18 places copied from `places.json`.

- **When:** as the code did before, on a tower with two long paths. It is 65 % of its size until both are at tier 6.
- **Clips:** `GC_Land` once, with a clang and a puff on frame 13, then `GC_Kick`. The game does the hovering itself, because a piece plays one clip at a time.
- **Far away:** `_Far` from 60 m and `_Tiny` from 150 m, both without kicking and without a shadow.
- **A tower without a place** (the five newer ones, or one that doesn't show its finished shape) gets the crown hovering over its top.
- **F1, page Endless:** the real one or the crown of light, on every tower, size, kicking legs, play the landing now.
- **For films:** `-GoldCrown=Freezer` builds that tower ahead of the car and crowns it.
- **Not yet:** the tower's nod on landing, a sound of its own (it uses the ram's clang), and the crown lands again when a tower moves.

**Not done:** Nobody has seen it on a real graphics card, so the 18 places are untested in the game. There are no collision shapes and no sounds. Merged towers have no place, because the design only talks about single towers. The sweatband of Max Volume was not tried together with the crown.

**Made up here:** the surfboards, the waves, the foam, the words, the stuck surfer and the landing. The design only says "a gold crown".

## Rebuild

Everything runs without a graphics card, with Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1). Run from this folder.

```sh
python source/paint.py                    # both maps
python source/package.py                  # gold-crown.blend, the GLBs and places.json
python source/verify.py
python source/clearance.py                # or only some: freezer ramp
python source/studio.py 1600              # close-ups
python source/studio.py freezer-62 freezer-26-whole 1200      # the crown on a tower
python source/stage.py road 100 40        # also above, before
python source/pictures.py                 # small JPGs for renders/, needs all pictures in work/
```

The places are written in `source/places.py`. The scripts read `super-weapons/source`, the nine tower folders, `surfers/crowd`, `hero-buggy/` and the coast map.
