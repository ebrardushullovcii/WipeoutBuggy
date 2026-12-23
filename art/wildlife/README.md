# Wildlife for Redwater and the giant dam

![A vulture, a gopher in a tumbleweed and Captain Crumbs in the desert](renders/desert-close.jpg)

[Redwater from the buggy](renders/desert.jpg) · [The dam](renders/dam.jpg) · [The dam up close](renders/dam-close.jpg)

Four animals for the background: cheap, easy to read from a moving car and funny up close. All of them notice the car, and all of them get away. Nobody gets hurt.

- **Vulture.** The desert was a sea once, and he has heard that it's coming back. Diving mask, snorkel, flippers. He thinks every car is the first wave.
- **Heron.** Lives at the dam and can't stand wet feet, so he wears yellow rubber boots. When a car comes he pretends to be a reed.
- **Beaver.** Inspects the giant dam with a hard hat and a safety vest. Slaps his tail when a car comes, then holds on to his hat and runs for the water with his log.
- **Tumbleweed.** Somebody lives in it: a gopher with a red helmet and a scarf, who runs inside it like a hamster in a wheel. The ball and the gopher are separate meshes, so most tumbleweeds can be empty.

## Size and pivots

One unit is one metre, Z is up and the front is −Y. Everything animates in place, so the game moves the animal.

| Model | Size | Origin | Bones |
| --- | --- | --- | ---: |
| Vulture | 1.75 m tall, 4.4 m between the wing tips | On the ground between the feet | 26 |
| Heron | 2.55 m tall, 3.2 m between the wing tips | On the ground between the feet | 28 |
| Beaver | 1.5 m tall with the hat | On the ground between the feet. In `Swim` it's the water line | 20 |
| Tumbleweed and Gopher | 0.95 m radius | The middle of the ball, 0.95 m above the ground. It rolls toward −Y | 23 |

The bone counts leave out the root, which never moves.

## Clips

All at 30 frames a second. Frame 0 and the last frame of a loop are the same pose, so play frames 0 up to but not including the last one. Every clip that isn't a loop ends where the next one starts.

| Model | Clip | Frames | Loop | What happens |
| --- | --- | ---: | :---: | --- |
| Vulture | `SitIdle` | 180 | ✓ | Hunched and bored, looks left and right, taps a flipper |
| | `MaskOn` | 54 | | Hears the car: neck up, mask on, wings ready |
| | `TakeOff` | 30 | | Runs on the spot in his flippers, then up |
| | `Fly` | 30 | ✓ | Big slow beats, kicking with his flippers |
| | `FlyGlide` | 120 | ✓ | Circles on the wind, still kicking |
| | `Land` | 42 | | Flippers first, then the mask goes back up |
| Heron | `StandIdle` | 210 | ✓ | On one leg, checks the other boot and shakes it |
| | `Startle` | 24 | | Sees the car and turns into a reed |
| | `ReedIdle` | 120 | ✓ | Bill to the sky, sways like the reeds. Only the eyes move |
| | `TakeOff` | 34 | | Runs three steps in the boots and flies |
| | `Fly` | 24 | ✓ | Neck in an S, heavy boots behind |
| | `FlyGlide` | 120 | ✓ | Checks whether a boot is loose |
| | `Land` | 48 | | Boots first, one hop, then up on one leg |
| Beaver | `GnawIdle` | 240 | ✓ | Eats the log like corn on the cob, looks over at the dam |
| | `Slap` | 50 | | Slaps his tail on the ground on frames 17, 26 and 35 |
| | `RunLoop` | 16 | ✓ | One hand on the hat, the log under the other arm. 1.1 m a loop |
| | `Dive` | 40 | | Two steps and a leap, belly first. Splash on frame 27 |
| | `Swim` | 24 | ✓ | Kicks along with the log as a kickboard |
| Tumbleweed | `Rest` | 180 | ✓ | The ball rocks in the wind, the gopher pants and dozes off |
| | `Peek` | 42 | | Pops out of the top, sees the car, dives back in |
| | `DashLoop` | 18 | ✓ | Runs for his life. One turn, 5.97 m |
| | `RollLoop` | 30 | ✓ | Just out for a run. One turn, 5.97 m |
| | `Bump` | 42 | | The car hit it: the ball squashes and springs, he goes round inside |

