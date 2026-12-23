# The whirlpool of the Plughole

In the last ride the car goes round the Plughole while it swallows the lake, 12 to 21 s after the king is beaten. This is that whirlpool, what goes down in it, and how it runs dry behind the results. The timing comes from [finale.md](../../finale.md), section 3.

**The jokes:** the ferry company has learned nothing. UNSINKABLE 7 goes down nose first, with its propeller still turning in the air. The pianist plays on until the end. The lake floor is full of left boots, and here two of them finally chase a right one. When the lake is gone, the drain burps.

![16 s, a camera a little higher than usual](renders/from-the-ride.jpg)

| 16.6 s, from above | The ferry goes down |
|---|---|
| ![From above](renders/from-above.jpg) | ![The ferry](renders/the-ferry-goes-down.jpg) |

| 13.7 s, from behind the car | 47.5 s, the lake runs out |
|---|---|
| ![Behind the car](renders/behind-the-car.jpg) | ![The lake runs out](renders/the-lake-runs-out.jpg) |

| | | |
|---|---|---|
| ![The whirlpool](renders/close-up-whirlpool.jpg) | ![A wave](renders/close-up-wave.jpg) | ![Ferry](renders/close-up-ferry.jpg) |
| ![Propeller](renders/close-up-propeller.jpg) | ![Captain](renders/close-up-captain.jpg) | ![Boots](renders/close-up-boots.jpg) |
| ![Piano](renders/close-up-piano.jpg) | ![Pianist](renders/close-up-pianist.jpg) | |

## Pieces

Everything is in `plughole-whirlpool.blend`. One unit is one metre, Z is up. The clips run at 30 fps and are keyed on every frame.

| Piece | Size | Triangles, full / LOD1 / LOD2 | Bones | Clips |
|---|---|---:|---:|---|
| `PlugholeWhirl` | 132 m across, of which up to 110 m show above the lake. From 7 m below it to 8 m above | 117,980 / 28,446 / 11,352 | 165 | `Whirl_Loop`, 70, loop. `Whirl_Empty`, 420, once |
| `PlugholeToys` | The ferry is 13 m long in the clips, the piano 7 m, a boot 4.5 m tall | 20,334 / 9,137 / 3,154 | 11 | `Toys_Loop`, 630, loop. `Toys_Empty`, 420, once |

- **Place for both: (188, 238, 26.5), not turned.** That is the middle of the Plughole, at the height of the lake in the last ride. They fit only there, because the water is shaped to its rim and bowl.
- **Lengths:** a loop of 70 has 71 keys, and the last one looks like the first. The same for 420 and 630.
- **How the water moves:** it is made of rings with one bone each. In a loop, every ring turns, shrinks and sinks to where the ring ten places on began. So the water really flows into the drain, with no moving texture. The bones need their **scale** keys.
- **Materials:** `Whirl water`, `Whirl foam`, `Whirl paint` and `Whirl hole` are plain: the painted color `Dye`, one roughness, no textures. `Whirl hole` is black, without shine. `Dye` is stored per face corner.

## In the game

| Second | Do this |
|---:|---|
| 7.0 | Show both while the foam fills the picture. Start `Whirl_Loop` and `Toys_Loop` together at frame 1 |
| 16.3 to 17.6 | The ferry stands upright in the drain, then it's gone |
| 42.0 | Switch to `Whirl_Empty` and `Toys_Empty`, both on frame 1. At this second both loops are where these two begin, so nothing jumps |
| 43 | The water level starts to fall, as in `finale.json`. The clip counts on it |
| 55.5 | The burp. Hide both at 56 |

- **Leave a round gap in the lake: no sea within 21 m of (188, 238).** The lake stands at 26.5 m and the bowl goes down to 20.6, so without the gap the sea fills the funnel. The whirlpool covers the edge of the gap. At the end the gap can stay until the level is below 20 m.
- **A higher camera from second 12 to 20.** The rim is 3 m higher than the lake, so from the normal camera behind the car you see the waves but not the hole. The first picture is 20 m behind the board, 5 m further out and 13 m above it, and looks past the car towards the drain.
- **Hide the map's sign `Drum • sign do-not-pull-plug`** during the ride, because its top sticks out of the water. The same for loot on the rim.
- **Only to look at, no collision.** Nothing higher than 0.45 m comes closer than 16 m to the middle of the board's path, and 10 m to the middle of a ring from `last-ride`. The board can slide 8 m to each side.
- **The toys** are a piece of their own, so you can leave them out or start them at another moment. They keep to the back of one wave each. That only works if both loops start together.
- **For the F1 menu:** "open the Plughole", "empty the lake" and toys on or off.
- **Sound:** `plughole_loop` fits both parts. The burp at 55.5 s has none yet; `whirlpool_burp` of the whirlpool tower may do, pitched down.

**If you play on in endless mode,** hide both. The empty bowl is the map's own.

## Checks

- Both loops close, and the emptying starts exactly where they stand at second 42 (0.000 m).
- The three GLBs were opened again: same triangles, materials, bones and color. The full one matches the clips at 12 moments.

**Not done:** nothing was tried in Unreal.

**Weak spots**

- The lighter versions have coarser foam, with visible corners up close.
- Far out, the striped water ends in a hard line where it dips under the lake. Foam from the sea's own shader along that line would help.
- A foamy crest sometimes brushes a toy.
- When the lake runs out, the water still climbs the hill for a few seconds after the lake has dropped away below. In the finale the results cover that.
- The full version is heavy. Try LOD1 first: the board's path stays about 25 m away from the big waves.

## Rebuild

With Blender as a Python module (`pip install bpy==5.3.1 pillow numpy`), without a graphics card. Run from this folder. The scripts use `kit.py` and `critters.py` of [dam-burst](../dam-burst), so keep it next to this one.

```sh
python source/package.py            # plughole-whirlpool.blend and three .glb files, 20 seconds
python source/check.py              # loops, clearance to the ride. With glb: opens the exports again
python source/stage.py camera       # on the map. Also above, funnel, ride, draining, burp, and film for a short film
python source/studio.py ferry       # close-ups. LOD=1 or 2 shows the lighter versions
python source/pictures.py           # small JPGs for renders/
```

`whirl.py` makes the water, `toys.py` what it swallows. The GLBs are not in Git, because they can be made again in a few seconds.
