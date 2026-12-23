# Wipeout Buggy · Nine hats for the water tank

High Tide already has eyes, goggles and a duck. Now it has a wardrobe. The plan is section 8 of [docs/more-surprises/models.md](../../docs/more-surprises/models.md). How you win each hat is in [docs/more-surprises.md](../../docs/more-surprises.md#hats-for-the-water-tank). Hats are only for looks.

![All nine, each on the healthy and on the badly hurt tank](renders/all-nine.jpg)

`tank-hats.blend` holds everything. One unit is one metre, Z is up, the front is −Y. The one picture is packed.

| Hat | What you see | Size, W × D × H in m | Triangles: full, `_LOD1`, `_LOD2` |
|---|---|---|---:|
| `SunHat` | Straw, a hibiscus, and the price tag is still on: FINAL SALE 3.99, NO RETURNS | 15.3 × 15.9 × 7.4 | 3,286, 1,152, 352 |
| `IceCreamCone` | Upside down, strawberry over vanilla, melting down one side, the cherry already sliding | 16.2 × 14.3 × 17.4 | 4,630, 1,718, 368 |
| `MoonCheese` | Full moon with holes and a big bite. A flag on a cocktail stick says YUM | 12.6 × 12.5 × 14.7 | 4,348, 1,600, 554 |
| `CowboyHat` | Far too small, so it sits on the tip of everything. Two sheriff's stars | 9.6 × 12.2 × 5.5 | 4,284, 1,224, 424 |
| `Cactus` | One arm up, one arm down, and it wears a smaller cactus that wears a flower | 11.0 × 16.6 × 12.4 | 4,444, 1,107, 372 |
| `SharkFin` | A costume fin on an elastic band, with bites and a plaster | 12.8 × 13.8 × 13.2 | 2,630, 984, 242 |
| `HardHat` | A dent, grey tape and two stickers: SAFETY INSPECTION, FAILED, REASON: ALL OF IT | 12.8 × 16.1 × 6.8 | 2,724, 1,150, 244 |
| `ShowerCap` | Ducks all over it, a pink frill and shampoo that never got rinsed out | 14.2 × 13.4 × 8.2 | 4,664, 1,252, 312 |
| `Crown` | King Kelvin's ring of golden surfboards, a size too big | 15.8 × 15.8 × 12.7 | 4,106, 1,776, 460 |

Each hat is `Hat_<Name>` with `Hat_<Name>_LOD1` and `_LOD2` on the skeleton `Hat_<Name>_Rig`. It has two bones, `Root` and `Hat`, the same in all nine. All 27 meshes share the material `M_TankHats` and the picture `source/maps/Tank_Hats.png`, 2048 × 2048, colour only. Roughness is 0.42 everywhere, metal 0. There is no collision.

Icons are in `icons`, 512 × 512, with the light and edge of [`art/icons`](../icons/README.md). They have no eyes.

![The nine icons](renders/icons.jpg)

## Where a hat goes

Three empties in the file, and the same numbers in [places.json](places.json), in the axes of [`art/water-tank`](../water-tank/README.md). Put the hat's origin there. All nine use the same three.

| Place | For | What it looks like |
|---|---|---|
| `Hat_Up` | State 0 | On the bend of the right pipe, where it comes over the rim, leaning outwards by 26° |
| `Hat_Down` | States 1 and 2 | Slipped over the rim and over the tank's left eye, the one at +X (`HT_S1_Eye_Right`). The other eye stays free |
| `Hat_Floor` | State 3 | On the ground in front, on the right, just outside the flood. Move it to the height of the ground there |

**Not on the back of the rim, as planned.** That was tried first. There the wave comes 2.4 m over the rim and the duck passes every 22 seconds, so a hat has to lean back by 48° to stay clear. From the front, the rim then hides the flat hats almost completely. On the pipe it touches neither.

**`Hat_Down` has to turn with the face.** In the game the goggles turn towards the car. Turn the hat by the same angle round the tank's middle, but only between **−75° and +25°** (`yaw_min` and `yaw_max` in the json, Blender's direction, anticlockwise from above). Beyond that it would hit the pipes. The hat then waits there while the face looks further round.

![Burst: the hat lies next to the flood](renders/floor.jpg)

## The clip

`Hat_Bounce`, 30 frames at 30 fps, once, one clip for all nine. Play it when the tank is hit. The hat is pressed flat on frame 3, is highest on frame 9 at 1.75 m, lands on frame 15 and hops once more. The first and last frames are the resting pose, so it can be cut off at any time and started again.

**A suggestion for the changes:** move from `Hat_Up` to `Hat_Down` in about 0.7 seconds, in an arc round the tank and not in a straight line, then play the bounce. In state 3 let it fall for about a second. These movements aren't in the file and haven't been tried.

## Fit

`source/fit.py` compares the real triangles of every hat with the finished tank. The wave and its duck are turned once all the way round in steps of 4°, at full water plus 25 cm for sloshing.

| Check | Result |
|---|---|
| `Hat_Up` against duck, wave, pipe, high board, and the goggles in every direction | Nothing touches, all nine |
| `Hat_Down` against the brows, lenses and eyes, states 1 and 2 | Nothing touches, all nine |
| `Hat_Down` against the lifebuoy | Five hats rest without touching. Four press into it: `IceCreamCone` and `ShowerCap` in both states, `SunHat` and `SharkFin` only in state 1 |
| Turning `Hat_Down` with the face | Free from −75° to +25° for every hat |

![King Kelvin's own crown on the right, enlarged to the same size](renders/with-kelvin.jpg)

The crown has the recipe and the proportions of King Kelvin's, 4.55 times as large, so it's 15.8 m wide.

## Weak spots

- **Not tested in Unreal.** Neither the import nor the clip.
- **Not tested on the three maps.** The pictures use the tank's own stage. `Hat_Floor` may be on a road or a slope there.
- **The crown is duller than Kelvin's.** His gold is half metal, and one picture for all nine leaves no room for a metal map.
- **`CowboyHat` is 9.6 m wide and 12.2 m deep,** smaller than the 12 to 16 m in the plan. It's the joke, but it's also the hardest to see from far away.
- **Seen from the left, the tank covers most of `Hat_Up`.** From 80 m away, only 0 to 30% of a hat shows from there, and the sun hat disappears completely. From 200 m it's 23 to 83%. From straight ahead, the right and behind, at least 70% of every hat shows.
- **`Hat_Down` rarely covers the whole eye.** The cactus, the moon cheese and the shark fin leave part of it peeking out.
- **Water jets, tears and closed eyelids weren't part of the fit check.** A leak may shoot through a hat.
- **During the bounce, contact wasn't measured.** The hat moves away from the tank, but it also tips by 10°.
- **On the ground,** the drips of the cone, the sun hat's tag and the foam sink in by up to 2.8 m.

## Make it again

Blender 5.3.1 as a Python module: `pip install bpy==5.3.1 pillow numpy`. No graphics card needed. Run in `source`:

```sh
python paint.py                 # the picture
python look.py Cactus           # quick look, LOD=1 or 2 for the lighter ones
python fit.py                   # places.json and the table of contacts
python package.py               # the .blend, 27 GLBs in ../glb, and loads them again
python icon.py                  # the icons
python pictures.py pair Crown   # on the tank. Also driver, far, floor and back
python studio.py                # each one on its own
python sheets.py                # puts the pictures into ../renders
```

The GLBs, `work` and `glb` aren't in Git. The scripts read `water-tank`, `icons`, `weapons-and-items`, `bosses`, `map-coast`, `drivers` and `hero-buggy` and change nothing there.
