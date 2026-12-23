# Wipeout Buggy · Tire roller

The enemy who gave up walking. He rolls downhill in a tractor tire, and you beat him by ramming him back through his friends. On the crowd's own body, its 21 bones and its movements. One unit is one metre, Z is up, he rolls towards −Y, **30 fps like the crowd**. Positions are in Blender axes. No downloaded models or generated images were used.

![The car has just hit him, and he rolls back through his friends](renders/ram.jpg)
![On his way down the coast road, next to the rubber surfer](renders/roll.jpg)

## The jokes

- **Coast.** Walking is for people without a tire. He regretted that after the first hill. The tire says THIS SIDE UP all the way around, with arrows in every direction. The flag on his swimming cap says HELP! on one side and WHEE! on the other. His face is green, his cheeks are full, and he's trying to keep it that way. A flip-flop and a starfish that he rolled over are still stuck in the tread. His number is 13.
- **Desert.** A wagon wheel. He's tied to the spokes with what looked like enough rope, and wears a cow cap with horns, because he thinks this is a rodeo. The rim says NO BRAKES and ~~NO~~ REGRETS.
- **Dam.** The drum of the town's biggest washing machine, with the programme still running: WASH, SPIN, BLEH. On the back it says HAND WASH ONLY. He has a shower cap and dish sponges for knee pads, and instead of the flag he flies the one sock that every machine keeps.
- **His end.** A stone throws him out. He lands on his back, and the tire rolls on without him. Then it turns around, comes back and drops over him.

| Coast | Desert | Dam |
|---|---|---|
| ![](renders/tire-roller.jpg) | ![](renders/desert.jpg) | ![](renders/dam.jpg) |

