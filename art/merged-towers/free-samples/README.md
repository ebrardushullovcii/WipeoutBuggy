# Free Samples · Brain Freeze and Big Phony merged

> It's never really free.

[Big Phony](../../decoy-tower) has a new disguise: he's an ice cream now. Four hands, a crooked cardboard sign, TOTALLY REAL ICE CREAM, and a wig of soft serve with a cherry on top. The whole crowd falls for it and has a lick. Then the penguin from [Brain Freeze](../../freezer) pulls a cord without even looking up, everything freezes, and there they hang by their tongues. The sign that said FREE SAMPLES rolls down and now says YOU LICK IT, YOU BUY IT!

![Everybody had a lick](renders/on-the-coast.jpg)

| Stuck | The bag on its way |
|---|---|
| ![Licking](renders/licking.jpg) | ![The frosty handbag](renders/bag.jpg) |

Same place, camera and light: the two finished towers, and what they turn into.

![Big Phony and Brain Freeze, and Free Samples](renders/compare-with-big-phony-and-brain-freeze.jpg)

| Frozen | It tickles | The penguin |
|---|---|---|
| ![Frozen](renders/brrr.jpg) | ![Ticklish](renders/ticklish.jpg) | ![Penguin](renders/penguin.jpg) |
| **The wig** | **The bag is ready** | **Knocked out** |
| ![Wig](renders/wig.jpg) | ![Bag ready](renders/bag-ready.jpg) | ![Knocked out](renders/knocked-out.jpg) |

More pictures: [whole tower](renders/tower.jpg), [back](renders/back.jpg), [Big Phony](renders/phony.jpg), [cone](renders/cone.jpg), [back of the cone](renders/cone-back.jpg), [the sign](renders/sign.jpg) and [what it turns into](renders/sign-after.jpg), [the bag leaves](renders/bag-throw.jpg), [the price list](renders/prices.jpg), [lost tongues](renders/lost-tongues.jpg), [the way through](renders/below.jpg), [a stuck surfer](renders/surfer-face.jpg), [the loose pieces](renders/pieces.jpg). The sticker is [`icon.png`](icon.png).

## What is new here

The game plan has the giant ice cream and the tongues. [docs/big-phony.md](../../../docs/big-phony.md) has the frosty bag out of the freezer and the frozen purse. Everything else is my idea, so it can all be changed:

- Big Phony himself is the ice cream, with the cone as his disguise and the soft serve as his wig
- the penguin who sells it, with a paper hat and a scoop, and the cord he freezes everybody with
- the sign that rolls down
- the small ice creams for groups that stand too far away from the big one
- it tickles: Big Phony has to laugh while they all hang there
- the price list: ONE LICK FREE, TWO LICKS FREE, LETTING GO $99, STAFF PICK: DO NOT. On the back: LOST TONGUES ARE KEPT FOR 30 DAYS. PLEATHE ATHK THE PENGUIN
- the jars of tongues in the freezer door
- the sign when the tower is knocked out: SOLD OUT AND KNOCKED OUT

## Files

| File | What it holds |
|---|---|
| `free-samples.blend` | Skeleton `FreeSamples`, the full meshes, two lighter versions, seven collision shapes and four loose pieces |
| `surfer-lick.blend` | Three clips for the crowd, shown on Kip, and the tongue on its own small skeleton with three matching clips. The paint in here is a small copy, so use only the clips and the tongue |

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. `package.py` and `surfers.py` also write the GLB files in a few seconds, so those aren't in Git.

| Mesh | What | Full | LOD1 | LOD2 |
|---|---|---:|---:|---:|
| `FreeSamples_Mesh` | The tower | 160,857 | 72,164 | 20,547 |
| `FreeSamples_Ice` | The clear ice around the foot of the cone during the attack | 352 | 147 | 41 |

The tower is 34.3 × 13.1 × 31.3 m, price list included. That's two towers and an ice cream at once.

| Loose piece | Size | Triangles | What for |
|---|---|---:|---|
| `SampleCone` | 2 m wide, 3.4 m high with its flag | 2,968 | A small ice cream for a group. Origin on the ground |
| `SampleIce` | same origin | 1,100 | The ice on it. Show it when they freeze |
| `BagFrost` | same origin as `HandbagBig` | 3,856 | Snow and icicles that sit on the big handbag |
| `PurseIce` | 2.2 m wide | 2,252 | The block of ice around the purse. Origin on the ground |

