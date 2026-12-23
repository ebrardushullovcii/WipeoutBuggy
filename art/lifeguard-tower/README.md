# Whistler 09 · the lifeguard post

> "NO RUNNING!"

A huge, strict walrus on a lifeguard chair that's much too tall. He blows his whistle at everything, including the weather. His lifeguards are vain sea lions who only ever run in slow motion.

![Whistler and his lifeguards](renders/hero.jpg)

| | |
|---|---|
| Files | `lifeguard-tower.blend` is the tower, `lifeguards.blend` the three kinds of lifeguards with skeleton and moves, `surfers-carried.blend` the moves of the surfers they carry off. `parts.json`, `moves.json` and `carry.json` are for the game. `icon.png` is the sticker |
| Size | 16.5 m tall, up to 22 m at tier 6 |
| Origin | On the ground in the middle of the way through. Metres, Z up, he looks to −Y |
| Materials | `M_Whistler_Enamel` and `M_Whistler_Glow`, on one 4096 px color map and one 2048 px roughness/metal map (green is roughness, blue is metal). The lifeguards use the same maps |

**The GLBs on the PC.** From this folder, nothing else needed:

```sh
blender -b lifeguard-tower.blend --factory-startup --python-exit-code 1 -P source/export.py
blender -b lifeguards.blend --factory-startup --python-exit-code 1 -P source/export.py
blender -b surfers-carried.blend --factory-startup --python-exit-code 1 -P source/export.py
```

That writes the tower, its two lighter versions and its collision shapes, then one file for each kind of lifeguard, and the surfers' side of being carried off.

![Holding the road on the coast map](renders/action.jpg)

## Which parts show at which tier

Names start with `LP_` for the base tower, `P1_` to `P6_` for Beach patrol and `R1_` to `R6_` for Rescue.

Start with the base parts, then apply every tier the tower owns. **A part shows only if neither path hides it.** `parts.json` also lists the finished result for all 33 allowed mixes under `visible`.

![Beach patrol](renders/path-patrol.jpg)

<!-- beach_patrol -->
| Tier | Looks like | Show | Hide |
|---|---|---|---|
| 1 | Double shift: a second slide and three rescue floats | `P1_Rack`, `P1_Slide` | - |
| 2 | Tough swim caps: his is enormous | `P2_SwimCap` | `LP_Cap` |
| 3 | **Muscle Beach:** a tank top that's far too small, water wings as biceps and a barbell made of life rings | `P3_Barbell`, `P3_Body`, `P3_Flipper_L`, `P3_Flipper_R`, `P3_Gym`, `P3_UpArm_L`, `P3_UpArm_R` | `LP_Body`, `LP_Flipper_L`, `LP_Flipper_R`, `LP_Ring`, `LP_UpArm_L`, `LP_UpArm_R` |
| 4 | Belly flop: a diving board, bent by a very round sea lion | `P4_Board`, `P4_Stand` | `LP_Slide` |
| 5 | Beach closed: four flags, raised barriers and a sign above the way through | `P5_Barrier_L`, `P5_Barrier_R`, `P5_Flag_1`, `P5_Flag_2`, `P5_Flag_3`, `P5_Flag_4`, `P5_Sign` | - |
| 6 | **The Big Hunk:** he does the splits on his tail flippers, with the chair upside down on his back | `P6_Backpack`, `P6_Body`, `P6_Cape`, `P6_Flipper_L`, `P6_Flipper_R`, `P6_Tail`, `P6_UpArm_L`, `P6_UpArm_R`, `P6_Whistle` | `LP_Legs`, `LP_Platform`, `LP_Tail_L`, `LP_Tail_R`, `LP_Whistle`, `P1_Rack`, `P1_Slide`, `P3_Barbell`, `P3_Body`, `P3_Flipper_L`, `P3_Flipper_R`, `P3_Gym`, `P3_UpArm_L`, `P3_UpArm_R`, `P4_Board`, `P4_Stand`, `P5_Barrier_L`, `P5_Barrier_R`, `P5_Flag_1`, `P5_Flag_2`, `P5_Flag_3`, `P5_Flag_4`, `P5_Sign` |
<!-- /beach_patrol -->

