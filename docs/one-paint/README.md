# Textures instead of objects

What a painted picture can replace in this game, what that saves, and how far each build is.
Made in the cloud against `perf-all` f1a19565. The cloud has no graphics card, so it can count drawing orders and triangles, but not milliseconds on the graphics card.

## The short version

Flat pictures for far-away things hardly save anything here. The far models are already light, and see-through pictures cost the graphics card more than solid ones.
Textures help when they let **many paints become one**: the game then gives the graphics card far fewer orders for the same picture.

## Ranked list

| # | Idea | Who does it | What it could save here | What changes in the look | Work |
|---|---|---|---|---|---|
| 1 | **The buggy with one paint.** Its 29 paints become one, with the numbers in a small table | [Epic's advice on draw calls](https://dev.epicgames.com/documentation/en-us/fortnite/reducing-draw-calls-in-fortnite), [one-texture environment](https://www.unrealengine.com/showcase/amazing-one-texture-enviroment) | Counted from the model: 69 drawing orders each time it's drawn, down to 10. On the PC the merged weapons scene has about 170 orders in the main pass and 159 in the motion pass, so the buggy may be over a third of them. The time saved is a guess: 0.2 to 0.5 ms | Meant to be none | Model made, code compiles, not yet seen in the game |
| 2 | **Plants drawn with Nanite** | [Fortnite's trees](https://www.unrealengine.com/tech-blog/bringing-nanite-to-fortnite-battle-royale-in-chapter-4), [Epic's Nanite guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/working-with-naniteenabled-content) | Counted from 60 car views on the coast: only about 32,000 plant triangles, but about 62 drawing orders each time (83 at most). Nearly all of those could go. The time is a guess | Nearly none, far leaves may differ slightly | Written, not yet run |
| 3 | **Lighter paint for ground, rock and houses** | [One look instead of three](https://arxiv.org/html/2407.06107v1), [Valorant](https://www.unrealengine.com/tech-blog/valorant-s-foundation-is-unreal-engine?lang=en-US) | 6 looks into a texture per pixel become 2, and 1 far away. The time is a guess | The fine grain may shimmer slightly. Needs pictures | Written, not yet run |
| 4 | **One paint each for towers, the water tank and merged towers** | Same as 1 | The tank has 51 parts and 69 drawing orders. Towers get the same treatment as the buggy | Meant to be none | The converter from 1 can be used again |
| 5 | **Fire trail as flat moving pictures** | [Let Them Come: Onslaught](https://www.unrealengine.com/en-US/tech-blog/optimizing-blood-and-vfx-systems-in-ue5-for-let-them-come-onslaught) paints splats into one ground picture | Up to 541,000 triangles at full length: 110 tiles and about 59 flames | Visible, so it's the owner's choice | Not started |

**Not worth it:** flat pictures for far trees, surfers and props. Epic's own [impostor guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/impostor-baker-plugin-in-unreal-engine) describes them, but Fortnite only uses them when Nanite is off.

## What's here

| File | What it does |
|---|---|
| `Game/Tools/one_paint.py` | Turns a model with many paints into one with a single paint. Plain Python, no Blender. Ran on the buggy: 29 looks, 16 pictures, 69 orders to 10 |
| `Game/Tools/build_one_paint.py` | Makes the pictures, paints and models in Unreal. `WB_ONE=car,plants,ground` picks which |
| `Game/Tools/shaders/one_paint_ground.hlsl` | The lighter ground paint |
| `Game/Source/WipeoutBuggy/OnePaint.h`, `.cpp` | Swaps old and new while playing and remembers the old ones |
| [hooks.patch](hooks.patch) | Switches `OneCar`, `OnePlants` and `OneGround`, one line in the buggy, and the fix below. For `perf-all` |

The patch also fixes `SignKit.cpp`, which doesn't compile on Linux: two calls to `::GetTypeHash` have to be `GetTypeHash`.
With the patch, everything compiles on Linux.

## Where it stands

- **Works:** the converter, and the code compiles with the three switches.
- **Not checked yet:** anything in the game. No pictures, no counted frames, no time measured.
- **Next:** make the buggy's paint in Unreal, count its orders with `-SpeedCompare=OneCar`, compare pictures from the car, then the plants, then the ground.