## Where it stands

- **On a pair of linked squares,** 8 × 8 m each and 18 m apart, middle to middle. Big Phony stands on the square at x −9 and is 35% bigger than on his own. Brain Freeze stands on the one at x +9 and is 10% bigger.
- **Origin:** on the ground in the middle of the pair. That's the marker `TowerGroup_xx`, minus the 17 cm it floats above the ground. Turn it like the marker, and another 180° if the road is on the marker's +Y side.
- **The price list** stands outside the square, down to x −19. It has no collision.
- **The buggy can drive through:** the opening is 8.6 m wide, between the drips on the cone and the freezer, and at least 5.38 m high in every clip. The lowest point is the sign SOLD OUT. The monster truck with its tallest weapons needs 4.05 m.

## Collision

Use only the seven convex shapes `FreeSamples_Col_*`: `Cone`, `Collar`, `Phony`, `Wig`, `Fridge`, `Penguin` and `Sign`. The price list, the flip-flop, the puddles, the drips below the collar and Big Phony's hands have none. Let `SampleCone` have none either, so the buggy can drive through it.

## Clips

All clips run at 30 frames a second and stay in place. `FreeSamples_Attack` and `FreeSamples_KnockedOut` start in the first pose of `FreeSamples_Idle`.

| Clip | Frames | What happens |
|---|---:|---|
| `FreeSamples_Idle` | 1–181, loops | Big Phony beckons with a finger, winks and looks around. The penguin has worked here for eleven years |
| `FreeSamples_Attack` | 1–205, once | See below. Ends in the first pose of the idle |
| `FreeSamples_KnockedOut` | 1–76, once | He faints with a hand on his forehead, the wig melts, the penguin hangs over the edge and the sign falls at frame 28. Hold the last frame. Play it backwards to get up |
| `FreeSamples_BagReady` | 1–37, once | The freezer door swings open and the drawer with the bag slides out. Hold the last frame |
| `FreeSamples_BagThrow` | 1–61, once | The drawer shoots out and kicks the bag away, then the door falls shut. Starts where `BagReady` ends |

**The two bag clips move only the bones `fridge_door`, `bag_tray`, `bag_kick` and `bag`.** Play them on their own layer for those four bones, on top of whatever the tower is doing. So he can throw while everybody hangs by their tongue.

| Frame of the attack | Seconds | What happens |
|---:|---:|---|
| 1–33 | 0.00 | Big Phony beckons with everything he has. The surfers run to the ice cream and lick |
| 31 | 1.00 | The penguin pulls the cord |
| **36** | **1.17** | **Frozen. Damage and the 5 seconds of `HoldSeconds` start here** |
| 38 | 1.23 | The sign has rolled down |
| 76–168 | 2.50 | It tickles |
| **186** | **6.17** | **The ice lets go. So do they** |
| 205 | 6.80 | Back in the idle |

**What the game has to do:**

- **Lure them.** From frame 1, enemies in reach run to the ice cream. Around the big one, a surfer stands 5.85 m from the middle of Big Phony and looks at it. For groups that are too far away, let a `SampleCone` pop out of the ground between them. There a surfer stands 1.93 m from its middle, four or five to a cone.
- **Lick, then freeze.** Everyone who arrived plays `Surfer_Lick`. On frame 36 they switch to `Surfer_LickStuck`, and `SampleIce` appears on the small ones. The clips show and hide the ice on the tower.
- **The tongue** is its own mesh, `SurferTongue_Mesh`, with its own skeleton. Put it at the same place as the surfer and start `Tongue_Lick`, `Tongue_LickStuck` or `Tongue_LickFree` in the same moment as the surfer's clip of that name. All six looks use the same one.
- **The bag.** Attach `HandbagBig` to the bone `bag`, without an offset, before `FreeSamples_BagReady` starts, and let it stand still on frame 1 of `HandbagBig_Idle`. He doesn't throw this one himself, so his clips `BagTake`, `BagHold` and `BagPunch` aren't needed here.
- **Let it go on frame 16 of `FreeSamples_BagThrow` (0.5 s).** From then on it flies like [his other bags](../../road-items/README.md). At that moment its root is at x 8.95, y −4.91, z 3.91 from the middle of the pair, and `HandbagBig_Fly` starts on **frame 21**, so its place and tilt fit. For a flight of 1.6 s that's a speed of 1.08. The clip hides nothing: when the door is shut, there should be no bag on the bone.
- **The frost** `BagFrost` goes on the bag's bone `front_hi`, at the place where it fits when both roots are at the same spot. Hide it when `HandbagBig_Burst` starts.
- **When the bag bursts,** the purse lies there in `PurseIce`. The surfers around it can play `Surfer_LickStuck` for a moment, and then walk at half speed for 4 seconds. That needs the column `BagSlowSeconds`, which docs/big-phony.md already asks for.
- **If no clip is playing,** hide `FreeSamples_Ice`, and mind that the pose without a clip shows the ice and the sign SOLD OUT.

