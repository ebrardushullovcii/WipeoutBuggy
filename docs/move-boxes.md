# Boxes for models that move

Bosses, enemies, weapons, animals and merged towers move on the graphics card: their paint bends every point with its bones. Unreal only knows the box around the model at rest. This page says why that made things disappear, what the game does about it, and how to check it.

## What went wrong

With `r.InstanceCulling.OcclusionCull 1` (F1 > Engine & picture > "Who skips hidden things" > "Card alone"), the card leaves out every model whose box is behind something. It uses the box at rest and doesn't know `BoundsScale`. A whale that hangs 44 m above its box is gone as soon as the box is behind a hill.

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

## Lighter versions stay where they were

The card also decides by this box from which distance it draws a lighter version of a model: the longer the box, the later. With a box twice as long, a weapon, boss or merged tower would only get lighter at twice the distance. So `PooledMeshProxy.cpp` raises the sizes at which the card changes versions by the same factor. Unreal's own choice, of which versions a pool needs at all, still uses the box at rest.

Pictures from the cloud with 12 whales, 12 motherships and 12 Shark Riders, from 30 m to 1.8 km away: without this, most of the whales and motherships in the nearer half were drawn in a heavier version. With it, one of the 36 differs. The middle of the box moves too, and the card measures the distance from there, so a model can still change a little earlier or later.

Two things stay as they are:

- **Models without a measured box** are 2 km long for the card, and Unreal only stores these sizes up to 8. Up close the card draws the heaviest version that the pool needs, far away the lightest. Measuring them solves it.
- **Shadows** on High and above use the box to find out which parts of the shadow map a model touches. A bigger box can touch more of them. That isn't measured.

## What it costs

Bigger boxes hide less. The median model's box is about twice as long as before, a surfer's went from 2 m to 8 m because his falls count too. In frames per second that isn't measured yet, because the cloud has no graphics card. On the PC:

`-SpeedTest=towers_35+merged_crowd+crowd_700 -SpeedOn=OccNoneSync=1 -SpeedCompare=MoveBoxes`

## Not covered

- **Tower skins** (`TowerSkin.cpp`) don't go through the pools. Their boxes already got bigger when they were made, see `TowerSkinTools.cpp`.
- **Gulls and plants** move by less than a metre or two and keep their boxes.
