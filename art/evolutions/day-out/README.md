# Day Out

The mini evolution of the roof tower. **The babies get out.** They let go of the car, land on their nappies, stand in the grass with their own bottle, shoot, and toddle home.

![Three babies are out: one at work, one on a break, one on the way home](renders/in-the-game.jpg)

![Level 5 on the left, Day Out on the right, at the size they have in the game](renders/level-5-and-day-out.jpg)

![All nine babies](renders/all-nine.jpg)

A day out needs equipment, so each baby has booties, a bottle, a yellow duck as a backpack and a DAY OUT! flag on a spring. On the empty seat hangs a new sign: BACK AFTER LUNCH.

## What's in the file

`day-out.blend`, 1 unit = 1 m, Z up, front along −Y.

| Piece | What it is | Triangles | Lighter | Lightest |
|---|---|---:|---:|---:|
| `Day_<Baby>_Rig`, `Day_<Baby>` | One baby with everything it carries, 25 bones | 10,386 to 11,931 | 3,518 to 4,044 | 1,034 to 1,191 |
| `Day_Shot_<Baby>` | Empty at its mouth. Shots start here | | | |
| `Seat_Back`, `Sign_Back` | The sign for the empty seat | 28 | 26 | 26 |

- **Babies:** `Riptide`, `BrainFreeze`, `Gusto`, `Livewire`, `BigPhony`, `Kicker`, `Glare`, `Gurgle` and `Whistler`. Heads, faces, bibs and belts are the ones of the finished babies.
- **Whistler's baby** can't hold a bottle with his flippers, so he gets arms with water wings here. His tail flippers are his shoes.
- **Origin:** on the ground between the feet.
- **Size:** 0.85 m tall in the file, 1.22 m with the flag. **Use scale 1.7 in the game:** 1.45 m tall and 2.1 m with the flag. Any smaller and nobody sees them from the driver's seat. Don't go much larger, because the giant babies belong to the ghost army.
- **Materials:** `M_Weapons6_Paint` and `M_Weapons6_Glass` from [last-weapons](../../last-weapons), `M_Babies_Paint` with the map from [tower-baby-whistler](../../tower-baby-whistler), which fits all three youngest babies, and one new small one, `M_DayOut_Signs`.
- **Shots:** the finished `Shot_…` of [last-weapons](../../last-weapons), [tower-babies](../../tower-babies) and [tower-baby-whistler](../../tower-baby-whistler). Nothing new.

## Clips

24 frames a second. All nine have the same clips. Loops end on a copy of their first frame.

| Clip | Frames | What happens |
|---|---:|---|
| `Day_Climb` | 25 | Loop. Climbs down the car backwards, facing it. The game moves it down |
| `Day_Hop` | 41 | Once. Lets go, lands on the nappy on frame 11, bounces, gets up and takes the bottle out of the duck |
| `Day_Stand` | 73 | Loop. Looks around, drinks, hiccups |
| `Day_Fire` | 19 | Once. The shot leaves on frame 6 |
| `Day_Walk` | 13 | Loop. Moves 0.40 m a loop at scale 1. **At scale 1.7 that's 1.36 m/s** |
| `Day_Up` | 25 | Loop. Both arms up: carry me |

![Climbing, landing, bottle, break, shot, walking home, arms up](renders/one-day-out.jpg)

## What the game has to do

1. **When it evolves,** nothing on the car changes yet. Both seats of level 5 stay.
2. **One baby gets out at a time.** Hide the baby in the seat, swap `Sign_Plate` for `Sign_Back` and place `Day_<Baby>_Rig` at the seat, with its back to the outside of the car. Grow it from scale 1 to 1.7 on the way down, about half a second with `Day_Climb`.
3. **It lets go.** Play `Day_Hop` where it lands. From now on it stays at that spot in the world.
4. **It works for 15 seconds.** Turn it to the target, and play `Day_Fire` for each shot and `Day_Stand` in between. Values and shot are those of the tower it copies, at the level 5 interval of 1.2 s.
5. **Up to three stand outside.** *(suggestion)* A new one every 5 seconds gives exactly three. There are only two seats, so let the third come out of a seat whose sign is already hanging. Nobody counts, and it's funnier.
6. **Then it toddles home** with `Day_Walk`. It never catches a moving car, so after about 3 seconds, or 2 m from the car, play `Day_Up`, let it shrink to 1 while it flies to the seat, and swap the sign back.
7. **Surfers walk around the babies** and don't attack them. They think they're sweet, so `Surfer_Aww` and `Breaker_Coochie` fit here too.

**In the F1 menu:** evolve the roof tower, choose the baby, send one out now, bring them all home, and set scale, seconds outside, how many stand outside and walking speed.

**Still needed in shared files:** a sound for the landing (a short squeak), for the toddling and for "carry me". The icon is in [icons](icons).

## Close-ups

| | |
|---|---|
| ![Riptide's baby](renders/riptide.jpg) | ![Gurgle's baby shoots](renders/gurgle-fires.jpg) |
| ![Glare's baby walks home](renders/glare-walks.jpg) | ![The duck backpack](renders/duck.jpg) |
| ![Whistler's baby](renders/whistler.jpg) | ![Face and bottle](renders/face-and-bottle.jpg) |
| ![Booties](renders/booties.jpg) | ![The empty seat](renders/back-after-lunch.jpg) |

![Full, lighter and lightest](renders/levels.jpg)

## Checked

`check.py`: all clips are there, loops close, weights add up, no foot sinks into the ground, and the three `.glb` files match the `.blend` after importing them again, with 0.000 m difference.

## Known limits

- **Not tested in Unreal.** There are no collision shapes.
- **The way down from the seat is up to the game.** `Day_Climb` moves arms and legs in place. The hands don't hold on to a real part of the car, because the seat can be in ten different places.
- From far behind the car you mostly see the flag, the duck and the nappy. The faces only show when a baby turns around.
- The feet stay flat on uneven ground.

## Rebuild

Runs without a graphics card, with Blender as a Python module (`pip install bpy==5.3.1 pillow numpy`). From `source`:

```sh
python paint.py                    # the signs of both evolutions
python package.py                  # the .blend and three .glb files
python check.py
python studio.py 1600              # close-ups. Names as in the file, SPP sets the samples
python scene.py 100 64             # the picture in the game
python pictures.py                 # small JPGs for renders/
```

`day_out.py` has the model and the clips. `base.py` loads the tools of `last-weapons`, and Spare Sheets uses it too. A new baby needs a line in `BABIES`, and its feet have to be where the others have theirs. The scripts read `last-weapons`, `tower-babies`, `tower-baby-whistler`, `hero-buggy`, `surfers`, `water-cannon` and `map-coast`, and never change them.
