# Dunk Tank · Riptide and Big Phony merged

> Three balls for a dollar. They line up to dunk him, and get dunked instead.

[Riptide](../../water-cannon) brings the water and [Big Phony](../../decoy-tower) brings the crowd. He sits on a plank above a glass tank, in Nana's swimming ring, and grins. One ball on the target and down he goes. But the ring gets stuck on the rim, so he stays dry. All the water has to go somewhere, and that's where the line is. The board keeps count: HIM 0, YOU 4812.

![He drops, they get the water](renders/dunk.jpg)

| They line up | Between the surfers |
|---|---|
| ![Lining up](renders/lining-up.jpg) | ![Between the surfers](renders/between-the-surfers.jpg) |
| **He's back on his seat. They aren't** | **Nana's Handbag** |
| ![Soaked](renders/soaked.jpg) | ![Handbag](renders/handbag.jpg) |

Same place, camera and light: the two finished towers, and what they turn into.

![Riptide and Big Phony, and the Dunk Tank](renders/compare-with-riptide-and-big-phony.jpg)

| Waiting | Falling | Not even wet |
|---|---|---|
| ![Waiting](renders/waiting.jpg) | ![Falling](renders/falling.jpg) | ![In the water](renders/in-the-water.jpg) |
| **Riptide runs the stall** | **Target and score** | **Knocked out: HIM 1** |
| ![Riptide](renders/riptide.jpg) | ![Target](renders/target.jpg) | ![Knocked out](renders/knocked-out.jpg) |

More pictures: [whole tower](renders/tower.jpg), [back](renders/back.jpg), [the dunk](renders/dunk-close.jpg), [the tank](renders/glass.jpg), [Riptide fills it up again](renders/refill.jpg), [the stall](renders/stall.jpg), [back of the stall](renders/sold-out.jpg), [the way through](renders/below.jpg), [pieces for the ground](renders/ground.jpg). The sticker is [`icon.png`](icon.png).

## What is new here

The game plan has the surfers who line up to dunk him and get dunked themselves. That he throws Nana's Handbag into the thickest crowd was decided later. Everything else is my idea, so it can all be changed:

- the glass tank with the seat above it, the target, the bell and the red rope between them
- the swimming ring that keeps him dry. It's PROPERTY OF NANA
- the scoreboard DUNKED TODAY. HIM goes to 1 only when the tower is knocked out
- Riptide as the owner of the stall, with a straw hat and a moustache. He fills the tank up again after every dunk
- the signs: 3 = $1, EVERYBODY WINS A BATH, TOWELS SOLD OUT and NO DIVING
- the handbag lies on the bottom of the tank until he throws it, so it comes out dripping

## Files

| File | What it holds |
|---|---|
| `dunk-tank.blend` | Skeleton `DunkTank`, the full meshes, two lighter versions, eight collision shapes and three pieces for the ground |
| `surfer-dunk.blend` | Two clips for the crowd, shown on Kip. His paint is a small copy, so use only the clips |

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. `package.py` and `surfers.py` also write the GLB files in a few seconds, so those aren't in Git.

| Mesh | What | Full | LOD1 | LOD2 |
|---|---|---:|---:|---:|
| `DunkTank_Mesh` | The tower | 152,577 | 75,454 | 21,627 |
| `DunkTank_Glass` | The glass of the tank | 96 | 96 | 40 |
| `DunkTank_Water` | The water in it, see-through | 960 | 806 | 230 |
| `DunkTank_Splash` | The big splash, the jet that fills the tank, and the splash of the handbag | 30,032 | 12,609 | 3,591 |

The tower is 34.5 × 12.9 × 33.5 m, signs and arch included.

| For the ground | Size | Triangles | What for |
|---|---|---:|---|
| `DunkWave` | 10 m from the middle to the crest, 2.5 m high | 5,472 | The ring of water that runs away from the tower |
| `DunkPuddle` | 6.6 m wide | 520 | What stays behind. Half as big fits under one surfer |
| `DunkBall` | 0.6 m | 276 | The ball. The surfers hold it at 0.55 of its size |

Wave and puddle have their origin on the ground, the ball in its middle.

## Where it stands

- **On a pair of linked squares,** 8 × 8 m each and 18 m apart, middle to middle. Riptide stands on the square at x −9, Big Phony on the one at x +9, both 10% bigger than on their own.
- **Origin:** on the ground in the middle of the pair. That's the marker `TowerGroup_xx`, minus the 17 cm it floats above the ground. Turn it like the marker, and another 180° if the road is on the marker's +Y side.
- **Outside the squares:** the price board at x −17.5, the crate with balls in front of Riptide up to y −6.3, and the feet of the arch at y +4.8. Board and crate have no collision.
- **The buggy can drive through** under the scoreboard: 8.3 m wide and at least 5.37 m high in every clip. The monster truck with its tallest weapons needs 4.05 m.

## Collision

Use only the eight convex shapes `Dunk_Col_*`: `Stand`, `Dock`, `Riptide`, `Board`, `Tank`, `Mast_L`, `Mast_R` and `Phony`. `Phony` is where he sits, so let it follow the bone `phony`. Target, bell, arch and water have none.

## Clips

All clips run at 30 frames a second and stay in place. The other three start in the first pose of `Dunk_Idle`.

| Clip | Frames | What happens |
|---|---:|---|
| `Dunk_Idle` | 1–181, loops | He swings his legs, waves them closer and looks down on them. Riptide twirls his moustache |
| `Dunk_Attack` | 1–166, once | See below. Ends in the first pose of the idle |
| `Dunk_Bag` | 1–61, once | The handbag jumps out of the tank between his feet. Ends in the first pose of the idle |
| `Dunk_KnockedOut` | 1–91, once | The ring loses its air, he goes all the way in, and HIM turns from 0 to 1. Hold the last frame. Play it backwards to get up |

