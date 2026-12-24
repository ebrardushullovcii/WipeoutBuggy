# Files to fetch: five home cars

Finished files for the Snow Cat, Popcorn Harvester, Runaway Piano, Lost Luggage and Flying Saucer and their five drivers. **Nothing has to be imported by hand.** Unpack the two tars, copy the tables, build, done. The code, tables and docs are in the commits before this one, and only those should be merged. What it all is: [docs/home-cars.md](../../docs/home-cars.md).

## How

From the repo's main folder, with Unreal closed:

```sh
cd from-cloud/five-home-cars && sha256sum -c checksums.sha256 && cd ../..
tar -xzf from-cloud/five-home-cars/content.tar.gz
tar -xzf from-cloud/five-home-cars/parts.tar.gz
cp art/sound/engines.csv Game/Content/Data/engines.csv
for t in cars car_extras garage_stats garage_upgrades finale_cars duck_places drivers unlocks; do cp data/$t.csv Game/Content/Data/$t.csv; done
```

Both tars start at `Game/Content`. `new-files.txt` lists all files, and none of them existed before. `shared-files.txt` says which shared tables change and how.

| Tar | What's in it |
|---|---|
| `content.tar.gz` | `Art/Cars/<car>`, `Art/Drivers/<driver>`, 30 pictures for the menus in `Art/Screens`, `Data/cars/<car>.json` and `<car>_places.json`, 90 engine sounds in `Data/engines` |
| `parts.tar.gz` | `Art/Parts/cars/<car>`: paint and source meshes that the cars above point to |

Made with Unreal Engine 5.9.0, CL 61469031, from the commits in this pull request, with the game's own import (`WB_STAGES=cars,drivers`). A full import on the PC makes the same files again.

## What to check on the PC

1. **The paint.** Here, without a graphics card, all five cars show up silver in the running game. Their materials are built exactly like those of the older drivers, with colour, roughness and normal pictures, so it should be this computer's fault. One look at each car settles it.
2. **How they drive.** Measured with robots, never felt by a person: the piano's drifts and the saucer's slow falling first.
3. **Weapons on the car.** `-MenuTest=homecars` puts six on each of them and then uses its trick in a crowd.
4. **The engines.** All five have sounds of their own.
