# Wipeout Buggy · Max Volume's baby

The tenth baby for the roof tower, the car weapon that puts a mini version of one of your towers in a child seat. It sits in the same seat as the others in [`last-weapons`](../last-weapons/README.md#roof-tower), [`tower-babies`](../tower-babies/README.md) and [`tower-baby-whistler`](../tower-baby-whistler/README.md), with the same skeleton, clips and timing. His father is in [`speaker-tower`](../speaker-tower/README.md). Built with Blender in a cloud session, no downloaded models or generated images.

![On the buggy, between the finished babies of Riptide and Whistler](renders/next-to-the-others.jpg)
![On the way past the big Max](renders/past-the-big-one.jpg)

## The jokes

- His father is a hi-fi. **He's a baby monitor:** a small aerial, four little lights, and a sticker on the back that says HE HEARS YOU. YOU HEAR HIM.
- His father is Max Volume. His bib says **MIN VOLUME,** under a tiny paisley tie.
- **His pacifier is a microphone,** and when he gets excited it pops out and he cheers for you.
- He talks and talks, falls asleep in the middle of a sentence, wakes up and gives you a thumbs up as if nothing had happened.
- He has his father's hair already, and one tooth.

| | | |
|---|---|---|
| ![Max's baby](renders/max.jpg) | ![The face](renders/face.jpg) | ![Fighting sleep](renders/asleep.jpg) |
| ![Thumbs up](renders/thumb-up.jpg) | ![He cheers](renders/cheers.jpg) | ![Tie and bib](renders/tie.jpg) |

| Without the seat | From behind |
|---|---|
| ![Without the seat](renders/alone.jpg) | ![From behind](renders/back.jpg) |

## Pieces

One unit is one metre, Z is up, everything faces −Y, 24 fps.

| Piece | Size, x × y × z | Triangles | LOD1 | LOD2 |
|---|---|---:|---:|---:|
| `Baby_Max` | 0.44 × 0.54 × 0.77 m | 6,472 | 2,322 | 764 |

The size is the space he needs in his clips. The limit in the check is 6,500. **He has no shot,** because he doesn't shoot.

- `tower-baby-max.blend` has the baby and the lighter versions (`_LOD1`, `_LOD2`, hidden). The child seat in it is a copy from `last-weapons`, only to look at.
- `package.py` also writes `tower-baby-max.glb`, `-lod1.glb` and `-lod2.glb`, without the seat. They are not in Git.
- **He has his own map of 1024 px,** because the one of the other three new babies is full: `M_Baby_Max_Paint` with `Baby_Max_Paint.png` and `Baby_Max_ORM.png`.

## In the game

- Parent `Baby_Max_Rig` to `BabySeat` at 0, 0, 0 when the roof tower copies Max Volume, and hide the other babies. Places on the car, seat parts per level and twins work as described in [`last-weapons`](../last-weapons/README.md#roof-tower).
- **Skeleton:** the same 14 bones at the same rest positions as `Baby_Riptide`, checked by `verify.py`.

| Clip | Frames | What happens |
|---|---:|---|
| `Baby_Suck` | 73 | Loop. Chats, falls asleep around frame 43, wakes up, thumbs up from 51 to 64 |
| `Baby_Fire` | 19 | **His cheer.** The pacifier pops out and the speaker shouts, loudest on frame 6. Nothing leaves him |

- **When to play `Baby_Fire`:** I'd do it when one of your other weapons defeats somebody, every 3 seconds at most. Twins half a second apart.
- `Shot_Spot_Max` is in front of his mouth. It's a good place for small notes of praise or a sound, not for a shot.
- **Turning the head** up to 40° each way works as with the others. `jaw` pushes the speaker out, `hair` is the hair.
- **Sound,** as a suggestion: his father's voice, much higher and through a tiny speaker.
- **F1 menu:** add him to the choice of babies.

![Full, lighter and lightest](renders/levels.jpg)

## Checked

- `verify.py`: bones and clips match the first six, weights add up, loops close, and all three GLBs match the `.blend` after importing them again, with 0.000 m difference.
- `clearance.py`, both clips, head straight and turned 40° each way: on the seat, as twins, and in all ten places on the buggy with Nana in her seat.

| Touches | Max |
|---|---|
| Milk bottle, level 3 | In 17 of 30 poses, like the others |
| Toys of the mobile, level 2 | In 1 of 30 |
| Crown on the seat, level 4 | Never |
| A twin | In 1 of 72 |
| Rear fenders | Yes, no more than the others |
| The other eight places | Never |

## In the game since 26 December

`export_weapons.py` and `bake_props.py` make `Baby_Max`, and `WeaponRoofTower.cpp` knows him as the tenth baby. He sits on the roof when Max Volume is your best tower.

- **His cheer is the hit.** A roof tower that does nothing would be a wasted weapon, so he cheers whenever the weapon fires: nothing flies, and a moment later the ones he cheered at are hit, stand there with ringing ears for half a second, and play their "too loud" move. This is my pick, not the suggestion above. Cheering for your other weapons would need a rule for what the weapon does instead.
- **Sound:** `max_baby`.
- **Day Out:** he has no model for walking around, so he goes out the way he sits.
- **F1, page Weapon habits:** he's in the choice of babies, and a switch turns the two youngest off.

**Not done:** nobody has seen him on a real graphics card.

## Known limits

- From the driver's view a baby is small. The white box, the black hair and the blue suit carry him. The lights and the sticker only read up close.
- The belts end in the seat, so without a seat he shows their loose ends. The others do that too.
- **Not tested in Unreal,** and there are no collision shapes.
- For [Day Out](../evolutions/day-out) he has no version yet that climbs out and cheers from the grass.

## Rebuild

Runs without a graphics card, with Blender as a Python module (`pip install bpy==5.3.1 pillow numpy`). Set `GPU=1` to use one for the pictures. From `source`:

```sh
python paint.py                    # both maps
python package.py                  # the .blend and three .glb files
python verify.py
python clearance.py
python studio.py 1600              # close-ups. Names as in the file, SPP=32 sets the samples
python coast.py next-to-the-others 100 32
python coast.py past-the-big-one 100 32
python pictures.py                 # small JPGs for renders/
```

`max.py` has the model and the clips, `regions.py` his map, `look.py` makes quick check pictures. The scripts read `tower-babies`, `tower-baby-whistler`, `last-weapons`, `speaker-tower`, `hero-buggy`, `drivers`, `surfers` and `map-coast`, and never change them.