| Frame of the attack | Seconds | What happens |
|---:|---:|---|
| 4–20 | 0.10 | A ball flies at the target |
| 20 | 0.63 | Hit. The bell rings, the seat drops away |
| 20–43 | 0.63 | He hangs in the air and runs on nothing |
| **52** | **1.70** | **He hits the water. Damage, `Wet` and the 2 seconds of `HoldSeconds` start here** |
| 52–80 | 1.70 | The splash |
| 93 | 3.07 | The last of it is gone, the tank is empty |
| 103–117 | 3.40 | He pops out like a cork, back on his seat |
| 113–148 | 3.73 | Riptide turns 82° and fills the tank up again |

**What the game has to do:**

- **The wave:** on frame 52, let `DunkWave` run away from the bottom of the tank by scaling it in X and Y, until it's as far out as the attack reaches. Lower Z on the way, and follow the ground if there are hills. Everyone it passes plays `Surfer_Dunked`.
- **The big splash** `DunkTank_Splash` is one frozen moment that the clip makes grow and shrink. Particles from the bone `splash` on top of it will help. The clips scale it away, so hide the mesh if no clip is playing.
- **The handbag:** attach `HandbagBig_Mesh` from [`road-items`](../../road-items) to the bone `bag`, with its middle on the bone. When Nana gives him one, show it on the bottom of the tank. Play `Dunk_Bag`, and let it go on **frame 22** (0.70 s) from the place of the bone. From there the game throws it to the thickest crowd. It comes out between his feet and over the front rim, where nothing is in the way. Anyone who fights over it should count as wet.
- **Aim** Riptide with `riptide_turn` on top of the clip, but not between frames 80 and 166 of the attack, because he's filling the tank.
- **The numbers:** `score_him` turns once in `Dunk_KnockedOut`. The 4812 is painted, so it doesn't count.

For the F1 menu I'd add: play each of the four clips, how big and how fast the wave is, how long the puddles stay, and give him a handbag now.

Sounds it could use: ball on wood, bell, a long scream that stops with a splash, the wave, a cork, and a slide whistle when he's back up.

## What the surfers do

![Throwing, hit by the wave, and sitting in the wet](renders/surfers.jpg)

Two new clips on the crowd skeleton of 21 bones. All six looks can play them.

| Clip | Frames | What happens |
|---|---:|---|
| `Surfer_BallThrow` | 1–61, loops | A real pitcher's throw, and then he celebrates, too early. Attach a ball to `hand.R` and let it go on frame 23 |
| `Surfer_Dunked` | 1–61, once | Starts on the first frame of `Run`. The wave lifts him, and he lands on his backside 1.3 m further back. He shakes himself like a wet dog (25–44) and sulks. Hold the last frame |

- Turn a surfer to the target before `Surfer_BallThrow`, and to the tower before `Surfer_Dunked`.
- Start the throws at different points, so there are always balls in the air. They're only for show: the ball that hits is part of `Dunk_Attack`.

## Materials

Two materials belong to Big Phony, `M_Phony_Paint` and `M_Phony_Glow`, and one to Riptide, `Riptide | sunburnt enamel & salt • PBR`. They use the maps of the finished towers. The new ones are `M_Dunk_Paint` and `M_Dunk_Glow` on one 4096 colour map and one 2048 roughness/metal map (green is roughness, blue is metal), `M_Dunk_Splash` on a 1024 map that repeats around the tower, and the see-through `M_Dunk_Pool` and `M_Dunk_Glass`. The new maps are in `source/maps`.

## What was checked

- Every GLB was loaded again: triangles, materials, weights, skeleton and all six clips match the .blend. The loops close, and `Dunk_Attack` and `Dunk_Bag` start and end exactly in the idle.
- The way through was measured in all four clips, on the whole surface.
- The handbag was attached to its bone and looked at on its way out.
- All six surfers were put on the coast map in both clips, with the wave laid over the real ground.

**Not done and weak spots:**

- Unreal is not tested.
- The splash is one shape that grows. From close by you see that it doesn't flow, and that the water isn't see-through.
- The surfers in the pictures were placed by hand. The wave running over the road is for the game.
- With 184 thousand triangles it's a heavy tower. 30 thousand of those are the water, which can stay off most of the time. Use the lighter versions early.
- From the side, his head hides a part of the name on the arch.
- Knocked out, his right hand hangs into the bell.
- While he's down, the splash covers the front of the tank and the ring.
- The soaked surfers sulk with their whole body, but the painted face keeps smiling. One of the sad ones from [the new faces](../../surfers/faces/README.md) would help. I haven't tried it.
- Only Kip was looked at up close in the surfer clips. There are no clips for the big enemies.

## Rebuild

With Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1). No graphics card needed. Run from `source`.

```sh
python paint.py                  # the three maps
python package.py                # dunk-tank.blend and its GLB files
python surfers.py                # surfer-dunk.blend and .glb
python verify.py                 # everything loaded again and compared
python icon.py
python studio.py 1400            # large pictures of every part. LOD=1 or 2 shows the lighter versions
python stage.py dunk 100 20      # on the coast map. Also line, road, soaked and before
python pictures.py               # small JPGs for renders/
python strip.py Dunk_Attack "-7,5,86,0,-3,14" 1 21 34 46 54 78 108 130      # any moments of a clip side by side
```

It reads the finished parts of `water-cannon` and `decoy-tower`, the mesh tools of `lifeguard-tower`, the brushes of `slushie-machine`, the crowd in `surfers`, the handbag in `road-items` and the font in `screens`.

Everything is our own work, made in Blender from code. No downloaded models, no generated images.
