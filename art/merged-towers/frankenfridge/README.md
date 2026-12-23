# Frankenfridge

> "It's alive! And it needs defrosting."

The freezer and the lightning tower, sewn together: a monster 30 m tall that stands astride both squares. Half of him is [Brain Freeze](../../freezer) and can hardly stay awake. The other half is [Livewire](../../lightning-tower) and has had coffee. Lightning strikes his jump leads, his door flies open, and the snowmen inside wake up, jump out and march down the road to hug people.

![Snowmen on the coast map, next to the lighthouse](renders/march.jpg)

**The jokes:**

- **One face, two moods.** The penguin half nods off, the lightning half looks around. When lightning strikes, both eyes are wide open. Then the left one falls asleep again.
- **FREE HUGS** in fridge magnets. On the door also hang his own drawing of himself with two friends, and a to-do list: wake up ✓, coffee ✓, defrost, hugs!
- **One leg is frozen to the ground, the other one stands on a tire** like Livewire does, with a cup of coffee on it. The sign: PLEASE DO NOT BUMP. THEY JUST FELL ASLEEP.
- **He holds a hot-water bottle.** He is defrosting, and there is already a bucket and a CAUTION sign with a melting snowman.
- **Three snowmen:** one with a top hat, one with Livewire's hair, one with Brain Freeze's hat. When they are done they melt, and boots, nose and hat stay behind.

![From the road](renders/street.jpg)

Same place, camera and light: the two finished towers, and what they turn into.

![Brain Freeze and Livewire, and Frankenfridge](renders/before-after.jpg)

## Files

| File | What it is |
|---|---|
| `frankenfridge.blend` | The tower, two lighter versions, collision shapes and 7 clips. To watch a clip, run the text `play_clip.py` inside it |
| `snowman.blend` | The three snowmen, one skeleton, 4 clips, two lighter versions |
| `surfer-hugged.blend` | One clip for the surfers, on their usual skeleton |
| `parts.json` | For each part its parent, place, pivot, triangles, and when it is hidden. Also legs, landing spots and collision |
| `moves.json` | All clips of the tower for the game |
| `icon.png` | Sticker, 512 px |

The GLB files are not in Git. `python source/export.py` writes the tower with its clips, `-lod1`, `-lod2` and `-collision`. `snowman.py` and `surfers.py` write theirs.

## Ground and size

**What I assumed:** a merged tower stands on the 28 × 10 m foundation of two linked squares, 18 m apart. The origin goes on the marker `TowerGroup_NN` in the middle. He looks to -Y, so turn -Y to the road.

| | |
|---|---|
| Whole tower, standing | 24.5 m wide, 10.9 m deep, 30.1 m tall |
| Below 3 m | X -12.4 to 12.1, Y -4.9 to 3.9 |
| Feet | At X -8.2 and X 8.2, on the two squares |
| Between his legs | 7.7 m wide up to 4.5 m high, and at least 5.7 m high in the middle in every clip. The puddle, the bucket and the CAUTION sign stand in there without collision |

- The parts at the feet go 1.2 m into the ground, which hides small slopes.
- **Three linked towers:** not looked at, only pairs.
- There is one look, whichever paths the two towers had before.

## Parts

![Front](renders/front.jpg)

| Part | What it is |
|---|---|
| `FF_Base` | Root of everything |
| `FF_Ground` | Both feet, ice, signs, bucket. Stands still |
| `FF_Flipper_Leg`, `FF_Coil_Leg` | Springs. Pivot at the ankle, their own Z points to the hip and stretches |
| `FF_Body_Pivot` | Carries everything above the legs. **For recoil, move this one** |
| `FF_Body`, `FF_Door`, `FF_Sleepers`, `FF_Scarf` | The fridge, its door with the pivot in the hinge, the three snowmen still asleep inside, the ends of the scarf |
| `FF_Head`, `FF_Jaw`, `FF_Lid`, `FF_Brow` | The head turns in the neck |
| `FF_Socket_Cold`, `FF_Socket_Volt`, `FF_Eye_Cold`, `FF_Eye_Volt` | The eyes turn around their own middle |
| `FF_Flipper_Upper`, `_Fore`, `FF_Mitten`, `FF_Bottle` | The sleepy arm. The bottle always hangs straight down |
| `FF_Coil_Upper`, `_Fore`, `FF_Clip_Out`, `FF_Clip_In` | The awake arm with the clip of a jump lead |
| `FF_FX_Hair`, `FF_FX_Clip` | Small sparks, always there |
| `FF_FX_Strike`, `FF_FX_Shock`, `FF_FX_Fog` | Lightning, sparks around him and cold fog, frozen. Swap them for real effects if you like |
| `FF_Snowman_1` to `_3` | The three who jump, not animated. **Better: put the real snowmen here** |