![Rescue](renders/path-rescue.jpg)

<!-- rescue -->
| Tier | Looks like | Show | Hide |
|---|---|---|---|
| 1 | First aid kit: a huge white suitcase behind the chair, and a roll of plaster | `R1_Kit` | - |
| 2 | Taxi!: a sign on the roof and a bus stop with two waiting lifeguards | `R2_BusStop`, `R2_TaxiSign` | - |
| 3 | **Pit stop:** the legs become an ambulance station with blue lights and a robot arm | `R3_Arm1`, `R3_Arm2`, `R3_ArmBase`, `R3_Rings`, `R3_Station` | - |
| 4 | Life jackets: one for him, and more on the station | `R4_Jacket`, `R4_Jackets` | - |
| 5 | Rescue helicopter with a rope ladder | `R5_Heli`, `R5_Rotor`, `R5_TailRotor` | - |
| 6 | **Nobody Gets Left Behind:** a landing pad on his cap, a big helicopter, a halo and small wings | `R6_Halo`, `R6_Heli`, `R6_Pad`, `R6_Rotor`, `R6_TailRotor`, `R6_TaxiSign`, `R6_Wing_L`, `R6_Wing_R` | `LP_Roof`, `R2_TaxiSign`, `R5_Heli`, `R5_Rotor`, `R5_TailRotor` |
<!-- /rescue -->

## Driving through under his chair

![60 m before the tower, with two lifeguards on the roof](renders/seat.jpg)

The way through runs from front to back, 5.5 m wide and at least 4.27 m high at every tier and in every move. The monster truck with the tallest weapons needs 4.05 m. Two swimming-lane ropes open like a funnel at both ends.

**Use only the shapes in `lifeguard-tower-collision.glb`.** Nothing else should collide, including ropes, slides, bus stop and flags.

| Shape | When |
|---|---|
| `LP_Col_Side_L`, `_R` | Always. Everything beside the way through as one smooth block, so there is nothing to get stuck in. Give them very little friction |
| `LP_Col_Body` | Always. From 6.1 m up |
| `P6_Col_Tail_L`, `_R` | Only at Beach patrol 6 |

Whole car outlines against these shapes, seen from above, with a simple test of my own (`source/hull.py`):

| Aimed beside the middle | Straight | Up to 15° crooked |
|---|---|---|
| Up to 2 m | Buggy and monster truck always get through | Always get through |
| 2 to 3 m | Always get through | Buggy 82 of 88, monster truck 86 of 88 |

A car that bounces off the side loses speed: a buggy keeps at least 64%, the monster truck at least 42%.

**Where he can stand:** the ropes reach 7.3 m to the front and back. On the coast map 26 of the 35 squares are flat enough for that (within 0.4 m) in at least one direction. At squares 05, 06, 18, 20, 21, 22, 34 and 35 the ground is 0.8 to 2.1 m off, and 19 is right at the limit. He can stand there, but the way through needs level ground.

## Whistler's moves

