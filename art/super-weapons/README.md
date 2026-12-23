# Wipeout Buggy · Super weapons

Six so far. Each has its own `.blend` and `.glb`, an icon and two pictures on the coast map.

| Super weapon | Parents | The joke |
|---|---|---|
| **Pinball** | Beach ball + boomerang surfboard | The road becomes a pinball table. The giant ball's angry eyebrow is the boomerang: every bounce throws it off, and it lands back on his face. Surfers he hits get stuffed into beach balls and bounce around too |
| **Tsunami** | Personal wave + whale drop | Ten Belly Flos do the stadium wave for you. They ride the ring backwards, cheering, and never notice they are bulldozing the crowd behind them. They start as babies beside the car and grow with the ring |
| **Sharknado** | Shark pack + tornado drift | The tornado is a fairground swing ride, and the sharks are having the best day of their lives. One screams with his fins up, one is seasick, one wears sunglasses and holds an ice cream. Surfers end up in the empty seats |
| **Nuclear ducks** | Rubber duck army + bubble blower | Bath bombs. A giant duck in a shower cap floats in inside a soap bubble with its own bath plug in its beak, like a pin. It spits the plug out, swells up in three gulps and becomes an even bigger duck made of foam. The surfers leave squeaky clean, calmly shampooing in mid-air |
<!-- more rows -->

| In action | From the building view |
|---|---|
| ![Pinball](renders/pinball.png) | ![From above](renders/pinball-from-above.png) |
| ![Tsunami](renders/tsunami.png) | ![From above](renders/tsunami-from-above.png) |
| ![Sharknado](renders/sharknado.png) | ![From above](renders/sharknado-from-above.png) |
| ![Nuclear ducks](renders/nuclear-ducks.png) | ![From above](renders/nuclear-ducks-from-above.png) |
<!-- more pictures -->

One unit is one metre, Z is up and everything faces −Y, like the buggy. In the GLB, up is +Y and forward is +Z. Every piece has its own root empty. The roots stand in a row for inspection, so set the root position when spawning. Icons are in `icons/`, 512 × 512, transparent. The gold and teal seal behind them marks a super weapon. `finish_icon.py` draws it, so all 14 can share it.

## Pieces

All clips run at 30 fps, stay in place and loop on a copy of frame 1, unless they say once.

| Piece | What | Triangles, full / LOD1 / LOD2 | Bones | Clips |
|---|---|---:|---:|---|
| `Boing` | Ball, 4 m | 10,066 / 3,201 / 884 | 7 | `Boing_Bounce`, `Boing_Flip`, 20 frames |
| `Bonk` | Boomerang board with a clown nose, 4.5 m, same face on both sides | 7,988 / 2,555 / 708 | 5 | `Bonk_Bounce`, 20 |
| `BallKid` | The original surfer stuffed into a beach ball | 5,073 / 1,622 / 455 | 7 | `BallKid_Bounce`, 16 |
| `PinballMachine` | Car part | 8,752 / 2,799 / 785 | 10 | `Machine_Fire`, 32, once |
| `FloWave` | One tenth of the ring: `FloWave_Water` and `FloWave_Flo` | 6,926 / 2,203 / 609 | 13 | `Flo_StadiumWave`, 24 |
| `WaveKid` | The original surfer carried off on his board | 6,072 / 1,943 / 546 | 5 | `WaveKid_Ride`, 24 |
| `TsunamiFlippers` | Car part | 5,656 / 1,808 / 508 | 7 | `Flippers_Wave`, 30, once |
| `Sharknado` | Tornado, canopy, five sharks, three empty seats. 5 m to the sharks, 14 m tall | 16,038 / 5,128 / 1,426 | 28 | `Sharknado_Loop`, 48. `Sharknado_Appear` and `_Vanish`, 30, once |
| `SharkWasher` | Car part | 2,938 / 1,013 / 352 | 5 | `SharkWasher_Idle`, 48. `SharkWasher_Spin`, 24 |
| `BathDuck` | Duck, 3 m tall, swells to about 7 m. `BathDuck_Bubble` is a second, see-through mesh | 3,598 / 1,150 / 357, bubble 856 / 385 / 154 | 10 | `Duck_Float`, 48. `Duck_Fuse`, 41, once |
| `FoamDuck` | The blast: foam ring of 7.5 m and a duck of foam | 8,984 / 2,512 / 1,150 | 11 | `FoamDuck_Boom`, 42, once |
| `BathTub` | Car part | 3,984 / 1,295 / 435 | 7 | `BathTub_Idle`, 48. `BathTub_Fire`, 30, once |
<!-- more pieces -->

