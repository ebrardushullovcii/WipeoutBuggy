# Lightning, cold fog, smoke, sparks and fire

Sixteen animated picture strips for everything dry. They have no color of their own: the game gives each one its color, so one flame is orange on a burning tower and blue out of a boosting car, and one bolt serves every electric weapon. Drawn by our own script, nothing downloaded.

**Not tested in Unreal.** The pictures and films below lay the strips over recorded pictures of the game with the same sums as the material. Colors, sorting, bloom and speed still need a look in the engine.

![A lightning strike and a lightning link, over the driving film](renders/in-the-game-storm.jpg)

Moving: [every strip](renders/all-strips.mp4) and [over the game](renders/in-the-game.mp4).

They use the same file format and the same material as the [wet strips](../wet/README.md) (splashes, slush, foam). The two bits of shader code, `art/effects/strip.hlsl` and `art/effects/strip_uv.hlsl`, come with that pull request, so **merge that one first**.

## The strips

All numbers are also in [`strips.csv`](strips.csv), so nothing has to be typed over. Frames run left to right, then the next row. Looks follow each other: look 2 of `Boom` starts at frame 16.

| Strip | Grid | Looks × frames | Per second | Size | Faces | Blending | For |
|---|---|---|---|---|---|---|---|
| `Bolt_Link` | 2 × 8 | 1 × 16 | 14, loops | 8 × 2 m | along the line | soft | Lightning link, Static Cling, Storm Grid, `O4_FX_Links`, `S2_FX_Jumps`, the jumps of the Eel of Fortune and the Bug Zapper, `BadHairDay_Bolts`, Hall of Mirrors' beam in gold |
| `Bolt_Strike` | 8 × 2 | 2 × 8 | 20, once | 6 × 12 m | upright | soft | `FF_FX_Strike` on Frankenfridge, the lightning tower (`S5_FX_Bolts`, `S6_FX_Strikes`, `O6_FX_Discharge`), storms |
| `Shock_Ball` | 4 × 4 | 1 × 16 | 15, loops | 2.6 × 2.6 m | camera | soft | Around anything that is being shocked: `FF_FX_Shock`, `FF_FX_Hair` and `FF_FX_Clip` (small), surfers hit by Bad Hair Day, `LW_FX_Idle`, `S6_FX_Core`, `O3_FX_Horns`, `O6_FX_Battery`, a charged car |
| `Shock_Ring` | 4 × 4 | 1 × 16 | 24, once | 10 × 10 m | flat on the ground | soft | Where a strike lands: `S3_FX_Shock`, `S3_FX_Moat`. Any other shock wave in another color |
| `Spark_Burst` | 8 × 4 | 2 × 16 | 30, once | 3 × 3 m | camera | soft | Every hit on metal, the foot of a strike, `S6_FX_Fireworks_L` and `_R`, crab bombers, a tower that is knocked out |
| `Spark_Spray` | 4 × 4 | 1 × 16 | 30, loops | 2.4 × 2.4 m | camera, turned | soft | Saw wheels, a car scraping a wall, welding, `S6_FX_Fuse` on the decoy tower, broken wires |
| `Twinkle` | 4 × 4 | 2 × 8 | 24, once | 0.8 × 0.8 m | camera | soft | Look 1: four points. Look 2: a star. Pickups, merges, ice, gold, dizzy stars |
| `Embers` | 4 × 4 | 1 × 16 | 16, loops | 3 × 3 m | upright | soft | Over every fire, the Fire Trail, Fire Tornado, meteors |
| `Fog_Creep` | 8 × 4 | 1 × 32 | 16, loops | 8 × 4 m | upright | soft | `FF_FX_Fog` at Frankenfridge's feet, the Freezer tower, frozen road, steam over warm water |
| `Cold_Breath` | 8 × 4 | 1 × 32 | 24, loops | 6 × 3 m | along the stream | soft | Out of Frankenfridge's door, the beak in his `Chill` move, `Gust_Swirl` and `E3_FX_Beam` on the Freezer, frost exhaust, `Fury_Steam`, the fire extinguishers |
| `Smoke_Puff` | 8 × 4 | 2 × 16 | 20, once | 3 × 3 m | camera | hard edges | Merges, landings, the Nest Egg landing and hatching, steam from the iron, the vampire's hand (`Count_Idle`, frame 46), exhaust, dust |
| `Smoke_Column` | 8 × 2 | 1 × 16 | 14, loops | 3 × 6 m | upright | hard edges | Any knocked-out tower, `S6_FX_Smoke` on the decoy tower, the lighthouse's burning shorts (small) |
| `Boom` | 8 × 4 | 2 × 16 | 22, once | 6 × 6 m | camera | soft | Mortars, meteors, coconuts, crab bombers, fuel, a tower that is knocked out |
| `Flame` | 8 × 4 | 2 × 16 | 16, loops | 2.4 × 2.4 m | upright | soft | Fire Trail (blue on level 4), Frying Pan, `S3_FX_Flames`, `S6_FX_Flames` and `K6_FX_Flame` on the ramp tower, `S6_FX_Flame` on the decoy tower, `GL_FX_Burn` at 0.4 |
| `Flame_Jet` | 4 × 4 | 1 × 16 | 24, loops | 4 × 2 m | along the jet | soft | Boost out of the pipes, the monster truck's two stacks, fire breath |
| `Fire_Glow` | 4 × 4 | 1 × 16 | 12, loops | 5 × 5 m | flat on the ground | soft | The light a fire throws on the road. Also under lightning, in its color |

