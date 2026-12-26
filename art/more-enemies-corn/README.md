# Wipeout Buggy · Four more enemies, dressed for the farm

The tower breaker, small surfer, kite surfer and crowd carrier for Crop Circle County. They go with the six from [../surfers/crowd-corn](../surfers/crowd-corn/README.md). Same bodies, same skeletons, same clips as on the coast. The game only swaps the mesh and the picture.

| | On the farm | Triangles, LOD0 / 1 / 2 / 3 |
|---|---|---|
| `tower-breaker` | HANK, the farmhand. Dungarees with one strap, a carved pumpkin on each fist, and BORN IN A BARN on his back | 16,880 / 3,969 / 1,132 / 352 |
| `small-surfer` | A chick that hatched as far as its feet. Half the egg is the helmet, the other half the shorts, and it rides an egg box with two eggs left | 2,172 / 880 / 279 |
| `kite-surfer` | The kite is a crow that has carried this surfer for far too long | 5,577 / 3,136 / 1,062 |
| `crowd-carrier` | Nine chicks in one cow. The sign on its back says THIS IS THE FRONT | 11,438 / 4,899 / 1,305 |

![Hank](renders/tower-breaker.jpg)
![The chick](renders/small-surfer.jpg)
![The crow](renders/kite-surfer.jpg)
![The cow](renders/crowd-carrier.jpg)

**Telling them apart:** blue dungarees with two orange pumpkins is the breaker, a blue egg box with a flag is a small surfer, dark wings in the sky are the kite surfer, and a tall black and white shape is the carrier.

## For the game

- `<name>-corn.blend` has the meshes `<name>_LOD0` and so on, on the coast's skeleton. Mesh, bone and clip names are the coast's.
- The small surfer has three looks: yellow, cream and brown chicks, with red, blue and pink flags. The two other pictures are `small-surfer-corn-color-b.png` and `-c.png` beside the file.
- `Import-Clothes.ps1` makes the Unreal files, `BreakerCorn_0` and so on. No code is needed.
- See them on the corn map. F1, "Newer enemies" has the switch between the farm's clothes and the coast's.
- Heights, distances, speeds, strength and collision stay as on the coast.

## Checked

- `check.py` passes for all four: skeleton, clips, names, triangle limits and GLBs.
- `poke.py` played every frame of every clip. The small surfer's egg box goes up to 8 cm into the arms in Attack, and in Tumble the flag's pole reaches 46 cm below the origin, the dam's mast 43 cm. That is fine as long as Tumble starts around 2 m up.
- When the kite surfer crashes, the crow's body goes through the cords for a moment.
- Not checked here: how they look in the game's light, and frames per second.

`source/make.py` builds them, `source/farm_paint.py` paints them, and `source/borrow.py` reuses the desert's and the coast's scripts with small changes.
