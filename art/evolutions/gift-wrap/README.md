# Wipeout Buggy · Gift Wrap

The evolved harpoon chain. It builds on [`more-weapons/harpoon-chain.blend`](../../more-weapons/README.md), which is unchanged.

**The joke:** a dog on a lead always runs round people's legs. This one runs round a whole group until the chain is used up, and because he is a good dog, he brings them back as a present: gift paper with bones on it, a bow bigger than the surfers, and a tag that says RETURN TO SEA. You drag the parcel along behind you.

![Gift Wrap on the coast](renders/gift-wrap.jpg)

Level 5 on the left, Gift Wrap on the right, same camera and light:

![Level 5 and Gift Wrap](renders/compare-with-level-5.jpg)

| The parcel | From the car | The dog | The kennel |
|---|---|---|---|
| ![Parcel](renders/parcel.jpg) | ![From the car](renders/parcel-from-the-car.jpg) | ![Dog](renders/dog.jpg) | ![Kennel](renders/kennel.jpg) |

| Running round the group | On the way back | Tied, dragged, opened |
|---|---|---|
| ![Laps](renders/laps.jpg) | ![On the way back](renders/parcel-in-the-game.jpg) | ![Three clips](renders/tie-drag-open.jpg) |

## Pieces

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. Clips run at 24 fps and stay in place. Loops end on a copy of frame 1, so a loop of 24 has 25 keys.

| Piece | What | Triangles, full / LOD1 / LOD2 | Bones | Clips |
|---|---|---:|---:|---|
| `GiftBundle` | `GiftBundle_Mesh`: paper, chain, bow, two tags. 2.6 m wide, 3 m tall. The surfers are not in it | 15,584 / 5,610 / 2,024 | 18 | `Bundle_Tie`, frames 1 to 29, once. `Bundle_Drag`, 24. `Bundle_Open`, frames 1 to 25, once |
| `WrapDog` | The finished dog, `WrapDog_Mesh` | 4,270 / 1,450 / 463 | 10 | New: `Dog_Lap`, 12, and `Dog_Tug`, 24. His old `Dog_Fly`, `Dog_Bite` and `Dog_Hold` are there too |
| | `WrapDog_Bow`, on the same skeleton | 1,810 / 814 / 285 | | |
| `Kennel_Bow` | `Kennel_Bow_Mesh`: ribbon, bow and sign for the finished kennel | 2,030 / 912 / 362 | – | – |
| `surfer-wrapped` | The clip for a surfer in the parcel, on the shared skeleton of 20 bones | | 20 | `Surfer_Wrapped`, 24 |

| Root | Where it is |
|---|---|
| `GiftBundle` | On the ground, in the middle of the parcel. +Y points at the car |
| `WrapDog` | The chain ring on his back, like `HarpoonDog`. He runs towards −Y. Keep him 0.5 m above the ground |
| `Kennel_Bow` | Same as `Kennel_Turn`. Attach it there with no offset, so it turns and shakes with the kennel |
| Surfer in `Surfer_Wrapped` | On the ground between the feet |

`Chain_Spot` on `GiftBundle` is where the chain to the car starts.

## In the game

1. **Fire** the dog as before, at the middle of a group.
2. **Laps:** move `WrapDog` round the group, on a circle 0.5 m outside it, with `Dog_Lap`. Two laps in about 1.2 seconds look right. Lay `Chain_Meter` along the way behind him, rising a little each lap. The surfers inside play `Surfer_Huddled` from [`synchronised-sharks`](../synchronised-sharks), and move towards the middle.
3. **Tie:** hide the laid chain and play `Bundle_Tie`. Attach up to six surfers to `seat_1` to `seat_6`, without boards, playing `Surfer_Wrapped` at different points of the loop. Turn the surfer on seat *n* by 60° × (*n* − 1) about Z, then all look outwards. The seats pull them in, and the bow pops up on frame 16. One of each look is the prettiest.
4. **Drag:** `Bundle_Drag`, +Y towards the car. The dog holds the end of the chain with `Dog_Tug` between parcel and car, his nose on the parcel's side. Fill the way to the kennel with `Chain_Meter`. The parcel hits everything on its way, within the 2.5 m of level 5.
5. **Open:** `Bundle_Open` when the damage is done. The paper flies up, the chain drops, and everyone is flung out. Let go of the surfers on frame 8 and use `Surfer_Blasted`. Hide the parcel on frame 25.

- **More than six surfers** in the group: only six are visible in the parcel. Hide the others under the paper when it closes, on frame 9 of `Bundle_Tie`.
- **Fewer than six:** seats can stay empty, but below four you can look inside. Scale the parcel to 0.8 for three.
- **On slopes:** tilt the parcel with the ground.
- **How many at once:** two parcels, about 31,000 triangles without surfers. The second one can use LOD1.

**For the F1 menu:** surfers per parcel (1 to 6), number and speed of the laps, how long it is dragged, length of the chain, radius of the hit, and a button that ties up the nearest group.

**Sounds this needs:** paws at a gallop, chain rattle that gets faster, wrapping paper, a "pop" for the bow, muffled complaints from the parcel, a tearing sound at the end.

## Materials

`M_Weapons3_Paint` is the shared map of `more-weapons`. `M_Acts_Paint` is the map of these three evolutions, in [`juggling-act/source/maps`](../juggling-act/source/maps). Load it once.

## Checks

- Each GLB was imported again. Triangles, materials, weights, skeletons and every clip match the .blend, with 0.000 m difference.
- `fit.py` tests the kennel with its bow in its three places against the car, Nana and all other weapon parts. It blocks exactly the same parts as the finished kennel. On the rear wing the bow goes through the tail of the surfboard, like the finished roof already does. On the passenger seat the bow and the sign go through the bars of the cage: leave `Kennel_Bow` off there.

**Not done:** Unreal is not tested, and there are no collision shapes. The chain that is laid during the laps is only shown in pictures, the game has to lay it. The hair of the tallest surfers touches the ribbon.

## Rebuild

The shared scripts are in [`juggling-act/source`](../juggling-act/README.md#rebuild). Run from `art/evolutions`.

```sh
python gift-wrap/source/surfers.py                                        # surfer-wrapped
python juggling-act/source/package.py gift-wrap gift_wrap                 # .blend and three .glb files
python juggling-act/source/verify.py gift-wrap gift-wrap surfer-wrapped
python juggling-act/source/stage.py gift-wrap gift_wrap 100 24            # L5=1 shows level 5, NEAR=1 goes closer
python juggling-act/source/studio.py gift-wrap 1600
python juggling-act/source/pictures.py gift-wrap
```
