# The Runaway Chest

It looks like every other chest. Then it notices the buggy, grows two bare, hairy legs and runs for it. The rules are in [docs/more-surprises.md](../../../docs/more-surprises.md), the plan in [models.md](../../../docs/more-surprises/models.md). This page says what's in the file and how to use it.

![It cuts across the road in front of the buggy, with a normal chest on the right](renders/coast-chase.jpg)

`runaway-chest.blend` has three things. Each has a skeleton of its own, and all three stand on the same spot, turned the same way:

| Object | What it is | Bones | Triangles, near / far / farthest |
|---|---|---|---|
| `RunawayChest` | The box with legs, eyes and tongue | 14 | 10,972 / 3,942 / 1,271 |
| `Spill` | What falls out: 12 coins, a sock, a toothbrush, sunscreen, an escape plan and shorts with hearts | 18 | 3,792 / 1,020 / 356 |
| `Sand` | The heap it digs itself into, and nine clods | 11 | 894 / 282 / 78 |

One unit is one metre, Z up, front is −Y, 30 pictures a second. The origin is on the ground, in the middle under the box. `python3 source/export.py` writes nine GLBs into `glb`, which isn't in Git.

**Size:** use it at 1.7, like the normal chest. Sitting, it's the same box at the same size, to within 2 mm, so nobody can tell them apart until it moves. At size 1 the box is 1.7 m wide. Running, it's about 2.6 m high up to the lid and up to 3.2 m with the lid open and the eyebrows in the air. In the game, at size 1.7, that's 4.4 m and 5.4 m.

## Clips

Frame 1 is the first. Loops end on a copy of their first frame. Every clip starts in the pose the one before it ends in, so nothing needs blending.

| Clip | Frames | | What happens |
|---|---|---|---|
| `Chest_Sit` | 1–61 | loop | Same as `Loot_Idle` of the normal chest |
| `Chest_Notice` | 1–20 | once | The glasses slip down, the eyes pop out, it jumps and lands on its legs |
| `Chest_Run` | 1–17 | loop | Runs on the spot |
| `Chest_Skid` | 1–25 | once | Brakes on its heels and runs on, for sharp turns |
| `Chest_Trip` | 1–49 | once | Falls on its face. Everything flies out **on frame 14** |
| `Chest_Spilled` | 1–73 | loop | Lies there dizzy, for as long as the cards are up |
| `Chest_Dig` | 1–103 | once | Dives into the ground. One foot waves goodbye on frames 66–87 and is gone by frame 98 |

Play `Spill` only together with `Chest_Trip` and `Chest_Spilled`, and `Sand` only with `Chest_Dig`, from the same frame.

**For the import: only `Chest_Sit`, `Chest_Run` and `Chest_Spilled` are loops.** `Game/Tools/bake_props.py` goes by the name, and none of these three has a word in it that it knows. They need to be added there.

## In the game

1. **Sitting:** `Chest_Sit`, with the same beam of light as a normal chest.
2. **The buggy comes within 18 m:** `Chest_Notice`. Turn it away from the buggy on frames 8–13, while it's in the air. The beam goes out.
3. **Running:** `Chest_Run`. At size 1.7 and 12 m/s it needs 0.97 times the normal speed for the feet to grip. Other speeds: metres a second ÷ 12.3.
4. **A sharp turn:** `Chest_Skid`, and turn it on frames 7–13. Let it slide on a little.
5. **Touched:** the game pauses right away, as with every chest. Play `Chest_Trip` and then `Chest_Spilled` **while it's paused**, with the cards on top. It must run on real time, otherwise it freezes in mid-air. In the clip it slides 1.7 m forward by itself, times its size, so stop moving it.
6. **After both picks:** take away the chest and everything that fell out.
7. **Not caught within 20 seconds:** stop it and play `Chest_Dig`. Then take it all away.

**On slopes:** tilt all three things with the ground for `Chest_Trip`, `Chest_Spilled` and `Chest_Dig`. What falls out lies up to 5.1 m in front of the box (8.7 m at size 1.7), so on a slope half of it would be buried. While it runs, it can stay upright.

**Sand:** it's the colour of the coast's beach. Tint `Sand` to match the ground on roads, on Redwater and at the dam.

**Collision:** none of its own. A box like the normal chest's is enough. Nothing that falls out should be solid.

**F1 menu:** a button that puts a runaway chest 30 m ahead, one button for each clip, and lines for the first wave, the distance at which it notices you, its speed and its time.

**Sounds:** bare feet slapping on frames 1 and 9 of `Chest_Run`, one long scream from frame 9 of `Chest_Notice`, and a clatter on frame 14 of `Chest_Trip`.

## Materials

The box keeps the two materials of the normal chest, `M_Arsenal_Paint` and `M_Arsenal_Glow`. Everything new is in `M_RunawayChest`, with one set of pictures: colour 2,048 px, normal and ORM (roughness in green, metal in blue) 1,024 px. All three things share it.

## Good to know

- **Not tried in the game.** The clips, sizes and all nine GLBs are checked in Blender only.
- **Added to the plan:** `Chest_Spilled`, because the cards can stay up for a long time, plus the sock, toothbrush, sunscreen, shorts and escape plan.
- **Higher than planned** while it runs, by 0.6 m, because of the open lid and the eyebrows.
- **The feet slide a little:** they move between 3.6 and 4.3 m a loop instead of always the same.
- **The farthest version has no hair**, and you only see that from up close.
- **From behind there's no face.** When it runs straight away from you, you see the back of the box and the legs. It looks best while it cuts across.

## Pictures

| | |
|---|---|
| ![From the road](renders/coast-front.jpg) | ![Caught](renders/coast-caught.jpg) |
| ![Dug in](renders/coast-dig.jpg) | ![Notices the buggy](renders/close-notices.jpg) |
| ![Running](renders/close-runs.jpg) | ![Its legs](renders/close-legs.jpg) |
| ![Tripping](renders/close-bursts.jpg) | ![Everything it had on it](renders/close-spilled.jpg) |

## Building it again

Everything runs with Blender 5.3 as a Python module (`pip install bpy`), without a graphics card. In `source`:

| | |
|---|---|
| `maps.py` | Draws the escape plan, the label and the shorts |
| `package.py` | Builds, paints and animates everything, about 2 minutes |
| `check.py` | Measures the loops, the steps, the feet and the size |
| `export.py` | Writes the GLBs, loads them again and compares them |
| `look.py`, `pictures.py`, `icon.py` | Close-ups, pictures on the coast and the sticker in `../icons` |
