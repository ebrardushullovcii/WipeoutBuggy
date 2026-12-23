# Snow Globe · Brain Freeze and Gusto merged

> A souvenir with real tourists inside. The sign says PLEASE DO NOT SHAKE THE TOURISTS. He has read it.

The [penguin](../../freezer) and [Gusto](../../giant-fan) now run a souvenir stand. Gusto takes a very deep breath and blows the whole road into the globe. The penguin puts the hat on, and for the first time ever it's wide awake: it shakes, throws the globe in the air, catches it, and pours everybody out again. Then it wipes its mittens and goes back to being bored.

![Shaking the tourists](renders/on-the-coast.jpg)

![Deep breath, wind, throw](renders/attack.jpg)

Same place, camera and light: the two finished towers, and what they turn into.

![The penguin and Gusto, and the Snow Globe](renders/compare-with-penguin-and-gusto.jpg)

| Bored | Awake | Gusto |
|---|---|---|
| ![Bored](renders/penguin.jpg) | ![Awake](renders/awake.jpg) | ![Gusto](renders/gusto.jpg) |
| **Inside** | **Travel size** | **Knocked out** |
| ![Inside](renders/beach.jpg) | ![Travel size](renders/shop.jpg) | ![Knocked out](renders/knocked-out.jpg) |

More pictures: [whole tower](renders/tower.jpg), [back](renders/back.jpg), [shaking](renders/shake.jpg), [throwing](renders/throw.jpg), [pouring](renders/pour.jpg), [wiping its mittens](renders/wipe.jpg), [signs](renders/signs.jpg), [key](renders/key.jpg), [hat](renders/hat.jpg), [from the road](renders/from-the-road.jpg), [wind](renders/wind-on-the-coast.jpg), [throw](renders/throw-on-the-coast.jpg) and [pour](renders/pour-on-the-coast.jpg) on the coast, [full, LOD1 and LOD2](renders/distance.jpg). The sticker is [`icon.png`](icon.png).

## Files

| File | What it holds |
|---|---|
| `snow-globe.blend` | Skeleton `SnowGlobe`, the full tower, two lighter versions, six collision shapes, and the small globe for a single surfer |
| `surfer-shaken.blend` | Two clips for the crowd, shown on Kip. His paint is a small copy, so use only the clips |

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. `package.py` and `surfers.py` also write the GLB files in a few seconds, so those aren't in Git.

| Mesh | Size, x × y × z | Full | LOD1 | LOD2 |
|---|---|---:|---:|---:|
| `SnowGlobe_Mesh` | 34.0 × 13.7 × 21.4 m | 154,988 | 63,168 | 19,472 |
| `SnowGlobe_Glass`, see-through | 13.7 × 13.6 × 14.8 m | 4,618 | 2,712 | 860 |
| `SnowGlobe_Wind`, only in the attack | 14.6 × 11.8 × 19.2 m | 14,832 | 5,882 | 1,640 |
| `SurferGlobe` + `SurferGlobe_Glass` | 2.8 × 2.8 × 3.0 m | 3,200 | – | – |

That's for two towers at once, and it's the heaviest merged tower so far (Speed Trap has 106,457). The lighter versions are called `_LOD1` and `_LOD2` and use the same skeleton. LOD2 has no lamps.

## Where it stands

- **On a pair of linked squares**, 18 m apart. **Origin:** on the ground in the middle of the pair, the marker `TowerGroup_xx`. Turn it like the marker. If the road is on the marker's +Y side, turn it another 180°.
- **It's wider than the pair:** the two of them stand at x ±11.6 instead of ±9, because the globe needs the middle. The fridge ends at x −14.9, Gusto's console at x +15.2, and scarf and earmuffs reach −17.6 and +16.5. In groups of three or four, the next square starts 23 m from the middle, so another tower still fits beside it.
- **It sticks out of the paved strip**, which is about 28 × 10 m: by a metre or so at both ends and 2.5 m at the front, with the shop and the signs. On the coast map that's grass and it looks fine. I only tried `TowerGroup_09`.
- **Nothing drives through.** The parts of the old towers reach 1 m into the ground, so small slopes don't show.
- **In the attack** it reaches 24.2 m high (the hat).

## Collision

Use only the six convex shapes `SnowGlobe_Col_*`: `Fridge`, `Penguin`, `Stand`, `Globe`, `GustoBase` and `GustoHead`. Signs, shop, key and pipes should not collide. `Globe` is where the globe stands in the idle. It doesn't follow the throw.

## Clips

All clips run at 30 frames a second and stay in place. `SnowGlobe_Attack` and `SnowGlobe_KnockedOut` start in the first pose of `SnowGlobe_Idle`.

| Clip | Frames | What happens |
|---|---:|---|
| `SnowGlobe_Idle` | 1–181, loops | It holds the globe like a job it hates, gives it a little jiggle at frame 60, and taps on the glass |
| `SnowGlobe_Attack` | 1–196, once | See below. Ends in the first pose of the idle |
| `SnowGlobe_KnockedOut` | 1–51, once | The hat slides off, the globe hangs in its stand, both close their eyes. Hold the last frame. Play it backwards to get up |

| Frame of the attack | Seconds | What happens |
|---:|---:|---|
| 1–16 | 0.0 | Hat off. Gusto breathes in |
| **18** | **0.57** | **Gusto blows. The first tourist leaves the ground. Damage and the 4 seconds of `HoldSeconds` start here** |
| 18–72 | 0.57 | One tourist after the other flies along the wind, up and in at the top |
| 80 | 2.63 | Hat on |
| 87–107 | 2.87 | Five hard shakes, at 87, 92, 97, 102 and 107 |
| 110–127 | 3.63 | Thrown up with a full turn, and caught |
| 137–158 | 4.53 | Hat off, globe tipped forward |
| 145–156 | 4.80 | The tourists fall out, one by one |
| 173 | 5.73 | Hat back on |
| 179–188 | 5.93 | It wipes its mittens. Gusto is very pleased with himself |

