# Conga Line: the disco ball evolves

The armadillo has been promoted to bandleader. He wears a headdress of 28 huge feathers, shakes two maracas and leads the whole beach through a conga: one, two, three, kick.

**The joke:** the maracas take up both his hands, so nobody is left to play the drum. He does it himself, with his platform shoes.

**Two sizes, like the disco ball.** Between dances he grooves on a small drum on the car. When the line starts, he shoots up into the sky and lands ahead of the car as a giant, on a flying drum carried by balloons. He is 11 m tall with his feathers. The disco ball at level 5 is 7 m.

What the evolution does and its numbers are in [docs/weapon-evolutions.md](../../../docs/weapon-evolutions.md). The finished disco ball in [more-weapons](../../more-weapons) is unchanged.

![The line winds along the road, the giant bandleader leads it](renders/conga-line.jpg)
![What the player sees](renders/conga-line-driver.jpg)
![The giant on his flying drum](renders/giant-stage.jpg)
![Left the disco ball at level 5, right its evolution](renders/versus.jpg)

More pictures: [the small one on the car](renders/bandleader.jpg), [his face](renders/face.jpg), [from behind](renders/back.jpg), [the dancers](renders/dancers.jpg).

One unit is one metre, Z is up, everything faces −Y like the buggy, 24 fps. No downloaded models or generated images were used.

## Pieces

| Piece | File | Size (m) | Triangles, full / LOD1 / LOD2 | Bones |
|---|---|---|---|---|
| `Bandleader_Mesh` | `conga-line` | 2.30 × 1.41 × 2.71 | 21,674 / 7,800 / 2,794 | 24 |
| `CongaDrum_Mesh` | `conga-line` | 0.65 × 0.69 × 0.58 | 2,184 / 860 / 336 | – |
| `CongaDrum_RoofArms` | `conga-line` | 0.36 × 0.30 × 0.12 | 416 / 208 / 104 | – |
| `CongaDrum_BumperArms` | `conga-line` | 0.34 × 0.82 × 0.20 | 496 / 248 / 124 | – |
| `CongaPlume_Mesh`, the small feathers for the dancers | `conga-line` | 0.52 × 0.14 × 0.59 | 670 / 268 / 106 | – |
| `CongaStage_Mesh`, the flying drum | `conga-line` | 7.44 × 3.95 × 2.90 | 6,280 / 2,498 / 988 | – |
| `Surfer_Conga`, `Surfer_Conga_First` | `surfer-conga` | the approved surfer | – | his own |
| `Breaker_Conga` | `breaker-conga` | the approved tower breaker | – | his own |

- **Pivots.** `CongaDrum` is in the middle of the drum's foot. `Bandleader` is its child and stands on the skin. `CongaStage` is in the middle of the flying drum's bottom, and its skin is 0.954 m higher. The plume's pivot is where it sticks in the hair.
- **Paint.** Everything uses `Weapons3_Paint` and `Weapons3_ORM` from [more-weapons](../../more-weapons), so there are no new textures.
- **The figures** in `surfer-conga` and `breaker-conga` are only there to look at. Take the clips and put them on the surfers in the game.

## Clips

| Clip | Frames | What happens |
|---|---|---|
| `Bandleader_Arrive` | 1–41, once | He drops in and lands on the drum |
| `Bandleader_Conga` | 1–97, loop | Eight beats: one, two, three, kick to one side, then to the other |
| `Bandleader_Leave` | 1–25, once | He folds his feathers, curls up and shoots back into the sky |
| `Surfer_Conga` | 1–97, loop | Hands on the shoulders of the one in front |
| `Surfer_Conga_First` | 1–97, loop | For the first in line: nobody to hold on to, so both arms are in the air |
| `Breaker_Conga` | 1–97, loop | The tower breaker, bent down to a surfer half his size |

One beat is 12 frames, so the clips run at 120 beats per minute. The last frame of a loop equals the first.

## What the game has to do

