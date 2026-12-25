# Which materials cost the graphics card the most

For `merged_crowd`, the heaviest of the five speed test moments. From the cloud, 25 December. The cloud has no graphics card, so nothing here is a frame time. What's **counted** and what's **estimated** is kept apart everywhere, and the last part is the list of runs on the PC that turn the estimates into numbers.

## How it was counted

`-SpeedMaterials` and `-SpeedMaterialPixels` (see [speed-test.md](speed-test.md)) on the cloud's software graphics card, 960 x 540, with the content of 23 December. That content has none of the one-paint pieces (`Art/One`), so on the PC some names differ. Run the table there once before anything else.

- **Shader steps** are the instruction counts the Unreal editor gives for a material's biggest shader, here for Vulkan. DirectX counts differ a little, the order doesn't. More steps aren't always slower: a picture read costs more than an addition, and a branch that's skipped costs nothing.
- **Share of the screen** of solid materials is counted: every piece gets a number, the picture is taken with the numbers instead of colours, and the pixels are added up. So it's what's really in front.
- **See-through materials** don't write into that picture. For them the tool estimates an outline from each piece's size and distance, which is far too big for flat sheets on the ground. To count them, each was drawn solid once (`-SpeedSwap=<name>:plain`) and counted like the others. That gives the part in front and misses sheets that lie over each other, so the truth is between the two numbers and nearer the counted one.

## The ranking

Sorted by share of the screen times pixel steps, the best the cloud has for "likely cost". The card's bill for this moment (9.04 ms, measured on the PC) says how much each group can cost at most.

| # | Material | What wears it | Screen | Pixel steps | Picture reads | Kind | At most, from the PC's bill |
|---|---|---|---|---|---|---|---|
| 1 | `M_Sea` | The sea and the pools | 23.1% counted | 1,538 | 7 | Unreal's water, moves its points (648 steps a point, 79,520 triangles) | Water 0.63 ms, of which 0.25 is its depth pass |
| 2 | `M_Painted` | Ground, rock, the map's solid pieces (18 paints, Unreal picks the triangles) | 43.9% counted | 323 | 9 | Solid | A part of Nanite's 1.25 ms |
| 3 | `MI_W_M_BurpShadow_Picture` (of `M_PropGlass`) | The soft shadow under every weapon shot, 35 to 40 sheets | 2.0% counted, 10.4% outline | 2,726 | 2 | See-through, lit, both sides | A part of see-through's 0.31 ms |
| 4 | `M_Disc` | The effects' flat discs on the ground, 20 to 23 | 14.3% counted, 36% outline | 223 | 0 | See-through, no light | A part of 0.31 ms |
| 5 | `M_Puff` | Smoke and dust puffs, 447 of them | 10.2% counted | 292 (131 in the depth pass) | 4 | Holes | A part of the base pass's 1.09 ms |
| 6 | `M_Prop`, `M_PropWater` | Weapons, things, the tank's pieces | 9.8% counted | 285 | 3 | Holes, both sides, moves its points (866 steps a point, 139,277 triangles) | Base pass and shadows |
| 7 | `M_Crowd` | The crowd | 5.3% counted | 306 | 2 | Holes, moves its points (1,434 steps a point, 159,577 triangles) | Base pass and shadows |
| 8 | `M_Atlas`, `M_AtlasWater` | The towers' joined paint | 6.4% counted | 210 | 2 | Solid | Base pass |
| 9 | `M_Mist` | Spray, 112 pieces | 2.0% counted, 3.3% outline | 275 | 4 | See-through, no light | A part of 0.31 ms |
| 10 | `M_Plant` | Plants | 1.0% counted | 204 | 3 | Solid, both sides | Small |

Everything else is about 0.3% of the screen together. The sky is 29 pixels of this picture.

### What the counts say

**1. The sea is the heaviest pixel shader by far, and two thirds of it is ours.** Counted: the same water with nothing of ours in it (`M_PlainWater`) takes 569 steps a pixel and 348 a point. So about 970 of the sea's 1,538 steps are our waves, foam, floor map and glints, on almost a quarter of the screen. Estimated: if steps were time, our part would be a little under two thirds of what the sea's own drawing costs, so at most about 0.25 ms of the 0.63. The first run below measures it.

What's in those 970 steps (read from `sea_look.hlsl`): one read of the floor map, five reads of the wave picture that every pixel makes, a swell of five waves worked out for every pixel, about ten foam rules, and two branches (light webs on the sand, glints towards the sun) that already skip their four reads where they don't show. The parts that fade out with distance still get worked out and then multiplied by nothing: the fine ripples' slope beyond 54 m and their read beyond 200 m, the swell's slope beyond 420 m, the wake's read outside its box. Skipping those is safe for the look. But in this view most sea pixels are near, so the estimate for it is small, 0.02 to 0.05 ms. It isn't built.

