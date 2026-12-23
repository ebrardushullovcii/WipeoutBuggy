# Wipeout Buggy · Grabby Water

The mini evolution of the [personal wave](../../weapons-and-items/README.md), built with Blender in a cloud session. What it does is in [weapon-evolutions.md](../../../docs/weapon-evolutions.md).

**The joke:** the wave has had enough of pushing. It rises into two giant hands with foam for fingernails, a lifebuoy as a ring on the left one and a starfish on the right. They reach out behind the surfers and rake them into a heap in front of your car. There they sit, with starfish and drops circling over their heads.

| They have just grabbed | Ready to grab |
|---|---|
| ![A heap of dizzy surfers in front of the car](renders/grabby-water.jpg) | ![The two hands beside the car](renders/grabby-water-ready.jpg) |

Same camera and light as level 5:

![Personal wave at level 5 and Grabby Water](renders/next-to-level-5.jpg)

| From the driver's side | From the front | Closing |
|---|---|---|
| ![Back of the hands](renders/hands.jpg) | ![Palms](renders/hands-front.jpg) | ![Grab](renders/grab.jpg) |

| Foam fingernails | Dizzy surfer |
|---|---|
| ![Fingernails](renders/nails.jpg) | ![Dizzy surfer](renders/dizzy.jpg) |

## Pieces

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. All clips run at 30 fps. Loops end on a copy of frame 1, so a loop of 48 has 49 keys.

| Piece | What | Size, x × y × z | Triangles, full / LOD1 / LOD2 | Bones |
|---|---|---|---:|---:|
| `GrabbyWater` | `GrabbyWater_Mesh`: both arms and hands, foam, lifebuoy, starfish | 11.4 × 8.0 × 7.7 m | 29,672 / 9,494 / 3,115 | 42 |
| `DizzyRing` | `DizzyRing_Mesh`: what circles over a dizzy head | 1.2 × 1.2 × 0.6 m | 1,208 / 482 / 216 | 7 |
| `surfer-dizzy` | Two clips for the surfers, on their shared skeleton. The surfer in the file is only there to look at | | | 20 |

| Root | Where it is |
|---|---|
| `GrabbyWater` | The buggy's origin, like the wave. Attach it at zero |
| `DizzyRing` | The middle of the ring. 1.62 m above the ground over a sitting surfer |
| Surfer in `Surfer_Dizzy` | On the ground, between his feet |
| Surfer in `Surfer_Grabbed` | Middle of the body |

| Clip | Frames | Type | What |
|---|---:|---|---|
| `Hands_Rise` | 22 | Once | They come out of the ground beside the car |
| `Hands_Ready` | 48 | Loop | Fingers wiggle, waiting |
| `Hands_Grab` | 76 | Once | The whole grab, 2.5 s. Starts and ends on frame 1 of `Hands_Ready` |
| `Hands_Sink` | 17 | Once | They fall apart into the ground |
| `Dizzy_Loop` | 48 | Loop | The ring turns once |
| `Surfer_Dizzy` | 48 | Loop | Sits and sways |
| `Surfer_Grabbed` | 24 | Loop | Arms out, legs kicking |

The `.blend` holds the lighter meshes as `<piece>_LOD1` and `_LOD2`, on the same skeleton. `package.py` also writes the GLBs. They are not in Git, because they can be made again in a few seconds.

## `Hands_Grab`, frame by frame

| Frame | Seconds | What happens | What the game does |
|---:|---:|---|---|
| 1 to 13 | 0 to 0.4 | They swing up to 9.5 m | Pick the side with the most surfers, see below |
| 22 | 0.7 | Down on the ground, palms towards the car | |
| 27 | 0.9 | They meet behind the surfers, up to 13.3 m in front of the car | Deal the damage. `Hold` everyone between the hands |
| 32 | 1.0 | Closed | Play `Surfer_Grabbed` or `Surfer_Dizzy` |
| 32 to 48 | 1.0 to 1.6 | They pull. The palms go from 10 m to 6.8 m in front of the car | Move the surfers along with the bone `heap` |
| 52 and 60 | 1.7 and 2.0 | Two squeezes | Surfers sit in the heap, with a `DizzyRing` |
| 66 | 2.2 | They let go | The dizzy time starts |
| 76 | 2.5 | Back beside the car | |

## In the game

- **The wave stays.** Keep `Wave_L`, `Wave_R` and the taps on the car. The hands rise beside them.
- **One grab fits between two waves** of level 5 (2.9 s). It lasts 2.5 s. Play it faster if the interval gets shorter.
- **Direction.** The hands grab in front. Level 5 works all around, so turn the root about Z towards the biggest group within about 13 m, during the swing up to frame 13. They swing over the car, not through it. While they lie on the ground, keep them at the same spot in the world for a moment, or the heap slides along with every turn of the car.
- **The heap.** 12 to 15 surfers fit between the hands. Put them around `heap`, about 1 m apart, two or three layers of 0.5 m, facing any way. `scene_grabby.py` has 15 good places in `spots`. Everyone past that gets pushed away by the wave as before.
- **Nobody is held forever.** From frame 27 the limits of the build sheet count: 6 seconds at most, then 1 second dizzy, then 6 seconds of rest. Bosses and surf vans only take the damage.
- **Dizzy ring** over about every third head is enough. In the picture it's on 5 of 15.
- **Size.** Keep it at 1, because the hands are fitted to the car. `BiggerArea` may scale them up to about 1.15, evenly.
- **Uneven ground.** Arms and foam reach 0.45 m into the ground at the shoulders. On a steep slope, tilt the root with the ground, not with the car's jump.
- **In the air:** play `Hands_Sink`, and `Hands_Rise` on landing.

## Materials

`M_Arsenal_Water` and `M_Arsenal_Paint`, the two of the personal wave, with their pictures. There are no new ones. Scroll U of the water, and it flows from the shoulders to the fingertips.

## Checks

LOD2 has no foam cuffs and loses the nail of one little finger, so use it from about 40 m. Each GLB was imported again. Triangles, materials, weights, skeletons and all seven clips match the `.blend`, with 0.000 m difference.

**Not done:** Unreal is not tested, and there are no collision shapes. **Still weak:** at up to 6.5 m while they wait, the hands are clearly bigger than the wave of level 5. If that is too much in play, scale the root to 0.85. They are solid water, not see-through, like the wave. From behind the car they cover part of the road for about half a second when they swing up. In a full heap, surfers pass through each other. A dizzy surfer still has his usual grin, because all surfers have one painted face, so only the pose and the ring say that he is dizzy.

## Rebuild

Runs without a graphics card, with Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1).

```sh
python source/package.py                  # grabby-water .blend and three .glb files
python source/surfers.py                  # surfer-dizzy
python source/verify.py grabby-water surfer-dizzy
python source/stage.py grabby 100 24 work # the picture in the game. READY=1: before the grab, LEVEL5=1: today's wave
python source/studio.py 1600              # each piece on its own. LOD=1 or 2 shows the lighter versions
python source/pictures.py                 # small JPGs for renders/
```

`look.py` makes small check pictures. The scripts read `weapons-and-items/`, `super-weapons/`, `more-weapons/`, `bosses/`, `surfers/` and `hero-buggy/`. The icon is the one of the personal wave in the purple ring of all evolutions.
