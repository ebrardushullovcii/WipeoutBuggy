# Sunbreak nursery

![Nine plant families on Sunbreak Cay](renders/family.png)

[Drive through the grove](renders/grove.png) · [Building view](renders/above.png) · [Palm comparison](renders/Palm.png) · [Shrub comparison](renders/Myrtle.png)

One mesh, one opaque two-sided material and one draw section per visible variant at any given distance. The colour ramps and highlights are painted into the vertices, so the whole family shares **Sunbreak_Foliage** without a texture or opacity mask. In the comparison pictures the original is on the left and the reimported GLB is on the right. Both stand on the south coast of Sunbreak Cay at a 3 m camera height.

## Export on PC

Use Blender 5.3.1 from this directory. The first command needs only the finished blends and export.py. GLBs are local build products. It writes a file per mesh beside its blend, then imports each file in a clean Blender scene and checks origin, bounds, triangles, material slots and the RGBA values at every vertex.

```powershell
blender --background --factory-startup --threads 3 --python-exit-code 1 --python export.py
# Optional subset
blender --background --factory-startup --threads 3 --python-exit-code 1 --python export.py -- Palm Heliconia
```

To regenerate the artwork from the Blender modelling scripts, replace export.py with source/build.py. This overwrites the selected blends. For the coast comparisons run the same command with source/photo.py and arguments `-- 910 Palm Heliconia` after export. Use `-- 1536 family grove above` for the three group photos. The photos read the sibling map and kit without saving them. They stage the plants on the original coast terrain with the original sunlight, road and houses. The two comparison subjects use the same rotation and scale. These are Blender Cycles renders of the GLBs. The Unreal map and materials are unchanged. The snapshot in source/kit.json stores original triangle count, XYZ dimensions, minimum Z and maximum Z in metres.

## Unreal

- Reuse each placement matrix. One unit is one metre, Z up in Blender, standard glTF Y up on disk. Convert axes and metres to centimetres once. The display row in each blend is for browsing. Export strips its translations. The local origin remains on the planting line with buried geometry below it.
- Combine the four suffixes as LODs of **one** static mesh. Instance by variant using HISM or equivalent. Do not spawn separate components per leaf, distance or instance. Start testing transitions at 20%, 8% and 3% of screen height and use a short dither. These are starting points for the game camera.
- Keep imported normals and vertex colours. Blender **Dye** becomes **COLOR_0**. RGB is linear base colour. Alpha is a wind weight, never opacity. Use vertex alpha to multiply world position offset along the horizontal breeze. A trunk foot is pinned, the palm crown moves about 10%, and the soft tips approach 100%. Phase by instance position and time so the whole plant bends together. Start at about 2% of plant height for peak travel. Expand bounds accordingly. Use roughness 0.56 and metallic 0. Do not discard back faces.
- Only the UCX files are collision. Attach the numbered convex pieces to the matching tree base name once as simple collision, without drawing them. They are separate GLBs, so assign them explicitly. Disable automatic colliders on everything else.

## Geometry budget

Run source/check.py with Blender after a full export to check the four levels, their original dimensions and vertical limits, one opaque material section per mesh, the agave list and these counts. The figures use all original plant placements, including every distant and off-camera instance. Each column assumes a single level everywhere to show the cost of that level. These are geometry totals, not measured frame times or draw counts.

| Saved map | Placements | Old → new distinct meshes | Original triangles | LOD0 | LOD1 | LOD2 | LOD3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sunbreak Cay | 17,765 | 41 → 43 | 3,645,284 | 6,684,486 | 2,650,799 | 946,771 | 551,886 |
| Salt Rush | 4,249 | 29 → 35 | 2,428,903 | 2,860,445 | 1,080,743 | 421,293 | 188,350 |

The added cost is concentrated in near-field ground cover. Keep LOD0 local and cull tiny patches once they are a few pixels tall. Sharing one material avoids separate leaf, stem, fruit and flower sections. Different meshes still need separate instance batches. The coast gets two extra citrus meshes and the track gets six agave meshes. Use a stable placement index modulo three to distribute the citrus variants. The 21 trunk hulls and six impact pieces are excluded from these budgets.

## Replacement table

Match Blender mesh names before instance suffixes. The game spelling Coconut_wind_N corresponds to Coconut • wind N. Names on the right omit the _LOD0 through _LOD3 suffixes. Numbers in each range correspond in order. Triangles exclude collision.

| Original mesh | New mesh | Original | LOD0 | LOD1 | LOD2 | LOD3 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Coconut • wind 0–4 | Palm_00–04 | 3622 | 3516 | 1312 | 384 | 108 |
| Heliconia 0–2 | Heliconia_00–02 | 520 | 616 | 196 | 110 | 48 |
| Heliconia 3–5 | Heliconia_03–05 | 928 | 1264 | 562 | 194 | 96 |
| Calamansi | Citrus_00, _01 or _02 | 5024 | 5074 | 1642 | 528 | 252 |
| Wax myrtle 0–3 | Myrtle_00–03 | 684 / 760 / 836 / 912 | 1264 | 416 | 140 | 60 |
| Island poppies 0 / 3 / 6 | Poppy_00 / 03 / 06 | 125 / 227 / 193 | 246 | 117 | 48 | 30 |
| Island poppies 1 / 4 | Poppy_01 / 04 | 159 / 125 | 298 | 141 | 60 | 37 |
| Island poppies 2 / 5 | Poppy_02 / 05 | 193 / 159 | 350 | 165 | 72 | 44 |
| Sea oats 0 / 1 | Oats_00 / 01 | 22 | 215 | 86 | 20 | 11 |
| Sea oats 2 | Oats_02 | 1202 | 207 | 96 | 39 | 30 |
| Sea oats 3 | Oats_03 | 22 | 255 | 102 | 21 | 12 |
| Dune carpet 00 / 02 / 04 / 06 / 08 / 10 / 12 | Dune_00 / 02 / 04 / 06 / 08 / 10 / 12 | 28 | 175 | 63 | 21 | 14 |
| Dune carpet 01 / 03 / 05 / 07 / 09 / 11 / 13 | Dune_01 / 03 / 05 / 07 / 09 / 11 / 13 | 68 | 247 | 105 | 42 | 35 |
| Heliconia 0–2 on dry verges | Agave_00–02 | 520 | 1012 | 322 | 190 | 78 |
| Heliconia 3–5 on dry verges | Agave_03–05 | 928 | 1012 | 322 | 190 | 78 |
| Prickly pear 0–2 | Saguaro_00–02 | 1604 | 1522 | 714 | 336 | 162 |
| Loose leaves | Scatter_00–02 | — | 14 | — | — | — |
| Loose gold, pink and ivory petals | Scatter_03–05 | — | 14 | — | — | — |

**Salt Rush.** The old "Prickly pear" is shaped like a saguaro. The race kit has no separate agave mesh. The route generator uses Heliconia for both dry and wet shoulders. For the supplied race-coast.blend, read **race-agave.csv** before stripping object suffixes. Its 666 named placements take the Agave variant in the last column. Coordinates are local Blender metres rounded to 1 cm for cross-checking. Keep the other 431 as Heliconia. This list was recovered by replaying the seeded dry/wet choices against the saved terrain and matching all 1,097 positions, original mesh names and scales. On a regenerated route, use the generator's dry flag at placement time.

**Impact pieces.** Scatter contains three leaves and three petals centred on their own pivots. Use the LOD0 files as individual tumbling mesh particles at the impact, with no collision or additional distance meshes. Omit wind offset if the particle simulation already supplies motion.
