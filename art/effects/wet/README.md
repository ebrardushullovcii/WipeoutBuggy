# Splashes, slush, foam, bubbles, mud and sand

Sixteen animated picture strips for everything wet or dirty. They have no color of their own: the game gives each one its color, so one splash serves every water weapon and all three maps, and one puddle can be water, soap, sunscreen or bubblegum. Drawn by our own script, nothing downloaded.

**Not tested in Unreal.** The pictures and the film below lay the strips over recorded pictures of the game with the same sums as the material. Colors, sorting and speed still need a look in the engine.

![Five moments of each strip](renders/overview.jpg)

Moving: [every strip](renders/all-strips.mp4) and [over the game](renders/in-the-game.mp4).

## The strips

All numbers are also in [`strips.csv`](strips.csv), so nothing has to be typed over. Frames run left to right, then the next row. Looks follow each other: look 2 of `Water_Splash` starts at frame 16.

| Strip | Grid | Looks × frames | Per second | Size | Faces | Blending | For |
|---|---|---|---|---|---|---|---|
| `Water_Splash` | 8 × 4 | 2 × 16 | 20, once | 4 × 4 m | upright | hard edges | A shot that lands, a car hitting water, the drop towers, `Splash_Burst`, `FD_FX_Splash`, dives, belly flops, the feet of the dam's jets (`jet01_splash` to `jet14_splash`) |
| `Water_Spray` | 8 × 4 | 2 × 16 | 24, loops | 3.4 × 3.4 m | upright | hard edges | Look 1: a wheel in shallow water, thrown to the right. Look 2: straight up, behind surfing cars and at the nozzles of Riptide and the eel |
| `Water_Drops` | 8 × 4 | 4 × 8 | 16, loops | 0.5 × 0.5 m | camera | hard edges | One round drop, one flying up, two together, a handful. Trails of shots, drops from `sheet_a1_4` to `sheet_h2_4`, wet cars, sunscreen globs |
| `Water_Jet` | 8 × 1 | 1 × 8 | 16, loops | 1 × 4 m | along the jet | hard edges | Riptide and its upgrades, the water tank's leaks, the dam's jets. Repeats along its length |
| `Water_Ring` | 4 × 4 | 1 × 16 | 20, once | 3.8 × 3.8 m | flat on the ground | hard edges | Under every splash on water, `Shark_Ripple`, the whirlpool |
| `Water_Mist` | 8 × 4 | 2 × 16 | 16, once | 3.6 × 3.6 m | upright | soft | Look 1: rising, for the flood (`flood_6w`, `flood_6m`, `flood_6e`) and waterfalls. Look 2: a hiss to the right, for `jet01_1` to `jet14_1`, valves and leaks |
| `Puddle` | 8 × 4 | 2 × 16 | 20, once | 3.8 × 3.8 m | flat on the ground | hard edges | Anything sticky or wet that stays: slush, soap, sunscreen, `Glob`, bubblegum, butter. Full size at frame 7: stop there, then play the rest |
| `Slush_Splat` | 8 × 4 | 2 × 16 | 20, once | 3.8 × 3.8 m | upright | hard edges | Where the Slushie Machine's blast lands, ice pops, Brain Freeze |
| `Slush_Bits` | 8 × 4 | 4 × 8 | 12, loops | 0.5 × 0.5 m | camera | hard edges | The blast itself, from its bone `blast` to the target during frames 36 to 100. Also flying ice cream |
| `Foam_Pop` | 8 × 4 | 2 × 16 | 20, once | 3.6 × 3.6 m | upright | hard edges | `FoamDuck`, `FoamPuff`, bath bombs, the soap weapons, surfers who wipe out |
| `Foam_Front` | 4 × 4 | 1 × 16 | 16, loops | 8 × 4 m | upright | hard edges | The edge of the flood, the breaking wave, tsunamis. Repeats to the left and right |
| `Foam_Patch` | 4 × 4 | 1 × 16 | 8, once | 3.6 × 3.6 m | flat on the ground | hard edges | What a wave or splash leaves on water or road |
| `Bubble` | 8 × 2 | 2 × 8 | 10, loops | 1 × 1 m | camera | soft | One bubble, or a bunch. Bubble Wrap, the bubble blower, Burp Blast in green, frying butter at 0.15 m |
| `Bubble_Pop` | 8 × 2 | 2 × 8 | 20, once | 1.4 × 1.4 m | camera | soft | Look 1: a bubble bursts, same size as `Bubble`. Look 2: a big ring for `Wrap_Burst` and Bubble Trouble |
| `Mud_Kick` | 8 × 4 | 2 × 16 | 22, once | 3.4 × 3.4 m | upright | hard edges | Look 1: a wheel in mud, to the right. Look 2: thrown up, for landings and the belly-flop crater |
| `Sand_Kick` | 8 × 4 | 2 × 16 | 20, once | 3.2 × 3.2 m | upright | soft | Look 1: with grains, for dunes and beaches. Look 2: fine dust, for dry roads |

