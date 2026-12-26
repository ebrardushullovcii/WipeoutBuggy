# The other five at the airport

![Small surfer, breaker, carrier, goose and kite, from the front and from behind](renders/lineup.jpg)

They go with the [six surfers](../surfers/crowd-airport/README.md), who have waited nine years for their flight. These five have given up waiting and taken jobs there. Same bodies, skeletons and clips as on the coast. The game only swaps the mesh and the picture.

| | At the airport | Triangles, LOD0 / 1 / 2 / 3 |
|---|---|---:|
| `tower-breaker` | A baggage handler with a huge suitcase as each fist: FRAGILE. Ear protectors, so he hears no complaints. THIS SIDE UP in front, WE CARE (WE DON'T) behind | 16,192 / 3,972 / 1,118 / 340 |
| `small-surfer` | An unaccompanied MINOR with a children's suitcase that looks like a duck. Three looks | 2,291 / 881 / 272 |
| `kite-surfer` | Hangs from an inflated life vest: BLOW HERE IF YOU MUST. The belt trails behind, the board is a safety card | 5,044 / 3,135 / 1,069 |
| `crowd-carrier` | Nine kids in one flight attendant: HELLO, I AM ONE. On the back: HONESTLY CABIN CREW. Drinks are served | 12,976 / 4,899 / 1,300 |
| `car-hunter` | The goose has a boarding pass, seat 1A, as big as a blanket. The knight waves the planes in with a traffic cone on his head, and his lance is a stop sign: STOP, PLANES TOO | 6,556 / 3,528 / 973 / 352 |

No enemy has more triangles than its coast version. One picture and one paint each, small surfers one more for each look (`small-surfer-airport-color-b.png` and `-c.png` beside the .blend). No shape comes from the paint or the UVs.

**From far away:** two brown boxes low on the ground are the breaker, a yellow duck on top of somebody is a small surfer, a big yellow U in the sky is the kite, a tall red shape is the carrier, and an orange cone above white wings is the goose.

## Checked

- `check.py` and `goose_check.py`: skeleton, clips, names, limits and every frame's poses are the coast's, and the exported files match.
- `poke.py` and `goose_poke.py` played every frame of every clip. What remains is short and mostly in the wipeouts:
  - Breaker: when he cheers or falls, his suitcases go up to 30 cm into his head and ear protectors.
  - Kite: in the crash the cords go 17 cm through the vest, as they do on the coast. The belt brushes the head while falling.
  - Carrier: the scarf goes 19 cm into a sleeve in Attack.
  - Goose: a wing touches the cone in Hit, and in Wipeout the cone ends up in the ground, because the knight lands on his head.
- Imported with Unreal 5.9 in the cloud without an error. Colours in the game's own light and the frame rate still have to be seen on the PC.

## Rebuild

`source/airport_paint.py` and `source/goose_paint.py` paint the pictures (Pillow and NumPy). Then in Blender:

```sh
blender -b -P source/make.py -- small          # also kite and carrier
blender -b -P source/breaker.py
blender -b -P source/goose.py
```

`Game/Tools/Import-Clothes.ps1` brings them into the game. The scripts load those of the desert and the car hunters with a few lines swapped, and never change them.