"Size" is the whole cell at a natural size. Today's strikes in the game are 24 to 32 m tall, so use `Bolt_Strike` at 2 to 2.7. "For" is what each model's README asks for or what fits. The `FX` names are the empties and dummy meshes already in those models.

**Where it stands.** `PivotU` and `PivotV` say which point of the cell belongs at the ground, the pipe or the hand.

| | |
|---|---|
| ![Lightning](renders/close-lightning.jpg) | ![Fire](renders/close-fire.jpg) |
| ![Fog and smoke](renders/close-smoke.jpg) | ![Sparks](renders/close-sparks.jpg) |

## Over the game

| | |
|---|---|
| ![Frankenfridge attacks](renders/in-the-game-fridge.jpg) | ![Cold air out of his door](renders/in-the-game-door.jpg) |
| ![Explosions and fire next to the road](renders/in-the-game-fire.jpg) | ![Boost](renders/in-the-game-boost.jpg) |

The last scene of the film, smoke and sparks for a knocked-out tower, is laid over a tower that still stands, because there is no picture of one that is down.

From the driver's camera, in real pixels of a 1920 × 1080 screen:

![At 8, 16, 32 and 64 m](renders/from-the-driver.jpg)

### Keeping the road free

- On the road less than 25 m ahead: `Boom` at most 0.8, `Smoke_Puff` at most 1, and never `Smoke_Column`. At its full size a `Boom` 8 m ahead fills the middle of the screen.
- `Fog_Creep` on the road: `Solid` at most 0.4. Full strength only at a tower's feet or beside the road.
- `Flame` next to the road, or in the wheel tracks at 0.5 for the Fire Trail.
- At the car: `Spark_Spray` at 0.5 or less, and `Shock_Ball` at 1.2 for at most half a second.
- The material fades everything out between 6 and 2.5 m from the camera, like the puffs do now.
- `Bolt_Strike` flashes. Not more than three strikes a second on screen, for players who can't take flashing light.

## Into Unreal