"Size" is the whole cell at a natural size. A splash fills about 2.5 m of its 4 m. Scale it with the weapon.

**Where it stands.** `PivotU` and `PivotV` in the table say which point of the cell belongs on the ground, or at the wheel. Two numbers mean one for each look. To throw to the left, mirror the quad.

![Close up](renders/closeups.jpg)

## Over the game

| | |
|---|---|
| ![River](renders/in-the-game-river.jpg) | ![Road](renders/in-the-game-road.jpg) |
| ![Slushie Machine](renders/in-the-game-slushie.jpg) | ![Dam](renders/in-the-game-dam.jpg) |
| ![Dunes](renders/in-the-game-dunes.jpg) | ![Flood](renders/in-the-game-flood.jpg) |

From the driver's camera, everything reads up to about 40 m and is still a clear dot of color at 80 m:

![At 10, 20, 40 and 80 m](renders/distance.jpg)

### Keeping the road free

- A splash on the road ahead: at most 1.2 times its size up to 25 m away. Bigger ones only beside the road or farther off.
- At the wheels: `Water_Spray` at 0.5, `Sand_Kick` at 0.4 and `Mud_Kick` at 0.3. Larger hides the car.
- The material fades everything out between 6 and 2.5 m from the camera, like the puffs do now.
- No `Water_Mist` within 13 m of the middle of the dam's road, as its own guide asks.

## What the colors in the files mean

The same for these wet strips and for the dry ones (lightning, fog, smoke, sparks), so one material plays all of them.

| Channel | Holds |
|---|---|
| Red | Light: 0 in the shade, 1 in the sun |
| Green | 0 the main color, 1 the bright color: foam, highlights, wet edges |
| Blue | Wet strips: how thick the water is there. Dry strips: glow |
| Alpha | The shape |

Straight alpha, no sRGB. The color runs on under the transparent parts, so small mips get no dark edges.

## Into Unreal

1. **Import** `strips/*.png` with sRGB off, BC7 and mips on. Together about 31 MB on the graphics card. If that is too much, halve the size of `Water_Mist`, `Sand_Kick` and `Puddle` first: nobody will notice.
2. **One material**, unlit, two-sided, blend mode Alpha Composite, usable with instanced meshes. Its two bits of code are [`strip_uv.hlsl`](../strip_uv.hlsl) and [`strip.hlsl`](../strip.hlsl). In `build_content.py`, after copying both files to `Tools/shaders`:

```python
m = fresh('M_Strip', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
m.set_editor_property('used_with_instanced_static_meshes', True); m.set_editor_property('two_sided', True)
m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('blend_mode', ue.BlendMode.BLEND_ALPHA_COMPOSITE)
one = lambda i: g.node('PerInstanceCustomData', data_index=i)
uv = code(g, ('strip_uv.hlsl',), dict(Uv=g.node('TextureCoordinate'), Frame=one(5), Grid=g.mask(g.vector('Grid', (8, 4, 0, 0)), 'rg')), 2)
tex = g.node('TextureSampleParameter2D', parameter_name='Strip', texture=EAL.load_asset(FX + '/Water_Splash'), sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR); g.link(uv, tex, 'UVs')
c = code(g, ('strip.hlsl',), dict(T=(tex, 'RGBA'), Main=g.node('PerInstanceCustomData3Vector', data_index=0), Glow=one(3), Solid=one(4), PixelZ=g.node('PixelDepth'),
         Shade=g.vector('Shade', (.10, .24, .40, 1)), Bright=g.vector('Bright', (1, 1, 1, 1)), Clear=g.scalar('Clear', 0)), 4)
g.out(g.mask(c, 'rgb'), 'EMISSIVE_COLOR'); g.out(g.mask(c, 'a'), 'OPACITY'); MEL.recompile_material(m)
```

