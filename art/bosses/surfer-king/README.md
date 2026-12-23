# Wipeout Buggy · King Kelvin, the surfer king

The last boss of the game: the vainest monarch on the beach rides the ultimate wave, and he can't swim. Everything royal about him is fake, and every damage step takes another piece away.

![King Kelvin on his wave in front of the dam, with a crowd of surfers and the buggy](renders/king.jpg)

| | King Kelvin | The wave he sends | His board on its own |
|---|---|---|---|
| Files | `surfer-king.blend`, `.glb` | `kings-wave.blend`, `.glb` | `kings-board.blend`, `.glb` |
| Size, W × L × H | 18.9 × 17.6 × 18.4 m with foam | 19.4 × 8.0 × 8.7 m with foam, the water is 5.3 m high | 4.2 × 10.9 × 2.3 m |
| Triangles | 91,752 / 93,722 / 83,080 / 58,674 in steps 0 / 1 / 2 / 3 | 11,158 | 4,172 |
| Skeleton | `KK_Rig`, 61 bones | `KW_Rig`, 8 bones | none |
| Materials | `surfer-king \| atlas`, `surfer-king \| robe` and `King water` | atlas and water | atlas |
| Pictures: colour, roughness/metal, normal | 4096, 2048, 2048, the same again for the robe, 1024 for the water | 2048, 1024, 1024 | 2048, 1024, 1024 |

At most 4 bones pull on a vertex. One unit is one metre, Z is up and **forward is −Y**. Origins are on the ground, in the middle of his wave and at the front of the one he sends. The board's origin is on the carpet, where the car stands. In the GLB, up is +Y and forward is +Z. Pictures are packed.

GLBs are not in git. The `rig` step below makes all three, and `ride_wave.py` makes the one of the low wave.

![King Kelvin between the surf van and the board giant](renders/lineup.jpg)

## The wave under his board

![Before and after: the wave under the golden board on the last ride](renders/ride-wave-before-after.jpg)

On the last ride through the giant dam, one of his waves carries his golden board. `kings-wave` is far too tall for that: its water and crown came up through the deck, up to 7.8 m. So there's a second, low wave, `kings-ride-wave.blend`: flat under the board, a curl on each side and the crown behind the tail. Same foam, water and pictures.

- **Size:** 14.9 × 12.1 × 3.7 m, 15,938 triangles. Objects `KR_Water` and `KR_Foam`, skeleton `KR_Rig`
- **Origin:** on the water, 0.9 m below the origin of `kings-board`. That's the difference between board and lake in [finale.json](../../map-dam/finale.json)
- **Clips:** `Roll`, `Rise` and `Break`, with the names and lengths of `kings-wave`
- **Checked:** in all 24 frames of `Roll` nothing pokes through the deck, and all six cars fit on the board. `Rise` and `Break` weren't measured, so use them while foam fills the picture
- **Surfers riding along** need about 9 m of distance to the side
- **Not solved:** its curls pass through the swim rings when you ride through one, and its blue is brighter than the dam's lake. It hasn't been in Unreal

`kings-wave` itself, the one he sends at you, hasn't changed.

## Damage steps

An object belongs to a step when that digit is in its `S` code, like the other bosses. `KK_S012_Name` shows in steps 0, 1 and 2. Show one step at a time.

![All four steps](renders/damage.jpg)

| Step | What you see |
|---|---|
| 0 Healthy | Wig of sea foam, crown of golden surfboards, brocade robe, golden plunger |
| 1 Damaged | Robe torn, seahorse swim ring underneath, bent crown, wig slipped, plasters |
| 2 Critical | Robe gone, spotted trunks, half a wig, black eye, the wave is lower |
| 3 Beaten | Bald except for three hairs, the wave is an ankle-deep puddle. For the end of `Wipeout`, `Puddle_Wave` and `Float` |

The spray tan ends where the robe used to be.

## Clips, 30 fps

Frame numbers count from 1. All clips play in place, start from `Ride` and return to it, except the entrance and the end.

