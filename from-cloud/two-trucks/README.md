# Files to fetch: tow truck, ice cream truck, ten small driver pictures

Finished files for the last two cars without a model, and for the small faces of the five newest drivers. **Nothing has to be imported by hand.** Unpack the two tars, copy one table, build, done. The code, tables and docs are in the commits before this one, and only those should be merged. What it all is: [docs/trucks.md](../../docs/trucks.md).

## How

From the repo's main folder, with Unreal closed:

```sh
cd from-cloud/two-trucks && sha256sum -c checksums.sha256 && cd ../..
tar -xzf from-cloud/two-trucks/content.tar.gz
tar -xzf from-cloud/two-trucks/parts.tar.gz
cp data/duck_places.csv Game/Content/Data/duck_places.csv
```

Both tars start at `Game/Content`. `new-files.txt` lists all files, and none of them existed before. No shared list changes, apart from two new lines in `duck_places.csv`.

| Tar | What's in it |
|---|---|
| `content.tar.gz` | `Art/Cars/TowTruck` and `IceCreamTruck`, `Data/cars/<car>.json` and `<car>_places.json`, both garage pictures and ten `driver-…-small` pictures in `Art/Screens`, the chain, the winch and the ice cream jingle in `Art/Sound` |
| `parts.tar.gz` | `Art/Parts/cars/<car>`: paint and source meshes that the trucks above point to |

Made with Unreal Engine 5.9.0, CL 61469031, from the commits in this pull request, with the game's own import (`WB_STAGES=cars`, and the same steps as `screens` and `sounds` for the new files only). A full import on the PC makes the same files again.

## What to check on the PC

Both trucks stay switched off (`Ready` is False) until you say they're good. Drive them from F1, pages "Tow Truck" and "Ice Cream Truck".

1. **The paint.** Here, without a graphics card, cars look pale or silver. One look at each settles it.
2. **How they drive.** Measured with robots, never felt by a person.
3. **The jingle.** It always plays while you drive the ice cream truck. Is it too loud after ten minutes? F1 has a line for it.
4. **`-MenuTest=trucks`:** weapons, tricks, the growing chain, the queue.
5. **Towing a tower isn't built.** The tow truck's bonus for towers promises it. Decide about that before you switch it on, see docs/trucks.md.
