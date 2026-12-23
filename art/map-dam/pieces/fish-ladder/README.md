# The Fish Ladder

![The queue, and a buggy that took the stairs](queue.jpg)

OUT OF ORDER. PLEASE USE THE STAIRS. The fish found a real ladder instead. They climb it with helmets and one rope for everybody. The rest take a number. NOW SERVING 3, and number 4 has been waiting for so long that only the bones are left. Number 907 is new. One fish did take the stairs. It sits on the wall and asks: ARE WE THERE YET?

The long sides say FISH LADDER and NO SWIMMING, in letters that grow with the wall.

[The steps, with the buggy](steps.jpg)

## The files

**fish-ladder.blend** is the map version. **fish-ladder-lods.blend** has the lighter versions, `Fish Ladder_LOD1` to `_LOD3`.

| Mesh | Stops the car | Size, W × L × H | Triangles | Lighter versions |
| --- | --- | --- | ---: | --- |
| `Fish Ladder` | No | 8.2 × 18.3 × 6.3 m | 17,881 | 11,401 · 4,367 · 1,692 |
| `Fish Ladder Solid` | Yes | The same | 60 | |

- **Origin:** on the ground in the middle. The front with the sign looks along −Y, the steps come up from +Y.
- **The way up it:** 25 steps, 7.05 m wide, from X −4 to 3.05. The solid shape is one smooth ramp of 17.2° to a height of 5.15 m, so the car doesn't rattle. The edges of the steps stand 6 cm above it, the inner corners 14 cm below.
- **The fish don't get hurt.** The queue, the ladder and the wall with the resting fish are solid shapes beside the way. Nothing stands in the air behind the top edge.
- **Underground:** everything goes on to 1.5 m below the ground, so small bumps leave no gap.
- **The old water line** is 5 m above the foot: algae below it, a pale ring just under the top.
- **Materials:** `Concrete • wet`, `Dam enamel`, `Soaked timber`, and `Signal lamp` for the headlamps and the red 3. Paint is in the points, in `Dye`. No textures, no fonts.

## Placing it

- **The foot belongs at Z 15,** because the full lake is at 20 m.
- **In the pictures** it stands near the start of road 2, at X 192, Y 110, turned by −130°, on ground that was levelled for the picture.
- **Leave room to land.** The coast's test car, on flat ground, jumps 9 m at 29 km/h, 17 m at 45, 25 m at 61, and 48 m at 94.

## Build it again

```
python build.py
python check.py        the test drives need numba
python photo.py
```
