# The moon's finished look, imported in the cloud

**Two parts that belong together: one commit to take, and the imported files to unpack.** Don't merge the whole branch, the files in this folder have no place in `next`.

- **Built on:** `next` at `1592c950`, which has the joint commit `035fe0eb` with all five new maps
- **Engine:** 5.9.0, changelist 61469031. The branch name is `UE5`, because it's Epic's Linux container

## Put it in

1. **Take two commits:** "The moon map's finished look" and "The moon's lever casts no shadow": `git cherry-pick e2de1b8a5b cb24b64979`. The first has the map, its source, the pictures, the new F1 page and the changes to shared files.
2. **If shared files clash** with another finished map, take everything else from the commit and use `git -c core.autocrlf=false apply --3way --ignore-whitespace from-cloud/moon-map/finished-look.patch` for these. It only holds code, tools, docs and the ground's check.
3. **Delete `Art/Maps/Moon` and `Art/Parts/map-Moon` in `Game/Content`,** because the pieces have new names. Then unpack `moon-map.tar` there. **New on 24 December, 14:40 UTC:** it also brings `Art/Materials/MI_Moon_paint_Both`, which the first version forgot. Without it the flags were plain gray. `moon-map-new-files.txt` lists every file with its checksum.
4. **Import two pictures** with the stage `screens`: the menu's card (`art/map-moon/renders/overview.jpg`) and the small round map (`minimap-moon.png`).
5. **Compile.** `MoonLook.cpp` is new, `MoonTrick.cpp` changed. The commit and the files need each other: without the new files the lever's arm isn't there, without the code it points straight up.

## What changes outside the moon's own folder

| File | Why |
| --- | --- |
| `export_art.py` | One line, the same as in the other finished maps: the kind of ground comes from the layer `Kind`, if there is one |
| `MoonTrick.cpp` | The lever's arm swings to LOW, HIGH and WHY, and the three lamps sit on its dial |
| `MoonLook.cpp`, new | F1 page "Moon: what you see", six switches that are saved |
| `maps/Moon.json` | The new file, sun, sky and haze |
| `grid.py`, `ground-checked.json` | They name the new file. The walking grid itself is the same, byte for byte |
| `make_minimaps.py`, `minimap-moon.png` | Cheese colours |
| `how-to-run.md`, `map-tricks.md` | The F1 page and the lever |

`art/README.md` isn't changed, because five maps would clash there. Its line for the ship says "Like the next eight, still in plain shapes", which is no longer right for the moon.

## Checked in the cloud

- **Same map:** ground, 33 solid shapes and 127 markers are the same as in the plain layout
- **84 test drives** with the moon's gravity: all end the same way as on the plain layout, and no car touches anything new
- **Nothing of its own moves but the lever's arm,** and that casts no shadow. The map's look has no other movable part
- **Four rounds** with 30 waves, played by the robot: no crash, the car never got stuck. It won one. With the plain layout it was two of four, both are too few to compare
- **The lever** goes through all three settings in the running game

**Not checked:** colours, light and frame rate in Unreal. The pictures in the README of the map are from Blender.

## Please measure on the PC

1. **F1, "Speed test"** on the moon, next to the coast in the same session. The map itself is light (1.15 million triangles, about 63 parts, nothing see-through), so it should cost less than the coast. If it doesn't, something is wrong.
2. **The same with each switch** of "Moon: what you see" off. The dust cloud is the one to watch: big, near the camera, all round the map.
3. **Triangles in the ground:** it's one mesh of 789,000, as before.

And please look at:

- **Is the ground too bright?** The sun is 6.6 in `maps/Moon.json`, and the cheese is pale. If white parts glow, lower that first
- **Is the sky black enough,** and do the stars stay sharp?
- **The swan rockets** at the entrances, whether their size fits the surfers who come out of them
