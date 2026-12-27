# Boxes for models that move

Bosses, enemies, weapons, animals and merged towers move on the graphics card: their paint bends every point with its bones. Unreal only knows the box around the model at rest. This page says why that made things disappear, what the game does about it, and how to check it.

## What went wrong

With `r.InstanceCulling.OcclusionCull 1` (F1 > Engine & picture > "Who skips hidden things" > "The card alone", the normal setting since version 11), the card leaves out every model whose box is behind something. By itself it uses the box at rest and doesn't know `BoundsScale`. A whale that hangs 44 m above its box is gone as soon as the box is behind a hill.

Pictures from the cloud show it for the whale and for the Shark Rider in the jump of his entrance: a wall in front of the box alone, everything else the same. With the old boxes both are gone, with the new ones both are there.

Two things decide whether it happens:

- **The pool needs more than one place.** Unreal doesn't check a model that is alone in its pool. Pools for enemies and bosses start with 4 or more places, so a boss can disappear even when he's alone. Pools for weapons start with one, so it takes two whales at once.
- **What's in front has to reach well past the box.** The check is coarse, and the bigger the box looks on the screen, the more room it needs.

The card uses the same box to leave out what's outside the picture, whatever that setting says. So large moves could also vanish at the edge of the screen before.

## What the game does now

`Content/Data/move_boxes.csv` has a box for each moving model that holds all of its moves. All of them go through `UPooledMeshComponent`, which hands that box to the card. No model needs a new import.

**A model that moves in its paint and isn't in the table, or has changed since, is always drawn.** So a forgotten measurement costs a little speed, and nothing disappears.

F1 > What costs speed > "Moving models have a box that holds all of their moves" switches back to the box at rest, to compare.

## Measuring and checking

`Build.ps1 -Package` measures all models by itself. By hand, with Unreal Editor and any map:

| | |
|---|---|
| `-game -unattended -nosplash -nosound -nullrhi -MoveBoxes=Write` | Measures every point of every moving model in every frame of its moves and writes the table. Run it after an import. About 35 s for 1,609 models |
| `-game -unattended -nosplash -nosound -nullrhi -MoveBoxes` | Measures again and compares. Exit code 1 and the names if a model sticks out of its box, has changed, or isn't in the table |

`Saved/MoveBoxes/how-far.csv` then lists how far each model goes, with the move and the frame.

New lists of moves need no code. The tool reads every file in `Content/Data` that has "clips" next to a "mesh". The table isn't in Git, because the models aren't either.

## Which models go far

Measured on 26 December with the content of 24 December. For pictures: put a hill in front of the box and leave the model above it in view.

| Model | Move | Frame of the move | The body is this high | Its old box ended at |
|---|---|---|---|---|
| Whale, bouncy whale | `Whale_Drop`, `Bouncy_Drop` | 0 | 44 to 52 m | 11 m |
| Mothership | `Mothership_Leave` | 40 of 41 | 50 to 70 m | 16 m |
| Mega Bass | `Bass_Drop` | 0 | 26 to 32 m | 5 m |
| Dino boots | `Boots_Leave` | 48 of 49 | 15 to 21 m | 4 m |
| Captain | `Entrance` | 0 | 13 to 23 m | 10 m |
| Shark Rider | `Entrance` | 32 | 6 to 17 m | 9 m |
| Storm cat | `Storm_Pounce` | 21 | 5 to 12 m | 9 m |

The other bosses mostly stay near their box while they walk and attack. In their `Wipeout`, single parts fly up to 61 m (Lord Thermidor), 38 m (Captain) and 23 m (Planet Gouda). Of the merged towers, the Frankenfridge goes furthest: 27 m in its attack, but only with a small part of it.

## Does anything still vanish?

One command takes every pair of pictures, without placing a camera. On a computer with a graphics card, from the folder with `Game`:

`UnrealEditor-Cmd.exe Game/WipeoutBuggy.uproject /Game/Maps/Redwater -game -unattended -nosplash -nosound -RenderOffscreen -windowed -ResX=1280 -ResY=720 -benchmark -UseFixedTimeStep -FPS=30 -HiddenTest`

It puts the first six rows of the table above behind a wall that covers the whole box at rest, two of each, and the two bosses alone too. `Saved/HiddenTest` then has one picture for each row and `result.txt`. From left to right:

