# Good Coach, Bad Coach

> "THAT WAS A SIX. AGAIN!" "THAT WAS A TEN! AGAIN!"

Max Volume and Kicker 07, linked: two coaches in one tracksuit, half lime green and half powder blue, with one sweatband around both heads. They never agree. Every 7 seconds she shouts LEFT and he shouts RIGHT, and half of the crowd listens to her, half to him. BONK.

You drive under them, over the ramp. While you fly, both hold up a score. Together it's always sixteen.

![Good Coach, Bad Coach on the coast map](renders/orders.jpg)

The design is in [docs/max-volume.md](../../../docs/max-volume.md).

**The new jokes, only when they stand together:**

- **BAD on her chest, GOOD on his.** From behind you read the whole name: GOOD COACH, BAD COACH.
- **One whistle on two strings.**
- The kid in the pouch does the sums on a flip board. The front says AGAIN! and the back says = 16. When they are knocked out, the kid throws in the towel.
- **TODAY'S PLAN** on the blackboard: her arrow, his arrow, BONK, and THEN AGAIN.
- Two coolers for the breaks: TEARS OF THE TEAM on her side and HAPPY TEARS on his.

| | |
|---|---|
| ![Both heads in one sweatband](renders/heads.jpg) | ![Six and ten](renders/cards.jpg) |
| ![The kid does the sums](renders/kid.jpg) | ![Today's plan](renders/plan.jpg) |

## Files

| File | What it is |
|---|---|
| `good-coach-bad-coach.blend` | The tower, the arrows and the BONK, two lighter versions, collision shapes and 7 clips. To watch a clip, run the text `play_clip.py` inside it |
| `surfer-coach.blend` | Two clips for the surfers, on their usual 20-bone skeleton |
| `parts.json` | For each part its parent, place, pivot, size and triangles. Also collision, the ramp and which score card is which |
| `moves.json` | All clips for the game. The moments for sounds are also in [`sounds.md`](../../speaker-tower/sounds.md) |
| `icon.png` | Sticker, 512 px |

The GLB files are not in Git. `python source/export.py` writes them from the .blend: the tower with its clips, `-road` with the arrows and the BONK, `-lod1`, `-lod2` and `-collision`. `python source/surfers.py` writes `surfer-coach.glb`.

## Ground and size

**What I assumed:** the same as for the other merged towers. It stands on the 28 × 10 m foundation of two linked squares, and the origin goes on the marker `TowerGroup_NN` in the middle. They look to −Y.

**This one has a road through it.** Cars drive along Y, both ways, between the shoes.

| | |
|---|---|
| Whole tower | 31.4 m wide, 19 m deep, 27.9 m to the tips of her ears |
| Ramp | 18.9 m long, 9.45 m wide, 2.63 m high, 26° at the top. Kicker's ramp, 1.35 times as big |
| Beyond the foundation | The ramp reaches 4.5 m further to the front and to the back, the blackboard and the bench 1 to 2 m to the sides |
| Her half | X−, lime. His half is X+, powder blue, with his white and orange shoe |

- The ramp goes a bit into the ground, which hides small slopes.
- **There is one look,** whichever paths the two towers had before.
- Only pairs were looked at. With a third linked tower somebody has to look again.

## Parts

![Front](renders/front.jpg)

![Back](renders/back.jpg)

`KK_` is Kicker, `MV_` is Max, `GB_` is new. Kicker's ramp, legs, tail, head and kid keep their names. Max keeps his head and hair.

| Part | What it is | Moves |
|---|---|---|
| `GB_Base` | Root of everything | - |
| `KK_Ramp`, `KK_Leg_L`, `_R`, `KK_Hips`, `KK_Tail` | From Kicker, bigger and in two colours | Hips and tail |
| `GB_Torso` | One body for two. Both heads, both arms and the kid hang on it | Yes |
| `GB_Print` | BAD, GOOD, the zip and the text on the back | With the body |
| `GB_Band` | The sweatband. Its X runs from head to head, and it stretches | Yes |
| `GB_Whistle` | One whistle, two strings | Swings |
| `KK_UpArm_R`, `KK_Forearm_R`, `KK_Hand_R_Fist`, `_Point`, `_Open` | Her arm. The hands that aren't needed are scaled to almost nothing | Yes |
| `MV_UpArm_L`, `MV_Forearm_L`, `MV_Hand_L_Thumb`, `_Point`, `_Fist` | His arm | Yes |
| `KK_Card`, `MV_Card` | The score cards on their sticks | In `Score` |
| `KK_Card_06` to `_10`, `MV_Card_06` to `_10` | The numbers on them, see below | - |
| `KK_Kid`, `GB_Board`, `GB_Towel` | The kid with the flip board and the towel | Yes |
| `GB_Plan`, `GB_Bench`, `GB_Cones` | Blackboard, bench with coolers, training cones | - |

**Materials:** `M_Kicker_Enamel` and `M_Max_Enamel` as on their own towers, `M_Coach_Paint` and `M_Coach_Glow` (2048 px, new). All pictures are packed.

**No sweatband from Max here.** They already wear one, so leave out `speaker-sweatband.glb` on this tower.

## The score

Pick her number from 6 to 10 and give him 16 minus that. Show one number on each card, hide the other four and play `Score`. In the file she has 6 and he has 10. The kid's board always says = 16, so it's right every time.

![You landed it](renders/score.jpg)

My suggestion: she gives more for a better jump, so a perfect one is her 10 and his 6. He'd find that unfair. Both numbers are orange up to 7 and green from 8.

## On the road

![Half run left, half run right](renders/crash.jpg)

| Part | What it is | Triangles |
|---|---|---:|
| `GB_Arrow_Left` | Lime, says LEFT! | 596 |
| `GB_Arrow_Right` | Powder blue, says RIGHT! | 877 |
| `GB_Bonk` | Pops up where they crash. Can be read from both sides | 6,884 |

None has collision.

**What the game has to do**

1. Play `Orders`. At 0.55 s they shout. Put the three pieces on the thickest crowd and play `RoadOrders` there at that moment.
2. The half on one side loops `Surfer_WhichWay` for about half a second. Start everybody at another frame. Then each half runs in the direction of its arrow, towards the other half.
3. **They crash at 1.45 s of `RoadOrders`,** which is 2.0 s of `Orders`. Whoever is in front plays `Surfer_Bonk` once. The crash is on frame 6, so start it 0.2 s earlier.
4. At 2.15 s of `Orders` the pile flies back to where it came from. That flight is up to the game, there is no clip for it.
5. When the car jumps off the ramp, choose the numbers and play `Score`. At 1.32 s the kid shows = 16. That's a good moment for the motivation on all towers.
6. If `Orders` is due while `Score` is playing, let `Score` finish.

![The two arrows](renders/road.jpg)

![The surfers' two clips](renders/surfers.jpg)

## The jump

The ramp is driven with the game's own driving code, `BuggySim.cpp` from `main` on 23 December, outside Unreal. All five cars, each new, with today's upgrades and with all of them, in both directions, up to 3 m beside the middle and up to 20° crooked. That's 7,920 jumps on flat ground.

**The size stays.** No car gets stuck, not even from a standstill right in front of the ramp. Aimed within 2 m of the middle, all 2,790 jumps without a flip land on their wheels and keep going.

| Car, today's upgrades | Top speed: far | high | in the air | With boost: far | high | in the air |
|---|---:|---:|---:|---:|---:|---:|
| Buggy | 39 m | 7.6 m | 2.2 s | 67 m | 11.4 m | 2.8 s |
| Motorcycle | 51 m | 8.5 m | 2.4 s | 75 m | 11.3 m | 2.9 s |
| Monster truck | 28 m | 6.0 m | 1.8 s | 45 m | 8.5 m | 2.3 s |
| Tow truck | 28 m | 5.9 m | 1.7 s | 50 m | 8.9 m | 2.3 s |
| Ice cream truck | 34 m | 6.9 m | 2.0 s | 62 m | 10.5 m | 2.7 s |

"High" is how far the wheels are above the ground. The shortest jump is a new tow truck without boost: 18 m far and 4.5 m high.

- **Room under their hips:** at least 1.1 m above the monster truck, 3 m above the others.
- **A smaller ramp is worse.** If the whole tower were only 1.2 times Kicker's size, some cars would hit a leg, and at her own size also the hips. A bigger one than now doesn't throw cars any farther, because the angle stays the same.
- **Whoever aims at a shoe hits a leg:** 3 m beside the middle and 15 to 20° crooked. The car bounces off and drives on.

**Two things in the game's flips have to be fixed,** or 291 of 2,970 jumps with the gas held down land on the nose or the roof. They don't come from this ramp and can happen on any steep, long jump. In `FBuggySim`:

1. **A flip too many.** The turns are counted from the nose-up angle at the take-off. After a finished flip the nose only has to sink a little and the code believes that the next one has begun. In `Air`, `Part > 0.08f` should be `(Part > 0.08f && bTrickHeld)`.
2. **Boost pushes a flipping car into the ground.** It pushes wherever the nose points, so halfway through a forward flip that's down, and the landing comes too early. In `Step`, only add the boost in the air with `if (!bTrickHeld || Fwd.Z > 0)`.

I tried both changes in a copy: then all 2,970 land on their wheels. I didn't change the game's code.

`python source/drive/drive.py` repeats the test, and `drive.py watch Buggy 1 76 boost` shows one jump step by step.

## Clips

| Clip | Seconds | What happens |
|---|---:|---|
| `Idle` | 6, loop | She tells him what was wrong with it, he tells her that it was perfect. The kid looks at whoever is talking |
| `Orders` | 3.2 | The attack. LEFT! RIGHT! The band stretches between them, and at the crash it pulls their heads together too |
| `Score` | 4.2 | Both hold up a card, the kid does the sum, and then they see what the other one gave |
| `Blame` | 2 | When something hits them. Each points at the other |
| `KnockedOut` | 5 | Head against head, and the kid throws in the towel. They stay in the last pose |
| `Revive` | 1.3 | Up again, starts where KnockedOut ends |
| `RoadOrders` | 2.6 | For the road: the arrows push in from both sides and BONK pops up |

| Clip | Moments for sounds and effects, in seconds |
|---|---|
| `Idle` | `she_talks` 0.35, `he_talks` 2.90 |
| `Orders` | `breathe_in` 0.05, `shout` 0.55, `road_orders` 0.55, `bonk` 2.00, `pile_flies_back` 2.15 |
| `Score` | `show_cards` 0.34, `cards_up` 0.62, `flip` 0.95, `sixteen` 1.32, `hmpf` 2.95, `flip_back` 3.35, `hide_cards` 3.69 |
| `Blame` | `your_fault` 0.42 |
| `KnockedOut` | `heads_together` 1.60, `towel` 2.31 |
| `Revive` | `again` 0.34, `towel_gone` 0.36 |
| `RoadOrders` | `arrows` 0, `bonk` 1.45 |

- All clips have 30 steps a second. In Blender they start at frame 1.
- `RoadOrders` only moves the three road pieces, so it plays beside the tower's clips.
- `Surfer_WhichWay` is 48 frames, a loop. `Surfer_Bonk` is 40 frames, once.
- `moves.json`: place (`loc`), turn (`rot`, x y z w) and `size` of each part inside its parent, in Blender's axes. One value means it doesn't change.
- **If code turns a head,** the sweatband has to follow, because it hangs on the body and not on a head. It's easier to leave both heads to the clips.

| | |
|---|---|
| ![LEFT! RIGHT!](renders/shout.jpg) | ![BONK](renders/bonk.jpg) |
| ![The kid throws in the towel](renders/towel.jpg) | ![Tears of the team](renders/coolers.jpg) |

## Collision

Use only the shapes with `_Col_` in their name. `KK_Col_Ramp` is the ramp and has to collide as the mesh it is. The other nine are convex: the guides at the shoes, the legs, the tail, body, heads, blackboard and bench. Give the guides very little friction, like on Kicker's own tower.

The cones have no collision.

## Distance

![Full, LOD1 and LOD2](renders/distance.jpg)

| Version | Tower | Arrows and BONK | Good from |
|---|---:|---:|---:|
| full | 92,534 | 8,357 | 0 m |
| LOD1 | 38,841 | 3,507 | 45 m |
| LOD2 | 14,991 | 1,294 | 110 m |

The lighter versions are in the same .blend, with `_LOD1` and `_LOD2` behind the names. The distances are a starting point.

## Checked

- `verify.py` opens the .blend and all GLBs again. Parts, pivots, parents, triangles, pictures and every step of every clip match the tables, and the collision shapes are closed.
- `check.py` tests the parts against each other in every clip. What is left is small: her left ear goes into his hair when their heads bump together and while they are knocked out, the strings of the whistle brush his chin, and in `Blame` her finger touches her jaw. Her fist rests on her knee on purpose.
- **Not tested in Unreal.** The pictures are from Blender.

## Weak spots

- **The jump is tested on flat ground only,** with a simple body for the car outside Unreal. Try it once in the game, also on a square with a slope.
- The ramp is longer than the foundation of a linked pair. Where the road bends right before or after it, somebody has to look.
- Seen exactly from the side, one head hides the other.
- The kid only does sums here and doesn't shoot. In the design the shouting is the attack.

## Rebuild

From `source`, with Python 3.13 and `pip install bpy==5.3.1 pillow numpy`:

```sh
python ../../../speaker-tower/source/paint.py      # Max's pictures, they aren't in Git
python maps.py && python paint.py       # Kicker's pictures, and the new ones
python surfers.py                       # the two surfer clips
python save.py && python export.py      # the tower
python verify.py blend                  # also tower, road, lod1, lod2, collision
python check.py
python drive/drive.py                   # all cars over the ramp, needs clang++ or g++
python shots.py coast && python shots.py studio && python icon.py && python pictures.py
```

`coach.py` is everything they share, `build.py` cuts and dyes Kicker, `clips.py` has the clips, and `towers.py` borrows both characters from their own scripts without changing them.