**For code instead of keys:** `penguin_eye_L/R` and `gusto_eye_L/R` can look around on top of the clips, and `gusto_yaw` up to 20° each way in the idle. Don't turn `penguin_head`, because both arms start there. Hide `SnowGlobe_Wind` if no clip is playing.

## What the surfers do

![A tourist in a globe of its own](renders/surfer-globe.jpg)

**Up to ten go into the big globe.** Their whole way is in the clip: in on the wind, bouncing off the glass while it shakes, and out again. It was worked out step by step against the moving glass. A hand can still poke through now and then.

1. At frame 18, pick up to ten surfers near the front and hang each one on a bone, `rider_1` to `rider_10`, over a short blend. `rider_1` goes first, then one every 2.6 frames. They all start from about the same spot, 11.8 m in front of the middle.
2. Play `Surfer_Shaken` on them, each from another frame. The bone also makes them 1.3 times bigger inside, or you couldn't see them.
3. Let go when they leave the globe and give them their speed: `rider_1` to `rider_10` leave at frames 151, 156, 145, 151, 154, 147, 146, 154, 150 and 148. From there they should fall on their own. 22 frames later the bones shrink to nothing.

**Their faces** are the new ones from [`surfers/faces`](../../surfers/faces): screaming (2) from frame 18, dizzy (3) from the throw at frame 110 until they get up. Surfers in a small globe scream. The pictures show it like that.

These ten are held 4.2 to 4.6 seconds, a little longer than the 4 seconds in the table.

**Everybody else in reach gets a globe of their own**, because 50 m is much more than ten people: put `SurferGlobe` and its glass on the ground around them, play `Surfer_Trapped`, and rock it a little. Let it pop when the time is up. Surfers have no surfboard in both clips.

| Clip | Frames | What happens |
|---|---:|---|
| `Surfer_Shaken` | 1–25, loops | Head over heels. The root is the middle of the body |
| `Surfer_Trapped` | 1–61, loops | Hands on the glass, looking for the way out. The root is on the ground |

## Materials

Five new ones: `M_SnowGlobe_Paint` and `M_SnowGlobe_Glow` on one 4096 colour map and one 2048 roughness/metal map (green is roughness, blue is metal), `M_SnowGlobe_Frozen` for the three regulars with a 1024 map, and the see-through `M_SnowGlobe_Glass` and `M_SnowGlobe_Air`. The rest belongs to the finished towers and uses their maps, so load each only once: `Brain Freeze • enamel, powder & frost`, `Gusto_Enamel` and `Gusto_Signs`.

**The glass needs one thing from the game:** it should be clear in the middle and milky at the edge (a Fresnel node, opacity about .09 to .72). A GLB can't hold that, so there it's evenly see-through.

## What the game should add

- Real wind and snow. `SnowGlobe_Wind` shows the way the air takes, but it's made of flat bands and looks like paper up close.
- Sounds: a music box that winds down in the idle, the deep breath, a rattle on each of the five shakes, and a plop for every tourist that falls out.
- For the F1 menu: how many tourists go into the big globe, how strongly the small globes rock, and a button that starts the attack.

## What I invented

The idea, the name and "traps everyone nearby in a giant snow globe and shakes it" come from the approved list. Everything else is mine: the souvenir stand and its signs, the bobble hat as a lid, the penguin's rubber arms and mittens, the winter beach inside with its three frozen regulars, pouring everybody out, and the small globes.

One repair: in the finished fan, the yellow tassels of the scarf float in the air next to its ends. Here they hang on the ends. `giant-fan` itself is unchanged.

## What was checked

- Every GLB was loaded again: triangles, materials, weights, skeleton and all clips match the .blend, and the loops close.
- On every fourth frame of all clips, neither face touches the glass, the arms sink in 0.3 m at most and the mittens 0.6 m where they grip it. The middle of every tourist stays at least 0.9 m inside the glass until the hat is off.
- All six looks play both surfer clips in the pictures on the coast.

**Not done:** Unreal is not tested. The clips for the surfers don't cover the big enemies. Theirs are in [big-enemy-moves](../../big-enemy-moves#snow-globe). The rubber arm wrinkles a little when the penguin waits for the globe to come down.

## Rebuild

With Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1). No graphics card needed. Run from `source`.

```sh
python paint.py                       # both maps
python faces.py                       # the frozen regulars, and the crowd's new faces for the pictures
python package.py                     # snow-globe.blend and its GLB files
python surfers.py                     # surfer-shaken.blend and .glb
python verify.py                      # everything loaded again and compared
python icon.py
PX=1600 SPP=32 python shots.py studio # large pictures of every part. LOD=1 or 2 shows the lighter versions
PX=1600 SPP=40 python shots.py coast  # on the coast map
python pictures.py                    # small JPGs for renders/
CLIP=Attack FRAME=18,50,97 CREW=1 python look.py "@-14,6,74,0,0,11"      # any moments of a clip side by side
```

It reads the finished parts of `freezer` and `giant-fan`, the crowd and its faces in `surfers`, a pose helper in `more-weapons`, the modelling kit of `lifeguard-tower`, the drawing board of `speed-trap` and the font in `screens`.

Everything is our own work, made in Blender from code. No downloaded models, no generated images.
