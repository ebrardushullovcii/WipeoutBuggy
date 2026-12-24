# Car Wash · Riptide and Gusto merged

> A car wash for surfers. Nobody booked, everybody gets the full program. Includes free wax.

[Riptide](../../water-cannon) is now the shower. He is an old sea dog in a pink shower cap, he has never been so embarrassed, and he looks the other way. [Gusto](../../giant-fan) is the dryer and thinks it's a day at the spa: towel turban, fresh wax in his moustache. Somebody sits in the bathtub on the roof and runs the place. Nobody has ever seen who it is.

![A brush as wide as the road takes everybody back to the beach](renders/sweep.jpg)

| The buggy goes through | What the driver sees |
|---|---|
| ![Drive through](renders/drive-through.jpg) | ![From the road](renders/driver-seat.jpg) |

Same place, camera and light: the two finished towers, and what they turn into.

![Riptide and Gusto, and the Car Wash](renders/compare-with-riptide-and-gusto.jpg)

| Riptide | Gusto | Knocked out |
|---|---|---|
| ![Riptide](renders/riptide.jpg) | ![Gusto](renders/gusto.jpg) | ![Knocked out](renders/knocked-out.jpg) |
| **The tub** | **Soap, please** | **The brush for the road** |
| ![Tub](renders/tub.jpg) | ![Pump](renders/pump.jpg) | ![Sweeper](renders/sweeper.jpg) |

More pictures: [whole tower](renders/tower.jpg), [back](renders/back.jpg), [washing](renders/washing.jpg), [brushes](renders/brushes.jpg), [the hand and the moustache](renders/hand.jpg), [price board and wax](renders/ground.jpg), [shampoo](renders/bottle.jpg), [asleep](renders/asleep.jpg), [the road brush from behind](renders/sweeper-back.jpg), [all three versions](renders/distance.jpg). The sticker is [`icon.png`](icon.png).

## Files

| File | What it holds |
|---|---|
| `car-wash.blend` | Skeleton `CarWash` with the full mesh and two lighter versions, seven collision shapes, and the brush for the road with its own skeleton `Sweeper` and two lighter versions |
| `surfer-scrubbed.blend` | One clip for the crowd, shown on Kip, and foam for the head. His paint is a small copy, so use only the clip and the foam |

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. `package.py` and `surfers.py` also write the GLB files, so those aren't in Git.

| Mesh | Size, x × y × z | Full | LOD1 | LOD2 |
|---|---|---:|---:|---:|
| `CarWash_Mesh` | 30.8 × 13.0 × 21.0 m | 171,313 | 68,879 | 20,473 |
| `Sweeper_Mesh`, with its foam wave | 11.4 × 8.8 × 5.7 m | 17,618 | 7,584 | 2,416 |
| `SurferFoam` | a foam hat and beard | 900 | – | – |

The tower is for two at once. Fully upgraded, Riptide alone has up to 85,386 triangles and Gusto up to 89,484, so together they have about as many. The lighter versions are called `_LOD1` and `_LOD2` and use the same skeleton.

## Where it stands

- **On a pair of linked squares,** 8 × 8 m each and 18 m apart, middle to middle. Riptide stands at x −9.75, Gusto at x +9.75, and the gate spans the way between them.
- **Origin:** on the ground in the middle of the pair. That's the marker `TowerGroup_xx`, minus the 17 cm it floats above the ground. Turn it like the marker. If the road is on the marker's +Y side, turn it another 180°.
- **Things stick out over the edge of the squares:** Riptide's shower head by about 2 m, 13 m up in the air, and the price board by about 1 m on the ground.
- **Two slabs with arrows** show the way in. They leave the brass ring in the middle of the coast's foundation free, so the ring can stay. Hide the chain with its posts if a square has one across the way through.

## Collision

Use only the seven convex shapes `CarWash_Col_*`: `Riptide`, `RiptideHead`, `Gusto`, `GustoHead`, `Rail_L`, `Rail_R` and `Roof`. Between the rails 9.7 m are free, and the roof starts at 9.5 m. The brushes, the felt strips, the foam, the bottle, the tin and the boards must not collide: the car drives through them, and that's the whole point.

While it waits, the way between the brushes is 4.90 m wide and 5.33 m high. The monster truck with its tallest weapons needs 4.05 m. In the other clips the brushes come closer and touch the car on purpose.

## Clips

All clips run at 30 frames a second and stay in place. All of them start in the first pose of `CarWash_Idle`, and the attack and the wash also end in it.

| Clip | Frames | What happens |
|---|---:|---|
| `CarWash_Idle` | 1–121, loops | One rubber glove scrubs Riptide's cap, the other twirls Gusto's moustache. The periscope looks around |
| `CarWash_Attack` | 1–151, once | The big brush leaves for the road. See below |
| `CarWash_Wash` | 1–91, once | The buggy gets washed. See below |
| `CarWash_KnockedOut` | 1–61, once | GO flickers out, the foam collapses, the moustache droops and both hands hang over the sign. Hold the last frame. Play it backwards to get up |
| `Sweeper_Roll` | 1–31, loops | The brush turns, the foam wave rolls. For skeleton `Sweeper` |
| `Surfer_Scrubbed` | 1–33, loops | He rides backwards on his own board, away from the tank, and washes his hair |

