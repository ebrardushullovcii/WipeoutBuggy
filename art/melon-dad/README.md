# Wipeout Buggy · Melon dad

A dad on holiday who carried eleven melons to the beach and won't carry them back. He stops far away and throws them at the water tank. On the crowd's own body, its 21 bones and rest pose, in three looks for the three maps. One unit is one metre, Z is up, he faces −Y, **30 fps, the first frame is 1**. Positions are in Blender axes. **Not tested in Unreal yet.** No downloaded models or generated images were used.

![He throws at the buggy on the coast, two more behind him](renders/coast.jpg)
![Three looks: desert, coast, dam](renders/three-looks.jpg)

## The joke

He licks a finger, holds it in the wind and closes one eye. It takes forever, and it's a perfect throw every time. Then he looks after it with a hand over his eyes, and nobody is watching. His vest says WORLD'S OKAYEST DAD, and the sign on his basket FREE MELONS, DELIVERY INCLUDED. When he is beaten, the basket falls off, ten melons roll away, and he sits down on the last one. It holds for half a second. Then he sits in it, tastes it, and has to admit that it's a good one.

| Map | He wears | He throws |
|---|---|---|
| Coast | Bucket hat, flowered shirt that hasn't closed since 2009 | Watermelons, red inside |
| Desert | Straw hat, a beach towel as a poncho | Pale yellow melons, nearly white inside |
| Dam | Knitted vest over the shirt, half a pumpkin on his head | Pale green and white pumpkins |

**From far away:** the pyramid of melons on his back, 1.7 m wide and 3 m above the ground, and one more over his head while he aims.

