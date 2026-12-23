# The dam's autumn plants

![The plants in the dam's meadow, next to the coast's citrus tree and the buggy](renders/family.jpg)

26 plants in 9 families for the giant dam, in the format of [art/plants](../plants/README.md). Names match the stand-ins in [map-dam](../map-dam/README.md), so only the meshes have to be swapped. Trees have exactly the same size, low plants about the same.

[The far woods, with the versions the game would pick](renders/dam.jpg) · [A grove](renders/wood.jpg) · [Trees alone](renders/trees.jpg) · [Low plants alone](renders/low-plants.jpg) · [All four distance versions](renders/versions.jpg)

| Mesh | What | Width x height above the ground | LOD0 | LOD1 | LOD2 | LOD3 | Trunk |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| MapleRed_00–02 | Red and orange maple with big star leaves | 7.6–7.8 x 8.9 m | 2,640 | 990 | 465 | 182 | 2 pieces |
| MapleGold_00–02 | The same in gold | 7.6–7.7 x 8.9 m | 2,574 | 981 | 470 | 182 | 2 pieces |
| Birch_00–02 | White trunk with dark scars, slim golden crown | 4.0 x 9.5 m | 1,752 | 390 | 150 | 54 | 2 pieces |
| Fir_00–01 | Dark green, with a few fat cones | 7.2 x 11.3 m | 2,014 | 688 | 174 | 65 | 2 pieces |
| Reed_00–02 | Golden clump with 4 to 6 brown heads | 1.5 x 2.2 m | 468 | 159 | 40 | 15 | none |
| Tuft_00–02 | Golden grass | 1.1 x 0.8 m | 196 | 96 | 15 | 7 | none |
| Fern_00–02 | Rusty and green | 1.6 x 0.9 m | 410 | 270 | 90 | 27 | none |
| Moss_00–02 | Cushion with golden spore pins | 1.2 x 0.3 m | 464 | 175 | 120 | 45 | none |
| Bush_00–02 | Deep red, orange-red, orange-gold | 2.2 x 1.0 m | 884 | 288 | 203 | 112 | none, drive through |

Triangles are those of the heaviest variant.

- **Origin:** on the ground. Trees go 0.5 m into it, low plants 6 to 24 cm. The rows in the blends are for browsing. The game's exporter reads the meshes, which have no offset.
- **Meshes:** `Name_00_LOD0` to `_LOD3`, plus `UCX_Name_00_00` and `_01` for the trunks. One opaque, two-sided material, no texture.
- **Trunks:** a radius of 0.42 m at the foot. They are solid up to 4.3 m on the maple, 5.2 m on the birch and 8 m on the fir. Crowns aren't solid.
- **Color and wind:** `Dye` holds the paint, and its alpha is the wind: 0 at the foot, 0.14 to 0.42 inside a crown, up to 0.92 at the leaf tips. The coast's plant material works without a change. The golds are painted a bit deeper than their given colors, because the dam's bright morning sun turns them pale. `sunlit` in `source/crowns.py` sets by how much.

## Far away

Each lighter version is painted so that its average color matches the full plant. `source/match.py` measures that from six sides, half of them against the sun. Red and green end up within 2%. The outline stays between 87 and 111% of the full plant's, except for the farthest fern with 78%.

The finished map places 7,099 plants. Their triangles add up to:

| Stand-ins | All LOD0 | All LOD1 | All LOD2 | All LOD3 |
| ---: | ---: | ---: | ---: | ---: |
| 2,849,802 | 5,341,335 | 1,953,590 | 758,474 | 305,923 |

These are sums for all plants, including those out of view, and not measured frame times. The switch points of the coast (22%, 8.5% and 3.2%) are a good start.

## Export

Use Blender 5.3.1 in this folder, with **art/plants** next to it. The GLBs are built locally and stay out of Git.

```
blender -b --factory-startup --python-exit-code 1 -P export.py          # writes 126 GLBs and imports each again
blender -b --factory-startup --python-exit-code 1 -P source/check.py    # names, sizes, origins, trunks, wind, triangles
```

`Game/Tools/export_plants.py` reads this folder too. It takes one folder at a time and overwrites `plants.json`, so for the game both plant folders have to go into the same run.

## Rebuild

`source/trees.py` has the trees, `source/ground.py` the low plants, and `source/crowns.py` the leafy crowns of maples and bushes. `source/kit.json` holds the sizes, in the order old triangles, X, Y, Z, lowest and highest point. `forms.py` comes from the coast's plants.

```
blender -b --factory-startup --python-exit-code 1 -P source/build.py    # overwrites the blends. One family: -- Birch
blender -b --factory-startup --python-exit-code 1 -P source/match.py -- fix   # after a change of color or shape, then build again
blender -b --factory-startup -P source/photo.py -- 1600 32 <folder> family dam wood maple birch fir
```

The three pictures on the map (family, dam, wood) and the count in `check.py` need `map-dam.blend` with its finished look. Name another file in the environment variable `DAM` if yours is elsewhere.
