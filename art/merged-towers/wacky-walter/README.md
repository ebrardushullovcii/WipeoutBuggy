# Wacky Walter · Gusto and Big Phony merged

> Hi! I'm Walter! Everything must go! Into the sea!

[Gusto](../../giant-fan) blows and [Big Phony](../../decoy-tower) is full of hot air anyway. Together they fill Walter: 38 metres of plaid jacket, gold tooth and googly eyes, the dancing tube man from every car dealer. Nobody can look away. Then he slaps them into the sea.

![Wacky Walter dances with Nana's Handbag, and the whole road dances along](renders/dance.jpg)

| The slap | Between the surfers |
|---|---|
| ![His hand comes down on the road](renders/slap-on-the-coast.jpg) | ![Between the surfers](renders/between-the-surfers.jpg) |

Same place, camera and light: the two finished towers, and what they turn into.

![Gusto and Big Phony, and Wacky Walter](renders/compare-with-gusto-and-big-phony.jpg)

Next to [Speed Trap](../speed-trap), a merged tower that's already finished:

![Next to Speed Trap](renders/next-to-the-speed-trap.jpg)

| Walter | He throws the handbag | Somebody pulled the plug |
|---|---|---|
| ![Walter](renders/walter.jpg) | ![The throw](renders/throw.jpg) | ![Upside down](renders/upside-down.jpg) |
| **Gusto blows** | **Big Phony sells** | **The offer** |
| ![Gusto](renders/gusto.jpg) | ![Big Phony](renders/big-phony.jpg) | ![The board](renders/board.jpg) |

More pictures: [whole tower](renders/tower.jpg), [back](renders/back.jpg), [jacket](renders/jacket.jpg), [the slap up close](renders/slap.jpg), [knocked out](renders/knocked-out.jpg), [the car](renders/car.jpg), [the key](renders/key.jpg), [back of the board](renders/made-you-look.jpg), [the way through](renders/below.jpg). The sticker is [`icon.png`](icon.png).

## What is new here

Decided were the dancing tube man, that nobody can look away, the slap into the sea, and that one of his long arms throws the handbag. Everything else is my idea, so it can all be changed:

- **who does what:** Gusto lies on his back and blows up the left leg, the right one comes out of Big Phony's lifebuoy
- Walter himself: jacket, tie, the name tag HI! I'M WALTER, the gold tooth, and pupils that fall and fly about when he shakes his head. The gloves are Big Phony's, only much bigger
- **the car dealer:** the board EVERYTHING MUST GO!, with a piece of cardboard over it that says INTO THE SEA. On the back: MADE YOU LOOK!
- the only car on offer is plywood and costs $1 OR LESS. Big Phony holds its key, and his sign says TOTALLY REAL CARS
- when the tower is knocked out, the air goes out of him. He hangs upside down between the two, with his tie in his face
- the surfers don't only stare, they dance along

## Files

| File | What it holds |
|---|---|
| `wacky-walter.blend` | Skeleton `WackyWalter`, the full mesh, two lighter versions, four clips and three collision shapes |
| `surfer-wacky.blend` | Two clips for the crowd, shown on Kip. His paint is a small copy, so use only the clips |

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. `package.py` and `surfers.py` also write the GLB files in half a minute, so those aren't in Git.

| Mesh | Triangles | |
|---|---:|---|
| `WackyWalter_Mesh` | 135,020 | up close |
| `WackyWalter_Mesh_LOD1` | 64,531 | |
| `WackyWalter_Mesh_LOD2` | 18,880 | far away |

![Full, LOD1 and LOD2](renders/lighter-versions.jpg)

The tower is 40 m wide with board and car, and up to 38 m high when he throws his arms up. The top of his head is at about 30 m.

## Where it stands

- **On a pair of linked squares,** 8 × 8 m each and 18 m apart, middle to middle. Gusto stands on the square at x −9, Big Phony on the one at x +9.
- **Origin:** on the ground in the middle of the pair. That's the marker `TowerGroup_xx`, minus the 17 cm it floats above the ground. Turn it like the marker, and another 180° if the road is on the marker's +Y side.
- **The board and the car** stand outside the squares, at x −19.7 to −14.5 and x 13 to 20.3. They have no collision.
- **The buggy can drive through between his legs:** the opening is 8.7 m wide (x −5.0 to 3.7) and at least 4.75 m high in every clip. The lowest thing is Big Phony's left arm. The monster truck with its tallest weapons needs 4.05 m.

## Collision

Use only the three convex shapes `Walter_Col_Pedestal`, `Walter_Col_Fan` and `Walter_Col_Phony`. Walter, flags, signs and car have none, so shots and cars go through him.

## Clips

All clips run at 30 frames a second and stay in place. The other three start in the first pose of `Walter_Idle`.

| Clip | Frames | What happens |
|---|---:|---|
| `Walter_Idle` | 1–121, loops | The dance. Once in every round he folds up (frame 62–78) and shoots up again |
| `Walter_Attack` | 1–166, once | The slap, see below. Ends in the first pose of the idle |
| `Walter_Throw` | 1–101, once | The handbag. Ends in the first pose of the idle |
| `Walter_KnockedOut` | 1–81, once | The air goes out. Hold the last frame. Play it backwards to blow him up again |

| Frame of the slap | Seconds | What happens |
|---:|---:|---|
| 1–34 | 0.00 | He winds up his left arm. Gusto takes a deep breath |
| **44** | **1.43** | **His hand hits the ground, 15 m in front of the tower. Damage starts here** |
| 44–50 | 1.43 | It sweeps from −X to +X, over about 15 m of road. Whoever it hits flies towards +X |
| 60–166 | 1.97 | He dances again |

| Frame of the throw | Seconds | What happens |
|---:|---:|---|
| 1–21 | 0.00 | The arm goes far back |
| **31** | **1.00** | **He lets go of the bag, 37 m up** |
| 31–101 | 1.00 | The arm swings on, and he dances again |

**What the game has to do:**

- **The bag** hangs on the bone `bag`, in his right hand. Attach `HandbagBig_Mesh` from [road-items](../../road-items) to it, 3.3 m lower, because its origin is at the bottom and not at the handle. Show it when it's ready: he then waves it about while he dances. On frame 31 of `Walter_Throw`, take it off and let it fly from there.
- **His hand is always in the same place when he slaps.** Turn the whole tower or move the hit with the target. The clip was made for a road 14 to 16 m in front of the middle.
- **Slapped surfers** use the finished `Wipeout_A` to `Wipeout_C`. The splash in the sea isn't part of this.
- **When the bag bursts,** the wind that blows everyone back is an effect for the game. There's no mesh for it here.
- Shadows of the arms move far, so don't use a fixed shadow.

## What the surfers do

![They stop and stare, dance along, and fold up](renders/surfers.jpg)

Two new clips on the crowd skeleton of 21 bones. All six looks can play them.

| Clip | Frames | What happens |
|---|---:|---|
| `Surfer_Look` | 1–21, once | Starts on the first frame of `Run`. He stops and looks up, and up |
| `Surfer_Copycat` | 1–97, loops | Now he's a tube man too. At frame 61 the air goes out of him. Starts where `Surfer_Look` ends |

- Turn them towards the tower while `Surfer_Look` plays.
- Start `Surfer_Copycat` at a different point for each surfer, or all at the same one: then the whole road folds up together.

## Materials and bones

Four materials belong to the finished towers and use their maps: `Gusto_Enamel`, `Gusto_Signs`, `M_Phony_Paint` and `M_Phony_Glow`. New are `M_Walter_Paint` and `M_Walter_Glow`, on one 4096 colour map and one 2048 roughness/metal map (green is roughness, blue is metal). They are in `source/maps`.

The skeleton has 100 bones, all in line with the axes of the tower. Walter's tubes are chains without a parent (`spine_0` to `6`, `arm_L_0` to `8`, `leg_L_0` to `7`, the same with `R`, `tie`, `hair`), because an air tube also gets longer and shorter. So don't turn single bones of a chain from code. Gusto's rotor is `gusto_rotor`.

## What was checked

- Every GLB was loaded again: triangles, materials, weights, skeleton and all six clips match the .blend. The loops close, and slap and throw start and end exactly in the idle.
- The way through was measured on every sixth frame of all four clips, on the whole surface.
- Slap, dance and bag were looked at on the coast map, on Windmill Pair and nowhere else.

**Not done and weak spots:**

- Unreal is not tested. A skeleton with 100 bones is more than the other towers have.
- Walter's cloth is moved by bones, not by real cloth. In the sharpest bends his jacket and sleeves squeeze flat.
- His arms can go through his own hair and legs for a moment, and in the knocked-out pose one arm lies against his cheek.
- At the slap his fingertips dip up to half a metre into flat ground, so that he also reaches a road that lies a bit lower.
- Seen from the side he covers a lot of sky. Nobody has tried yet how much he hides from the driver.
- Only Kip was looked at up close in the surfer clips. There are no clips for the big enemies.
- The .blend is 91 MB, most of it the maps of the two old towers.

## Rebuild

With Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1). No graphics card needed. Run from `source`.

```sh
python paint.py                  # the two maps
python package.py                # wacky-walter.blend and its GLB files
python surfers.py                # surfer-wacky.blend and .glb
python verify.py                 # everything loaded again and compared
python icon.py
python studio.py 1600            # large pictures of every part. LOD=1 or 2 shows the lighter versions
python stage.py dance 120 24     # on the coast map. Also slap, road, next and before
python pictures.py               # small JPGs for renders/
python strip.py Walter_Attack "-8,4,84,0,0,14" 1 22 34 41 44 47 54 75      # any moments of a clip side by side
```

It reads the finished parts of `giant-fan` and `decoy-tower`, the mesh tools of `lifeguard-tower`, the crowd in `surfers`, the bag in `road-items` and the font in `screens`.

Everything is our own work, made in Blender from code. No downloaded models, no generated images.