3. **One material instance and one instanced quad for each strip**, with its own `Strip`, `Grid`, `Shade` and `Bright`. The quad is 1 × 1 m; scale it to the cell size times the size you want. `FInstancePool` already does the rest. Each instance has six numbers: the five the puffs have (color, glow, solid), then the frame.
4. **The frame** is `look * FramesPerLook + floor(age * Fps)`. Looping strips take the remainder; the others are gone after their last frame. Pick the look at random, and mirror every other one: that gives four splashes from two.
5. **Facing.** `Camera`: turn fully to the camera. `Upright`: turn only around the vertical axis, so it stays on the ground. `Ground`: lie flat, 3 cm above it. `Along`: one axis along the jet, the other toward the camera; for a jet longer than 4 m, line up several quads.
6. **Order.** Instances of one mesh are not sorted by Unreal, so add the far ones first. Soft strips after hard ones.

With Niagara instead: a sprite with SubUV, the grid as Sub Image Size, and the same material reading its color and frame from the particle. Then use the pivot as Pivot in UV Space.

### Colors to start with

As on screen. Shade is a multiplier for the main color, not a color.

| | Main | Shade | Bright |
|---|---|---|---|
| Sea, Riptide | `45BDF0` | .10 .24 .40 | `FFFFFF` |
| The river on Boardwalk Bay | `86E6EC` | .12 .38 .45 | `FFFFFF` |
| The dam's lake | `5FD0C4` | .10 .30 .34 | `FFFFFF` |
| Slush | `58BDF4` | .10 .22 .50 | `FFFFFF` |
| Foam | `BFE9F0` | .45 .55 .62 | `FFFFFF` |
| Mist | `E9F8FA` | .45 .55 .62 | `FFFFFF` |
| Soap and bubbles | `BDF3F2` | .25 .50 .80 | `FFFFFF` |
| Bubblegum | `FF7DB8` | .45 .12 .30 | `FFFFFF` |
| Sunscreen, butter | `FFF3CF` | .60 .50 .36 | `FFFFFF` |
| Mud | `8F5535` | .16 .13 .11 | `E8C6A2` |
| Road dust | `D98C48` | .30 .24 .20 | `F2C58E` |
| Beach sand | `F3D09A` | .50 .42 .34 | `FFF0D2` |
| Redwater's sand | `DD7A4B` | .38 .30 .26 | `FFC9A0` |

The material takes linear colors, so convert these. `Clear` makes thin water see-through: 0 for everything here, try 0.3 to 0.5 for splashes in clear water.

### A few together

- **A shot lands in water:** `Water_Ring` and `Water_Splash` at once, 5 to 8 `Water_Drops` in an arc, `Foam_Patch` 0.4 s later.
- **The Slushie Machine:** about 40 `Slush_Bits` a second along the arc, every third one lands as a `Slush_Splat` with a `Puddle` under it.
- **The dam's jets:** `Water_Splash`, `Water_Ring` and `Water_Mist` at each `_splash` bone, a new set every 0.4 to 0.5 s, starting 13 frames after the jet.
- **The flood:** two rows of `Foam_Front`, 1 to 2 m apart, one mirrored and with another start frame. One row alone looks too regular.
- **A wheel:** one `Water_Spray` for each wheel while it is in water; a new `Sand_Kick` every 0.16 s on dry ground.

## For the F1 menu

- A page "Strips" with a button for each one: play it 10 m ahead of the car, once or looping.
- Sliders for size, speed, `Clear` and the three colors.
- "Everything at once": 50 splashes around the car, to measure what they cost.
- A switch between the old round puffs and the strips.

## Weak spots

- They are flat pictures. A camera high above sees upright splashes lean, and a splash cut by a slope shows a straight edge.
- The light always comes from the upper left, so it will not match the sun everywhere.
- The material is unlit: in dark places turn the main and bright color down.
- `Foam_Front` repeats every 8 m, which shows when many stand in one row.
- `Water_Jet` is meant for jets up to about 1.5 m thick. Close up, its stripes look painted.
- `Puddle` lies on flat ground only. On bumps use a decal, or keep it under 2 m.

## Building them again

No Blender needed, only Python with NumPy, SciPy, Numba and Pillow, and OpenCV and ffmpeg for the previews. About 5 minutes on four cores.

```
python source/make.py                  all strips, or only the ones you name
python source/check.py                 nothing cut off, loops close, tiles meet, endings are empty
python source/preview.py stills        the pictures on this page, also: film, sheet
```

[`strips.py`](source/strips.py) has one short function for each strip, [`blobs.py`](source/blobs.py) draws shapes that melt together.
