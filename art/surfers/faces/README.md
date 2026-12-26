# Wipeout Buggy · Three more faces for the six looks

Frozen, screaming and dizzy, for Kip, Coco, Finn, Luna, Bo and June. Everybody keeps their own mouth: Finn's gap is still there, and Luna and June keep their lips together even when they are dizzy.

![As always, frozen, screaming, dizzy](renders/four-faces.jpg)

## How it works

`maps/surfer-faces.png` is one extra picture, 2048 × 1024, about 1.4 MB on the graphics card. It holds 18 mouths with cheeks and 18 irises. The crowd's material paints them over the face when a number per surfer says so. Two small areas change, everything else stays as it is:

- **No new meshes, no new material slots, no extra draw calls.** A surfer without a new face costs one comparison per pixel, one with a new face one more look into a picture.
- **No new data per surfer.** Each one already sends nine numbers, and the material doesn't use number 7 (`S.Look`).
- **One picture for all maps.** The six faces are the same on the coast, in the desert and on the dam. It works at all four distances.

## What the game has to do

1. **Import** `maps/surfer-faces.png` as a normal colour picture (sRGB, with mipmaps).
2. **Material `M_Crowd`** (`crowd_material` in `Game/Tools/build_round.py`): put the custom node from [source/faces.hlsl](source/faces.hlsl) right after the `Base` picture. Its inputs are listed at the top of the file: `Base`, `UV`, `Faces`, `Face` = number 7, `Time`. It gives back the colour, and in the fourth channel how much of that point is a new face.
3. **Let the ice stay thin on the face**, or the teeth disappear under it. Instead of `ice × 0.72` use `ice × lerp(0.72, 0.36, fourth channel)`. The picture above shows it like that.
4. **`Crowd.cpp`**, where the nine numbers are filled in: send the face instead of `S.Look` as number 7. `S.Look` itself stays, the code uses it for other things. The beach-ball suit gets the same number.
5. **Only for the six basic looks.** The node expects the crowd's picture. All other enemies with this material have to send 0.
6. **F1 menu:** a line that gives everybody one of the four faces.

| Face | Number | When |
|---|---:|---|
| As always | 0 | Everything else |
| Frozen | 1 | `Now < S.FrozenUntil`. It wins over all others. Slowed down is not frozen |
| Screaming | 2 | In the air or out of control: `Ride`, `Spun`, `Bubble`, `Dropped`, `Blasted`, `HotFeet`, `Dragged`, `Swatted`, `Stuffed`, and all three wipeouts |
| Dizzy | 3 | `Dazed`, `Hit`, `Slide`, `GetUp`, `Loud`, and about one second after `Spun` |

The irises of the dizzy face turn by themselves, one turn per second in eight steps (`floor(Time * 8)` in the node).

**The dizzy eye is a dark eye with a light swirl** since 26 December. The first one was a thin dark spiral on white, turning smoothly, and in the game it read as an empty white eye: a surfer's eye is about ten pixels wide there, and the smoothing over several frames blurred the turning line away. Now it's a coloured disc from far away and a swirl up close, and it holds each step for an eighth of a second.

![The dizzy eyes before and after, and each at 24, 12, 8 and 6 pixels](renders/dizzy-eyes.jpg)

## Checked

- `try.cpp` runs `faces.hlsl` word for word over every pixel of the 4096 picture. With face 0 not one pixel changes. With 1 to 3 only the mouths and irises do, on the coast's and on the desert's picture, and Kip's desert gear in the corner stays untouched.
- The picture above comes from exactly that result, on the crowd's own meshes. There is clear skin between nose and lips on all 18.
- Not looked at in Unreal. The cloud's Unreal built the material with the node and ran rounds with it, without a graphics card.

## In the game

- **`crowd_material` in `Game/Tools/build_round.py`** puts the node into `/Game/Art/Materials/M_Crowd` and imports the picture as `/Game/Art/Crowd/surfer-faces`. Run the import's `crowd` stage, then `clothes`.
- **Only paints with `Faces` = 1 get faces:** `MI_Kip` and the surfers' desert and dam clothes. For every other paint the node does nothing, whatever number it is sent.
- **Not beyond 30 m.** `M_CrowdFar` stays as it is, so the far models cost nothing more. A face is a few pixels there.
- **`ACrowd::FaceOf` in `Crowd.cpp`** picks the face from the table above. A surfer in the ice pop is frozen too. "About one second after `Spun`" is left out.
- **F1, page Newer enemies:** "Surfers' faces: frozen, screaming and dizzy" turns them off, and "Surfers' faces: everybody wears" gives everybody one face. For films: `-Faces=2` (1 as always, 2 frozen, 3 screaming, 4 dizzy).
- **Please look at the dam's clothes first.** The node was tried on the coast's and the desert's picture only.

## Known limits

- Eyebrows are part of the mesh and can't move, so everybody still looks a little angry about it.
- Rubber surfer, leader and the other enemies have their own pictures and keep their faces.

## Rebuild

```
cd source
python paint.py                 # the picture. Needs Pillow and NumPy, and a Mac for Kip's clean skin
python swap.py coast            # tests the node, and makes the crowd's picture with each face
./run.sh show.py screaming      # one row: normal, frozen, screaming or dizzy
python sheet.py
```