![Riding backwards, and clean](renders/surfer.jpg)

| Frame of the attack | Seconds | What happens |
|---:|---:|---|
| 4 | 0.10 | The light changes to WAIT |
| 20 | 0.63 | The hand hits Riptide's head like the pump on a soap bottle |
| 20–92 | 0.63 | Water from the shower head |
| 22 | 0.70 | The big brush is down on the ground |
| **24** | **0.77** | **The brush leaves. Put `Sweeper` on the road. Damage and push start here** |
| 96–118 | 3.17 | A new brush grows under the roof |
| 122–148 | 4.03 | The moustache sparkles, one tip after the other |
| 139 | 4.60 | The light changes back to GO |

| Frame of the wash | Seconds | What happens |
|---:|---:|---|
| 8–54 | 0.23 | Riptide showers the car, the brushes come in and the roller comes down |
| 24–62 | 0.77 | Gusto turns to the car and dries it |
| **30** | **0.97** | **A good moment to fill the boost** |
| 62–86 | 2.03 | Free wax: the moustache sparkles |

## What the game has to do

The game has no merged towers yet. These are my suggestions, except for the numbers, which are already in `data/merged_towers.csv`.

1. **Drive through:** when a car crosses the middle between the rails, play `CarWash_Wash` and fill the boost. Don't stop or slow the car. Drops of water and some bubbles on the car for a few seconds would be lovely.
2. **Attack:** play `CarWash_Attack`. On frame 24 the roller vanishes under the gate and `Sweeper` appears on the road.
3. **The brush for the road** drives towards its own −Y. Its origin is on the ground under the axle. It is 11.4 m wide, so scale it in x to fit the road. Send it back the way the crowd came from. That works on a road and for a crowd that walks off the roads.
4. **The surfers in front of it** play `Surfer_Scrubbed`, each from a different frame, and wear `SurferFoam` on the head bone. Turn them so that they face the tank while they slide back to the beach.
5. **The light** is yours too: scale the bones `light_go` and `light_wait` between 0.001 and 1 to show if the tower is ready. The clips already do that for their own length.
6. **Water:** the drops at the shower head are solid shapes for the pictures. Scale the bone `riptide_water` to 0.001 and use a real effect at its place, if you have one.
7. **F1 menu:** a line to put up a Car Wash for free, one to send the brush, one for the width and speed of the brush, and one to wash the car.

**For code instead of keys:** turn `riptide_yaw` and `gusto_yaw` on top of the clip to let them look at something. The hands don't follow, so only do that during the attack between frames 38 and 98, while both hands are up in the air.

## Materials

Six. Three belong to the finished towers and use their maps, so load each only once: Riptide's enamel, `Gusto_Enamel` and `Gusto_Signs`. The new ones are `M_CarWash_Paint` and `M_CarWash_Glow`, on one 4096 colour map and one 2048 roughness/metal map (green is roughness, blue is metal), and the see-through `M_CarWash_Bubble`. `SurferFoam` has a plain white one. Both maps are in `source/maps`.

## What was checked

- Every GLB was loaded again: triangles, materials, weights, skeletons and all clips match the .blend, both loops close, and the clips fit together.
- The way through was measured on the whole surface in all four clips.
- Kip, Bo, Coco and June were looked at in the surfer clip. Finn and Luna have the same skeleton, but I only saw them in the crowd.

**Not done and weak spots:**

- Unreal is not tested.
- It's the heaviest merged tower so far. Use the lighter versions early.
- From some angles the shower head hides half of Riptide's face.
- The second line of the sign at the way out, NOW GET DIRTY AGAIN, is too small to read from far away.
- The surfer clip doesn't cover the big enemies. Theirs are in [big-enemy-moves](../../big-enemy-moves#car-wash).
- Nobody has decided how the attack starts. The clips work every 7 seconds, as in the data, and also right after somebody drives through.

## Rebuild

With Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1). No graphics card needed. Run from `source`.

```sh
python paint.py                  # both maps
python package.py                # car-wash.blend and its GLB files
python surfers.py                # surfer-scrubbed.blend and .glb
python verify.py                 # everything loaded again and compared
python icon.py
python studio.py 1600            # large pictures of every part. LOD=1 or 2 shows the lighter versions
python stage.py sweep 100 28     # on the coast map. Also wash, seat and before
python pictures.py               # small JPGs for renders/
python strip.py CarWash_Attack "-12,5,50,0,0,11" 1 18 43 76 116        # any moments of a clip side by side
```

It reads the finished parts of `water-cannon`, `giant-fan` and `lifeguard-tower`, the crowd in `surfers`, the clips in `more-weapons` and the font in `screens`.

Everything is our own work, made in Blender from code. No downloaded models, no generated images.
