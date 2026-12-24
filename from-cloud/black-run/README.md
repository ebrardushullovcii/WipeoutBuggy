# Black Run's finished look, imported in the cloud

**Two parts that belong together: one commit to take, and the imported files to unpack.** Don't merge the whole branch, the files in this folder have no place in `next`. This replaces the plain race that was here before.

- **Needs the finished moon first,** because its tools draw the things on Black Run too. See [moon-map](../moon-map/README.md)
- **Built on:** `next` at `51664075`
- **Engine:** 5.9.0, changelist 61469031. The branch name is `UE5`, because it's Epic's Linux container

## Put it in

1. **Take the commit** "Black Run's finished look": `git cherry-pick a150d1b629`.
2. **If shared files clash,** take everything else from the commit and use `git -c core.autocrlf=false apply --3way --ignore-whitespace from-cloud/black-run/finished-look.patch` for these. It only holds code, tools and docs.
3. **Delete `Art/Race/Tracks/BlackRun`, `Art/Race/Materials/BlackRun` and `Art/Parts/race_BlackRun` in `Game/Content`,** because many pieces have new names. Then unpack `black-run.tar` there. `black-run-new-files.txt` lists every file with its checksum.
4. **Compile.** `BlackRunLook.cpp` is new.

`check_package.py` finds every piece, together with the moon's package.

## What changes outside the race's own folder

| File | Why |
| --- | --- |
| `export_race.py` | One line, the same as in the finished maps: the kind of ground comes from the layer `Kind`, if there is one |
| `build_content.py`, `build_race.py` | A race can have a sky of its own. Only one with `sky_top` in its settings gets it, so every other race and map stays the same |
| `races/BlackRun.json` | Calls the look during the export, and has its sun, sky and haze |
| `BlackRunLook.cpp`, new | F1 page "Black Run: what you see", nine switches that are saved |
| `how-to-run.md` | The F1 page |

## Checked in the cloud

- **Same race:** ground, road, solid shapes, drops and markers are the same as in the plain race, 415 in all. The game's own track comes out byte for byte the same, and so does the route
- **Nothing new in the way:** nothing stands between the kerbs, up to 5 m above the road
- **Four races** with a simulated player and seven rivals: nobody got stuck, 4 falls in 32 drives. The plain race had 1 to 5 falls in every race of 8
- **Pictures from the running game** at the start, on the climb and at the finish show paint, sky and light

**Not checked:** light and colours as a real graphics card shows them, frame rate, and the F1 page by hand.

## Please measure on the PC

1. **The speed test in Black Run,** next to another race in the same session. The race has 1.53 million triangles, was 0.98 million. Nothing is see-through, nothing decorative moves, and clouds, chairs, arrows and everything far away cast no shadow.
2. **The same with each switch** of "Black Run: what you see" off. The posts (446) and the clouds beside the climb are the ones to watch.
3. **The three DROPs** are the only movable parts, as before. They still cast a shadow, because it shows where they hang.

And please look at:

- **The orange arrows and the black and cream kerb.** The arrows lie 7 cm above the road. In the cloud, which can only draw the rough version of Nanite shapes, the road swallows parts of them. A real card should show them whole. If it doesn't, `NANITE` for the pieces `Packed_snow` is the place to look
- **Is the snow too pink on the climb?** `sun_color` and `sky_light_color` in `races/BlackRun.json` change it
- **The moon from below,** whether the cheese is bright enough