**Lighter versions.** The .blend holds the lighter meshes as `<piece>_LOD1` and `_LOD2`, on the same skeleton. `<name>-lod1.glb` and `<name>-lod2.glb` have them without clips, like the other enemies and the crowd.

## Pinball in the game

- Five at once, for example three `Boing` and two `Bonk`. Frame 1 is the touch: Boing on the ground, Bonk on his target. Move the root along the jump and stretch the clip to the jump's length.
- Boing's origin is his centre, 2 m above the ground. Turn his face roughly towards the camera, that is where the fun is. Use `Boing_Flip` now and then.
- Tilt `Bonk` so his deck is a little towards the camera.
- Swap a beaten surfer for `BallKid` at the same place and heading, let it hop two or three times, then remove it. Cap how many exist at once.
- `PinballMachine` sits at (0, 0.30, 2.18) in buggy space and takes both roof places. Balls leave at `Ball_Spawn` on frames 10, 13, 16, 19 and 22. `reel_1` (left) to `reel_5` turn 36° about X per digit, so they can show the real number of hits.

## Tsunami in the game

- Spawn ten `FloWave` around the car, 36° apart. The origin is on the ground under Flo and the car is in her −Y direction. At distance `r` from the car, place each at that distance and scale it evenly by `r / 30`. Then the ten always close the ring.
- Go from `r` = 3 to 30 in about 2 seconds. A new ring starts every 1.5 seconds, so a baby ring and a big ring are visible together. Hit surfers when the ring reaches them. At the end, sink it into the ground.
- Start each clip `i / 10` later than its neighbour. Then the arms go round the ring like in a stadium.
- **Hills:** keep each Flo upright on the ground. The bones `end_L` and `end_R` move the two ends up or down. Set each to the ground height halfway to that neighbour, minus Flo's own height, divided by the scale. Neighbours then meet without a step.
- Scroll U of the water texture to make it flow, as with the personal wave.
- `RideSpot_1` to `RideSpot_4` mark the crest. Put `WaveKid` there at normal size, facing the car. The spots do not follow the end bones: add 80, 55, 55 and 80% of the height of the end on their side.
- `TsunamiFlippers` sits at the buggy's origin and takes both bath tap places. The whale signal's place on the wing stays free. The arms are up on frames 10 to 20, so spawn the ring on frame 10.

## Sharknado in the game

- Scale evenly by `Radius` ÷ 5. Move the root towards the crowd and turn it slowly so the face looks at the camera. The ride itself turns inside the clip.
- Attach caught surfers to `catch_1`, `catch_2` and `catch_3` with `Surfer_SwingRide`. The bone is the middle of the seat, so put the surfer's hips 0.4 m above it. Everyone else in reach plays `Surfer_Spun` from `more-weapons`.
- `SharkWasher` sits at (0, 0.28, 2.18), the washing machine's place. Pinball needs the whole roof, so move the washer to the passenger seat when the player has both, like the first washing machine. Spin while a tornado is out.
- Scroll U of the water texture so the wind keeps turning between frames.

## Nuclear ducks in the game

