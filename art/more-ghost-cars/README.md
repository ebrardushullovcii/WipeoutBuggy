# Wipeout Buggy · Ghosts of the tow truck, the ice cream truck and the shopping cart

The three bed sheets that were missing for the ghost cars weapon. The buggy, the motorcycle and the monster truck have theirs in [`last-weapons`](../last-weapons/README.md#ghost-cars), and these work the same way: same skeleton, clip names, timing and cloth. Built with Blender in a cloud session, no downloaded models or generated images.

![The three new ghosts, with the finished monster truck ghost at the back on the right](renders/ghosts.jpg)

## The jokes

Every sheet is too short, has two eye holes cut by hand and carries the washing instructions, like the first three. New is one thing per car, so you can tell whose ghost it is:

- **Tow truck.** The crane lifts the sheet into a point. The dachshund from the kennel has walked over the clean laundry, in the same orange as on the truck.
- **Ice cream truck.** Eight scoops under a warm sheet are a bad idea. Every flavour soaks through and drips, in front and behind.
- **Shopping cart.** The sheet still has its price on. There is a −50% sticker on each side, and two times half price is free.

The paws, the melted ice cream and the stickers are this folder's own idea. They are separate meshes, so hiding them leaves a plain ghost.

| From the front | From behind | Close |
|---|---|---|
| ![Tow truck](renders/tow-truck.jpg) | ![Tow truck from behind](renders/tow-truck-back.jpg) | ![Paws](renders/tow-truck-paws.jpg) |
| ![Ice cream truck](renders/ice-cream-truck.jpg) | ![Ice cream truck from behind](renders/ice-cream-truck-back.jpg) | ![Melted scoops](renders/ice-cream-truck-scoops.jpg) |
| ![Shopping cart](renders/shopping-cart.jpg) | ![Shopping cart from behind](renders/shopping-cart-back.jpg) | ![Its face](renders/shopping-cart-face.jpg) |

## Pieces

One unit is one metre, Z is up, everything faces −Y, 24 fps.

| Car | Root | Meshes | Triangles | LOD1 | LOD2 |
|---|---|---|---:|---:|---:|
| Tow truck | `Ghost_TowTruck` | `GhostSheet_`, `GhostEyes_`, `GhostTag_`, `GhostPaws_TowTruck` | 7,149 | 2,469 | 782 |
| Ice cream truck | `Ghost_IceCreamTruck` | `GhostSheet_`, `GhostEyes_`, `GhostTag_`, `GhostStains_IceCreamTruck` | 8,901 | 3,170 | 1,132 |
| Shopping cart | `Ghost_ShoppingCart` | `GhostSheet_`, `GhostEyes_`, `GhostTag_`, `GhostPrice_ShoppingCart` | 7,379 | 2,562 | 828 |

- The first three have 3,794 to 6,453 triangles. The difference is the new thing on each sheet.
- `more-ghost-cars.blend` has everything, with the lighter versions hidden (`_LOD1`, `_LOD2`). The ghosts stand 5 m apart there, so you can see them all.
- `package.py` also writes `more-ghost-cars.glb`, `-lod1.glb` and `-lod2.glb`, with every ghost at 0, 0, 0. They are not in Git.
- **Materials and maps are those of `ghost-cars.blend`:** `M_Weapons6_Sheet_White`, `M_Weapons6_Paint`, `M_Weapons6_Glow` and, on the pegs and stickers, the same atlas. Reuse the ones the game already has.

## In the game

- **Origin:** where the car has its own, so put a ghost exactly where the car was.
- **Wheels:** show the car's own `Wheel_FL`, `Wheel_FR`, `Wheel_RL` and `Wheel_RR` underneath, in their lightest version, and nothing else of the car. They turn and steer as they did then. For the cart that means no `Fork_*`.
- **Three sheets:** give `M_Weapons6_Sheet_White` another map for the second and third ghost, `last-weapons/source/maps/Sheet_Roses.png` and `Sheet_Picnic.png`. Paws, ice cream and stickers stay as they are.
- **Bones:** `root`, `top`, `front`, `back`, `left`, `right`, as before. The clips fit each car, so use the ones from its own skeleton.
- **Baby ghosts** start at `Puff_Spot_TowTruck`, `Puff_Spot_IceCreamTruck` and `Puff_Spot_ShoppingCart`, about every half second. Mirror every second one to the other exhaust. `Ghost_Puff`, `Boo` and the ironing board are in `last-weapons`.
- **F1 menu:** worth a line that switches the ghosts' car, so all six can be compared without changing cars.

| Clip | Frames | What happens |
|---|---:|---|
| `Ghost_Appear` | 19 | The sheet comes down from above and lands on nothing |
| `Ghost_Drift` | 49 | Loop, while driving |
| `Ghost_Boo` | 17 | Rears up, hits on frame 6 |
| `Ghost_Vanish` | 21 | The sheet falls flat on the road. Hide the wheels on frame 1 and the sheet on the last one |

![Appear, drift, boo and vanish](renders/moves.jpg)
![The same ghosts in roses and picnic cloth](renders/sheets.jpg)
![Full, lighter and lightest, without distance to hide it](renders/levels.jpg)

## Checked

`verify.py` opens the finished files again:

- Bones, clips, clip lengths and the sheet's material are the same as on `Ghost_Buggy`.
- Weights add up, the loop closes, and all three GLBs match the `.blend` in every clip, with 0.000 m difference.
- The real wheels stay under the drifting sheet at rest, at full steering and at full travel up. As a counter-check, wheels moved 0.5 m outwards are found.

## Known limits

- The shopping cart is the weakest shape: under a sheet it's a box. The small wheels and the stickers have to say what it is.
- Seen very close, a few folds at the front hem of the cart cross each other. The first three have such folds too.
- The ice cream's vanilla is pale on the white sheet, and in bright sun from 15 m the other flavours fade a little too. On picnic cloth they stand out.
- Orange paws are harder to see on the roses.
- When a ghost boos, the sheet lifts off the wheels for a moment, as with the first three.
- Places for the ironing board on these three cars were not tested. Unreal is not tested either, and there are no collision shapes.

## Rebuild

Runs without a graphics card, with Blender as a Python module (`pip install bpy==5.3.1 pillow numpy`). Set `GPU=1` to use one for the pictures. From `source`:

```sh
python drape.py tow                # drops the cloth on the car, about a minute each
python drape.py icecream
python drape.py cart
python package.py                  # the .blend and three .glb files
python verify.py
python studio.py 1600              # close-ups. Names as in the file, SPP sets the samples
python coast.py ghosts 100 32      # the picture on the coast
python pictures.py                 # small JPGs for renders/
```

`cars.py` has the cloth for each car, `ghosts.py` the eyes, tags and the thing on each sheet, `look.py` makes quick check pictures. The simulation, the skeleton and the clips are read from `last-weapons`, and the cars from their own folders. Nothing there is changed. A new simulation can fall a little differently on another computer.
