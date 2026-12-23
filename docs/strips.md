# Playing the picture strips

The 32 strips in [`art/effects`](../art/effects) (splashes, spray, mud, sand, fire, smoke, lightning) can now play in the game. One line of code shows one.

**Never compiled in Unreal and not seen in the game yet.** The code was checked with a normal compiler and a stand-in for the engine, and its math with tests: strips stand where they should, mirror and turn the right way, and end on time.

## Hooking it up

1. Merge this. The new files change nothing you can see: without imported pictures the little balls stay.
2. Apply the changes to the existing files:

   ```
   git -c core.autocrlf=false apply --3way --ignore-whitespace docs/strips/hooks.patch
   ```

3. `.\Import-Art.ps1 -Only effects`, then `.\Build.ps1`. The import needs no Blender, only Python with Pillow.
4. Delete `docs/strips/hooks.patch`.

| File | What the patch changes |
|---|---|
| `BuggyPawn.h`, `BuggyPawn.cpp` | Wheels in water, sand and mud. The car hitting water. The strips load when the car does |
| `FxField.cpp` | `Splash` plays strips. So everything that already calls it has them: the water cannon, jets, sharks, surfers who get hit, waves that roll by |
| `ArsenalWeapons.cpp` | The personal wave breaks where it ends |
| `Import-Art.ps1`, `build_content.py` | `-Only effects`, and part of a full import |
| `DefaultGame.ini` | The packaged game takes the pictures along, because only their names are in the code |
| `docs/how-to-run.md` | The two F1 pages and the new import |

## One line

```cpp
#include "FxStrips.h"

AFxStrips::Play(this, { "Water_Splash", At });
AFxStrips::Play(this, { "Water_Splash", At, 1.2f, "Slush" });                     // size, color
AFxStrips::Play(this, FStrip("Mud_Kick", At, 0.3f).Picture(0).Toward(Right));     // which look, thrown to which side
AFxStrips::Play(this, FStrip("Flame", At).Lasting(5.f).Mirrored());               // loops for 5 seconds
AFxStrips::Hold(this, FStrip("Flame_Jet", Pipe, 0.5f, "BlueFire").Toward(Back), Clock); // only this frame, so call it on every one
AFxStrips::Line(this, { "Bolt_Link", From, 1.f, "Teal" }, To, Clock);             // between two points, only this frame
```

Without a look it picks any, and it mirrors by chance where that looks right. There's also `Moving`, `Growing`, `Later`, `Faded`, `Faster`, and `Tinted` for a color that isn't in the table. Every strip fits in the same line: it stands, lies flat, faces the camera or follows a line on its own, as its row in the table says.

[`StripFx.h`](../Game/Source/WipeoutBuggy/StripFx.h) has a few put together: `Strike`, `Explode`, `Burn`, `Bolt` and `Boost`. Nothing in the game calls those yet, only the F1 menu.

## The tables

- [`data/strips.csv`](../data/strips.csv): one row per strip, wet and dry together. Their scripts write it, so don't change it by hand, except for `Paint`, its own color. The scripts keep that.
- [`data/strip_paints.csv`](../data/strip_paints.csv): 28 sets of colors. Main and Bright are as on screen, Shade multiplies the main color, and Glow is light that is only added: 1 for lightning, 0 for water, fog and smoke.

A new strip needs its picture, its row and the import. No code.

## How it draws

- **One draw call for each sheet that plays**, no matter how many of it. All share one material, `M_Strip`, and the colors belong to each single picture, so blue and orange flames are one call too.
- **Order:** first what lies on the ground, then hard edges, then soft ones. Within a sheet the far ones go first. Two different sheets of the same kind can still be drawn in the wrong order.
- **Import:** `bake_effects.py` turns the PNGs into TGA first. Unreal may fill the see-through pixels of a PNG with colors from next to them, and lightning keeps its glow there.

## Keeping it fast, and the road free

| Limit | Now | What it does |
|---|---|---|
| How many at once | 160 | After that, those closest to their end make room |
| How tall on the road ahead | 40% of the screen | Bigger ones shrink. To the side they may be as tall as they want |
| How much of the screen all may cover | 150%, overlaps count twice | After that no new ones start. This is what costs time on the graphics card |
| Distance | 140 m | Nothing starts beyond it. A splash is a few pixels there |

All but the last are in the F1 menu. The spray of the wheels, jets and bolts are drawn for one frame at a time and don't count toward the 160.

In the stand-in, 160 strips of all 32 kinds took under half a millisecond of the processor per frame, in a build made for finding mistakes. What the graphics card needs can only be measured in the game.

## What to look at first

1. F1, Every strip: does each one stand on the ground, the right way up, with the look you know from the [films](../art/effects/wet/README.md)?
2. F1, Strips, "One splash": the balls on the left and a strip on the right.
3. Drive through the river, the beach and mud. Are the sprays at the wheels on the right side, and is the car still in sight?
4. Wave 15 with a few water cannons, with "Splashes, sand and mud are made of" on balls and then on strips. Compare the frame times, and look at the line "50 splashes".

If a strip is upside down or mirrored, look at `Spot` in `build_effects.py`. If it stands in the wrong place, look at `AFxStrips::Place`.

## Not in it

- Dust on dirt roads and in grass, splashes of heat, and the balls of a shot while it flies stay as they were.
- Lightning, fire and smoke still look like before on towers and weapons. They are ready to use, but each one needs its line of code.
- `Clear`, which makes thin water see-through, has no slider. It's in the material and stands at 0.
