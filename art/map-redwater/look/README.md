# Redwater Harbour · how the second map looks when it's finished

![Over the pool roofs towards the harbour](../renders/look-roofs.png)

A desert town that has everything a harbour needs, except water. This folder holds one finished corner, east of the mining town, and the kit to fill the rest. Open **../redwater-look.blend** in Blender 5.3.1.

[The harbour](../renders/look-harbour.png) · [The Drip](../renders/look-drip.png) · [Main street](../renders/look-street.png) · [Dunes](../renders/look-dunes.png) · [Racetrack and mesa](../renders/look-rock.png) · [On the pier](../renders/look-pier.png) · [The kit laid out](../renders/look-kit.png)

## The idea

Everybody here is ready for the sea. It just hasn't come yet.

- **The Drip** is a brass tap as tall as a lighthouse, with one fat drop that has been about to fall since 1911. Buckets queue under it. Somebody brought a bathtub. The sign says NEXT DROP: TOMORROW.
- **The houses** have waves painted round their feet, portholes in lifebuoys and very clean rain pipes. The flat roofs are swimming pools, as far as paint can take you: DEPTH 0.0 m.
- **The launch humps** are breaking waves. Their shape is the layout's, so they drive the same.
- **The pier** starts at the end of main street and lifts at its tip, so it's a jump into the dunes. The fishing boat Hope has been waiting for the tide for a while.

## What survives a moved road

| Piece | Why |
| --- | --- |
| **Ground** | One material for the whole map. Sand, rock and hard ground come from position, slope and the painted colour. Move a dune, run `build.py`, and the look follows |
| **Houses, humps, bridges, horizon** | They replace the layout's pieces by name, wherever those stand |
| **Rocks, harbour, plants** | Placed by short lists in `build.py`. Plants keep 6.5 m away from every road, square and kicker by themselves |

## The ground

- **Sand** has broad brush strokes along the wind that you read at 76 km/h, and ripples up close. The ripples fade out between 16 and 62 m, so they can't flicker.
- **Rock** has ten painted layers, 13.5 m in all, bent by noise. The order is the same all over the map, so two mesas look like parts of the same land. The loose rocks use the same colours.
- **Hard ground** has blotches, cracks and a film of blown sand.
- **[ground.hlsl](ground.hlsl)** has the same formulas for the game. They only need the noise texture that is already there. **It has not been tried in Unreal yet.** Until then the import still works with its own ground, because the painted colours haven't changed.
- The vertex colour's **alpha** is new: 1 is sand, 0 is rock or hard ground. The shader needs it, and the import's height and colour rules ignore it.

## The kit

- **Rocks:** 3 boulder groups, 3 balanced rocks, 2 ledges, 3 horizon towers
- **Town:** 3 houses (each also for the lower ground of the northern row, called "tall"), launch wave, bridge, harbour gate, 2 shop signs
- **Harbour:** The Drip and its drop, pier, Hope, 3 rowing boats, bathtub, 4 buckets, lifeguard chair, deck chairs, rain barrels, 3 signs
- **Plants:** paddle cactus, barrel cactus, ocotillo, Joshua tree, marigold cushion, golden grass, tumbleweed. 17 in all, each with four levels of detail

**[plants/Desert.blend](plants/Desert.blend)** has the plants in the format of [art/plants](../../plants/README.md): `_LOD0` to `_LOD3`, paint in `Dye`, wind in its alpha, and `UCX_` trunks for the Joshua trees. The game's plant import only looks into art/plants, so point it to this folder too. The tumbleweed's origin is in its middle, so it can roll.

Plants grow in groups: one tall one, a few chunky ones, a skirt of flowers and grass. Between the groups the ground stays empty.

## Light

A low, golden sun from the south-south-west, a teal sky that turns peach at the horizon. As a start for the map's settings: sun colour 1, 0.79, 0.55; horizon ffd2a0; top 1f79b4; haze in peach instead of blue.

## What stops the car

Measured with the coast's test car on the shapes the game collides with, 76 km/h, metres driven between two stops:

| | Bare layout | With the finished corner |
| --- | ---: | ---: |
| In and around the corner | 3688 m | 990 m |
| The whole map | 2343 m | 1940 m |

The finished coast has about 900 m. All main ways still work with a new car at 60 km/h, and it still reaches 11 of the 12 pickups. None of this has been driven in the game yet.

Solid are the houses, humps, bridges, big rocks, The Drip, the pier's deck, Hope and the trunks of the Joshua trees. Everything else is only to look at, and every object in 03, 04, 06 and 07 says so in its property `solid`. If the rest of the map gets dressed, run `solids.py` and `drive.py` again: a few pretty rocks cost more free driving than you'd think.

## Budget

| | Triangles | Without the ground | Pieces | Materials |
| --- | ---: | ---: | ---: | ---: |
| Coast, all of it | 4,139,200 | 3,047,120 | 4755 | 12 |
| Redwater with one finished corner | 1,246,359 | 457,879 | 425 | 9 |

Everything counted at full detail, without the tank. So the rest of the map can take about 2.6 million more triangles before it costs as much as the coast. The frame rate itself has not been measured. `count.py` makes these numbers.

## Build it again

From `map-redwater`, after `source/land.py`:

```
blender -b map-redwater.blend --python-exit-code 1 -P look/build.py
blender -b work/look.blend --python-exit-code 1 -P look/photo.py
blender -b work/look.blend --python-exit-code 1 -P look/kitphoto.py
blender -b work/look.blend --python-exit-code 1 -P look/solids.py
python look/drive.py work/collision-new.npz work/collision-look.npz
```

`SAVE_AS=redwater-look.blend` in front of the first line writes the finished file.