| Clip | Frames | What happens |
|---|---:|---|
| Ride | 48, loop | Rides and waves like royalty |
| Entrance | 120 | Only the crown shows and circles like a shark fin. **The wave shoots up on frame 57**, he lands on frame 79 |
| Big_Wave | 96 | Plunges three times. **The wave leaves on frame 61** |
| Drop | 45 | Sends surfers off his wave like staff. **They jump on frame 22** |
| Attack | 54 | Swings the plunger while the wave surges forward. **Hit on frame 27** |
| Hit | 18 | Crown and wig jump |
| Tantrum | 60 | Stamps his feet. **Switch the damage step on frame 9** |
| Wipeout | 210 | Plunges once too often. **The plug pops on frame 26**, he spins down the drain, **switch to step 3 on frame 93**, splash on frame 102, the crown lands on him on frame 173, he waves shyly from frame 187 and looks up at the big wave from frame 200. Hold the last frame |
| Puddle_Wave | 72, loop | Step 3. Sits in his puddle and waves shyly, a crab lives in his wig |
| Float | 60, loop | Step 3. Drifts by in his swim ring. Height 0 is the water. Puddle, wig, plunger, board and wave wait 30 m below |
| Cheer | 48, loop | If he wins: jumps on his wave with both arms up |

| Clip of his wave | Frames | What happens |
|---|---:|---|
| Rise | 14 | Comes out of the ground |
| Roll | 24, loop | Rolls |
| Break | 26 | Tips over and sinks |

## For the game

- **Weak spot:** the hot pink bath plug at the back, 2.8 m across, 3.9 m above the ground. It's visible in steps 0 to 2 and lies on the ground at the end.
- **Surfers on his wave:** put normal surfers on the bones `seat_1` to `seat_5`, two on each shoulder and one in front, until they jump in `Drop`.
- **Water:** `King water` is a material of its own. Scroll its V coordinate to let the water run. One repeat is 6 m. The vertex colour `Depth` makes it darker at the bottom and lighter at the top.
- **Reach:** his foam already goes 9.6 m to the front. In `Attack` the surge reaches 11.4 m and the plunger 12.3 m, about 4.5 m above the ground.
- **The entrance** needs solid ground or water that hides him. He waits up to 18 m below it.
- **The end** needs level ground with a radius of about 15 m. The puddle is 14 × 12 m, the board, the plunger, the wig and the plug lie around it.
- **One move at a time:** every clip uses the whole body.
- Simple collision: a box for the wave, a capsule for him. Give foam, plug, crown and wig none.

![The plug at the back](renders/plug.jpg)

![A crowd of 300 around him](renders/crowd.jpg)

![The end](renders/wipeout.jpg)

The dam, rocks and beach in the pictures are staging, not part of the files. Only the first and the last picture show the final version. The others were made before the robe got its sharper pattern.

## Checks

The GLBs of the king and his wave were loaded back into Blender. Triangles, bones and clips match, and every clip plays the same as in the source file. The loops close without a seam. Unreal itself is not tested yet.

## Rebuild

`python source/paint.py` draws the flat art. Then, with Blender 5.3:

```sh
blender -b -P source/assemble.py -- model         # sculpts everything
blender -b -P source/assemble.py -- bake color    # then orm, normal, robe-color, robe-orm, robe-normal. DEV=GPU uses the graphics card
blender -b -P source/assemble.py -- rig           # skeleton, clips, all .blend and .glb
blender -b -P source/check.py -- surfer-king      # or kings-wave
blender -b -P source/ride_wave.py                 # the low wave, needs kings-wave.blend
blender -b -P source/ride_check.py                # that wave and all six cars against the board
blender -b -P source/shots.py -- king 100 96      # or wave, crowd, driver, plug, lineup, damage, wipeout, float, board, face
```

The scripts borrow tools from `../source`, `../../more-enemies/source` and `../../surfers/crowd/source` and never change them. The iris and the dizzy eyes come from the first two bosses.
