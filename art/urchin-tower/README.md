# Auntie Ouch 11 · the urchin nursery

> "MIND YOUR FEET, DEARS. TOO LATE."

A soft-hearted granny sea urchin in a rocking chair. She sends her small ones out for a nap, and they always lie down exactly where people walk. The design is section 11 of [docs/new-towers.md](../../docs/new-towers.md), the wishes for the model are in [docs/new-towers/models.md](../../docs/new-towers/models.md).

![Auntie Ouch next to Big Phony, with a nap in the road](renders/coast.jpg)

| | |
|---|---|
| `urchin-tower.blend` | The tower with all 12 upgrades, two lighter versions and the collision shapes |
| `urchins.blend` | The small ones, Big Sister, the beanbag (closed and popped), a seat belt and three places on the buggy |
| `surfer-hop.blend` | `Surfer_Hop`, the clip for everybody who stepped on one |
| `parts.json`, `moves.json` | For the game: what shows at which tier, where parts sit, and her moves |
| `icon.png` | The sticker, 512 px |
| Size | 13.3 m tall, 24.8 m at tier 6. Up to 8.9 m from the middle |
| Origin | On the ground in the middle. Metres, Z up, she looks to −Y |
| Materials | `M_Ouch_Paint`, `M_Ouch_Glow` (windows, lanterns, phone) and `M_Ouch_Glass` (lenses, no picture). One 4096 px color map and one 2048 px map with roughness in green and metal in blue. The small ones use the same material. `urchins.blend` only has half-size copies of the pictures |

**The GLBs.** From this folder, nothing else needed. They stay out of Git:

```sh
blender -b --factory-startup --python-exit-code 1 -P source/export.py
```

## Which parts show at which tier

Names start with `AO_` for the base, `P1_` to `P6_` for Playtime and `S1_` to `S6_` for Sharp lessons. Start with the base, then apply every tier the tower owns. **A part shows only if neither path hides it.** `parts.json` has the finished answer for all 33 mixes under `visible`.

**`AO_Lift` carries her, her chair, the bunk bed, the bell, the height chart and the shoe rack.** Set its height from `AO_Lift_height` in `parts.json`: 0, 7.2 m from Playtime 3, 11 m at Playtime 6, 6.7 m at Sharp lessons 6.

![Playtime 1 to 6](renders/path-playtime.jpg)

| Playtime | Looks like | Show | Hide |
|---|---|---|---|
| 1 Bigger class | A bunk bed with five beds, all taken | `P1_Bunk` | `AO_Spines_BackR` |
| 2 Field trip | A rope over both armrests with children in yellow caps | `P2_Rope` | - |
| **3 Hopscotch** | A 7 m climbing frame with a spiral slide, her chair on top | `P3_Frame`, `P3_Hopscotch`, `P3_Slide`, `P3_SlideLegs` | `AO_Slide` |
| 4 Recess | A giant bell on a bent pole | `P4_Pole`, `P4_Bell`, `P4_Clapper` | `AO_Spines_BackL` |
| 5 Sleepover | A patchwork tent with lanterns over the frame | `P5_Tent` | - |
| **6 School's Out** | The whole school, open at the front, with a clock tower. She sits on the roof and waves | `P6_School`, `P6_Sign`, `P6_Slide`, `P6_Children`, `P6_Tower`, `P6_Bell` | All of `P3_` but the hopscotch, `P4_`, `P5_` |

![Sharp lessons 1 to 6](renders/path-sharp-lessons.jpg)

| Sharp lessons | Looks like | Show | Hide |
|---|---|---|---|
| 1 Extra pointy | A pencil sharpener on the armrest, freshly cut wooden tips | `S1_Sharpener`, `S1_Spines` and its `_BackL`, `_BackR`, `_Limp` | `AO_Spines` and its three |
| 2 Splinters | Tweezers and a magnifier | `S2_UpArm_L`, `S2_Arm_L`, `S2_UpArm_R`, `S2_Arm_R` | The four `AO_` arms |
| **3 Big Sister** | A mohawk 5 m high and a teenager on her lap | `S3_Crest`, `S3_Crest_Limp`, `S3_Band`, `S3_Sister`, `S3_SisterLids`, `S3_SisterPhone` | `AO_Bun`, all `S1_Spines` |
| 4 Growing pains | A height chart, with marks above its top | `S4_Chart` | - |
| 5 Steel toecaps | Iron spines with rivets, a rack of flattened shoes | `S5_Crest`, `S5_Crest_Limp`, `S5_Shoes` | `S3_Crest`, `S3_Crest_Limp` |
| **6 Please Sit Down** | The headmistress on a throne of school desks. In front of her, a very comfortable beanbag | All of `S6_` | `AO_Apron`, `AO_Chair`, all other `S1_`, `S2_`, `S3_`, `S5_` parts |

