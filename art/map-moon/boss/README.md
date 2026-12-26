# King Kelvin on the moon

![Fresh, cracked, broken and in his puddle](renders/king-moon.jpg)

He comes back halfway through the moon and has heard that you can't breathe up there. So he wears the goldfish bowl, crown on top, water still inside. **The goldfish is on your side.** Kelvin hasn't noticed.

Same king, same skeleton, same moves, same fight. Only the parts on his head change.

| Step | What you see | Triangles, coast | On the moon |
|---|---|---:|---:|
| 0 | The bowl with gravel, a castle and a very smug fish that swims beside his cheek | 91,752 | 89,440 |
| 1 | A crack with a plaster on it, and less water | 93,722 | 92,748 |
| 2 | The top is gone, more plasters, and the fish looks out with a small crown of its own | 83,080 | 89,878 |
| 3 | The wreck of the bowl floats in his puddle and the fish is its captain | 58,674 | 54,278 |

## How it is made

- `king-moon.blend` holds only the seven new parts. `Game/Tools/boss_clothes.py` says which boss they go on, what he takes off (his wig, and the crown where it was) and what he keeps. The king's own file in [surfer-king](../../bosses/surfer-king) isn't touched.
- The parts hang on the bones of his wig. So the bowl flies off his head in Wipeout exactly where the wig did, and the fish bobs on a side curl.
- Solid parts take the nearest colour in the king's own picture, at most 4% off, so they need no paint of their own.
- The glass and the water are one part per step, see-through, with colour and strength in the points. That's one extra draw call, only while he is there, only on the moon.

## Weak spots

- Glass inside glass isn't sorted, so from some sides the water in front may cover the fish more than it should.
- Fast moves with the plunger close to the head can go through the glass.

## Rebuild

```sh
blender -b --factory-startup -P source/king.py
```

Then `Game/Tools/Import-Clothes.ps1`. In the game: F1, "Newer enemies", "The boss who comes back halfway wears new clothes" switches it on and off, and the boss page brings him.
