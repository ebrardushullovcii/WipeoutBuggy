# The Gift Shop

![The counter, the jars and the buggy](shop.jpg)

LAKE IN A JAR. LAST ONE! There are eleven on the counter: LAST ONE, ALSO THE LAST ONE, REALLY THE LAST ONE. Every jar holds a small wave, and two hold a crab that surfs it: one on the counter, one in the huge jar on the roof. DO NOT SHAKE. A pelican runs the shop and keeps some of the stock in its beak. NO REFUNDS, NO REFILLS.

One side has a shirt: THE KING TOOK THE LAKE AND ALL I GOT WAS THIS SHIRT. The other has a postcard, WISH YOU WERE WATER, and a door: COME IN, WE ARE DRY. The back is for everyone who drives away: LAST CHANCE TO TURN AROUND. And for everyone who lands on the roof: NO DIVING.

[By the road where you arrive](arrival.jpg)

## The files

**gift-shop.blend** is the map version. **gift-shop-lods.blend** has the lighter versions, `Gift Shop_LOD1` to `_LOD3`.

| Mesh | Stops the car | Size, W × L × H | Triangles | Lighter versions |
| --- | --- | --- | ---: | --- |
| `Gift Shop` | No | 10.2 × 7.9 × 6 m | 14,842 | 9,691 · 4,299 · 1,505 |
| `Gift Shop Solid` | Yes | 9.4 × 6.6 × 6 m | 60 | |

- **Origin:** on the ground in the middle. The counter looks along −Y.
- **Solid shape:** one box up to the flat roof at 3.5 m, and two on top for the sign and the big jar. The front is closed at the counter, so no car ends up between the jars. The awning hangs 1.1 m over it, more than 2.6 m above the ground.
- **The jars have no real glass.** The back half of each jar is a pale wall, and the front is open, with a few white lines as shine. So they need no see-through material. From behind they look like white jars.
- **Materials:** `Dam enamel`, `Soaked timber`, and `Signal lamp` for the bulbs. Paint is in the points, in `Dye`. No textures, no fonts.

## Placing it

- **In the pictures** it stands left of the road from the gate to the dam, at X −262, Y −226, turned by −60°, on ground that was levelled for the picture. The front looks at everyone who arrives.
- **It was never under water,** so there is no water line on it.

## Build it again

```
python build.py
python check.py        the test drives need numba
python photo.py
```
