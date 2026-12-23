# Wall of Sound: the loud speakers evolve

Four towers of old speakers shoot out of the ground, right in the middle of the crowds. They wobble like jelly, the cones jump out with every beat, and everyone nearby is thrown into the air.

**The joke:** on top of tower A sits the roadie, a mole with ear defenders and thick glasses. He is proudly holding the plug. Nobody has plugged it in, and the music plays anyway.

What the evolution does and its numbers are in [docs/weapon-evolutions.md](../../../docs/weapon-evolutions.md). The finished loud speakers in [more-weapons](../../more-weapons) are unchanged.

![Four towers in the crowds, on the beat](renders/wall-of-sound.jpg)
![What the player sees](renders/wall-of-sound-driver.jpg)
![Close up](renders/towers.jpg)
![Left the loud speakers at level 5, right their evolution](renders/versus.jpg)

![In the way of the driver, a tower keeps its head down](renders/duck.jpg)

More pictures: [the mole](renders/mole.jpg), [from behind](renders/back.jpg), [the hop](renders/hop.jpg).

One unit is one metre, Z is up, everything faces −Y like the buggy, 24 fps. No downloaded models or generated images were used.

## Pieces

| Piece | File | Size (m) | Triangles, full / LOD1 / LOD2 | Bones |
|---|---|---|---|---|
| `SpeakerTower_A_Mesh`, with the mole | `wall-of-sound` | 5.20 × 4.76 × 6.43 | 16,186 / 5,826 / 2,103 | 14 |
| `SpeakerTower_B_Mesh`, with the striped horn | `wall-of-sound` | 4.69 × 4.49 × 6.34 | 11,848 / 4,265 / 1,540 | 12 |
| `Surfer_BeatHop` | `surfer-hop` | the approved surfer | – | his own |
| `Breaker_BeatHop` | `breaker-hop` | the approved tower breaker | – | his own |

- **Pivots.** On the ground, in the middle of each tower. The ring of broken ground is part of the tower, that's why it is so wide.
- **Paint.** Everything uses `Weapons3_Paint` and `Weapons3_ORM` from [more-weapons](../../more-weapons), so there are no new textures.
- **The figures** in `surfer-hop` and `breaker-hop` are only there to look at. Take the clips and put them on the surfers in the game.

## Clips

| Clip | Frames | What happens |
|---|---|---|
| `Tower_A_Rise`, `Tower_B_Rise` | 1–29, once | Shoots out of the ground, too far, and settles |
| `Tower_A_Beat`, `Tower_B_Beat` | 1–49, loop | Two beats. **The hits are on frames 1 and 25** |
| `Tower_A_Duck`, `Tower_B_Duck` | 1–17, once | Drops into the ground until only the mole or the horn looks out |
| `Tower_A_DuckBeat`, `Tower_B_DuckBeat` | 1–49, loop | The same beat with its head down. Never higher than 2.6 m |
| `Tower_A_Up`, `Tower_B_Up` | 1–21, once | Out again |
| `Tower_A_Sink`, `Tower_B_Sink` | 1–21, once | Back into the ground |
| `Surfer_BeatHop` | 1–25, loop | One beat. Leaves the ground on frame 3, 1.35 m high, lands on frame 23 |
| `Breaker_BeatHop` | 1–25, loop | The same, but he is too heavy: 0.40 m |

The last frame of a loop equals the first.

## What the game has to do

1. **Up to four towers,** in the order A, B, B, A, in the middle of the crowds around the car. Turn each one roughly towards the camera, a few degrees off, so they don't look lined up.
2. **`Rise`, then loop `Beat`, then `Sink`.** During `Rise`, `Sink` and all the duck clips, parts are below the ground, and the ground has to hide them. On bridges and decks they would show underneath, so don't put towers there. On a slope, tilt the tower with the ground.
3. **Keep the driver's view free.** The game's camera is 2.9 m up, and a tower with its head down is lower than that. A tower plays `Duck`, then loops `DuckBeat`, as soon as it is less than 4 m to the side of the way ahead of the car, or closer than 9 m to the camera. It plays `Up` when it has been clear of that for a second. It hits just as hard with its head down. `Duck` starts from frame 1 of `Beat`, so blend for about 3 frames. `DuckBeat` runs in step with `Beat`.
4. **Everyone within about 6 m hops.** Start `Surfer_BeatHop` on the hit, tower breakers `Breaker_BeatHop`. The height is in the clip, so don't lift them as well. Keep about 3 m around the middle free, that's where the tower stands.
5. **The beat.** The clips have one beat per second, the speakers at level 5 one every 3.3 s. A faster beat looks best: a third of the interval with a third of the damage each. Or play everything slower together.
6. **Keep the speakers on the car.** `Speakers` stays where it is, with the bass. Only the towers are new, so nothing changes on the car.
7. **Lighter versions** for far away: `_LOD1` and `_LOD2` for both towers. `_LOD2` has no plug and simpler speakers, so use it only from about 50 m.
8. **F1 menu.** Besides the lines in the build sheet: number of towers, size, seconds between beats, how far people hop, how long the towers stay, and when a tower ducks.

## Checks

`source/verify.py` loads each `.blend` and its GLB again and compares triangles, materials, weights and every frame of every clip: no differences, no problems.

## Still weak

- **The ducking is only tested in pictures.** The distances for it are a first guess, so please try them in the game.
- **The ground doesn't really open.** The ring of broken ground hides the seam. It has the colors of the coast road, so on other maps it may need new ones.
- **Only surfers and tower breakers hop.** Other enemies have other skeletons and need their own clip.
- **In the comparison picture,** the ring of the level 5 speakers is drawn at 8 m, so it fits. In the game it reaches 18 m.
- **Not tested in Unreal,** and there are no collision shapes.

## Build it again

With Blender 5.3 as a Python module, or with `blender -b --python`:

```
python source/package.py                         wall-of-sound.blend, .glb and the lighter versions
python source/hoppers.py                         surfer-hop and breaker-hop
python source/verify.py                          the checks above
python source/stage.py wall-of-sound 100 32      the picture on the road, VIEW=driver for the player's view
python source/studio.py 1600                     the pictures on a plain background, LOD=1 or 2 for the lighter versions
```