The order in the game:

- Vulture: `SitIdle` → `MaskOn` → `TakeOff` → `Fly` or `FlyGlide` → `Land` → `SitIdle`
- Heron: `StandIdle` → `Startle` → `ReedIdle` → back to `StandIdle` with a short blend if the car stays away, or `TakeOff` → `Fly` or `FlyGlide` → `Land` → `StandIdle`
- Beaver: `GnawIdle` → `Slap` → `RunLoop` → `Dive` → `Swim`. Blend `Slap` into `RunLoop` over about 5 frames
- Tumbleweed: `Rest` → `Peek` → `DashLoop`, and after a hit `Bump` → `RollLoop`

## Moving them

- **Birds up and down.** Start lifting on frame 8 of `TakeOff` and reach about 4 m/s at the end: the wings swing 0.7 m below the origin. In `Land` the feet touch the ground around frame 17.
- **Rolling.** One turn is 5.97 m. Play `RollLoop` at speed ÷ 5.97 and `DashLoop` at speed ÷ 9.95 of the normal rate and the ball never slides.
- **Folded and open wings** are both in the mesh. The pair that isn't needed is shrunk to almost nothing by its bones, and they swap in two or three frames.

## Material and paint

Each model has one mesh per level of detail, `_LOD0` to `_LOD3`, all on one skeleton, and one opaque two-sided material called **Wildlife**. There are no textures. As in art/plants, Blender's **Dye** becomes **COLOR_0** and RGB is the linear base colour.

**Different from the plants:** alpha isn't wind, it's shine. Roughness goes from 0.62 at alpha 0 to 0.12 at alpha 1, for eyes, rubber boots and the hard hat. Metallic is 0. Never use alpha as opacity.

| Triangles | LOD0 | LOD1 | LOD2 | LOD3 |
| --- | ---: | ---: | ---: | ---: |
| Vulture | 11,438 | 5,010 | 1,188 | 592 |
| Heron | 9,634 | 4,480 | 1,160 | 544 |
| Beaver | 9,198 | 3,744 | 995 | 499 |
| Tumbleweed | 5,392 | 1,680 | 546 | 144 |
| Gopher | 4,894 | 1,880 | 605 | 266 |

Good distances to start testing with: LOD0 up to 15 m, LOD1 up to 40 m, LOD2 up to 90 m. LOD2 and LOD3 only hold up when they're small. All four levels side by side: [Vulture](renders/levels-vulture.jpg) · [Heron](renders/levels-heron.jpg) · [Beaver](renders/levels-beaver.jpg) · [Tumbleweed](renders/levels-tumbleweed.jpg)

## Export

Use Blender 5.3.1 from this directory. Each GLB is written beside its blend, loaded again and compared: triangles, size, paint at every vertex and every bone in every clip. GLBs are local build products.

```
blender --background --factory-startup --python-exit-code 1 --python export.py
# Only some of them
blender --background --factory-startup --python-exit-code 1 --python export.py -- Vulture Heron
```

The scripts in `source` made the models. They run with Blender's Python module (`pip install bpy==5.3.1`), for example `python source/build.py Vulture`.

- `build.py` makes the blends again and overwrites them.
- `check.py` looks for jumps in the loops, between clips that follow each other, and feet in the ground.
- `closeups.py`, `levels.py` and `scenes.py` make the pictures, and `film.py` a short film of the moves.

## Pictures

| | | |
| --- | --- | --- |
| ![](renders/vulture-sits.jpg) | ![](renders/vulture-mask.jpg) | ![](renders/vulture-flies.jpg) |
| ![](renders/heron-stands.jpg) | ![](renders/heron-reed.jpg) | ![](renders/heron-flies.jpg) |
| ![](renders/beaver-stands.jpg) | ![](renders/beaver-slaps.jpg) | ![](renders/beaver-runs.jpg) |
| ![](renders/tumbleweed-rolls.jpg) | ![](renders/tumbleweed-peeks.jpg) | ![](renders/tumbleweed-face.jpg) |
