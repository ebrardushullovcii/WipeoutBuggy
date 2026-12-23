# Wipeout Buggy · Charms for the five new effects

An aerial for the car, a charm for each of the five effects in [more-effects](../../docs/more-effects.md), the hot dog on the ground, and what the surfers get. Built with Blender in a cloud session. Their icons are in [`icons`](../icons/README.md).

**Not tested in Unreal.** Everything here was checked in Blender only.

![All five effects on the coast map](renders/effects.jpg)

| The aerial from behind | What the driver sees |
|---|---|
| ![Aerial](renders/effects-aerial.jpg) | ![From the seat](renders/effects-seat.jpg) |

| All charms | On the surfers |
|---|---|
| ![Charms](renders/charms.jpg) | ![Surfers](renders/enemy.jpg) |

| Wet socks | Grudge | Show-off |
|---|---|---|
| ![Wet socks](renders/wet-socks.jpg) | ![Grudge](renders/grudge.jpg) | ![Show-off](renders/show-off.jpg) |

| Snacks | Cactus hug | Hot dog on the ground |
|---|---|---|
| ![Snacks](renders/snacks.jpg) | ![Cactus hug](renders/cactus-hug.jpg) | ![Hot dog](renders/hot-dog.jpg) |

## Pieces

`effect-charms.blend` holds everything. One unit is one metre, Z is up and the front is −Y. One material and one 1024 picture for all pieces. Each piece has a lighter version, `<piece>_LOD1`, on the same skeleton, except the four marked with a star.

| Piece | Size, x × y × z | Triangles, near / LOD1 | Origin | Clips, last frame |
|---|---|---:|---|---|
| `Aerial` | 0.31 × 0.33 × 1.68 m | 920 / 156 | Its foot | `Aerial_Idle` 61, `Aerial_Drive` 41, *`Aerial_Land` 37* |
| `Aerial_Rod` ★ | 1 m high | 28 | Its foot | – |
| `Charm_WetSocks` | 0.31 × 0.23 × 0.29 m | 488 / 122 | Upper end of the string | `WetSocks_Drip` 61 |
| `Charm_Grudge` | 0.20 × 0.10 × 0.26 m | 324 / 82 | Upper end of the string | `Grudge_Flap` 97, *`Grudge_Write` 25* |
| `Charm_ShowOff` | 0.25 × 0.07 × 0.27 m | 376 / 52 | Upper end of the string | `ShowOff_Swing` 61, *`ShowOff_Score` 37* |
| `Charm_Snacks` | 0.25 × 0.14 × 0.24 m | 660 / 212 | Upper end of the string | `Snacks_Swing` 61, *`Snacks_Eat` 25* |
| `Charm_CactusHug` | 0.30 × 0.14 × 0.27 m | 695 / 226 | Upper end of the string | `CactusHug_Wave` 61, *`CactusHug_Hug` 41* |
| `Pickup_HotDog` | 0.92 × 0.44 × 0.59 m | 708 / 252 | On the ground, below its middle | `HotDog_Bob` 61 |
| `Score_6_5`, `Score_7` | 0.94 × 0.24 × 1.03 m | 360 / 40 | Bottom of the glove | *`Score_Pop` 46* |
| `Sock_L`, `Sock_R` | 0.27 × 0.46 × 0.33 m | 198 / 70 | Between the surfer's feet | The surfer's own |
| `Note_KickMe` | 0.35 × 0.06 × 0.35 m | 36 / 12 | Middle of the top edge, writing faces +Y | – |
| `Spines` ★ | 0.18 × 0.25 × 0.16 m | 54 | Where they went in, pointing to +Y | – |
| `Footprint` ★, `Drops` ★ | 0.31 m long, 0.15 m wide | 99, 24 | On the ground | – |

All clips run at 30 fps and start on frame 1. Clips in *italics* play once. The others are loops and end on a copy of frame 1. `WetSocks_Drip` and both notepad clips also scale and move bones, so keep that in the export. `Score_Pop` starts and ends at 2% of its size.

Each piece with bones sits on a rig called `<piece>_Rig`. The two socks share `Sock_Rig`, a copy of the crowd surfer's skeleton.

## On the car

[`places.json`](places.json) has one place for each of the six cars:

| Car | Where | Size | Rod |
|---|---|---:|---:|
| Hero buggy | Left edge of the roof, behind the seats | 0.65 | 0.95 m |
| Monster truck | Right bed rail, front | 0.80 | 0.27 m |
| Ice cream truck | Rear left corner | 0.75 | 0.78 m |
| Tow truck | Right side, behind the door | 0.80 | 0.77 m |
| Motorcycle | Right side of the tail | 0.62 | 1.02 m |
| Shopping cart | Rear left corner | 0.75 | 1.75 m |