**For the F1 menu:** start the attack, throw the bag, knock the tower out, the hold time, the number of `SampleCone`s and how far they may stand from the tower.

## What the surfers do

![Lick, stuck, and pulling with both feet](renders/surfers.jpg)

Three new clips on the crowd skeleton of 21 bones. All six looks can play them.

| Clip | Frames | What happens |
|---|---:|---|
| `Surfer_Lick` | 1–31, loops | A happy lick |
| `Surfer_LickStuck` | 1–121, loops | It doesn't come off. They lean back with all their weight, get snapped into the ice, and push with both hands while their feet run on the spot. Starts in the first pose of `Surfer_Lick` |
| `Surfer_LickFree` | 1–26, once | The tongue snaps back. Ends in the first frame of `Run` |

Start `Surfer_LickStuck` at a different point for each surfer, and the tongue at the same point as its surfer.

## Materials

Three materials belong to the finished towers and use their maps: `Brain Freeze • enamel, powder & frost`, `M_Phony_Paint` and `M_Phony_Glow`. The new ones are `M_Free_Paint` and `M_Free_Glow` on one 4096 colour map and one 2048 roughness/metal map (green is roughness, blue is metal), and the see-through `M_Free_Ice` without a map. The new maps are in `source/maps`.

## What was checked

- Every GLB was loaded again: triangles, materials, weights, skeletons and all clips match the .blend. The loops close, the attack starts and ends exactly in the idle, and the bag's clips fit together.
- The way through was measured on every sixth frame of all five clips, on the whole surface.
- On the coast map, with the surfers and the big handbag that are already in the project.

**Not done and weak spots:**

- Unreal is not tested.
- With 161 thousand triangles it's as heavy as the Slushie Machine. Use the lighter versions early.
- **It's a busy tower.** From far away you read the ice cream, his face and the red sign. Everything on the small signs is for up close.
- The bag comes out at the front of the freezer, never at the back. If the crowd is behind the tower, it has to fly around or over it.
- `BagFrost` doesn't bend with the bag. In the air the bag's sides move about 10 cm under it, and its handles more, so a few flakes float for a moment. The way from the freezer into `HandbagBig_Fly` is calculated, not looked at in motion.
- The ice around the foot of the cone is one frozen shape that grows. Some cold mist from particles would help.
- The hanging drips are thick and smooth, more like plastic than like melting ice cream.
- Only Kip was looked at up close in the surfer clips. The clips for the big enemies are in [big-enemy-moves](../../big-enemy-moves#free-samples).

## Rebuild

With Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1). No graphics card needed. Run from `source`.

```sh
python paint.py                  # the two maps
python package.py                # free-samples.blend and its GLB files
python surfers.py                # surfer-lick.blend and .glb
python verify.py                 # everything loaded again and compared
python icon.py
python studio.py 1600            # large pictures of every part. LOD=1 or 2 shows the lighter versions
python stage.py lick 100 64      # on the coast map. Also stuck, bag, before and after
python pictures.py               # small JPGs for renders/
```

It reads the finished parts of `decoy-tower` and `freezer`, the mesh tools of `lifeguard-tower`, the crowd in `surfers`, the handbag in `road-items` and the font in `screens`.

Everything is our own work, made in Blender from code. No downloaded models, no generated images.
