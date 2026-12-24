# Abandon Ship's finished look, imported in the cloud

**Two parts that belong together: one commit to take, and the imported files to unpack.** Don't merge the whole branch, the files in this folder have no place in `next`.

- **Needs what's on `after`** since `65393d40`: `look.sky_top` for a race's own sky, and the ground's kind from the layer `Kind`
- **Built on:** `after` at `1a2f555`
- **Engine:** 5.9.0, changelist 61469031. The branch name is `UE5`, because it's Epic's Linux container

## Put it in

1. **Take the commit** "Abandon Ship's finished look": `git cherry-pick 312c4ff`.
2. **If shared files clash,** take everything else from the commit and use `git -c core.autocrlf=false apply --3way --ignore-whitespace from-cloud/abandon-ship/finished-look.patch` for these. It only holds code, tools and docs.
3. **Delete `Art/Race/Tracks/AbandonShip`, `Art/Race/Materials/AbandonShip` and `Art/Parts/race_AbandonShip` in `Game/Content`,** because many pieces have new names. Then unpack `abandon-ship.tar` there. `abandon-ship-new-files.txt` lists every file with its checksum.
4. **Compile.** `AbandonShipLook.cpp` is new.

`check_package.py` finds every piece, on a Content folder that never had this import.

## What changes outside the race's own folder

| File | Why |
| --- | --- |
| `build_race.py` | One setting more for a race's paints: `dye_gamma` from its own file, as the maps have it. The others keep 2.2, which is what they had |
| `races/AbandonShip.json` | Calls the look during the export, and has its sun, sky and haze. `dye_gamma` 1.5 is the cruise ship's |
| `AbandonShipLook.cpp`, new | F1 page "Abandon Ship: what you see", twelve switches that are saved |
| `how-to-run.md`, `art/README.md` | The F1 page, and that the race isn't gray any more |

## Checked in the cloud

- **Same race:** ground, road, solid shapes, drops and markers are the same as in the plain race, 451 in all. The game's own track comes out byte for byte the same, and so does the route
- **One thing you see is lower:** the road's shoulder beside the two shortcuts. It stuck out through the planks, up to 1 m above what the car drives on. Now the drawn road is within 6 cm of it
- **No dark crack** where the shortcuts lie over the road: their edges slope down to it
- **Nothing new in the way:** nothing new stands between the kerbs, up to 5 m above the road
- **Four races** with a simulated player and seven rivals: nobody got stuck, 1 fall in 32 drives
- **Pictures from the running game** at the start and on the car deck show paint, sky and light.

**Not checked:** light and colours as a real graphics card shows them, frame rate, and the F1 page by hand. All twelve switches do find their pieces.

## Please measure on the PC

1. **The speed test in Abandon Ship,** next to Black Run in the same session. The race has 2.5 million triangles. Nothing is see-through, and nothing decorative moves.
2. **The same with each switch** of "Abandon Ship: what you see" off. The ceilings, which throw the shadows, the corn (1,398 pieces) and the posts (484) are the ones to watch.

And please look at:

- **Is it too dark inside?** The lamps glow, but light nothing. `sky_light` and `sun` in `races/AbandonShip.json` change it
- **The arrows and the paint on the walls** lie a few centimetres in front of what they're painted on. They shouldn't flicker