![Both tier 6 with tier 2 of the other path](renders/both-paths.jpg)

`show_tier.py` in the .blend shows any mix, `play_move.py` puts a move on the timeline.

## Her moves

![Send, send, oops, asleep, bell, wave, knocked out from the front and the side](renders/moves.jpg)

`moves.json` has each move as keys per part, 20 a second: position in metres, rotation as w, x, y, z and scale, all inside the part's parent. **Set the values as they are**, in Blender's axes. A part that isn't listed keeps its rest from `parts.json`.

| Move | Seconds | What happens | Events |
|---|---:|---|---|
| `idle` | 6.0, loop | Rocks, counts with one finger, gets another number than last time, starts again | - |
| `send` | 1.2 | A child gets a kiss on the head and has to go | `kiss` 0.50, **`child_leaves` 0.90** |
| `oops` | 1.0 | Somebody stepped on one. Both hands to her cheeks | - |
| `bell` | 1.5 | Playtime 4 to 6. The bell swings and she waves them out | `ring` 0.32, `ring_2` 0.80, `ring_3` 1.22 |
| `wave` | 2.0, loop | Playtime 6. Waves from the roof | - |
| `asleep` | 3.0, loop | For the lullaby singers: chin down, eyes shut, slow breaths | - |
| `knocked_out` | 1.2 | The chair tips back, the slippers stick up, all spines go limp. Stays like that | `spines_limp` 0.25 |
| `revive` | 1.0 | One slipper twitches, the spines pop back, nothing happened | `spines_back` 0.42 |

- **`AO_Rock (throne)`** replaces `AO_Rock` at Sharp lessons 6. A throne can't rock as far as a chair.
- **Parts that only a move shows** are scaled to 0.001 at rest: `AO_Child`, `AO_Mouth_Oh` and everything that ends in `_Limp`. Leave them switched on.
- **The child in `send`** disappears at `child_leaves`, at (0, −5.0, 3.05) from `AO_Lift`. Put a real `Urchin_Small` there. At Playtime 3 to 5 it can take the slide: `slide_path` in `parts.json` runs from top to bottom.
- **Eyes:** `AO_Eye_L` and `AO_Eye_R` turn freely around their middle. `AO_Lid_L` and `AO_Lid_R` close at 58°, turned about X.
- `P6_Bell`, `P4_Bell` and `P4_Clapper` swing about Y.