A cheaper sea that gains more has to drop something that shows (fewer wave reads, the swell as a picture, foam rules joined). The coast, the dam and the ship are approved as they look, so that needs a pair of pictures from the driver's camera, near and far, and the cloud can't take them. It isn't built either. The run below says first whether it's worth it.

**2. The ground covers the most, and its cost is its nine picture reads.** 323 steps is little, but nine reads on 44% of the screen is the most reading of any material. `OneGround` (in `next`, off, not measured yet) is the same ground with two noise reads instead of six, and one far away. Nothing new was built for it.

**3. The weapons' soft shadow has the biggest shader in the game for the least to show.** It's a dark, see-through picture, but its parent is lit glass, so every pixel of it works out light it then doesn't show: 2,726 steps. Counted: its twin without light, same picture, same parameters, takes **217** steps a pixel, 773 a point instead of 1,170, and one picture read instead of two. **This is built**, behind the switch `FlatShadowPictures`, off. What it can save is a part of see-through's 0.31 ms, more when many weapons fire. What the cloud can't see is whether it looks the same: lit glass takes a little colour from the sky and the sun, the twin is just dark. That needs the film.

**4. The discs cover more than anything else see-through.** They're cheap a pixel (223 steps, no light, no picture) but lie over each other on up to a third of the screen. Whether 20 discs are needed at once is a question for the effects, not for the material.

**5. Puffs, things and the crowd have holes, and the crowd and the things are heavy a point, not a pixel.** Holes mean a second small shader in the depth pass (130 steps) for a quarter of the screen. The crowd's 1,434 steps a point on 160,000 triangles, drawn again for every shadow and depth pass, is likely more than its pixels cost. Counts can't tell. The last run below can.

**The towers' joined paint is already the cheapest solid material here** (210 steps, 2 reads, 5% of the screen). Nothing to win.

## What's built, each behind its own switch, off

| Switch | What it does | Counted | Needs |
|---|---|---|---|
| `FlatShadowPictures` (F1: Light & shadows, "Weapons' soft shadows: drawn without light") | Draws the weapons' soft shadows with the twin without light | 217 steps a pixel instead of 2,726 | The weapons built again (`build_round.py`), which makes `MI_W_M_BurpShadow_Picture_Flat`. Without it the switch says so in the log and changes nothing |

And three tools:

- **`-SpeedMaterials`**, **`-SpeedMaterialPixels`**: the tables above, for any speed test moment.
- **`-SpeedSwap=<material>:<plain|hide|/Game/...>`**: one material, or several with `+`, is swapped everywhere while the game runs. A name fits a material or everything made from it. Works in a packaged game.
- **`Game/Tools/build_plain_water.py`**: builds `M_PlainWater`, Unreal's water with nothing of ours in it, for the first run. Nothing in the game wears it.

## Runs for the PC

In the packaged game, with the settings of the run that gave 9.04 ms, each with `-SpeedTest=merged_crowd` and its own `-SpeedTag`. Compare **the card's time**, not the frame rate: the swap looks through the pieces twice a second, which the processor notices a little.

Once before: run `build_plain_water.py` and `build_round.py` in the editor and package. Then a run with `-SpeedMaterials` and no swap, to see the PC's own names. If a name below isn't in that table, the piece wears a one-paint twin there, and that name goes into the swap instead.

| # | Add to the command | Proves | Can't tell apart |
|---|---|---|---|
| 0 | nothing | The base, twice, to know the noise | |
| 1 | `-SpeedSwap=M_Sea:/Game/Art/Materials/M_PlainWater` | What our own sea shader costs: waves, foam, glints and the moving points. The water passes stay | The pixel part from the moving points. The flat sea also has fewer steep triangles |
| 2 | `-SpeedSwap=M_Sea:plain` | The whole sea, with Unreal's water passes | It's what `StandInSimpleWater` shows, so one of the two is enough |
| 3 | `-SpeedOn=OneGround=1` | The lighter ground that's built | |
| 4 | `-SpeedSwap=M_Painted:plain` | The most any ground paint could win: no reads of ours at all | The plain paint reads four pictures of its own, so this is a little under the true ceiling |
| 5 | `-SpeedSwap=MI_W_M_BurpShadow_Picture:hide` | The most the soft shadows cost | |
| 6 | `-SpeedOn=FlatShadowPictures=1` | What the built switch wins. With run 5 it says how much is left | |
| 7 | `-SpeedSwap=M_Disc:hide` | What the discs cost | |
| 8 | `-SpeedSwap=M_Puff:plain` | What the puffs' holes and four reads cost. They become solid blobs | Holes from reads |
| 9 | `-SpeedSwap=M_Crowd:plain+M_Prop:plain` | What holes and moving points cost on the crowd and the things. They stand still and solid | Points from pixels, and the crowd from the things. Split the two names if it's worth it |

Runs 1, 3 and 6 are changes that could stay. The others are only for measuring, they look wrong on purpose.

For looks, `FlatShadowPictures` wants a film of 5 to 10 seconds with weapons firing over sand and over grass, the switch off and on.
