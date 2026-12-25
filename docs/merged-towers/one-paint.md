# Merged towers with one paint, and lighter far away

A merged tower was already one mesh, but with 2 to 8 paints, and every paint is a draw of its own. It also had only three versions: 102,000 to 184,000 triangles up close, 43,000 to 89,000 from 52 m on and 13,000 to 26,000 from 118 m on, however far away it was. Now each of the 14 towers, and the seven small things they send out, has **one paint plus its glass** (0 to 2 more), and a tower has **five versions**.

| Shows from | What it is | Triangles |
|---|---|---|
| 0 m | the same points as before | 102,000 to 184,000 |
| 40 m | the same as the old second version, 12 m sooner | 43,000 to 89,000 |
| 75 m | the same as the old third version, 43 m sooner | 13,000 to 26,000 |
| 140 m | new | 6,000 to 13,000 |
| 230 m | new | 4,000 to 8,000 |

The small things keep their versions and distances, and get only the one paint.

**State: made, counted and pictured in the cloud. No frame rate was measured, and nobody has seen it on a real graphics card.** The switch is on.

## What it saves

Counted in `merged_14` (45 normal and 14 merged towers, 700 surfers), one run each way:

| | As before | One paint |
|---|---:|---:|
| Draw orders of all towers | 177 | 117 |
| Shadow orders of all towers | 172 | 112 |
| Triangles of all towers | 1,060,000 | 561,000 |
| Draw orders of the whole scene | 507 | 469 |
| Triangles of the whole scene | 2,949,000 | 2,463,000 |

A surprise with 16 draw orders came up only in the run with one paint, so the scene saves less there than the towers do.

## Put it in

`.\Import-Merged.ps1 -Step one` in `Game/Tools`, after compiling. It needs the imported merged towers and a graphics card, but no Blender. It took 3.5 minutes in the cloud on four processor cores, and makes 66 MB in `Content/Art/Merged/One` plus `Content/Data/merged_one.json`. The normal `.\Import-Merged.ps1` does it too, as its last step. Without it the game draws the merged towers as before, and says so in its log ("no merged_one.json").

`WB_MERGED=CarWash,DunkTank` makes only some of them, if you start `build_merged_one.py` yourself.

## Compare it

- F1 > Speed test > "Merged towers: one paint, lighter far away", or `wb.MergedOne 0` and `1`. It works right away.
- Speed: `-SpeedTest=merged_14 -SpeedCompare=MergedOne`
- On film: `.\Compare-Looks.ps1 -Scenes merged_14 -Looks 'Before: wb.MergedOne=0; After: wb.MergedOne=1'`

**Up close nothing should look different.** [10 m from the tower](close-10m.jpg) and [28 m](close-28m.jpg) show all 14, the old way left and the new way right. At 10 m the pictures differ by less than one step of 255 on average.

**Far away you can find differences if you look for them.** [far.jpg](far.jpg) shows the two new versions about as large as they are at 90 m, so larger than you ever see them: small letters go missing, the eel's smallest bulbs too, and round things get corners.

The pictures come from a graphics card in software with the older kind of shadows. Please look at the shadows on the PC.

## How it works

- `Game/Tools/build_merged_one.py` makes the material, one instance per tower, and says what to join. `UTowerSkinTools::JoinMerged` joins, in the editor only.
- The paint's number lies in the last picture channel, where the third bone's share was. The material works that share out from the other two. A small table in the material says how rough, how metal, how bright and which of up to five pictures each paint has. So no picture had to be made again.
- `FMergedArt` picks the version. In fast mode ("Merged towers get lighter nearer") they come sooner, the two lightest from 60% of the way at the earliest.
- A lamp that blinks changes its line in the table (`FMergedArt::Light`).

**Traps for whoever thins a mesh that bends:**

- Thin each bone's pieces by themselves, or a hand sticks to the thing next to it.
- The Frankenfridge holds three snowmen in the same place, each on its own bone. Pieces that share a point but not a bone aren't one piece. Otherwise the thrown snowman stays stuck in the fridge.
- Thin planks vanish as a whole, and the buckets turned black. If less than 80% of a group's surface is left, it keeps more triangles.
- An import from before 24 December has a near paint that throws no shadow. If only the old towers lack shadows, import the merged towers again.
