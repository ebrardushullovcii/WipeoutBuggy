# The airport's finished look, imported in the cloud

**Two parts that belong together: one commit to take, and the imported files to unpack.** Nothing has to be imported on the PC. Don't merge the whole branch, the files in this folder have no place in `next`.

- **Built on:** `next` at `706feefe`, which has the plain airport
- **Engine:** 5.9.0, changelist 61469031. The branch name is `UE5`, because it's Epic's Linux container

## Put it in

1. **Take the commit** "The airport's finished look": `git cherry-pick f694a23669`. It has the map, its source, plants, pictures, light and sky, the new F1 page and the small changes to shared files.
2. **If shared files clash** with another finished map, take everything else from the commit and use `git -c core.autocrlf=false apply --3way --ignore-whitespace from-cloud/airport/finished-look.patch` for these. It only holds code, tools, docs and the ground's check.
3. **Delete `Art/Maps/Airport`, `Art/Parts/map-Airport` and `Art/Parts/plants-Airport` in `Game/Content`,** because the pieces have new names. Then unpack `airport.tar` in `Game`. It writes to `Content/Art/Maps/Airport` and `Content/Maps/Airport.umap`. `new-files.txt` lists every file with its checksum, and `airport.tar.sha256` is the one of the archive.
4. **For the card in the menu,** import its picture with the stage `screens`. It's `art/map-airport/renders/overview.jpg`. The small round map stays as it is.
5. **Compile.** `AirportLook.cpp` is new.

**No other import stage has to run.** `paint`, `plants`, `meshes` and `map` ran here. What the level borrows from the rest of the game is in `shared-files.txt`, and all of it was there before.

## What changes outside the airport's own folder

| File | Why |
| --- | --- |
| `export_art.py` | One line, the same as in the other finished maps: the kind of ground comes from the layer `Kind`, if there is one |
| `AirportLook.cpp`, new | F1 page "Airport look": trees, flowers, paint, small things and everything beyond the fence on and off, and how pink the sky is |
| `maps/Airport.json` | Plants, sun, sky and haze |
| `data/ground-checked.json` | It knows the new file. The walking grid itself is the same, byte for byte |
| `how-to-run.md` | One line for the F1 page |

## Checked in the cloud

- **Same map:** the ground is the same to the last triangle, no solid shape moved by more than 3 mm, and grip and all 141 markers are the same as in the plain map
- **All 100 test drives** with the game's car: 82 arrive and 18 run out of time, as many as in the plain map, 98 of them with the same end. No car touches anything new, and the camera never ends up inside something. Random drives can still leave the map in the north and are put back, because nothing stops you at the edge
- **Imported from nothing** with the final models, without errors: 97 meshes, 18 plants, 3,655 things in 106 groups

**Not checked:** colours, light and frame rate in Unreal, the new F1 page by hand, and Visual Studio. The pictures in the [README of the map](../../art/map-airport/README.md) are from Blender.

## Please measure on the PC

1. **Frame rate** at the start, on the runway at X 200, Y -132 looking west, and in front of the board at -2, 66 looking north, next to the dam in the same session.
2. **The same with each switch** of "Airport look" off. The 1,176 trees beyond the fence are the first suspect, the paint on the ground the second. No plant casts a shadow.
3. **The arrows on the six belts.** `MapTrick.cpp` line 196 draws the moving shapes of all maps' tricks with shadows. `false` instead of `true` there turns them off.

And please look at:

- **Does the paint on the ground flicker** from far away? It lies 5 to 12 cm above it.
- **Are sky and light as pink** as in the pictures? All numbers are in `maps/Airport.json`, and `Import-Art.ps1 -Map Airport -Only look` is enough after a change.
