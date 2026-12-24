# The moon's ground with sharp edges, and Black Run's penguins

**Three commits to take, and one small archive to unpack.** It needs the finished moon and Black Run, which are already on `after`. Don't merge the whole branch.

## Put it in

1. **Take the commits,** oldest first: `git cherry-pick 176c7f9 148c22b 02bda08`. They sit on `after` at `9aa4541`.
2. **Unpack `moon-ground.tar`** in `Game/Content`, over what's there. Delete nothing. `moon-ground-new-files.txt` lists all 17 files with their checksums. New is `Art/Materials/M_Moon`. The levels `Moon` and `BlackRun` are in it, too.
3. **Compile.** `MoonLook.cpp` changed.

If a level has changed on the PC since it was imported, leave mine out and build it there: `WB_STAGES=map` for the moon, `WB_RACE=map` for Black Run. Neither needs Blender, except that Black Run's `layout.json` has to be exported first.

| Commit | What |
| --- | --- |
| `176c7f9` | Pictures for Abandon Ship's README, nothing for the game |
| `148c22b` | Black Run: four penguins hung in front of the ice bridge's wall. They stand on the ground now, 22 m further on |
| `02bda08` | The moon: eyes, brows, grin, teeth, holes, roads and ski jump have sharp edges at any distance |

## How the edges work

The ground has one colour per metre, so every edge faded over a metre. The new material, `M_Moon`, works the edges out for every pixel, from the distance to the nearest road, grin, brow and hole. These distances lie in two UV layers of the ground.

- **No picture,** so nothing to load or to run out of sharpness
- **Two noise samples** instead of the six that `M_Painted` takes, but more arithmetic
- **Sun, sky and every colour** stay as they were. The brown shade beside the roads is a little softer
- **Same ground to drive on:** 33 solid shapes, 127 markers and the kinds of ground are the same as in the plain layout

Black Run and Abandon Ship don't have this weak spot. Their roads are painted per face, and their arrows are shapes of their own.

## Checked in the cloud

- **Close-up pictures from the running game** of an eye, the grin, a hole, a road and the square round the tank
- **The F1 switch** "Sharp edges in the painted ground" does what it says, on and off
- **Black Run's moon from below** is bright gold in the game, 600 m before the finish. Nothing changed there
- **`check_package.py`** finds every piece

## Please measure on the PC

- **The moon with the switch on and off** shows only what the drawing over the paint costs, because off still runs the same material. For the real difference, compare with a speed test from before this commit.
- **By eye:** drive over the rim of an eye and up the ski jump
