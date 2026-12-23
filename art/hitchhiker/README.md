# Wipeout Buggy · The hitchhiker

She wants to get to your water tank, and you're going there anyway. So she jumps on your car, waves to the crowd, and gets off at the tank to attack it. Shake her off with a flip or a drift.

One unit is one metre, Z is up, she faces −Y, **30 fps like the crowd**. Positions are in Blender axes. She has the crowd's own body, 21 bones and rest pose. No downloaded models or generated images were used. **Not tested in Unreal yet.**

![Three of them on the buggy, a fourth is still waiting. The seat on the roof is optional, because it hides some of the road](renders/ride.jpg)

## The jokes

- **The thumb** is cut out of foam and as big as she is. The sign says YOUR CAR. The one on her back, for whoever drives behind her, says TO THE TANK PLEASE.
- **The sunburn.** She fell asleep with her sunglasses on. The stuffed crocodile on top of her luggage wears them now, and it's in better shape than she is.
- **One boot and one flip-flop**, with a sock in it.
- **The plungers** are how she holds on. On the car she either sits like a queen in her carriage, or flaps behind it like a flag, thumb up.
- **The tent.** When you shake her off, it unfolds over her. The thumb comes up again a moment later.
- **Desert:** she sat down on a cactus without looking, and the water bottle is as big as a child. **Dam:** a yellow raincoat, buttoned up to the nose, and a duck in the suitcase that has never seen the dam. BATH, says the sticker. NOT YET, says the one next to it.

![Coast, desert and dam, next to a surfer and the rubber surfer](renders/line.jpg)

She follows the concept picture in `art/concepts/enemies/hitchhiker.jpg`: braids, headband, vest, foam thumb, plungers. The tower of luggage, the crocodile, the odd shoes and the tent come from the plan for the new enemies. The thumb is bigger than in the picture.

## Can you see her?

**Draw her 1.1 times as big, like the rubber surfer.** She is 3.1 to 3.3 m tall in the file, most of it luggage. In the crowd test with 80 surfers, crocodile and thumb stand out at 50 m from the car, and the crocodile still does at 60 m.

![80 surfers from behind the car, hitchhikers 14, 22, 35, 50 and 60 m away](renders/crowd.jpg)

## Files

| File | What is in it |
|---|---|
| `hitchhiker-coast.blend`, `-desert.blend`, `-dam.blend` | `surfer-hitchhiker_LOD0` to `_LOD3`, `hitchhiker-tent_LOD0` to `_LOD2`, and all clips. Same names in all three |
| `places.json` | Where she sits or hangs on all five cars |
| `icons/hitchhiker.png` | 512 × 512, clear background |
| `source/maps` | One 2048 colour picture for each map, and one roughness/metal picture for all three |

| Triangles, everything she carries included | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---:|---:|---:|---:|
| Coast | 13,810 | 4,180 | 1,591 | 493 |
| Desert | 13,961 | 4,321 | 1,697 | 503 |
| Dam | 11,393 | 4,031 | 1,476 | 517 |
| Tent | 798 | 256 | 48 | |

One material each. No corner uses more than two bones. All luggage hangs on the bone `board`, thumb and plunger on the hands.

## Clips

![Run, jump, both ways to ride, attack, thanks, thrown off](renders/moves.jpg)

`Hitch_Run`, `Hitch_Wave`, `Hitch_Ride_A`, `Hitch_Ride_B` and `Hitch_Idle` are loops and end on a copy of their first frame. The others play once. All of them stay in place.

| Clip | Frames | When |
|---|---:|---|
| `Hitch_Run` | 19 | Instead of Run, 4 m/s |
| `Hitch_Wave` | 49 | Now and then beside the road: bounces, thumb out |
| `Hitch_Jump_A`, `Hitch_Jump_B` | 33, 31 | Jumps on, to sit or to hang on. She takes off after frame 8 and lands on frame **20** or **19**. The game moves her root to the place in between. Ends on the first frame of the ride |
| `Hitch_Ride_A` | 61 | Sits, waves to all sides. The root is the spot she sits on |
| `Hitch_Ride_B` | 25 | Hangs on behind and flaps. The root is the spot where the plunger sticks, and she flies backwards from there (+Y) |
| `Hitch_Thanks` | 61 | At the tank. Begins like `Hitch_Ride_A`, stands on the ground from frame 12, and bows so low that the luggage nearly wins |
| `Hitch_Attack` | 50 | Plunger on the tank, 1.0 m in front of her and 1.1 m up. It sticks on frame **13** and comes off with a plop on frame **34** |
| `Hitch_Hit` | 10 | A small hit. She keeps running, only the luggage objects |
| `Hitch_Off` | 71 | Thrown off or beaten. Two somersaults, on the ground on frame **22**, tent on frame **38** |
| `Hitch_Idle`, `_Cheer`, `_Slide`, `_GetUp` | 67, 37, 25, 19 | The crowd's clips, with the luggage on her back instead of a board in her hand |
| `Tent_Open` | 11 | The tent grows and wobbles. Its frame 1 is frame 38 of `Hitch_Off` |