- **Hidden except in `Attack`:** `FF_FX_Strike`, `FF_FX_Shock`, `FF_FX_Fog` and `FF_Snowman_1` to `_3`. Inside `Attack` their size goes to almost nothing when they aren't needed.
- `FF_Sleepers` has almost no size while the door is shut. `parts.json` and `moves.json` do that by themselves. You can also hide it to save 12,662 triangles.
- **Materials:** everything, snowmen included, uses `M_Frankenfridge_Paint` and `M_Frankenfridge_Glow` with the same two pictures (4096 px color, 2048 px roughness/metal). They are packed in the tower's file, and `snowman.blend` reads them from `source/maps`.

## The attack

| The fridge | Lightning |
|---|---|
| ![Fridge](renders/fridge.jpg) | ![Lightning](renders/lightning.jpg) |

`Attack` is 4.6 s long and the tower attacks every 6.5 s.

| Second | What happens | Event |
|---:|---|---|
| 0.55 | Lightning hits the clip, three flashes. Both eyes open | `lightning` |
| 1.28 | The door flies open | `door_open` |
| 1.35, 1.62, 1.89 | A snowman jumps | `jump_1` to `jump_3` |
| 2.30, 2.57, 2.84 | He lands on the road, 10 to 12 m in front of the tower | `land_1` to `land_3` |
| 3.30 | The door shuts. Half of him goes back to sleep | `door_shut` |

If more than three snowmen are needed, repeat 1.35 to 1.89 while the door is open.

## Snowmen

![The three snowmen](renders/snowmen.jpg)

| Clip | Frames | What happens |
|---|---:|---|
| `Snowman_Jump` | 46 | Flies until frame 29, lands in frame 30 with a splat, then starts to march |
| `Snowman_March` | 31, loops | Stiff legs, arms straight out |
| `Snowman_Hug` | 46 | Arms wide, grabs in frame 13, lets go in frame 40 |
| `Snowman_Melt` | 46 | Only boots, nose, arms and hat are left in a puddle |

![Jump, land, march, hug, melt](renders/life-of-a-snowman.jpg)

They are 3.7 to 4.1 m tall with hat or hair, and the clips have 30 frames a second. `Snowman_Jump`, `_Hug` and `_Melt` end or start in frame 1 of `Snowman_March`. All clips stay in place.

**What the game has to do**

1. At `door_open`, put a snowman on each `FF_Snowman_n`, let him play `Snowman_Jump` from `jump_n` on, and move him the way that part moves. Play it at 1.02 times the speed, because the way down takes 0.95 s and the clip 0.97 s. In the file the waiting snowmen are 84 % of their size, so their hats fit under the shelf, and grow on the way down.
2. After the landing he marches along the road. In the clip his feet cover about 1.6 m a second. For a faster march play it faster, or let him slide: he is a snowman.
3. When a surfer is in reach, both stop. Put the surfer on the snowman's origin, turned half a circle. The snowman plays `Snowman_Hug` and the surfer loops `Surfer_Hugged` from frame 13 to 40. The clip itself lifts the surfer off the ground, and the surfboard is hidden. After that let the surfer go.
4. One hug takes 0.9 s from grab to letting go. The table says `HoldSeconds` 1.5, so stay longer around frame 27, or play it slower.
5. At the end `Snowman_Melt`, then fade out the puddle.

![Two hugs](renders/hug.jpg)