1. **When it evolves,** swap `Podium` and the ball for `CongaDrum` and `Bandleader`. Play `Bandleader_Arrive`, then loop `Bandleader_Conga`. A merge takes him away with `Bandleader_Leave`.
2. **When the line starts,** the small one plays `Bandleader_Leave` and stays hidden. The drum on the car stays, empty. The giant is the same `Bandleader_Mesh` at size 4, standing on `CongaStage_Mesh`: `Bandleader_Arrive`, then `Bandleader_Conga` in step with the dancers. When the line ends, the giant plays `Bandleader_Leave`, the flying drum floats up out of sight, and the small one arrives again.
3. **Where the giant flies:** 25 m ahead of the car, the bottom of his drum 3.4 m above the road, facing the player. That's just above the horizon for the driver, so the road, the enemies and the towers below him stay visible. Let him follow the road a little late, bob up and down by about 0.2 m, and give him no collision.
4. **Everyone on the same frame.** All dancers and the bandleader play the same frame at the same moment. With an offset, their hands slip off the shoulders.
5. **The line follows the car's trail.** The clips stay in place and the game moves the dancers. The first one starts next to the left rear wheel, about 2.4 m to the side, and the rest follow the way the car went. Directly behind the car they would block the camera.
6. **Distances:** 0.70 m from surfer to surfer, 1.08 m from a tower breaker to the surfer in front of him, 1.0 m from him to the surfer behind him. Turn each one towards the one in front.
7. **Speed.** For a faster line, play all the clips faster together, up to about twice as fast. The feet aren't tied to the ground, so they slide a little at any speed.
8. **Surfboards away** while they dance. Hide anyone closer than about 3 m to the camera.
9. **Small feathers for everyone in the line.** Attach `CongaPlume_Mesh` to the bone `head`, at these offsets in the head's rest space (y, z): kip .02, 1.82 · coco .02, 2.05 · finn 0, 2.065 · luna 0, 1.835 · bo .02, 1.965 · june .02, 2.07. That way you see from far away who is in the line.
10. **Lighter versions** for far away: `_LOD1` and `_LOD2` for every piece. `_LOD2` has no hands and no glasses, so use it only from about 40 m.
11. **F1 menu.** Besides the lines in the build sheet: distance between dancers, how far to the side the line starts, the speed of the dance, and the giant's size, distance and height.

## Where he goes on the car

He takes the podium's places. He faces backwards, towards the player.

| Place | Position | Turned about Z | Bracket |
|---|---|---|---|
| Right edge of the roof | (−0.80, 0.13, 2.0) | 180° | `CongaDrum_RoofArms` |
| Hood, middle | (0, −1.00, 1.045) | 180° | – |
| Front bumper | (0, −2.46, 0.60) | 180° | `CongaDrum_BumperArms` |

The last two are a little different from the podium's: 2 cm back on the hood and 16 cm forward on the bumper, so he clears the laser headlights. `places.json` isn't changed, these places have to be added there.

**Checked.** `source/sets.py` sweeps the small one through all his clips and tries him with every possible five other weapons, super weapons included: 142,637 sets. 142,627 fit. **Ten have no free place**, nine of them with the pinball machine, which takes the whole roof. There, use the front bumper and accept that he touches a neighbor. On the hood, a few feathers brush the nose of the surfboard.

## Checks

`source/verify.py` loads each `.blend` and its GLB again and compares triangles, materials, weights and every frame of every clip: no differences, no problems.

## Still weak

- **He can fly through tall things,** like trees next to a bend. He needs to go a bit higher there, or fade.
- **In the comparison picture,** the giant flies 5 m ahead of the car so both fit. In the game it's 25 m.
- **The flying drum has no clip.** The game moves it.
- **Only surfers and tower breakers can dance.** Other enemies have other skeletons and need their own clip.
- **Not tested in Unreal,** and there are no collision shapes.

## Build it again

With Blender 5.3 as a Python module, or with `blender -b --python`:

```
python source/package.py                         conga-line.blend, .glb and the lighter versions
python source/dancers.py                         surfer-conga and breaker-conga
python source/verify.py                          the checks above
python source/sets.py                            does he fit on the car
python source/stage.py conga-line 100 32         the picture on the road, VIEW=driver for the player's view
python source/studio.py 1600                     the pictures on a plain background, LOD=1 or 2 for the lighter versions
```