![Shaken off. The thumb still works](renders/tent.jpg)

**The tent** is a small model of its own. On frame 38 of `Hitch_Off`, when her luggage has shrunk to nothing, put it at (0, −0.67, 0) from her root, with her turn and size, and play `Tent_Open` (only the scale changes, so three keys in code do it too). It can stay a while after she's gone.

![The end of the clip up close](renders/nap.jpg)

## On the car

![On all five cars, beside weapons in the places the game gives them. The last one shows the optional seat on the roof of the buggy](renders/cars.jpg)

`places.json` works like the weapon lists: take the first place that nothing blocks. `blocked_by` lists weapon parts with the number of their place, `not_with` lists other hitchhikers. `size` is how big she is on that car: 1.1 on the monster truck, 1.0 on the ice cream truck and tow truck, 0.85 on the buggy and 0.8 on the motorcycle. Change the size during the jump. Where there are `needs`, show that luggage rack on the motorcycle.

Tested on real triangles, through all frames of both rides: against the body, wheels, crane, lids and scoops in motion, all ten drivers, and all 41 weapon parts in all their places. Then with 4,000 random sets of six weapons for each car:

| Car | Hang on | Sit | Room for at least 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|---:|
| Buggy | 4 | 0 and 1 optional | 93% | 56% | 0% | 0% |
| Monster truck | 4 | 3 | 100% | 98% | 84% | 42% |
| Ice cream truck | 4 | 2 | 100% | 100% | 98% | 86% |
| Tow truck | 4 | 0 and 3 optional | 89% | 55% | 13% | 0% |
| Motorcycle | 3 | 3 | 100% | 89% | 52% | 14% |

If no place is free, she keeps running. She never covers any of the road from the driver's seat. Seats that cover 21 to 27% of the road ahead for the camera behind the car are marked `optional`: the roof of the buggy and three seats on the tow truck. The table counts without them, and the game should leave them out unless the owner likes them anyway.

![What the player sees, with one hanging on each side of the buggy](renders/view.jpg)

**The game has to do this:** pick a place, move her there during the jump, let her follow the car, slow it down, and throw her off with `Hitch_Off` after a flip, a big jump or a drift. The numbers are in [docs/new-enemies.md](../../docs/new-enemies.md), nothing here depends on them.

**One thing to know about weapon clips:** the ones for the crowd shrink the bone `board` to a point, and all her luggage hangs on it. So it's gone while she's caught in a bubble, for example. To keep it, let `board` follow `chest` for her. Only the gulls should really get it.

**For the F1 menu:** "Hitchhiker jumps on now", how many may ride (0 to 4), sit or hang on, how much one slows the car, how long a drift has to be to shake her off, and her size on the car.

## Weak spots

- **Not tested in Unreal.** The clips have been exported and loaded again in Blender only.
- **Buggy and tow truck:** they only hang on there. Every seat that is clear of drivers and weapons hides about a quarter of the road, so those are optional. Beside six weapons, at most two fit on the buggy and three on the tow truck.
- The shopping cart has no places yet.
- The path of the jump isn't tested against the car, only the landing.
- When she lies on the ground, the tips of her braids go up to 10 cm into the sand.

## Make it again

`source/run.sh <script> <arguments>`, with Blender 5.3.1 or Python and `bpy`: `paint.py` (pictures), `build.py Coast`, `check.py Coast`, `show.py`, `shot.py` and `draft.py` (pictures), `finish_icon.py`. For the places: `cars.py` and `racks.py` in `car-places/source`, then `part_space.py`, `ride_space.py go`, `places.py <car>`, `write.py`, and `verify.py nudge <car>`, which tests the finished list once more. It uses the tools of `new-enemies/source`.

![Close-up](renders/face.jpg)
![The back](renders/back.jpg)
![Desert](renders/desert.jpg)
![Dam](renders/dam.jpg)