- `BathDuck` floats in on `Duck_Float`, moved by the game, to a spot 0.95 m above the ground. Then play `Duck_Fuse`: the bubble pops, it lands on frame 6, spits the plug on frame 18 and is gone on frame 41. On that frame spawn `FoamDuck` at the same place and deal the damage.
- Scale `FoamDuck` evenly by `Radius` ÷ 7.5. The foam ring stays low and its middle is empty, so the crowd and road stay visible. Turn both ducks' faces towards the camera.
- Surfers that fly off play `Surfer_Shampoo` with `Extra_Shampoo` on their head.
- `BathTub` sits at (−1.00, 1.08, 1.31) in buggy space, turned 180°, on the right rear fender. That way the pufferfish faces the player. The tuba's place stays free. Bubbles leave at `Duck_Spawn` on frames 9, 13, 17, 21 and 25.

<!-- more weapons -->
## What happens to the surfers

`surfer-super.blend` and `.glb` have five clips on the surfer's own skeleton. That skeleton is identical in `surfers/animated` and `surfers/crowd` (checked: 0.000 m difference in every joint), so all six looks can play them. Hide the board.

| Clip | For | Root |
|---|---|---|
| `Surfer_Stuffed`, 16 frames, with `Extra_BeachBall` | Pinball. Use this instead of `BallKid`, which only exists as the blond surfer | On the ground |
| `Surfer_StadiumWave`, 24 | Tsunami, on the crest. Use this instead of `WaveKid`. Keep the board, laid flat under the feet | On the ground |
| `Surfer_SwingRide`, 24 | Sharknado seats | Middle of the body |
| `Surfer_Shampoo`, 24, with `Extra_Shampoo` | Nuclear ducks | Middle of the body |
| `Surfer_Flamenco`, 24 | Fire tornado | On the ground |

`Extra_BeachBall` (1,038 triangles, 120 light) and `Extra_Shampoo` (1,540, 320 light) are skinned to the same skeleton. Add them as a second mesh that follows the surfer's pose. Raise the foam by 5 to 10 cm for the looks with tall hair or hats. The tower breaker, car hunter, kite surfer, small surfers and crowd carrier have other skeletons and need clips of their own.

## Fit on the car

![Pinball machine with the other weapons](renders/pinball-on-the-buggy.png)
![Flippers with the other weapons](renders/tsunami-on-the-buggy.png)
![Shark in the washing machine with the other weapons](renders/sharknado-on-the-buggy.png)
![Pufferfish in the tub with the other weapons](renders/nuclear-ducks-on-the-buggy.png)
<!-- more fits -->

`mount.py check` tests every frame against the parts of the first ten weapons, the driver and every mortar direction in 30° steps. No part touches anything. The parts of two super weapons were not tested against each other.

## Materials

`M_Super_Paint`, `M_Super_Glow` and `M_Super_Glass` share one 4096 colour map and one 4096 roughness/metal map in all files, so load them once. `M_Super_Water` has a 2048 map of its own. `M_Flo` is Belly Flo's own paint at 2048. `M_Surfer` is the surfers' own material. Dust, swooshes, stars, spray and foam lines on the ground are staging and not in the files.

## Checks and rebuild

`verify.py` imports each GLB again and compares triangles, materials, weights and every clip with the .blend. All passed. `film.py` films every clip, and every film was looked at as a row of pictures. **Unreal is not tested yet** and there are no collision shapes.

Run from this folder. The runner keeps to two Blender jobs and 3 GB of free memory. The paint script needs Pillow and NumPy.

```sh
python source/paint.py
./source/run.sh package.py pinball        # or another name. Writes the .blend and three .glb files
./source/run.sh verify.py none pinball
./source/run.sh film.py pinball           # films into work/film
./source/run.sh mount.py check pinball
./source/run.sh shot.py pinball-all 100 40 renders
./source/run.sh icon.py pinball && python source/finish_icon.py pinball
./source/run.sh surfers_super.py          # surfer-super
./source/run.sh batch.py "package.py pinball" "verify.py none pinball"   # several in one go
```

Building needs `surfers/surfer.glb`, `whale-drop/whale.blend` and `more-weapons/`, and pictures need `surfers/crowd/surfer-crowd.blend`. `look.py` makes small check pictures. Render one thing at a time on the Mac, two at once can run out of graphics memory.
