# Textures instead of objects

What a painted picture can replace in this game, what that saves, and how far each build is.
Made in the cloud against `next` c1f4ba8f. The cloud has no graphics card, so it can count drawing orders and triangles, but not milliseconds on the graphics card.

## The short version

Flat pictures for far-away things hardly save anything here. The far models are already light, and see-through pictures cost the graphics card more than solid ones.
Textures help when they let **many paints become one**: the game then gives the graphics card far fewer orders for the same picture.

## Ranked list

| # | Idea | Who does it | What it could save here | What changes in the look | Work |
|---|---|---|---|---|---|
| 1 | **The buggy with one paint.** Its 29 paints become one, with the numbers in a small table | [Epic's advice on draw calls](https://dev.epicgames.com/documentation/en-us/fortnite/reducing-draw-calls-in-fortnite), [one-texture environment](https://www.unrealengine.com/showcase/amazing-one-texture-enviroment) | Counted from the model: 69 drawing orders each time it's drawn, down to 10. **Measured on the Mac: 130 drawing orders to 12.** On the PC the merged weapons scene has about 170 orders in the main pass and 159 in the motion pass, so the buggy may be over a third of them. The time saved is a guess: 0.2 to 0.5 ms | Meant to be none | Built, swaps live, colours compared |
| 2 | **Plants drawn with Nanite** | [Fortnite's trees](https://www.unrealengine.com/tech-blog/bringing-nanite-to-fortnite-battle-royale-in-chapter-4), [Epic's Nanite guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/working-with-naniteenabled-content) | Counted from 60 car views on the coast: only about 32,000 plant triangles, but about 62 drawing orders each time (83 at most). **Measured on the Mac, quiet coast: 110 to 0.** | Nearly none, far leaves may differ slightly | Built, swaps live. Leaves far away still to check |
| 3 | **Lighter paint for ground, rock and houses** | [One look instead of three](https://arxiv.org/html/2407.06107v1), [Valorant](https://www.unrealengine.com/tech-blog/valorant-s-foundation-is-unreal-engine?lang=en-US) | 6 looks into a texture per pixel become 2, and 1 far away. The time is a guess | The fine grain may shimmer slightly. Needs pictures | Built, swaps live, colours compared |
| 4 | **The water tank drawn with Nanite.** One paint wasn't needed for it, the towers are done separately | [Epic: Nanite needs one order per paint, not per piece](https://dev.epicgames.com/documentation/en-us/fortnite/reducing-draw-calls-in-fortnite) | Counted from its pieces: 49 drawing orders each time while it's whole, 57 and 69 when it's damaged, 44 at the end. **Measured on the Mac: 69 to 1.** | Meant to be none | Built, swaps live, not compared |
| 5 | **Salt Rush's 75 spectators with one paint.** Three figures and three boards that stand still, 60 paints in all | [Reducing draw calls](https://dev.epicgames.com/documentation/en-us/fortnite/reducing-draw-calls-in-fortnite) | Counted from the models: 60 drawing orders each time they're drawn, down to 6. A figure goes from 10,988 triangles to 3,844, 1,318 and 658 from 12, 30 and 80 m on | Meant to be none | Built, swaps live, colours compared |
| 6 | **The rivals' cars drawn with Nanite.** Each already has one paint | [Epic's Nanite guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/working-with-naniteenabled-content) | Their 37 parts need 37 orders each time, and then nearly none. The drivers move, so they stay as they are | Meant to be none | Built, swaps live, not compared |
| 7 | **Fire trail as flat moving pictures** | [Let Them Come: Onslaught](https://www.unrealengine.com/en-US/tech-blog/optimizing-blood-and-vfx-systems-in-ue5-for-let-them-come-onslaught) paints splats into one ground picture | Up to 541,000 triangles at full length: 110 tiles and about 59 flames | Visible, so it's the owner's choice | Not started |

**Not worth it:** flat pictures for far trees, surfers and props. Epic's own [impostor guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/impostor-baker-plugin-in-unreal-engine) describes them, but Fortnite only uses them when Nanite is off.

## What's here

| File | What it does |
|---|---|
| `Game/Tools/one_paint.py` | Turns a model with many paints into one with a single paint. Plain Python, no Blender. Ran on the buggy: 29 looks, 16 pictures, 69 orders to 10 |
| `Game/Tools/build_one_paint.py` | Makes the pictures, paints and models in Unreal. `WB_ONE=car,plants,tank,people,rivals,ground` picks which |
| `Game/Tools/Import-OnePaint.ps1` | Does both on Windows, without Blender |
| `Game/Tools/bake_far.py`, `art/buggy-far` | The buggy's lighter versions for far away: a body of 101,776 triangles, then about 20,200 from 25 m and 8,000 from 100 m, all with the same single paint. Made with Blender once, so the import needs none |
| `art/race-people` | The spectators with one paint and their lighter versions, also from `bake_far.py` |
| `Game/Tools/shaders/one_paint_ground.hlsl` | The lighter ground paint |
| `Game/Source/WipeoutBuggy/OnePaint.h`, `.cpp` | Swaps old and new while playing and remembers the old ones |
| [hooks.patch](hooks.patch) | Two lines in `SpeedSwitches.cpp` for the newest switches, `OnePeople` and `OneRivals`. `OneCar`, `OnePlants`, `OneTank` and `OneGround` are in `next` already |

## What the Mac measured

A small picture, commit 630dafd:

| Switch | Drawing orders | Time | Look |
|---|---|---|---|
| `OneCar` | 130 to 12, far triangles 148,700 to 29,600 | `merged_crowd`: drawing thread -1.1 ms, graphics card -1.7 ms | Like the original |
| `OneTank` | 71 to 83 down to 1 | `quiet`: drawing thread -1.4 ms, graphics card -0.9 ms | The same |
| `OnePlants`, Redwater | 70 to 0 | frame -1.5 ms | Clean |
| `OnePlants`, coast | not listed | not listed | 85 to 90% of the flowers and grass tufts were gone at 70 to 100 m, and with 45 m more still all of them on the hill behind the plaza. Fixed since, see below |

- **The buggy isn't a Nanite model.** That version had speckles up close, so it's gone. The buggy now has ordinary lighter models that start at 25 and 100 m. Checked in pictures with the normal camera (90 degrees): the second one starts between 95 and 105 m. Fast mode's `r.StaticMeshLODDistanceScale` of 1.6 brings it closer.
- **Small plants are seen as far as their old clumps.** The map keeps them in clumps, and a clump stays as long as its nearest edge is close enough. Measured on the coast, the clumps of grass tufts are 95 to 164 m wide, those of flowers up to 95 m. So a tuft meant to be seen until 95 m could be seen until 250 m. Nanite looks at every plant by itself, and so do the plain groups of `PlantDraw.cpp`. **That one is on by default, so the far flowers went missing without `OnePlants` too.** `OnePaint.cpp` now measures each group's clumps when the map opens and adds their size to the distance, for both. Fast mode is included. `-LogCmds="LogTemp Verbose"` lists the distances.
- The maps' ground, rocks and houses are Nanite already, so its fixed cost is paid either way.
- The new pieces are loaded together with the level when a switch is on or about to be compared. Turned on for the first time in the F1 menu, they're read at that moment, so the picture may stop briefly.

## Try the spectators and the rivals' cars on the PC

1. `git -c core.autocrlf=false apply --3way --ignore-whitespace docs/one-paint/hooks.patch`, then compile.
2. `Game\Tools\Import-OnePaint.ps1 -Only people,rivals`. The races have to be imported.
3. `-SpeedTest=race_saltrush -SpeedCompare=OnePeople+OneRivals`. Leave `RaceLightPeople` off, because it's another way to make the same spectators lighter. The lines to look at are the drawing thread and the number of drawing orders.
4. By eye: the spectators from the track, and the rivals' cars up close, where the Nanite buggy had speckles.

The other switches: `-SpeedTest=merged_crowd+coast_wave -SpeedCompare=OneCar+OnePlants+OneTank+OneGround` on the coast, and `-SpeedTest=crowd_700 -SpeedCompare=OneCar+OnePlants+OneTank` on Redwater.

The same switches are in the F1 menu.

**The flowers:** on the coast, look from the plaza at the hill behind it, just above the four build spots. The flowers should stay the same when you switch `OnePlants`, and also when you switch "The graphics card picks what to draw" on the F1 page for plants.

## Where it stands

![The buggy before and after](buggy.jpg)

- **The buggy works.** 10 pieces, 1 material, and all of them switch over live in the game. The pictures show only the plain colours, without light. They match, and the shape is the same model. Metal, gloss and glow still need a look on a real graphics card. The stripe on the bonnet looks sharper after, probably because the old picture hadn't fully loaded in the cloud.

![The buggy at 30, 60 and 110 m, left as before and right with one paint and lighter models, plain colours, enlarged](buggy-far.jpg)

- **The spectators work.** All six groups swap live, and they stand still exactly as before. In pictures of the plain colours they match at 5, 14 and 34 m. The new ones are called `Fan_...`, so that nothing that looks for the old ones by name changes them.
- **The rivals' cars swap live,** all 37 parts. Their drivers aren't part of it. The Nanite buggy had speckles up close. Their paint is a plainer one, but whether they're clean has to be checked on a real graphics card.

![The spectators at 5, 14, 34 and 75 m, left as before and right with one paint, plain colours, enlarged](people.jpg)

![The hill behind the coast's plaza: before, with every plant by itself at the same distance, and now](far-flowers.jpg)

- **The far flowers are back,** in pictures of the plain colours. The cloud can't draw Nanite, so these are the ordinary models, and for the lower two pictures only the plants that are close enough were put there. The black ground is missing in all three, the cloud's graphics card can't draw models this big. `OnePlants` is still off until someone has seen that hill on a real graphics card.
- **The plants work on every map and race.** The first version only knew the coast's plants, so it changed nothing on Redwater. Every map keeps its plants in its own folder, and all of them are covered now. The cloud's graphics card can't draw Nanite, so how far leaves look has to be checked on the PC.
- **The water tank works.** 71 of its 73 models are made with Nanite. The two with glass stay as they were, because Nanite can't draw glass. The 62 pieces that stand in the round swap live, and its moving parts are the same pieces as before.
- **The ground swaps live** on 110 pieces of the coast. In still pictures of the plain colours it looks the same. Up close in a zoomed picture there are faint single dots, which the game's smoothing should average away. Whether anything shimmers while driving has to be checked on the PC.
- **Not measured: milliseconds, and the count of orders in the running game.** The cloud can do neither. The orders above are counted from the models.
- **Next:** the test on the PC.

![The ground before and after. The black parts are missing on both sides, because the cloud's graphics card can't draw models this big](ground.jpg)