![Whistler's moves](renders/moves.jpg)

`moves.json` has every move as keys per part, 20 a second: position in metres, rotation as w, x, y, z and scale, all inside the part's parent. **Set the values as they are,** in Blender's axes. A part that isn't listed keeps its rest pose from `parts.json`. Skip parts that are hidden.

<!-- moves -->
| Move | Seconds | What happens | Events |
|---|---:|---|---|
| `idle` | 4.0 | Watches the beach, blinks, breathes. Loops | - |
| `whistle` | 1.7 | Takes the whistle from his belly, puffs up both cushions until his cap jumps, and lets it drop | `whistle_starts` 0.42, `whistle_ends` 1.15 |
| `point` | 1.3 | NO RUNNING! A whole flipper points at you | `point` 0.34 |
| `throw_ring` | 1.0 | Swings the ring back and throws. The next one is on his flipper right away | `throw` 0.36, `next_ring` 0.72 |
| `lift` | 2.0 | Barbell down, barbell up, a proud look around. Loops. Beach patrol 3 to 5 | `throw` 0.55 |
| `flex` | 2.4 | Shows off one flipper, then the other. Loops. Beach patrol 6 | `throw` 0.90 |
| `pit_stop` | 1.2 | The robot arm swings over the way through and tightens something. Rescue 3 to 6 | `fixed` 0.75 |
| `board_bounce` | 0.9 | The diving board after a jump. Beach patrol 4 and 5 | - |
| `knocked_out` | 1.0 | Slumps with his eyes closed. Stays in the last pose. Play it backwards to get up | - |
<!-- /moves -->

From Beach patrol 3 on both flippers are busy, so he throws at the event `throw` in `lift` and `flex`.

**For code instead of keys:**

| Part | How it moves |
|---|---|
| `LP_Head` | Z, up to 25° each way. Further, and the tusks touch his shoulders |
| `LP_Eye_L`, `LP_Eye_R` | Turn freely around their center |
| `R5_Rotor`, `R6_Rotor` | Spin on Z. `R5_TailRotor`, `R6_TailRotor` spin on X |
| `R5_Heli` | Move it wherever it's needed. The parked place is only for the shop picture |
| `P5_Barrier_L`, `P5_Barrier_R` | Leave them up. Down, they would block the way through |
| `LP_Cord_L`, `LP_Cord_R` | Their own Z runs along the cord. Point Z at the whistle and scale Z to distance ÷ `length` in `parts.json` |

`parts.json` also has `slide_path`, a line down the slide for new lifeguards, and `board_tip`, where they jump off the diving board. The second slide is the same line with X turned around.

## The lifeguards

![The lifeguards next to a surfer](renders/crew.jpg)

<!-- crew -->
| File | Who | Tall | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---|---:|---:|---:|---:|---:|
| `lifeguard.glb` | The normal ones | 2.4 m | 9,436 | 3,772 | 1,300 | 378 |
| `lifeguard-muscle.glb` | Muscle Beach, from Beach patrol 3 | 3.0 m | 9,928 | 3,969 | 1,338 | 410 |
| `lifeguard-hunk.glb` | The Big Hunk, Beach patrol 6 | 7.2 m | 10,108 | 4,042 | 1,364 | 418 |
<!-- /crew -->

- All three have the same 24 bones and share the 12 moves below, 30 frames a second. The moves for carrying are further down. They face −Y, and the root stays at the origin.
- **Pieces:** `Body` always shows. `Hair` (with the sunglasses) and `Cap` take turns: show `Cap` from Beach patrol 2 on and hide `Hair`. `Float` is the red rescue float, only on the normal ones.
- `belly`, `pecs`, `quiff` and `whisker.L`, `whisker.R` are extra bones for the wobble. You can add physics to them, but the moves already have it.
- With 12 on the map, use LOD1 from about 15 m, LOD2 from 40 m and LOD3 from 90 m. Those distances are my estimate.

![Moves of the lifeguards](renders/guard-moves.jpg)

<!-- clips -->
| Move | Frames | Seconds | Loops | What happens |
|---|---:|---:|---|---|
| `Stand` | 90 | 3.00 | yes | Flippers on the hips, checking who's watching |
| `Run` | 72 | 2.40 | yes | The slow-motion run. Belly, chest, hair and whiskers wobble at different speeds |
| `RunLook` | 72 | 2.40 | yes | The same run with a look to the side. Swap it in for one round now and then, the steps match |
| `Block` | 48 | 1.60 | yes | Holds the road |
| `Flex` | 96 | 3.20 | yes | Muscle Beach pose |
| `Hit` | 12 | 0.40 | - | Flinches while blocking. Starts and ends in `Block` |
| `Arrive` | 54 | 1.80 | - | Belly flop from 3 m up, one bounce, then up. Lands on frame 13 |
| `Repair` | 40 | 1.33 | yes | On one flipper, slapping on plasters. Hits on frames 14 and 29 |
| `Hold` | 36 | 1.20 | yes | Flat on the car's roof, holding on, tail flippers flapping |
| `Tired` | 50 | 1.67 | - | Worn out. Ends where `GoHome` starts |
| `GoHome` | 36 | 1.20 | yes | Trudges home |
| `Cheer` | 40 | 1.33 | yes | Jumps for joy |
<!-- /clips -->

- **Speed:** the soles don't slide at 1.25 m/s for `Run` and 0.53 m/s for `GoHome`. Times 1.24 for Muscle Beach and 3.05 for The Big Hunk. `Run` spends most of its time in the air, so I think up to about double looks fine.
- **On the buggy's roof:** (±0.64, 0.40, 2.10) in the buggy's own axes, turned 9° outward, with `Hold`. That leaves the middle free, so the player still sees the road. They need the roof, so check the roof places in `more-weapons/places.json`: with a weapon up there, let them stay on the ground or move them.
- Don't blend out of `Arrive` before frame 41, when both flippers are back on the ground.

## Carrying surfers off

![Carrying surfers off](renders/carrying.jpg)

Beach patrol's own job: they pick surfers up, carry them to the edge of the road and throw them towards the sea.

**One rule for every pair: put the surfer's actor exactly on the lifeguard's.** Same position, same turn, scale 1, and start both moves on the same frame. The hanging, kicking and wobbling is already inside the moves, so nothing has to be attached to a bone. The surfer keeps his board: it's under the lifeguard's other flipper.

The surfers' side is in `surfers-carried.blend`. It holds only skeletons and moves, with one plain body to look at. `surfer-carried.glb` fits the skeleton of all six looks in `../surfers/crowd`, `tower-breaker-carried.glb` the tower breaker's. Nothing in `../surfers` was changed.

| Lifeguard | Normal ones play | Muscle Beach plays | Surfer or breaker plays | Frames |
|---|---|---|---|---:|
| Picks up | `Grab` | `Grab` | `Grabbed`, `Grabbed_Muscle` | 32 |
| Carries, loops | `CarryRun` | `CarryRun` | `Carried`, `Carried_Muscle` | 72 |
| Throws | `Toss` | `Toss` | `Tossed`, `Tossed_Muscle` until frame 24, then `Flying` | 96 |

The names with `_Muscle` belong to the Muscle Beach lifeguards. The breaker only has those, because only Muscle Beach is strong enough for him.

- **Before `Grab`,** slide the surfer to the place in the table and turn him towards the lifeguard. A fifth of a second is enough.
- **`Grab`:** touches him on frame 13, he lies on the shoulder from frame 23.
- **`CarryRun`:** the proud look to the side is built in. The soles don't slide at the same speeds as `Run`.
- **`Toss`:** lets go on frame 24. Then he dusts off his flippers until about frame 57 and looks left (74) and right (84) to see if anybody was watching.
- **`Flying`** loops every 26 frames. **Its origin is the middle of the body, not the feet.** Move the actor to the release point and throw it from there. I'd start with 9 m/s forwards and 7 m/s up. The board tumbles along.

**Where exactly the surfer hangs.** Middle of the pelvis in metres, in the lifeguard's own space (Blender axes, he looks to −Y, +X is his left):

<!-- carry -->
| Lifeguard | Carries | Stands before `Grab` at | Hangs at (frame 0 of `CarryRun`) | Let go at |
|---|---|---|---|---|
| Normal | Surfer | (0.00, -1.02, 0.00), feet | (0.25, -0.07, 1.71) | (0.10, -0.98, 1.86) |
| Muscle Beach | Surfer | (0.00, -1.13, 0.00), feet | (0.44, -0.08, 2.05) | (0.12, -1.22, 2.31) |
| Muscle Beach | Tower breaker | (0.00, -1.61, 0.00), feet | (0.57, -0.15, 2.21) | (0.12, -1.43, 2.54) |
| The Big Hunk | Seven surfers | In front of him | Pressed to his chest, see `carry.json` | See `carry.json` |
<!-- /carry -->

### The Big Hunk

| He plays | The seven surfers play | Frames | |
|---|---|---:|---|
| `ScoopUp` | `Scooped_1` to `Scooped_7` | 44 | Lifts them from frame 13, all are up by frame 27 |
| `ArmfulRun` | `Armful_1` to `Armful_7` | 72 | Loops |
| `ArmfulToss` | `Flung_1` to `Flung_7`, then `Flying` | 66 | Lets go on frame 26 |
| `Wrestle` | - | 126 | For bosses. Closes in until frame 18, holds on for 3 seconds until 108, pushes away on 116 |

The same rule: all seven actors sit exactly on the Big Hunk's. The places work alone too, so for six surfers leave one out. Where each one stands before and is let go is in `carry.json`. For the throw, give each of them a slightly different direction. `Flung` ends upright and `Flying` starts tilted, so blend over about 4 frames.

**`Wrestle`** needs a boss in front of him, chest to chest. The Big Hunk's chest is 1.7 m in front of his origin and his flippers meet about 3.1 m in front of it, so the middle of the boss belongs at about 2.4 m. The bosses have no matching move. They are also taller than he is (Tiny is 15 m with his board), so he'll have Tiny around the waist or a leg. Making him 1.5 times bigger for that moment would help.

**Checked:** both GLB files loaded together, and the surfers stay with the lifeguard while they are carried. Not checked: `Wrestle` with a real boss, the crowd carrier, and Unreal. The crowd carrier has a skeleton of his own and no moves for this yet.

## Triangles of the tower

<!-- triangles -->
| Build | Full | LOD1 | LOD2 |
|---|---:|---:|---:|
| Base | 43,332 | 18,194 | 6,623 |
| Beach patrol 3 | 56,208 | 23,598 | 8,175 |
| Beach patrol 6 | 49,930 | 20,967 | 7,392 |
| Rescue 3 | 67,924 | 28,516 | 10,213 |
| Rescue 6 | 84,308 | 35,392 | 12,612 |
| Beach patrol 6 + Rescue 2 | 68,202 | 28,639 | 9,873 |
| **Heaviest: Rescue 6 + Beach patrol 2** | 89,842 | 37,715 | 13,330 |
<!-- /triangles -->

The two lighter versions have the same part names with `_LOD1` or `_LOD2` at the end, and the same pivots.

## What was checked

- All GLB files imported into Blender again. Tower: names, parents, pivots, rest rotations, triangles and textures match `parts.json`. Lifeguards: bones, weights (at most four per point), all moves, and every loop closes.
- Height of the way through in all moves, measured on every part.
- Not tested: Unreal itself, Whistler beside every other tower, and the riders on the other cars.

## Changed from the design page

- **One slide in front would block the way through,** so the slides are at the sides.
- **The barriers point up** and the sign hangs above the way through.
- **He only thinks he's muscular.** He stays fat, and the biceps are water wings.
- **The whistle hangs on his belly** until he needs it, so the tusks stay visible.

## Rebuild

From `source`, with Blender 5.3. `paint.py` needs Pillow, NumPy and the macOS font Arial Black, `hull.py` NumPy.

```sh
python paint.py                              # both maps. They aren't in Git, the .blend files have them packed
sh run.sh "save" save.py                     # the tower, parts.json, moves.json
sh run.sh "rig" rig.py                       # the lifeguards
sh run.sh "carry" carry_save.py              # the surfers they carry off, and carry.json
sh run.sh "verify" verify.py blend           # also glb, lod1, lod2, collision after export.py
sh run.sh "verify" verify_guards.py Hunk     # also Lifeguard, Muscle
sh run.sh "verify" verify_carry.py surfer guard   # also surfer muscle, surfer hunk, breaker muscle
sh run.sh "check" check.py room              # also mix and turn
sh run.sh "sheet" film.py Lifeguard Run,Block,Arrive   # film strips of any moves
sh run.sh "hero" shots.py hero               # also path-patrol, path-rescue, moves, crew, guard-moves. PCT=100 SPP=20 OUT=folder
sh run.sh "coast" coast.py action            # also seat
sh run.sh "icon" icon.py && python icon.py
```

Before committing: `python ../../privacy.py clean ../lifeguard-tower.blend ../lifeguards.blend ../surfers-carried.blend`

Everything is our own work, made in Blender from code. No downloaded models, no generated images.