![Knocked out at Playtime 3, School's Out and Please Sit Down](renders/knocked-out-tiers.jpg)

**The place for a sleeping cap or Max Volume's sweatband.** Inside `AO_Body`, so it nods along: middle at (0, −0.35, 5.75), tilted 22.8° forward about X, 4.3 m across, up to 3.6 m high. On the base tower that's (0, −0.20, 8.95) from the ground. Hide `AO_Bun` under a cap. A sweatband 3.9 m across fits at the same place, `S3_Band` is one already. With a mohawk, shrink `S3_Crest` or `S5_Crest` to 0.001 and set its `_Limp` twin to 1, then the cap has room. At Sharp lessons 6 she wears `S6_Cap`: hide it, or hang the sleeping cap over it.

## The small ones

![Awake, asleep and dropped off by you](renders/small.jpg)

| Piece | Size | LOD0 | LOD1 | LOD2 |
|---|---|---:|---:|---:|
| `Urchin_Small`, nightcap | 0.9 m across | 782 | 293 | 83 |
| `Urchin_Yellow`, school cap | the same | 826 | 301 | 98 |
| `Urchin_Sister` | 3.1 m wide, 3.4 m long, 3.3 m high | 4,431 | 1,978 | 737 |
| `Urchin_Beanbag` | 8.4 m across, 6.5 m high | 2,756 | 992 | 329 |
| `Urchin_Beanbag_Popped` | 10.2 m across, 7.2 m high | 5,358 | 1,928 | 641 |
| `Urchin_SeatBelt` | For one small one | 220 | - | - |

![Waddle, lie down, sleep, stepped on, pop](renders/small-moves.jpg)

Both small ones share the skeleton `Urchin`. 30 frames a second.

| Clip | Frames | What happens |
|---|---:|---|
| `Urchin_Waddle` | 24, loop | Two steps |
| `Urchin_LieDown` | 24 | Leans back, eyes shut. Ends where `Urchin_Sleep` starts |
| `Urchin_Sleep` | 60, loop | Slow breaths |
| `Urchin_Stepped` | 30 | Flat on frame 3, a cross face from 6 to 15, then it rolls 2.6 m to its own left and is gone on 31 |
| `Urchin_Pop` | 12 | Swells and is gone. Smoke or stars are up to the game |
| `Urchin_Ride` | 48, loop | For the bumper: looks about and swings its feet |

The three faces are bones (`face_awake`, `face_nap`, `face_cross`) that shrink to nothing, so everything stays one mesh with one material. **60 sleeping ones don't need 60 skeletons:** the sleeping pose can be baked to a plain mesh, only the ones that move need the clips.

![60 of them from behind the wheel](renders/from-behind-the-wheel.jpg)

### Big Sister

![Phone, stepped on, one look, leaves](renders/sister-moves.jpg)

Use her at size 1, 1.2 and 1.45 (5 m). `Sister_Idle` (60, loop) nods to her music. `Sister_Stepped` (30) squashes on frame 3, looks up, sighs and goes back to the phone. `Sister_Leave` (45) is for the last step: she turns round and sinks into the sand.

### The beanbag

![It is not a beanbag](renders/beanbag.jpg)

Two plain meshes with the same origin. Swap them on the frame when it goes off.

### On the bumper

![Three with seat belts](renders/on-the-bumper.jpg)

`Seat_1` to `Seat_3` in `urchins.blend` are the places, in the buggy's own axes: (−0.50, −1.90, 0.60), (0, −1.97, 0.60) and (0.50, −1.90, 0.60), turned 12°, 0° and −12°, size 0.52. `Urchin_SeatBelt` goes on the same place at the same size. The design has eight on board, but only three fit without hiding the car's face. The other cars still need places.

## Hopping

![One second, two hops](renders/hop.jpg)

`Surfer_Hop` is on the skeleton of the [crowd](../surfers/crowd), so all six looks can play it. 30 frames, loops, two hops 0.3 m high. He holds his right foot with both hands. He stays on the spot, so moving is up to the game. The board stands beside him.

## Room and collision

- **On the ground** she keeps to the 8 × 8 m square, with small exceptions: the open gate reaches 5.0 m to the front, the spiral slide 4.8 m and the rope 5.7 m. Below 3 m Big Sister's feet hang 6.9 m to the front, and when she's knocked out limp spines hang 6.0 m to the back.
- **Up high** 8.9 m from the middle at rest. In `send` with Playtime 6 and Sharp lessons 2 the tweezers reach 9.24 m for a moment, 20 m above the ground. Asleep on the school she's 25.1 m high.

Use only the shapes in `urchin-tower-collision.glb`, all convex. `parts.json` has the parent of each one.

| Shape | When |
|---|---|
| `AO_Col_Lawn`, 0.3 m high | Always |
| `AO_Col_Chair`, `AO_Col_Body` | Always, they go up with `AO_Lift` |
| `P1_Col_Bunk` | Playtime 1 to 6, with `AO_Lift` |
| `P3_Col_Frame` | Playtime 3 to 5 |
| `P6_Col_School`, `P6_Col_Tower` | Playtime 6 |
| `S4_Col_Chart` | Sharp lessons 4 to 6, with `AO_Lift` |
| `S5_Col_Shoes` | Sharp lessons 5, with `AO_Lift` |
| `S6_Col_Desks` | Sharp lessons 6 |

Fence, signs, hats, rope, slides, bell and tweezers have none.

## Triangles

| Build | Full | LOD1 | LOD2 |
|---|---:|---:|---:|
| Base | 30,718 | 11,517 | 4,024 |
| Playtime 3 | 48,913 | 19,133 | 6,279 |
| Playtime 6 | 63,361 | 25,249 | 8,103 |
| Sharp lessons 3 | 38,257 | 14,691 | 5,039 |
| Sharp lessons 6 | 44,657 | 18,088 | 5,855 |
| Sharp lessons 6 + Playtime 2 | 54,793 | 22,140 | 7,080 |
| **Heaviest: Playtime 6 + Sharp lessons 2** | 68,365 | 26,321 | 8,423 |

![Full, LOD1 and LOD2 at the same size](renders/distance.jpg)

The lighter versions have the same names with `_LOD1` or `_LOD2` and the same pivots. The spines are built again for them, so the white tips stay.

## Close-ups

| | | |
|---|---|---|
| ![Her face](renders/face.jpg) | ![Oops](renders/oops.jpg) | ![From behind](renders/back.jpg) |
| ![The signs](renders/sign.jpg) | ![The hats](renders/hats.jpg) | ![The tiny slide](renders/little-slide.jpg) |
| ![The bunk bed](renders/bunk.jpg) | ![The rope](renders/rope.jpg) | ![The climbing frame](renders/frame.jpg) |
| ![The bell](renders/bell.jpg) | ![The tent](renders/tent.jpg) | ![The school](renders/school.jpg) |
| ![The sharpener](renders/sharpener.jpg) | ![Tweezers and magnifier](renders/splinters.jpg) | ![On her lap](renders/big-sister-lap.jpg) |
| ![The shoe rack](renders/shoes.jpg) | ![Iron spines](renders/iron.jpg) | ![The headmistress](renders/headmistress.jpg) |

![Both tier 6 on the coast](renders/coast-tier-6.jpg)

## For the F1 menu

The [design](../../docs/new-towers.md) already asks for: fill the ground now, clear it, how many lie at once, how long they sleep, how long people hop, put eight on my bumper, show where they'll lie down. For looking at the model, these would help too:

- Playtime and Sharp lessons 0 to 6, straight away
- Play one of her moves, and knock her out or wake her up
- Drop a small one, Big Sister (three sizes) or a beanbag here, and pop it
- Everybody near me hops

## What was checked

`source/verify.py` loads the finished files and all GLBs again. Parts, pivots, triangles, materials, weights and clips match, loops close, and clips that follow each other fit. It also measures all 33 mixes in every move.

**Not checked:** Unreal, and how the shapes feel to drive into.

**Weak spots:**

- LOD2 of Big Sister has 737 triangles instead of the 500 asked for, LOD1 1,978 instead of 1,400. There's only one of her at a time.
- LOD2 of the small ones has no feet and only a few spikes. It's meant for 40 m and more.
- Her hands have no finger joints. For `oops` the whole forearm turns, so the left hand stays a fist.
- The closed eyelids are round and plain.
- Surfers keep their smile while they hop. The crowd's faces have no other one.

**My own ideas, easy to change:** what's written on the school's boards, letter blocks on the lawn, an orange bow with a gold pin for the headmistress, `Sister_Leave` and `Urchin_Ride`, and the hats' colors.

## Rebuild

From `source`, with the Python package `bpy` 5.3, Pillow and NumPy. The mesh kit comes from `../lifeguard-tower`, the lettering from the game's own font in `../screens/fonts`.

```sh
python paint.py                 # both maps, into maps/. They are not in Git, the .blend files have them packed
python save.py                  # urchin-tower.blend, parts.json, moves.json and its GLBs
python children.py              # urchins.blend and its GLBs
python surfers.py               # surfer-hop.blend
python verify.py                # has to end with PROBLEMS []
python icon.py                  # the sticker
python studio.py tower 1600     # one large picture. Without a name, all of them
python stage.py coast 100 24    # on the coast map. Also sixes, driver, belts
python pictures.py              # small JPGs for this page
python look.py "62:-16,8,60,0,0,12:oops@.4"    # quick look at Playtime 6, Sharp lessons 2, in the middle of a move
```

Everything is our own work, made in Blender from code. No downloaded models, no generated images.
