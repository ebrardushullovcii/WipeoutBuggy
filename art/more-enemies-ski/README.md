# The other enemies in the ski valley

**Models by an agent, 26 December 2026.** Same skeletons, clips and sizes as on the coast, so nothing about the fight changes. They go with the six surfers from [../surfers/crowd-ski](../surfers/crowd-ski/README.md).

![The breaker, a small surfer, the kite surfer, the carrier and the goose knight](renders/five.jpg)

[From behind](renders/five-back.jpg) · [The three small surfers](renders/penguins.jpg)

| File | What they wear | Triangles, near to far | On the coast or dam |
|---|---|---|---|
| `tower-breaker-ski` | Two giant snowballs for fists, icicles in his moustache, red hotel pyjamas and bunny slippers | 19,094 / 4,534 / 1,440 / 404 | 18,182 / 3,970 / 1,136 / 360 |
| `small-surfer-ski` | Penguin costumes and an ice floe with a fish on it. The third one isn't wearing a costume, he's a real penguin | 3,504 / 899 / 280 | 2,300 / 899 / 291 |
| `kite-surfer-ski` | Hangs from chair number 7 of the chairlift. Lost skis are its wings | 7,884 / 4,343 / 1,080 | 5,674 / 3,199 / 1,098 |
| `crowd-carrier-ski` | Nine kids in one yeti | 17,056 / 5,905 / 1,693 | 14,900 / 4,998 / 1,375 |
| `car-hunter-ski` | The goose has earmuffs, a scarf and skis. The knight's lance is an icicle | 8,790 / 4,490 / 1,180 | 7,290 / 3,600 / 1,195 |

- **One paint each,** as before. The new parts take their colours from an empty corner of the old picture. The small surfers' second and third picture lie beside the file, where the import finds them.
- **Close up, they have more triangles than on the coast.** The far versions of the kite surfer and the goose and both lighter ones of the small surfers have no more than the coast's: `LIMIT` in `source/dress.py` holds them to that.

## Not checked yet

- Every frame of every clip. The breaker's snowballs are bigger than his old fists and may touch his body when he cheers or falls.
- How they look and what they cost in the game.

## Rebuild

`python source/dress.py [breaker small kite carrier goose]` with Blender's Python. It opens the finished models of the coast and the dam, takes parts off, dyes the picture and adds the new parts. Those files stay as they are.