1. Unreal asks the card, as before version 11.
2. The card alone, with the boxes of today. **This one has to look like the first.**
3. The card alone, with the box at rest.
4. The control: the same as the third, box at rest included, but the card doesn't check what is hidden. **The model has to be back.** Otherwise something else took it away in the third picture, such as its other box or a lighter version.

| In `result.txt` | |
|---|---|
| `ok` | Proven: the model is there in the second picture, gone in the third and back in the fourth. So the card's check hides its old box and leaves the new one alone |
| `not hidden` | It's there in all four. Nothing vanishes, but the row doesn't prove the new box, because the card didn't hide the old one either |
| `NO CONTROL` | It isn't back in the fourth picture, so the third says nothing about the card's check |
| `VANISHES` | It's missing in the second picture. The card alone must not be the normal setting then |
| `NOT SEEN` | It isn't in the first picture either, so the row says nothing |

Each line also has the dots that show the model in all four pictures, which of the three wall heights it was, and the name of its picture. **Every row counts for its own model only.**

Only the dots above the wall count, because the wall's own grain looks different in every picture. Exit code 0, in the packed game too: all nine rows are `ok`. 1: something vanished. 2: at least one row isn't proven, or a model is missing. The last line then says how many are.

**On the owner's PC all nine rows are `ok`** (version 10, RTX 4060, 26 December, exit code 0). Dots that show the model:

| Model | Asked | Card alone | Card alone, old box |
|---|---:|---:|---:|
| Whale, two | 7,606 | 7,608 | 266 |
| Bouncy whale, two | 7,584 | 7,604 | 0 |
| Mothership, two | 6,208 | 6,224 | 0 |
| Mega Bass, two | 5,735 | 5,715 | 20 |
| Dino boots, two | 23,113 | 23,150 | 5 |
| Captain, two | 12,356 | 12,411 | 159 |
| Captain, alone | 8,674 | 8,765 | 170 |
| Shark Rider, two | 28,140 | 28,306 | 97 |
| Shark Rider, alone | 13,393 | 13,453 | 86 |

So the card alone is the normal setting since version 11. Run the test again after changing boxes, models or Unreal.

On the cloud's software card, at 480 x 270 in Redwater, only both whales are `ok` and the other seven rows are `not hidden`.

## Lighter versions stay where they were

The card also decides by this box from which distance it draws a lighter version of a model: the longer the box, the later. With a box twice as long, a weapon, boss or merged tower would only get lighter at twice the distance. So `PooledMeshProxy.cpp` raises the sizes at which the card changes versions by the same factor. Unreal's own choice, of which versions a pool needs at all, still uses the box at rest.

Pictures from the cloud with 12 whales, 12 motherships and 12 Shark Riders, from 30 m to 1.8 km away: without this, most of the whales and motherships in the nearer half were drawn in a heavier version. With it, one of the 36 differs. The middle of the box moves too, and the card measures the distance from there, so a model can still change a little earlier or later.

Two things stay as they are:

- **Models without a measured box** are 2 km long for the card, and Unreal only stores these sizes up to 8. Up close the card draws the heaviest version that the pool needs, far away the lightest. Measuring them solves it.
- **Shadows** on High and above use the box to find out which parts of the shadow map a model touches. A bigger box can touch more of them, see below.

## What it costs

Bigger boxes hide less. The median model's box is about twice as long as before, a surfer's went from 2 m to 8 m because his falls count too. Measured on the owner's PC on 26 December while Unreal still asked the card, it costs nothing that shows. The time of the graphics card, with the new boxes against the old ones:

| 35 towers | Six merged weapons | 700 surfers | Dam, full wave |
|---|---|---|---|
| -0.03 ms | +0.08 ms | -0.04 ms | +0.03 ms |

The average frame rate moved by 1.3 at most. Shadows cost 0.01 to 0.04 ms on High and nothing on Ultra. So the boxes stay on, whoever skips hidden things.

With the card alone, the normal setting now, it isn't measured yet: `-SpeedTest=towers_35+merged_crowd+crowd_700 -SpeedCompare=MoveBoxes`.

## Not covered

- **Tower skins** (`TowerSkin.cpp`) don't go through the pools. Their boxes already got bigger when they were made, see `TowerSkinTools.cpp`.
- **Gulls and plants** move by less than a metre or two and keep their boxes.
