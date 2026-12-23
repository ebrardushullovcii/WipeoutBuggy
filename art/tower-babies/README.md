# Wipeout Buggy · Glare's and Gurgle's babies

Two more babies for the roof tower, the car weapon that puts a mini version of one of your towers in a child seat. They sit in the same seat as the first six in [`last-weapons`](../last-weapons/README.md#roof-tower), with the same skeleton, clips and timing. Built with Blender in a cloud session, no downloaded models or generated images.

![Both babies on the buggy, next to the finished Riptide on the right](renders/next-to-riptide.jpg)
![At work on the rear wing, with their parents watching](renders/babies.jpg)

## The jokes

- **Glare's baby** has inherited the eye, the lashes and grandmother's eyebrows. The sign by her mother's door counts the days since her last blink. The bib counts the days since the last nap, and it's nine. Before every shot the eye narrows, then somebody gets a bright idea: a light bulb. The copper roof makes a fine propeller beanie.
- **Gurgle's baby** is a potty, of course. It has a crown, a monocle, one tooth (gold), lion's paws with pink beans and a cistern of its own. The chain with the rubber duck pulls itself, the lid flies open, out comes a loo roll, and the lid claps with laughter. The bib says I DID IT!

| | | |
|---|---|---|
| ![Glare's baby](renders/glare.jpg) | ![The eye](renders/glare-eye.jpg) | ![Fire](renders/glare-fires.jpg) |
| ![Gurgle's baby](renders/gurgle.jpg) | ![The face](renders/gurgle-face.jpg) | ![Fire](renders/gurgle-fires.jpg) |

![A light bulb and a loo roll](renders/shots.jpg)

## Pieces

One unit is one metre, Z is up, everything faces −Y, 24 fps.

| Tower | Baby | Shot |
|---|---|---|
| Lighthouse | `Baby_Glare` | `Shot_Glare`, a light bulb with its filament bent into a heart |
| Whirlpool | `Baby_Gurgle` | `Shot_Gurgle`, a loo roll with a crown on every sheet |

| Piece | Size, x × y × z | Triangles | LOD1 | LOD2 |
|---|---|---:|---:|---:|
| `Baby_Glare` | 0.40 × 0.51 × 0.75 m | 5,941 | 2,006 | 583 |
| `Baby_Gurgle` | 0.36 × 0.55 × 0.71 m | 6,499 | 2,177 | 627 |
| `Shot_Glare` | 0.60 × 0.45 × 0.60 m | 624 | 212 | 54 |
| `Shot_Gurgle` | 0.24 × 0.65 × 0.27 m | 638 | 215 | 61 |

The size of a baby is the space it needs in both clips, with the pacifier flying. The first six have 5,378 to 5,892 triangles, and the limit in their check is 6,500.

- `tower-babies.blend` has both babies, both shots and the lighter versions (`_LOD1`, `_LOD2`, hidden). Gurgle's baby stands 0.8 m to the side there, so you can see both. The child seat in it is a copy from `last-weapons`, only to look at.
- `package.py` also writes `tower-babies.glb`, `-lod1.glb` and `-lod2.glb`, without the seat and with every baby at 0, 0, 0. They are not in Git.
- **Materials:** `M_Babies_Paint` and `M_Babies_Glow` (the same map, also as light, only for the bulb). Both use one 1024 colour map and one 1024 roughness/metal map in `source/maps/`. Green is roughness, blue is metal. The lower quarter is empty, enough for one more baby.

## In the game

- Parent `Baby_Glare_Rig` or `Baby_Gurgle_Rig` to `BabySeat` at 0, 0, 0 and hide the other babies. Places on the car, seat parts per level and twins work as described in [`last-weapons`](../last-weapons/README.md#roof-tower).
- **Skeleton:** the same 14 bones at the same rest positions as `Baby_Riptide`, checked by `verify.py`.

| Clip | Frames | What happens |
|---|---:|---|
| `Baby_Suck` | 73 | Loop. Glare stares at one thing, then the next, and the head follows a moment later. It never shuts the eye. Gurgle looks down on everybody |
| `Baby_Fire` | 19 | The shot is on frame 6. Same length as the first six |
| `Shot_Fly` | 13 | Loop, in place, one turn around the flight direction |

- Shots leave at `Shot_Spot_Glare` and `Shot_Spot_Gurgle` and point along −Y. Scale: Radius ÷ 2.5.
- **Turning the head** up to 40° each way works as before. Some bones have another job here: `jaw` is Glare's iris and Gurgle's bowl, `hair` is Gurgle's whole lid, `spin` is the propeller and the chain.
- **Hits,** as a suggestion: the bulb sets surfers on fire like the big Glare (`GL_FX_Burn`, sound `lighthouse_burn`). The loo roll opens a small whirlpool (`X_Whirl_…` from `whirlpool-tower`, scaled by Radius ÷ 5).
- **Ghost army:** the prams take them like any other baby, on the bone `seat` with `Baby_Suck`.

![Full, lighter and lightest](renders/levels.jpg)

## Checked

- `verify.py`: bones and clips match the first six, weights add up, loops close, and all three GLBs match the `.blend` after importing them again, with 0.000 m difference.
- `clearance.py` compares them with the first six in both clips, with the head straight and turned 40° each way: on the seat, as twins and in all ten places on the buggy with Nana in her seat. Twins never touch.

| Touches | First six | Glare | Gurgle |
|---|---|---|---|
| Milk bottle, level 3 | All six, in some poses | In some poses | In some poses |
| Crown on the seat, level 4 | Nobody | Nobody | When the head is thrown back or turned |
| Rear wing, middle | Two of them, as twins or when firing | Never | A little, as a twin or when firing |
| Rear fenders | All six | Yes | Yes |
| The other seven places | Nobody | Never | Never |

## Known limits

- The other car weapons next to the seat were not tested again. Both babies stay inside the space of the first six, apart from 4 mm at the very top of Glare's propeller.
- From the driver's view a baby is small. The eye, the crown and the colours carry it, the bibs only read up close.
- The belts end in the seat, so a baby without a seat shows their loose ends. That goes for the first six too.
- In the lightest version the monocle and the chain fall apart into a few triangles.
- Unreal is not tested, and there are no collision shapes.

## Rebuild

Runs without a graphics card, with Blender as a Python module (`pip install bpy==5.3.1 pillow numpy`). Set `GPU=1` to use one for the pictures. From `source`:

```sh
python paint.py                    # both maps
python package.py                  # the .blend and three .glb files
python verify.py
python clearance.py
python studio.py 1600              # close-ups. Names as in the file, SPP=32 sets the samples
python coast.py next-to-riptide 100 32
python coast.py babies 100 32
python pictures.py                 # small JPGs for renders/
```

`babies.py` has the models and clips, `regions.py` the layout of the map, `look.py` makes quick check pictures. The scripts read `last-weapons`, `hero-buggy`, `drivers`, `surfers`, `map-coast`, `lighthouse-tower` and `whirlpool-tower`, and never change them.
