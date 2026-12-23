# Wipeout Buggy · Bubble Wrap

The evolved bubble blower. It evolves with Chain reaction, see [weapon-evolutions.md](../../../docs/weapon-evolutions.md).

**The joke:** the biggest bubble of them all goes around your car, and it's bubble wrap. It's packed like a parcel, with FRAGILE tape around the middle. In front it says THIS WAY UP and DRIVER INSIDE. At the back it asks PLEASE DO NOT POP, and below that: YES, YOU TOO, KEVIN. The surfers can't resist, of course.

![Bubble Wrap on the coast](renders/bubble-wrap.jpg)
![Around the buggy](renders/around-the-car.jpg)
![Level 5 on the left, Bubble Wrap on the right](renders/level-5-and-evolved.jpg)

More close-ups are in [renders](renders): from behind, the skin up close, a surfer flat against it, his whole flight, and the burst.

One unit is one meter, Z is up, the front is −Y, 24 frames per second. The tuba, the small bubbles and their files are unchanged.

## Pieces

`bubble-wrap.blend` has one skeleton of 9 bones, `BubbleWrap_Rig`, for all of these:

| Mesh | What it is | Triangles, full and two lighter ones |
|---|---|---:|
| `Wrap_Film` | The soap skin, see-through | 2,064 / 928 / 330 |
| `Wrap_Bumps_1`, `_2`, `_3` | The little bubbles in three groups, see-through | 1,400 / 629 / 280, the others a bit less |
| `Wrap_Tape` | The FRAGILE tape and the shine | 336 / 201 / 201 |
| `Wrap_Labels` | The labels in front and at the back | 320 |
| `Wrap_Burst` | Splashes and drops, only for the burst | 4,876 / 1,950 / 715 |

- **A clear window for the driver:** there are no little bubbles where the chase camera looks at the car and the road ahead, on this side and on the far one, and the film is thinner there. They used to cover 40% of the road ahead, now none of it.
- **Size:** 5.2 m wide, 6.4 m long and 3.75 m high. Its pivot is the car's pivot, on the ground.
- **Two materials:** `M_BubbleWrap_Paint` is solid. `M_BubbleWrap_Film` is see-through and gets its transparency from the texture `BubbleWrap_Film`. In Unreal it wants a translucent material with a bright edge.
- **`Wrap_Middle`** marks the middle, 1.3 m above the ground, for effects.

`surfer-boing.blend` has one clip for the shared surfer skeleton, so all six looks can play it.

### Other cars

It's sized for the buggy. The big ones would stick out of it, so scale the root. The values are calculated from the points of each model, but not yet looked at in a picture. The motorcycle has room for a rider.

| Car | Scale |
|---|---:|
| Buggy | 1 |
| Motorcycle | 0.8 |
| Monster truck | 1.25 |
| Tow truck | 1.45 |
| Ice cream truck | 1.3 |
| Shopping cart | 1 |

Move the surfer out by the same factor, but don't scale him. Weapons that stand far out may poke through the skin.

## Clips

| Clip | Frames | | What happens |
|---|---:|---|---|
| `Wrap_Grow` | 25 | Once | Swells up around the car, far too big for a moment |
| `Wrap_Float` | 49 | Loop | Wobbles softly |
| `Wrap_Hit_Front`, `_Back`, `_Left`, `_Right` | 19 | Once | A deep dent on that side. It throws him back from frame 8 on |
| `Wrap_Burst` | 31 | Once | One last deep breath, the bang on frame 5, then the labels sail down |
| `Surfer_Boing` | 37 | Once | Flat against the skin, thrown back from frame 8, on his bottom 2.45 m further back around frame 18, then dizzy |

## What the game has to do

1. **The bubble appears.** When the weapon evolves, attach `BubbleWrap` to the car, play `Wrap_Grow` and then loop `Wrap_Float`. Hide `Wrap_Burst`. The tuba keeps blowing its small bubbles as before.
2. **A surfer attacks the car.** Turn him toward the car, put him about 0.2 m outside the skin and play `Surfer_Boing`. At the same time play the `Wrap_Hit_…` clip of the closest side. The attack doesn't hurt the car.
3. **The little bubbles show how much it can still take.** Hide `Wrap_Bumps_1` after a third of the hits, `_2` after two thirds. When `_3` goes, it bursts. Nine hits is a good start.
4. **It bursts.** Show `Wrap_Burst` for this clip only and hide everything after frame 31. Everybody within about 9 m floats off in the normal `Bubble`, with the clip `Surfer_Bubble`. The new rules count: 6 seconds at most, then 6 seconds of rest. Bosses and surf vans only take the damage.
5. **A new one** grows after about 8 seconds.
6. **Merging** removes it together with the tuba.

- **It must not touch anything else.** No collision with houses, ramps or towers, and no shadow, or the car sits in the dark.
- **Keep the view clear.** If the camera comes closer than about 1 m to the skin, fade film and little bubbles out. The tape and labels can stay.
- **On its roof, or in the air,** the bubble turns with the car.

**Damage:** keep the whole weapon at about 25% more than level 5. Count the burst and the hits it stops.

**F1 menu:** a line "Bubble Wrap" on the Weapons page that evolves the bubble blower right away. On Weapon habits, sliders for the number of hits it takes, the seconds until the next one, how far the burst reaches and how clear the skin is, and a line "Burst now".

**Sounds still needed:** a stretchy boing for every hit, small pops when a group of little bubbles goes, a big soft bang and the bubble swelling up. `bubble_blow` and `bubble_pop` can stand in, lower and longer.

The icon is [icons/bubble-wrap.png](icons/bubble-wrap.png).

## Known limits

- The surfers keep smiling while they're flat against the skin. Their face has no clip of its own.
- The burst wants real drops and mist from the game.
- Not yet imported into Unreal. Opened again as `.blend` and as GLB in Blender, every clip was the same.

## Build it again

Uses the tools of [Nest Egg](../nest-egg). Needs Blender 5.3 as the Python module `bpy`, NumPy and Pillow.

```
cd source
python paint.py                              # the maps
python surfer_boing.py                       # surfer-boing.blend
cd ../../nest-egg/source
python package.py bubble-wrap                # bubble-wrap.blend, and a GLB that Git ignores
python verify.py bubble-wrap                 # compares both files, clip by clip
python closeups.py bubble-wrap               # close-ups, into work
python stage.py bubble-wrap bubble-wrap      # the picture on the coast
```
