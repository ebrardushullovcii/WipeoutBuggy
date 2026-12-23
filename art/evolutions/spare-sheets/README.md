# Spare Sheets

The mini evolution of the ghost cars. **Whoever gets scared gets a sheet too.** A sheet drops on him, he can't see a thing, and he runs off in his flip-flops and scares the others for you.

![The rose ghost goes BOO while the next one is just getting his sheet](renders/in-the-game.jpg)

![Level 5 on the left, Spare Sheets on the right](renders/level-5-and-spare-sheets.jpg)

![All six surfers of the crowd under the three sheets](renders/all-six.jpg)

On the car, the ironing ghost has been busy: next to him stands a pile of folded sheets with a sign, TAKE ONE!

## What's in the files

`spare-sheets.blend` has the models, `surfer-spare.blend` the surfer's clips. 1 unit = 1 m, Z up, front along −Y.

| Piece | What it is | Triangles | Lighter | Lightest |
|---|---|---:|---:|---:|
| `SpareSheet` | The sheet, on `Spare_Rig` with 10 bones | 2,899 | 984 | 288 |
| `SpareEyes` | Two holes, cut by hand, with eyes behind them | 380 | 128 | 38 |
| `SpareTag` | Washing instructions at the back | 208 | 69 | 19 |
| `FlipFlops` | All that's left of him in the end | 1,004 | 340 | 100 |
| `SheetStack` | On the ironing board: `Stack_1` to `Stack_9` and `Stack_Sign` | 2,992 | 1,064 | 362 |

- **`SpareGhost` has its origin where the surfer has his,** on the ground between the feet. Put it exactly where he stands, scale 1, and turn it the same way.
- **`SheetStack` has the same origin as `IroningBoard`** and hangs in the same place on the car.
- **Size:** about 2.1 m tall and 2.1 m wide with a surfer inside.
- **One sheet fits all six looks of the crowd.** It isn't made for the tower breaker.
- **Three sheets.** He gets the sheet of the ghost that scared him: `M_SpareSheets_White`, `M_SpareSheets_Roses` or `M_SpareSheets_Picnic`. All three share the same UVs, so only swap the material.
- For the word, use the finished `Boo` of the [ghost cars](../../last-weapons) at scale 0.4, about 2.7 m above the ground.

## Clips

24 frames a second. Clips with the same name on surfer and sheet belong together: **start both on the same frame.**

| Clip | Frames | On | What happens |
|---|---:|---|---|
| `Spare_Catch` | 25 | Both | Once. He jumps with fright, the sheet lands on him on frame 12, he looks left and right |
| `Spare_Run` | 13 | Both | Loop. Short, quick steps, fits about 2.5 m/s |
| `Spare_Boo` | 19 | Both | Once. Rears up, BOO on frame 6. Starts and ends in the first frame of the run |
| `Spare_Vanish` | 21 | Sheet | Once. Nobody home: the sheet falls flat |
| `Ironing_Loop`, `Ironing_Boo` | 73, 25 | Stack | Rocks along with the finished clips of the ironing ghost |

![Fright, sheet, run, BOO, gone](renders/one-spare-sheet.jpg)

## What the game has to do

1. **When it evolves,** attach `SheetStack` to the car. *(suggestion)* Hide the top sheet for every small ghost that's running, and show it again when he's gone.
2. **A ghost car scares a surfer.** Hide his surfboard, show `SpareGhost` in the ghost's cloth and play `Spare_Catch` on both. Not for tower breakers, bosses and surf vans.
3. **He runs to the nearest group** with `Spare_Run`. While he has the sheet, he attacks nothing.
4. **He reaches somebody.** Play `Spare_Boo` with a small `Boo` on frame 6. Whoever is close gets scared and hurt, like from a ghost car, and plays `Surfer_Spooked`. **They don't get a sheet,** so it ends.
5. **After at most 6 seconds it's over,** then the 6 seconds of rest from [weapon-evolutions.md](../../../docs/weapon-evolutions.md) count. If he still has health, let the sheet blow away: play `Spare_Vanish` a step behind him, and he's a dizzy surfer again.
6. **If he's beaten under the sheet,** hide the surfer on frame 1 of `Spare_Vanish`, hide the sheet on the last frame and leave `FlipFlops` lying there for about 2 seconds.

**In the F1 menu:** evolve the ghost cars, give the nearest surfer a sheet now, choose the sheet, and set seconds under the sheet, running speed, how far a BOO reaches and how many small ghosts there can be at once.

**Still needed in shared files:** a sound for the sheet landing (a flap) and a higher, squeakier BOO. The icon is in [icons](icons).

## Close-ups

| | |
|---|---|
| ![BOO](renders/boo.jpg) | ![Running](renders/run.jpg) |
| ![The sheet comes down](renders/catch.jpg) | ![Eyes](renders/eyes.jpg) |
| ![Feet](renders/feet.jpg) | ![Flip-flops](renders/flip-flops.jpg) |
| ![TAKE ONE!](renders/take-one.jpg) | ![Full, lighter and lightest, without the surfer](renders/levels.jpg) |

## Checked

`check.py`: all clips are there, loops close, weights add up, and the three `.glb` files match the `.blend` after importing them again, with at most 2 cm difference in the cloth. None of the six surfers pokes through the sheet in `Spare_Run` and `Spare_Boo`. In `Spare_Catch`, one sticks out by 8 mm for a moment.

## Known limits

- **Not tested in Unreal.** There are no collision shapes, and the cloth moves with bones only, without a simulation.
- **The pile was not tested against other weapons** in the neighbouring places on the car. It stands on the free end of the ironing board and reaches 1.24 m, where the ghost with his cap reaches 1.06 m.
- `FlipFlops` always have the same colours, whoever wore them.
- A white small ghost in front of a white ghost car is hard to tell apart. The roses and the picnic cloth are much clearer.

## Rebuild

Runs without a graphics card, with Blender as a Python module (`pip install bpy==5.3.1 pillow numpy`). From `source`:

```sh
python ../../day-out/source/paint.py   # the signs of both evolutions
python drape.py                        # drops a cloth over all six surfers
python package.py                      # spare-sheets.blend and three .glb files
python surfers.py                      # surfer-spare.blend and .glb
python check.py
python studio.py 1600                  # close-ups. Names as in the file, SPP sets the samples
python scene.py 100 64                 # the picture in the game
python ../../day-out/source/pictures.py  # small JPGs for renders/ of both
```

`spare_sheets.py` has the models, `ghost_pose.py` how a surfer moves under a sheet. The tools are in `../../day-out/source`. The scripts read `last-weapons`, `hero-buggy`, `surfers` and `map-coast`, and never change them.