What the four channels hold, the material as a snippet for `build_content.py`, facing and sorting are in the [wet strips' guide](../wet/README.md#into-unreal). In short:

1. **Import** `strips/*.png` with sRGB off, BC7, mips on, Clamp. Together about 30 MB on the graphics card. If that is too much, halve `Smoke_Puff`, `Smoke_Column` and `Spark_Burst` first.
2. **One material instance and one instanced quad for each strip** of the shared `M_Strip`, with `Strip`, `Grid`, `Shade` and `Bright`. Leave `Clear` at 0.
3. **Six numbers for each instance:** main color (3), glow, solid, frame.
4. **The frame** is `look * FramesPerLook + floor(age * Fps)`. Looping strips take the remainder within their look; the others are gone after their last frame. Give every looping one a random start, or a row of flames moves in step.
5. **Mirror** every other one, but not `Bolt_Link`.

What is different for the dry ones:

- **Glow** is the fourth number, and it is light that is only added. 1 for lightning and sparks, 0.8 for fire, 0 for fog and smoke. If bloom makes a bolt too fat, turn this down first. `Fire_Glow` is nothing but glow, so at 0 it can't be seen.
- **A line between two points** (`AFxField::Bolt` draws it with cylinders now): put `max(1, round(length / 8 m / size))` quads of `Bolt_Link` end to end, stretched to fit. Each piece starts 5 frames after the one before. Every frame begins and ends in the middle of the cell, so the pieces meet, give or take a few centimeters.
- **Longer strikes:** play `Bolt_Strike` two or three times, 0.15 s apart, with the other look each time.
- **`Flame_Jet` from straight behind** gets very short. For the driver's own boost let it hang a little down and out, or add a `Flame` at 0.4 that faces the camera in each pipe.

With Niagara instead: a sprite with SubUV, the grid as Sub Image Size, the same material reading color and frame from the particle, and the pivot as Pivot in UV Space.

### Colors to start with

As on screen; the material takes linear colors, so convert Main and Bright. Shade is a multiplier for the main color, not a color.

| | Main | Shade | Bright | Glow |
|---|---|---|---|---|
| Storm lightning | `8F70FF` | .30 .25 .60 | `FFFFFF` | 1 |
| Blue shocks | `38B6FF` | .25 .35 .60 | `FFFFFF` | 1 |
| Gold lightning, stars | `FFB521` | .75 .35 .10 | `FFFBE0` | 1 |
| Teal link | `1CCDB6` | .30 .40 .45 | `FFFFFF` | 1 |
| Red link | `FF4C38` | .50 .20 .25 | `FFF4EA` | 1 |
| Sparks | `FFA21C` | .75 .35 .20 | `FFF6C8` | 1 |
| Fire | `FF5B12` | .62 .22 .30 | `FFD63C` | .8 |
| Blue fire, boost | `2F70FF` | .30 .35 .60 | `B4EAFF` | .8 |
| `Boom` | `FF6A14` | .10 .52 11 | `FFE14E` | .8 |
| Cold fog | `B4E0F7` | .42 .60 .80 | `FFFFFF` | 0 |
| Steam | `E9EEF0` | .55 .62 .70 | `FFFFFF` | 0 |
| White smoke | `C6BFBA` | .34 .33 .42 | `FFFAF2` | 0 |
| Dark smoke | `6A6270` | .30 .30 .36 | `A79EAC` | 0 |
| Dust | `D9A06A` | .45 .38 .34 | `F7DDB4` | 0 |

The 11 for `Boom` is right: orange has almost no blue in it, and its ash should turn brown, not dark orange.

### A few together

- **A strike:** `Bolt_Strike`, `Shock_Ring` and `Spark_Burst` at once, then a `Shock_Ball` for half a second on everything it hit.
- **An explosion:** `Boom` and a `Spark_Burst` at 1.6, and 0.4 s later one or two dark `Smoke_Puff`s above it.
- **Frankenfridge's attack:** the strike on his raised hand 0.55 s in, three times 0.16 s apart. Three or four `Shock_Ball`s over his body for 1.5 s, the biggest at 6. `Fog_Creep` at his feet all the time, four pieces with different starts.
- **A fire:** two `Flame`s, one mirrored, `Embers` above and one `Fire_Glow` under them.
- **Boost:** a `Flame_Jet` in each pipe, orange first and blue once it runs.

## For the F1 menu

- The "Strips" page the wet strips ask for can hold these too: play each one 10 m ahead of the car, with sliders for size, speed, glow and the colors.
- Buttons for the five combinations above.
- A switch between today's cylinder bolts and `Bolt_Link`.

## Weak spots

- They are flat pictures. A camera high above sees upright flames and strikes lean, and a fog bank cut by a slope shows a straight edge.
- They don't light the scene. `Fire_Glow` only paints the ground, so a big strike could use a short real light too.
- `Shock_Ring` lies flat, and from the driver's camera it is a thin line beyond 30 m. Farther off the strike and its sparks have to do the work.
- `Shock_Ball` and `Spark_Burst` are small beyond 40 m at size 1. Use 1.5 to 2 there.
- `Smoke_Column` ends in a few thin wisps that look like leaves up close.
- `Flame` has a flat foot. Sink it 5 cm into the ground.
- `Fog_Creep` is seen through softly, so many layers cost the most of all of these. Four at one tower is plenty.
- The light on smoke and fog always comes from the upper left.

## Building them again

No Blender needed, only Python with NumPy, SciPy and Pillow, and ffmpeg for the films. All sixteen take about 10 seconds on four cores.

```
python source/make.py                  all strips, or only the ones you name
python source/check.py                 cells empty at the edges, loops close, endings nearly empty
python source/film.py sheet            the films and pictures on this page, also: film, stills, close, far
```

[`strips.py`](source/strips.py) has one short function for each strip, [`draw.py`](source/draw.py) the pens: soft clay balls for smoke and fire, and jagged lines for lightning.
