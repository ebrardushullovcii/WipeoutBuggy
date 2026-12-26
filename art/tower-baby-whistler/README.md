# Wipeout Buggy · Whistler's baby

The ninth baby for the roof tower, the car weapon that puts a mini version of one of your towers in a child seat. It sits in the same seat as the first six in [`last-weapons`](../last-weapons/README.md#roof-tower) and the two in [`tower-babies`](../tower-babies/README.md), with the same skeleton, clips and timing. Built with Blender in a cloud session, no downloaded models or generated images.

![On the buggy, between the finished babies of Glare and Riptide](renders/next-to-the-others.jpg)
![Twins at work, with their father holding the road behind them](renders/no-crawling.jpg)

## The jokes

- He can't talk yet, but he can already blow a whistle. **So the pacifier is a whistle.**
- His father's sign says NO RUNNING! His bib says **NO CRAWLING!**
- He wears his father's spare cap. It slips over his eyes until he throws it back, and then he wags a flipper at everybody who saw it.
- One tusk is well on its way. The other one had an accident and wears a plaster, like his father's.
- Real lifeguards are for grown-ups, so he throws **a swimming ring with the head of a sea lion.** It does the crawl.

| | | |
|---|---|---|
| ![Whistler's baby](renders/whistler.jpg) | ![The face](renders/face.jpg) | ![The cap slips](renders/cap-slips.jpg) |
| ![Holding his breath](renders/holds-his-breath.jpg) | ![Fire](renders/fires.jpg) | ![Feet and bib](renders/feet.jpg) |

| Without the seat | What he throws |
|---|---|
| ![Without the seat](renders/alone.jpg) | ![The swimming ring](renders/shot.jpg) |

## Pieces

One unit is one metre, Z is up, everything faces −Y, 24 fps.

| Piece | Size, x × y × z | Triangles | LOD1 | LOD2 |
|---|---|---:|---:|---:|
| `Baby_Whistler` | 0.41 × 0.65 × 0.72 m | 6,472 | 2,321 | 765 |
| `Shot_Whistler` | 0.61 × 0.65 × 0.38 m | 888 | 318 | 102 |

The size is the space it needs in its clips, with the whistle flying. The limits in the check are 6,500 and 900.

- `tower-baby-whistler.blend` has the baby, the shot and the lighter versions (`_LOD1`, `_LOD2`, hidden). The child seat in it is a copy from `last-weapons`, only to look at.
- `package.py` also writes `tower-baby-whistler.glb`, `-lod1.glb` and `-lod2.glb`, without the seat. They are not in Git.
- **One map for all three new babies.** `source/maps/` holds the map of `tower-babies` with Whistler's baby in the quarter that was still empty. Everything else on it is the same, pixel by pixel, and the names are the same too: `M_Babies_Paint`, `Babies_Paint.png`, `Babies_ORM.png`. So use this folder's two maps for Glare's and Gurgle's babies as well, and import them only once.

## In the game

- Parent `Baby_Whistler_Rig` to `BabySeat` at 0, 0, 0 when the roof tower copies the lifeguard post, and hide the other babies. Places on the car, seat parts per level and twins work as described in [`last-weapons`](../last-weapons/README.md#roof-tower).
- **Skeleton:** the same 14 bones at the same rest positions as `Baby_Riptide`, checked by `verify.py`.

| Clip | Frames | What happens |
|---|---:|---|
| `Baby_Suck` | 73 | Loop. Looks around strictly. The cap slips down until frame 45, he throws it back on 49 and wags his right flipper until 68 |
| `Baby_Fire` | 19 | Whisker cushions full of air, the whistle pops out, the cap jumps, and the flipper comes up. The shot is on frame 6, like the others |
| `Shot_Fly` | 13 | Loop, in place. Rocks from side to side. The head stays in front, so it doesn't spin like the other shots |

- The shot leaves at `Shot_Spot_Whistler` and points along −Y. Scale: Radius ÷ 2.5.
- **Turning the head** up to 40° each way works as before. The right flipper comes along, because it hangs on the bone `spin`. Two other bones have a new job: `jaw` is both whisker cushions and `hair` is the cap.
- **Hit,** as a suggestion: the ring drops over the surfers and holds them for a moment, like the life rings of the big Whistler (`RingSeconds`).
- **Sound,** as a suggestion: `lifeguard_whistle` and `lifeguard_ring`, both higher. Keep the whistle's pause of 1.8 s, or twins will drive everybody mad.
- **F1 menu:** add him to the choice of babies.

![Full, lighter and lightest](renders/levels.jpg)

## Checked

- `verify.py`: bones and clips match the first six, weights add up, loops close, the map matches `tower-babies`, and all three GLBs match the `.blend` after importing them again, with 0.000 m difference.
- `clearance.py` compares all nine in both clips, with the head straight and turned 40° each way: on the seat, as twins and in all ten places on the buggy with Nana in her seat.

| Touches | The other eight | Whistler |
|---|---|---|
| Milk bottle, level 3 | All, in 6 to 18 of 30 poses | In 19 of 30 poses |
| Crown on the seat, level 4 | Kicker, Glare and Gurgle, in 1 to 12 of 30 | In 6 of 30, when the head is thrown back |
| A twin | Riptide and Livewire, in 2 and 3 of 72 | In 2 of 72, only when a head is turned all the way |
| Rear wing, middle | Three of them | Never |
| Rear fenders | All | Yes, no more than the others |
| The other seven places | Never | Never |

## In the game since 26 December

`export_weapons.py` and `bake_props.py` make `Baby_Whistler` and `Shot_Whistler`, and `WeaponRoofTower.cpp` knows him as the ninth baby. He sits on the roof when the lifeguard post is your best tower.

- **Hit:** as suggested. The ring holds everybody it lands on for the big Whistler's `RingSeconds`.
- **Sound:** `lifeguard_ring`, higher. Not yet: the whistle with its pause.
- **The paint:** the bake takes this folder's map for `M_Babies_Paint`, so Glare's and Gurgle's babies get it too.
- **Day Out:** he has no model for walking around, so he goes out the way he sits.
- **F1, page Weapon habits:** he's in the choice of babies, and a switch turns the two youngest off.

**Not done:** nobody has seen him on a real graphics card.

## Known limits

- From the driver's view a baby is small. The red cap, the tusk and the white bib carry it. The whiskers and the plaster only read up close.
- The seat's belts cross under the water wings, and the belts end in the seat, so without a seat he shows their loose ends. The first six do that too.
- When the game turns the head all the way, the right shoulder slides along the body a little.
- In the lightest version the whiskers and the short tusk are gone.
- Unreal is not tested, and there are no collision shapes.
- In [Day Out](../evolutions/day-out), the roof tower's evolution, he gets new arms, because his flippers can't hold a bottle.

## Rebuild

Runs without a graphics card, with Blender as a Python module (`pip install bpy==5.3.1 pillow numpy`). Set `GPU=1` to use one for the pictures. From `source`:

```sh
python paint.py                    # both maps. Run it again if the map of tower-babies changes
python package.py                  # the .blend and three .glb files
python verify.py
python clearance.py
python studio.py 1600              # close-ups. Names as in the file, SPP=32 sets the samples
python coast.py next-to-the-others 100 32
python coast.py no-crawling 100 32
python pictures.py                 # small JPGs for renders/
```

`whistler.py` has the model and the clips, `regions.py` his part of the map, `look.py` makes quick check pictures. The scripts read `tower-babies`, `last-weapons`, `hero-buggy`, `drivers`, `surfers`, `map-coast` and `lifeguard-tower`, and never change them.