| Snowman | Full | LOD1 | LOD2 |
|---|---:|---:|---:|
| `Snowman_Topper` | 14,044 | 5,897 | 1,814 |
| `Snowman_Sparky` | 13,864 | 5,821 | 1,787 |
| `Snowman_Bobble` | 14,300 | 6,005 | 1,846 |

With many of them on the road use LOD1, and LOD2 from about 40 m. They have no collision shapes. A capsule 0.9 m in radius fits.

## Clips of the tower

| Clip | Seconds | What happens |
|---|---:|---|
| `Idle` | 6, loop | Half of him nods off and jerks awake. The other half looks around and crackles |
| `Attack` | 4.6 | The attack |
| `Bump` | 2 | Somebody drove into his foot. The door swings open a little at 0.30 s |
| `Zap` | 0.9 | Livewire's own attack. The clip snaps at the road at 0.32 s |
| `Chill` | 1.3 | Brain Freeze's own attack. Cold air from the beak from 0.45 to 0.95 s, without waking up |
| `KnockedOut` | 1.6 | His legs give way, his head hangs. Stays in the last pose |
| `Revive` | 1.5 | Up again, starts where `KnockedOut` ends |

![Knocked out](renders/knocked-out.jpg)

- **`Bump` is for an idea that isn't decided yet:** bump him with the car to wake the next snowmen. Without it the clip is just a joke.
- All clips have 30 steps a second. In Blender they start at frame 1, so `Attack` is frame 1 to 139.
- `moves.json`: place (`loc`), turn (`rot`, x y z w) and `size` of each part inside its parent, in Blender's axes. One value means it doesn't change.
- **If code moves the body,** let the legs follow: `legs` in `parts.json` has ankle, hip and length. Point the leg's Z at the hip and set its Z size to distance ÷ `length`.

## Collision

Use only the six convex shapes with `_Col_` in their name: both feet, both legs, body and head. The signs, the ice and the bucket have none, so cars and surfers go through.

## Distance

![Full, LOD1 and LOD2](renders/distance.jpg)

| Version | Standing | During the attack | Good from |
|---|---:|---:|---:|
| Full | 111,740 | 164,268 | 0 m |
| LOD1 | 46,902 | 68,960 | 45 m |
| LOD2 | 15,479 | 22,338 | 110 m |

"Standing" includes the three sleepers behind the door. The lighter versions have `_LOD1` and `_LOD2` behind their names. The distances are a starting point.

## More pictures

| | |
|---|---|
| ![Face](renders/face.jpg) | ![Back](renders/back.jpg) |
| ![Awake](renders/face-awake.jpg) | ![Door](renders/door.jpg) |

## Checked, and what is weak

- `verify.py` opens the files and all GLBs again. Parts, pivots, parents, triangles, pictures and every step of every clip match the tables, and the collision shapes are closed.
- `check.py` looks for parts that run through each other. What is left is small: the boots brush the bottom of the fridge before a jump, the bottle touches his leg while he faints, and the scarf touches his chin.
- **The snowmen are stiff.** Every piece hangs on one bone, so nothing bends smoothly. That suits them, but you see it up close.
- **In a hug the mittens pass through each other** behind the surfer, and with other surfers than the six of the crowd it wasn't tried.
- **The lightning and the fog are frozen shapes.** Real effects will look better.
- **The clip of the jump lead** is hard to recognize straight from the front, where you see its narrow side.
- **Not tested:** Unreal, driving between his legs, a whole road full of snowmen, and other maps than the coast.

## Rebuild

From `source`, with Python 3.13 and `pip install bpy==5.3.1 pillow numpy`:

```sh
python paint.py                         # the pictures
python snowman.py && python surfers.py  # the snowmen and the hugged surfer
python save.py && python export.py      # the tower
python verify.py blend                  # also tower, lod1, lod2, collision, people
python check.py
python shots.py coast && python shots.py studio && python icon.py && python pictures.py
```

Before a commit, `privacy.py clean snowman.blend` (in `art`) removes leftovers of folder names.

`tower.py` is the model, `clips.py` has the clips, `tiles.py` says where everything is on the map. `kit.py` borrows the basic shapes from Livewire's scripts without changing them.
