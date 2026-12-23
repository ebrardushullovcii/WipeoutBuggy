# Eight riders for Scorchfin 77 · Wipeout Buggy

![All eight riding](renders/all-eight.jpg)

Nana Nitro and Captain Crumbs already had their own riding style. Now the other eight do too. `riding-actions.blend` is an action library with a hold and a two-second loop for each of them. It works exactly like the one in [`../motorcycle`](../motorcycle), and neither the motorcycle nor the driver files were changed.

[All eight loops as a film](renders/all-loops.mp4), four times around.

| Driver | Armature | Hold | Loop | How they ride |
| --- | --- | --- | --- | --- |
| Big Tuna | Tuna_Rig | Tuna_Saddle | Tuna_Ride | Reels the bike in like the biggest catch of his life. Leans back on the bars, holds, gives a little line. Knees wide, boots turned out |
| DJ Coconut | Coconut_Rig | Coconut_Saddle | Coconut_Ride | Dances in the saddle, four beats a loop at 120 BPM. Hips against shoulders, one heel taps, the records turn |
| Kevin the Intern | Kevin_Rig | Kevin_Saddle | Kevin_Ride | Holds on for dear life. As far back as the seat allows, arms locked, knees together, trembling, two frightened glances. His badge flies beside him |
| Lucky Lou | Lou_Rig | Lou_Saddle | Lou_Ride | Looks at everything except the road. Turns his whole chest and camera to one side, then finds something better on the other |
| Professor Puddle | Puddle_Rig | Puddle_Saddle | Puddle_Ride | Nose on the gauges, following a needle. Then an idea lifts him up straight and shakes the duck |
| Sir Floats | Floats_Rig | Floats_Saddle | Floats_Ride | Rides a noble horse. A rising trot, up and down twice a loop, with a straight back and his chin high |
| Tina Torque | Torque_Rig | Torque_Saddle | Torque_Ride | Flat in a racing tuck, elbows out. Throws her weight from side to side while her eyes stay on the road |
| Pinchy | Pinchy_Rig | Pinchy_Saddle | Pinchy_Ride | Scuttles sideways, knees rippling. One eye on the road, the other looks behind, then they swap |

## Using them

- Append the actions onto the existing driver armatures and keep every location, rotation and scale key, also on the hidden fit bones.
- Match the driver to `Scorchfin_Lean`, bank included. No offset: one unit is one metre, Z up, front is −Y, and the origin is the bike's.
- Play frames 1–48 at 24 fps. Frame 49 repeats frame 1.
- The hold has two identical frames. It is the first frame of the loop, so the two can switch without a jump.
- Start the loops at different times when several riders are on screen.
- The bars are straight in every clip. If steering is visible, move the hands with the turned grips, as for Nana and Crumbs.
- The driver files still contain an older `Saddle` and `Ride`. Those are close to one pose for everybody. Use these instead.

Sir Floats leaves the seat on purpose, by up to 12 cm. Only his hands and feet hold on then.

## Checked

`source/check.py` puts the released driver meshes on the released motorcycle and looks at every whole frame of all 16 clips, 408 in total.

- Both hands touch the bars and both feet touch the boards in all of them. For Pinchy that means the claws and the walking legs.
- Everybody except Sir Floats keeps the seat of their pants on the saddle in every frame.
- Nothing else touches the bike: no hats, tails, straps, cameras, water or belts.
- The loops close without a gap. Nothing moves faster than 9 cm from one frame to the next.
- `source/verify.py` exports each driver with both clips to a GLB and imports it again. The shapes match within 0.007 mm over 13 frames of each loop.

Not tested: the import into Unreal, turned bars, and the wheelie.

## Close up

| | | | |
| --- | --- | --- | --- |
| ![Big Tuna](renders/tuna.jpg) | ![DJ Coconut](renders/coconut.jpg) | ![Kevin](renders/kevin.jpg) | ![Lucky Lou](renders/lou.jpg) |
| ![Professor Puddle](renders/puddle.jpg) | ![Sir Floats](renders/floats.jpg) | ![Tina Torque](renders/torque.jpg) | ![Pinchy](renders/pinchy.jpg) |

Next to Nana, who was finished earlier, with the same camera and light:

![Big Tuna, Nana Nitro and Tina Torque](renders/next-to-nana.jpg)

## Change something

The poses are in `source/riders.py`, one short function per driver. `source/rig.py` keeps hands and feet in place whatever the body does. Run from this folder with Blender 5.3.1, or with its Python module.

```sh
blender -b --python-exit-code 1 -P source/build.py     # writes riding-actions.blend
blender -b --python-exit-code 1 -P source/check.py     # every frame against the bike
blender -b --python-exit-code 1 -P source/verify.py    # GLB there and back
VIEWS=all,compare,Tuna,Kevin PCT=100 SPP=48 OUT=work blender -b -P source/render.py
```

`ONLY=Tuna,Kevin` limits the first three to some drivers. The film needs `VIEWS=film-Tuna,film-Coconut,…` first, then `python3 source/film.py work renders/all-loops.mp4` with Pillow and ffmpeg.