![In the desert, with that map's own surfers](renders/on-the-map-desert.jpg)
![At the dam](renders/on-the-map-dam.jpg)

More close up: [face](renders/tire-roller-face.jpg), [back](renders/tire-roller-back.jpg), [dizzy](renders/tire-roller-dizzy.jpg), [lifting the tire](renders/tire-roller-up.jpg), [thrown out](renders/tire-roller-thrown.jpg), [beaten](renders/tire-roller-down.jpg), [desert face](renders/desert-face.jpg), [back of the drum](renders/dam-back.jpg), [all three wheels](renders/three-maps.jpg), [next to the others](renders/next-to-the-others.jpg)

## Tell him apart

A black wheel, 2.4 m high, with big white splashes of paint that show how it turns. Nothing else in the crowd is black and round, and he's half a metre taller than the others. His head and the flag stick out at the side. In the desert the rim is white and wood in turn, in the dam the drum is pale metal with blue stripes.

![About 80 surfers from behind the car. He is there at 14, 26, 38 and 50 m](renders/crowd.jpg)
![The far half of the same crowd, three times as big](renders/crowd-far.jpg)

In this crowd he's clear at 14, 26 and 38 m. At 50 m, straight behind his friends, only the top of the tire looks out. He's faster than they are, so in the game he should mostly be in front of them.

## Files

| File | What is in it |
|---|---|
| `tire-roller.blend`, `tire-roller-desert.blend`, `tire-roller-dam.blend` | One for each map, with the same mesh names, bones and clips |
| `icons/tire-roller.png` | 512 × 512, clear background |

| Mesh | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---:|---:|---:|---:|
| `surfer-tire_LOD0` to `3`, coast | 11,714 | 4,812 | 1,310 | 436 |
| The same, desert | 13,650 | 4,880 | 1,342 | 486 |
| The same, dam | 13,318 | 4,686 | 1,488 | 492 |
| `surfer-tire-dizzy_LOD0` to `2`, spiral eyes | 308 | 100 | 60 | |
| `tire_loose_LOD0` to `3`, coast / desert / dam | 2,396 / 1,928 / 4,076 | 1,320 / 1,016 / 1,226 | 224 / 216 / 372 | 80 / 130 / 120 |

One material with one 2048 colour picture and one 2048 roughness/metal picture for each map, all packed. Together with the spiral eyes he stays below 14,000 / 5,000 / 1,700 / 670. At most 2 bones move a point.

## For the game

**He's one more look of the surfer.** Bones and rest pose are the crowd's, so his clips are only more rows in the picture of bone movements. Draw him at size 1.0, not 1.1, or the wheel no longer fits the ground it covers.

**The root stays on the ground,** straight below the middle of the wheel. The middle is 1.2 m above it. All clips are in place, the game moves him.

**The wheel hangs on the bone `board`.** Hide the bone, and the wheel is gone, for example when the gulls take it. Then he's a normal surfer with a cap and runs with the crowd's `Run`. Use `tire_loose` for the wheel that flies away. It has no skeleton, its origin is its middle, and it rolls towards −Y.

| Clip | Frames | When |
|---|---:|---|
| `Tire_Roll` | 36, loop | His run. One turn is 35 frames and 7.54 m, so at normal speed it fits 6.46 m/s. For another speed, play it that much faster or slower. **When he rolls back, play it backwards** |
| `Tire_Hit` | 36, loop | The same turn, but shaken: for a small hit, and for the moment you ram him. It's exactly `Tire_Roll` on frames 1, 8, 15, 22, 29 and 36, so switch there, in or out, and stay on the same frame |
| `Tire_Wobble` | 76 | He has no speed left, or something stunned him. Falls over like a coin, faster and faster, and lies flat from frame 73. Starts from `Tire_Roll` 1. Let him slide to a stop during the first 15 frames |
| `Tire_Dizzy` | 61, loop | Lies there, with a hiccup from frame 34 to 42. Loop it as long as he's dizzy, or frozen |
| `Tire_Up` | 81 | Climbs out until frame 20, lifts the tire from 30, it stands at 53, he sighs, jumps in from 60 to 67. Ends on `Tire_Roll` 1 |
| `Tire_Crash` | 61, loop | At the water tank. Hits on **frame 5** and bounces back more than a metre. One round is exactly the 2 seconds between two hits. On frame 5 the front of the wheel is 1.5 m ahead of the root, so stop the root 1.5 m before the wall |
| `Tire_Down` | 106 | Beaten. Thrown out on frame 8, lies on his back from 25, at (1.30, 0). The tire drives a loop, 2.9 m to the front and 2.8 m to the right (−X), takes off at 60, and **drops over him on frame 78** |

- **Rammed:** `Tire_Hit` backwards for about 10 frames, then `Tire_Roll` backwards, slower and slower. 30 m are four turns. Then `Tire_Wobble`, `Tire_Dizzy` for 3 seconds, `Tire_Up`.
- **Spiral eyes:** draw `surfer-tire-dizzy` on top of him with the same bones and frame during `Tire_Dizzy`, from frame 40 of `Tire_Wobble`, and from frame 25 of `Tire_Down`. LOD3 has none, they're too small there.
- **Desert and dam:** swap meshes and pictures together. Names, bones and clips are the same.
- **Crowd and weapon clips** (run, dance, thrown, frozen and so on) are made for a surfboard. In those, hide `board` first, or the wheel follows the hand. If he should keep it, use `Tire_Hit` or `Tire_Dizzy` instead.
- **To push things aside:** a cylinder with 1.2 m radius, 0.8 m wide, lying across the way he rolls. His head and the flag stick out 0.6 m further on the left (+X), which the game can ignore.
- **F1 menu:** a line that spawns him in the outfit of any map, one that rams him, and values for how far he rolls back, how long he's dizzy and how fast he rolls.
- **Wanted sounds:** a rubber rumble that goes up and down with every turn, a long "whoa-oa-oa" in the same rhythm, and a coin that settles for `Tire_Wobble`.

## Checked

- Every file was exported and loaded again: meshes, triangles, bones, clips and poses match, and the four loops close.
- Skeleton and names are the crowd's, and all three maps have the same clips, compared pose by pose.
- He was drawn in a crowd of 80 on the coast from the car, and with their own surfers in the desert and at the dam.
- All 47 clips of the crowd and the weapons were played on him without the wheel. Nothing tears.
- **Not tested in Unreal.**

## Known limits

- The hands have the crowd's shape, thumb and little finger out. They touch the tire, but they don't really hold it.
- The face is fixed. Only the spiral eyes change it.
- Pressed into the ground: his head 6 cm when he lies on his back, the stuck flip-flop and starfish 3 cm with every turn. In the dam the foam sinks in up to 14 cm when the drum drops over him, which looks like squashed foam.
- In the last frames of `Tire_Down` the wheel hides most of him from the side. From the driver's seat you look into it from above.
- The full cheeks are only on LOD0. From LOD1 on they're flatter.
- Dust, flying sand and foam need real effects in the game.

## Rebuild

From `source/`, with Blender 5.3.1 or its Python module. GLBs are not in git.

```sh
python paint.py                       # the pictures, needs Pillow and NumPy
python build.py -- Coast              # or Desert, Dam: the .blend, and a .glb in work
python check.py -- Coast              # or Desert, Dam
python shot.py -- ram 100 40          # or roll, crowd: on the coast map. FAR=1 with crowd shows the far half
python map_shots.py -- desert 100 40  # or dam
python close.py -- all 100 40         # large pictures on a plain background
python close.py -- icon 100 48 && python finish_icon.py
python look.py -- out.png Coast 4 2.9 2.9 Tire_Roll:1:42:12 Tire_Wobble:30:42:12      # a quick look, a few seconds
```

`roller.py` has him, the three wheels and the flag, `rolling.py` all movements. The scripts read `new-enemies/source`, the crowd and the maps and never change them.