![80 surfers from the driver's seat, four melon dads among them, two of their melons in the air](renders/driver.jpg)
![The same picture three times as big. The four are 31, 44, 57 and 69 m away](renders/far-away.jpg)
![Desert](renders/desert.jpg)
![Dam](renders/dam.jpg)

## Files

| File | What is in it |
|---|---|
| `melon-dad-coast.blend`, `-desert`, `-dam` | Him, the basket and all his clips. Same names, bones and clips in all three |
| `melons-coast.blend`, `-desert`, `-dam` | The melon that flies, the splat, and the eleven that roll away |
| `icons/melon-dad.png` | Icon, 512 pixels |

| Mesh | On | What |
|---|---|---|
| `surfer-dad_LOD0` to `3` | the body | Him |
| `basket_LOD0` to `3` | `board` | Basket, straps and sign |
| `basket_melons_LOD0` to `3` | `board` | The pile |
| `melon_hand_LOD0` to `3` | `hand.R` | The melon in his hand |
| `wink_LOD0` to `2` | `head` | His right eye, closed. Not needed at LOD3 |
| `basket_chest_…`, `basket_melons_chest_…` | `chest` | The same basket and pile, for the crowd's and the weapons' clips, see below |
| `melon_LOD0` to `3` | no skeleton | 0.8 m wide, pivot in the middle |
| `melon_splat_LOD0` to `2` | `MelonSplatRig`, 8 bones | 2.7 m wide with the drops, pivot on the ground |
| `melons_fall_LOD0` to `2` | `MelonsFallRig`, 12 bones | All eleven |

| Triangles | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---:|---:|---:|---:|
| Limit from the brief, everything he carries included | 14,000 | 5,000 | 1,700 | 670 |
| Coast and desert, closed eye included | 13,934 | 4,988 | 1,696 | 564 |
| Dam, closed eye included | 13,778 | 4,982 | 1,698 | 558 |
| Flying melon (dam) | 472 (852) | 64 (68) | 36 (44) | 20 |
| Splat | 998 | 500 | 120 | |
| Eleven rolling melons, coast | 1,976 | 704 | 396 | |

One material. One 2048 colour picture for each map and one 2048 roughness/metal picture for all, in `source/maps`. At most 4 bones per point.

## For the game

**Draw him 1.1 times as big**, and `melons_fall` with him. The flying melon and the splat already have their real size. Positions below are for 1.1.

| Clip | Frames | When |
|---|---:|---|
| `Dad_Run` | 25, loop | Heavy waddle, **3.2 m/s** at 1.1 times the size. His feet don't slide at that speed |
| `Dad_Hit` | 10 | A small hit while he runs. Starts on frame 1 of the run, his legs keep going |
| `Dad_Take` | 25 | Once, when he has arrived: stops and takes a melon off his back. **Show `melon_hand` from frame 13** |
| `Dad_Aim` | 91, loop | Aims for 3 s. Show `wink` on frames 1 to 35 and 75 to 91. In between he licks the finger |
| `Dad_Throw` | 61 | Once. The melon leaves between frame 27 and 28. He takes the next one on frame 50 |
| `Dad_Cheer` | 97 | Once: the dance he does at every wedding. For when a melon has hit, or when the tank is empty |
| `Dad_Down` | 131 | Beaten. He sits on the melon from frame 66, **it bursts on frame 79** |
| `Melons_Fall` | 131 | The melons for `Dad_Down`, same frames |
| `Splat` | 25 | A melon lands. Whole on frame 1, open on frame 4, still from frame 25 |

![His moves: run, take, aim, throw, dance, and the end](renders/moves.jpg)

- **One throw every 5 s:** `Dad_Take` once, then `Dad_Aim` once and `Dad_Throw` once, again and again. Together 150 frames, 5.0 s. Aim, throw and take meet in exactly the same pose, so they need no blending.
- **The throw:** hide `melon_hand` on frame 28 and start `melon` where it was on frame 27, at **(0.02, −0.81, 2.16)**, 0.8 m in front of him. Show `melon_hand` again on frame 50, when his hand is at the pile. For a high arc of 2 s the melon needs more gravity than usual: with 40 m/s² it climbs about 20 m. Let it turn slowly, about once per second.
- **It lands:** hide the melon, put `melon_splat` flat on the ground with a random turn and play `Splat`. Six pieces fall outwards, and the last frame can stay as long as you like. On the tank, `Splat` can also play on a wall: turn it so that its Z points away from the wall, and let it fade before anyone wonders why nothing falls down.
- **Beaten:** hide `basket_melons` and `melon_hand`, then play `Dad_Down` and `Melons_Fall` from frame 1 at the same place and size. On frame 79, put `melon_splat` at **(0, 0.36, 0)**, behind him, and play `Splat`. The burst melon makes itself disappear. The others roll up to 7.4 m away. If he has to be gone sooner, cut after frame 95.
- **When somebody takes his basket** (the gull): hide `basket` and `basket_melons`. He is complete without it.
- **The crowd's clips and the weapons:** they move the bone `board` like a surfboard. Use `basket_chest` and `basket_melons_chest` there, which stay on his back, and hide the ones on `board`.

**F1 test menu, page Enemies:** one line to put a melon dad 80 m in front of the tank, one 30 m from the car, and sliders for stopping distance, seconds between throws, flight time and height of the arc. One button for each of the clips above and one for `Splat` at the car.

## Checked, and weak spots

- `source/check.py` finds no problems in any of the three looks: skeleton same as the crowd's, limits kept, loops close, nobody sinks into the ground, feet move at 3.2 to 3.3 m/s, and a GLB loaded again has the same shapes. All 36 weapon clips play on him, and `basket_chest` stays on his back.
- **In the crowd test** you see him by his melons, not by his body. At 31 and 44 m he is easy to find. At 57 and 69 m the others hide him, and what you see is a green melon or two above their heads. In the game he should stand out more, because he stops when the crowd runs on.
- **His arms are too short for his belly and his hat.** When he throws, upper arm and forearm get up to a third longer. You don't see it in the movement, only in a still.
- **From LOD2 on, the sunglasses are a flat plate** and his hands are blocks. Use LOD2 from about 30 m, as for the crowd.
- **The splat is not transparent.** On a steep slope its edge can stand in the air. Turn it with the ground.
- `Melons_Fall` was simulated on flat ground. On a slope, the melons roll through the hill or float a little.
- In the dam he wears a shell in the colour of his pumpkins instead of an orange one, because big orange things there are landmarks.

![Close-ups](renders/close-ups.jpg)

## Build it again

`source/run.sh` paints the pictures, writes the six files and checks them, in one or two minutes. It needs Blender 5.3 as a Python module (`pip install bpy`), Pillow and NumPy, and it reads `../surfers` and `../new-enemies` next to it. `source/view.py` is for quick looks, `source/sheets.py` draws icon and close-ups, `source/shot.py` and `source/shot_map.py` the pictures on the maps.