1. Stand `Aerial_Rod` on `foot`, turn it by `rod_turn` and stretch it in Z to `rod_m`. It is a bare pole that carries the aerial past the weapons.
2. Put `Aerial` on the rod's upper end at `aerial`, not turned, and draw it `size` times as big. No car had room for the full 1.6 m.
3. Hang the charms on `Hook_1` to `Hook_6`, 0.50 to 1.50 m up, on alternating sides. Each hook follows its bone and is already turned, so the charm faces the player.
4. Draw a charm at 0.8, 1.0 or 1.3 times its size for level 1, 2 and 3, on top of the aerial's size.

`source/places.py check` tests this against all 41 weapon parts in all their places, the ten drivers, the moving parts of the car and the Golden Duck, with six charms at level 3 swinging in wind and curves:

- In 20,000 random sets of six weapons for each car, the aerial was never in the way.
- One place overlaps: `TsunamiFlippers` on the motorcycle, "Both sides, high at the back". None of those sets used it.
- **Not tested:** the parts of the evolved weapons.
- Falling drops of the wet socks may touch the car.

| Hero buggy | Monster truck |
|---|---|
| ![Hero buggy](renders/car-hero-buggy.jpg) | ![Monster truck](renders/car-monster-truck.jpg) |
| **Ice cream truck** | **Tow truck** |
| ![Ice cream truck](renders/car-ice-cream-truck.jpg) | ![Tow truck](renders/car-tow-truck.jpg) |
| **Motorcycle** | **Shopping cart** |
| ![Motorcycle](renders/car-motorcycle.jpg) | ![Shopping cart](renders/car-shopping-cart.jpg) |

Every car with six weapons, both tower babies and six charms at level 3. Below, the same cars from the owner's camera, 8.4 m back, 4.7 m up and 90 degrees wide on the buggy, and the same step back on the others. The aerial stays out of the middle, where the road is:

![Six cars from the game's camera](renders/chase.jpg)

## On the surfers

![Wet socks on all six looks](renders/feet.jpg)

- **Socks** are skinned to the `calf` and `foot` bones, so they play the surfer's clip. They fit all six looks. The flip-flop's sole stays outside, as it should.
- **Notes and spines** hang on one bone each. Places in the pose the surfer was built in, in metres:

| What | Bone | Position | Turn, x and y | Size |
|---|---|---|---|---:|
| First note, from half the limit | `chest` | 0, 0.112, 1.17 | −4°, 7° | 1 |
| Second note, at the limit | `pelvis` | 0.05, 0.165, 0.86 | 4°, −12° | 0.8 |
| Third note, at the limit | `board` | 0.60, −0.222, 1.42 | 0°, 9° | 1 |
| Spines | `pelvis` | 0.04, 0.12, 0.70 | 8°, 0° | 1.5 |

## In the game

- A suggestion: play `Aerial_Drive` from about half speed, `Aerial_Land` after a jump, and `Aerial_Idle` otherwise.
- `Grudge_Write` when a name is added, `ShowOff_Score` with a score, `Snacks_Eat` with a hot dog, `CactusHug_Hug` with a hug.
- `Score_7` is only for a double flip. Every other jump gets `Score_6_5`.
- Alternate `Footprint` left and right behind a wet surfer, about 0.55 m apart, and fade them out.
- Only the 40 enemies closest to the car wear anything.

## Good to know

- **The charms are small on the game screen,** above all from the owner's farther camera. There you see a colorful pole, and only from closer the single charms. If they should say more, `size` can grow on cars with room, but then `places.py check` has to pass again.
- Notes and spines are on the back, so you see them on surfers who have turned round or whom you have passed.
- `Aerial_Rod`, `Score_7`, `Spines`, `Footprint` and `Drops` were not on the list of models. The effects needed them.
- The larger parts in the first concept pictures were not built, because the final design hangs everything on the aerial.

## Make it again

Needs Python 3.13 with `bpy` 5.3.1, NumPy and Pillow. Pictures land in `work/`, which Git ignores.

```
cd source
python paint.py                       # the picture for all pieces
python package.py                     # effect-charms.blend
python verify.py                      # triangles, loops, room, and a GLB out and back in
python space.py                       # the space all weapons take, once. Then: space.py duck, and space.py car <car>
python places.py check                # tests the places and writes places.json
python studio.py charms enemy         # close-ups
python car.py tow-truck back          # one full car. chase: from the game's camera
python stage.py effects 100 14        # on the coast map. VIEW=aerial and VIEW=seat for the other two
python pictures.py                    # the JPGs in renders
```
