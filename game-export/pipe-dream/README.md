# Pipe Dream, ready for Unreal

**Files to fetch, not to merge.** The second race with all its finished pieces, exported so that the game's PC needs no Blender, and the changes the import needs. **None of it is compiled or tried in Unreal.**

The patch fits `next` at `5af304e4`. Merge the commit "big rocks beside the road" of this branch first, so the pieces in `art` match these files.

## Fetch it

In the repo's folder, in PowerShell:

```
git fetch origin claude/project-thread-6geyuz
git archive -o Game\Saved\export.tar FETCH_HEAD game-export/pipe-dream
tar -xf Game\Saved\export.tar -C Game\Saved --strip-components 1
Remove-Item Game\Saved\export.tar
git -c core.autocrlf=false apply --3way --ignore-whitespace Game\Saved\pipe-dream\import.patch
Copy-Item Game\Saved\pipe-dream\ArtCache\* Game\ArtCache -Recurse -Force
Game\Tools\Import-Race.ps1 -Only track,map -Track PipeDream -NoExport
Game\Tools\Build.ps1
```

`-NoExport` is what keeps Blender out of it. The coast has to be imported already, because the race uses its materials, sky and loose leaves. Then open F1, **Go racing**, **Race: Pipe Dream**.

## What the patch does

Salt Rush is built as before. Everything new hangs on one file, `Game/Tools/races/PipeDream.json`.

| | |
|---|---|
| Water | The last gorge gets its river, and both waterfalls move. The river runs away from the spillway. The lake in the distance moves too. No sea and no gulls |
| Plants | The race brings its own ten kinds: maples, birches and firs from the dam, Joshua trees, barrel cacti, ocotillos, marigolds and golden grass. They come from `plants-dam` and `map-redwater/look/plants` |
| Big rocks | Eight invisible simple meshes stop a car at 689 rocks within 25 m of the road. The rocks you see have no collision |
| Shadows | None from small props, grass, small plants, markings and everything in the distance. Props under 2.7 m disappear after 350 m |
| Distance | The dam and its lake stand on the horizon, in plain shapes |
| F1 | A page **Beside the road**: rocks solid or not, and rocks, grass and cliff layers on or off, to see what they cost. **Go racing** lists every race whose level is built |
| Finished game | `PipeDream` is packed along |

## What's in `ArtCache`

- `race_PipeDream`: 263 pieces, 147 lighter versions and `layout.json` with 1,478 placements, 104 MB. The biggest file has 6.5 MB.
- `plants-PipeDream`: ten plants, each in four versions, 1.2 MB.

**There are no textures,** so 2K doesn't come into it. All pieces are painted in their vertices.

**Lighter versions:** Unreal's Nanite thins the pieces out, like on the coast. To try the versions made by hand, set `nanite` to `false` in `PipeDream.json` and import again. Plants always use their own.

## Checked

- Every exported piece was loaded again and has the size and the triangles of the Blender scene.
- The race's driving test ran on the exported files. The big rocks change next to nothing: of 100 cars that get shoved, 98 finish at 62 km/h, 99 at 76 and 38 at 95. Without the rocks it's 98, 97 and 37.
- No invisible rock is closer than 1.4 m to the edge of the road.
- `build_race.py` ran to the end against a stand-in for Unreal, with Nanite and without. That shows its own mistakes, not whether Unreal accepts the files.
- Salt Rush exports the same models as before, byte for byte.
- The patch applies cleanly. The new F1 page was checked with clang against stand-in Unreal headers.

## Not checked

- The import, the compile, the look and the frame rate in Unreal.
- The change in `Import-Race.ps1`. There was no PowerShell to run it.

## Weak spots

- The falls have no mist. The game makes it together with the sea, and this race has none.
- The water in the drains of the spillway is only painted.
- The race has the coast's sky and light, not autumn's.
- On the third jump, one of 45 cars at 104 km/h now lands against a rock.
- The bathtub and the sneaking forest come from the thread of PR 135 and aren't in here.
