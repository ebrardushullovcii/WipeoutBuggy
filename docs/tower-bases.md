# Bases for towers on slopes, in the game

A tower on a slope used to stand on a plain block. Now it stands on the base of its map: a jetty on the coast, a harbour wall in Redwater, a small dam at the giant dam. The models are in [art/tower-bases](../art/tower-bases).

**Nothing here has been compiled, imported or played yet.** It was written on a machine without Unreal. The new C++ was checked with Clang against hand-written stand-ins for the engine and for our own headers. That finds typing errors, not wrong engine calls. The model export did run.

## Switch it on

The code is for the branch `next`, written at `c2bc8fe` on 23 December. Both patches also apply cleanly at `4526347`, later that evening.

1. **Get the models:** the folder `art/tower-bases` from this branch.
2. **Apply the first patch.** The second one, for merged towers, is optional and goes on top.
   ```
   git -c core.autocrlf=false apply --3way --ignore-whitespace docs/tower-bases/1-bases.patch
   git -c core.autocrlf=false apply --3way --ignore-whitespace docs/tower-bases/2-wide.patch
   ```
3. **Build:** `Game\Tools\Build.ps1`
4. **Import the models:** `Game\Tools\Import-Bases.ps1`. `Import-Art.ps1` has to have run once before. The export needs Blender. On a computer without it, run `python Game/Tools/export_bases.py -- art Game/ArtCache/bases` somewhere else with Blender 5.3 as a Python module, copy that folder over, and use `-Step import`.
5. **Look at it:** press F1, open the page Building and choose "Build a freezer on the steepest place around the car".

Without step 4 everything still works. Towers on a slope then keep the plain block, and the F1 menu says that the model isn't there yet.

## What the first patch does

| File | What |
|---|---|
| `TowerBase.h`, `TowerBase.cpp` | New. Picks the base of the map, or the plain block when there's no model |
| `TowerActor.cpp`, `TowerActor.h` | `SetBase()` takes the place of the block in `Build()`. The F1 menu can call it again at any time |
| `BuildRules.cpp` | Lifts a tower on a slope by 12 cm, so no grass comes through the floor. The F1 lines |
| `export_bases.py`, `build_bases.py`, `Import-Bases.ps1` | New. The import |
| `docs/how-to-run.md` | The F1 page and the import script |

- **Which way it looks:** the side with the lifebuoy, the gauge or the pipe turns downhill, in steps of 90°. The tower itself still looks at the road.
- **How deep it goes:** 6.2 m. If the ground is further down, the base gets stretched, so it never floats. That only happens when "How uneven the ground may be" is above 5.7 m.
- **What stops the car:** a full block with cut corners, also between the posts of the jetty.
- **Saved rounds** keep working. Towers from an older save get the new base, without the 12 cm.
- **Kicker's ramp** still has none, because it needs level ground.
- **Whistler** isn't lifted, because cars drive through him. Where he stands lower than the highest ground, his base does too.

### In the F1 menu, page Building

| Line | At first | When it works |
|---|---|---|
| Under towers on a slope: this map's own, the coast's, Redwater's, the dam's, or a plain block | This map's own | At once, for all towers |
| They stand above the ground by | 12 cm | From the next tower on |
| One wide base under merged towers (second patch) | On | From the next merge on |
| Build a freezer on the steepest place around the car | | Looks up to 60 m around the car and gives you the XP for it |

## What the second patch does

Until now a merged tower on a slope stood as low as the lower one of its two halves. The higher half's base stuck out of the floor, and the model could end up inside the hill. With the patch, one base of 30 × 12 m goes under the whole model, and the bases of the two halves disappear until it's taken apart again.

- **When:** one of the two has a base, and the ground under the 30 × 12 m is more than 60 cm uneven. Otherwise everything is as before.
- **How high:** 12 cm above the highest ground under it.
- **How deep it has to be,** measured at 4,000 random pairs on each map that the game would allow: 6.2 m is enough for 96% on the coast, 95% in Redwater and 98% at the dam. The rest get stretched.
- **Seven of them have a sign or something else that sticks out,** so their base is moved or stretched to reach under it. Wacky Walter's gets the longest, 39 m. The numbers are in `FootprintOf()` in `TowerBase.cpp`, measured on the models.
- **Go With The Flow and Good Coach, Bad Coach** aren't in the list yet, because they aren't in `merged_towers.csv` yet either. They'd get the plain 30 × 12 m.
- **Flume of Doom** never gets one, because nobody could reach the ramp up there.
- **Without the wide models** it's a wide plain block.

## What's weak

- **You can't drive through a merged tower on a wide base** from below. Uphill the edge is 12 cm high, so from there it may work.
- **Surfers go around towers and bases** when they roam freely. Where there's no room beside one, they still walk through. The F1 line "Surfers go around towers" switches it off.
- **Merged towers on steep ground:** now that the ground may be 5 m uneven, about 4 in 10 pairs on the coast and at the dam and half of them in Redwater need a base deeper than 6.2 m, so it gets stretched. For 1 in 20 it's 10 m or more.
- **The numbers for the lift and the 60 cm** are guesses.
- **How fast it draws** with 35 towers on slopes isn't measured. Every base is one mesh with two to four materials and two lighter versions.
