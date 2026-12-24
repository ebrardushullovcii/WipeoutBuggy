# Wipeout Buggy · Three steady weapons and their two merges

They shoot the closest surfer, all the time. No waiting for a big hit, so they're easy to understand as a first weapon. The owner asked for three: one with bullets that spread over an area, one that goes through, one that bounces from target to target.

![All three on the buggy](renders/on-the-car.jpg)

One unit is one metre, Z is up, everything faces −Y like the buggy, 24 fps. No downloaded models, generated images or samples were used.

## The jokes

- **Popcorn cannon.** A grumpy corn cob in a popcorn cart. He spits his own kernels, and they pop when they hit somebody. He's the only cannon that gets a bucket of snacks out of a miss.
- **Squirt gun.** The tank on top of the water pistol is a goldfish bowl, and somebody lives in it. The more he shoots, the less water he has left, and he knows it. Then the bowl fills up again.
- **Flip-flop launcher.** A centipede bought fifty pairs, all in size 1, and none of them match. So he kicks them off, one after the other. Every slap sounds a little higher than the last one.

![Popcorn cannon](renders/popcorn-cannon.jpg)
![Squirt gun](renders/squirt-gun.jpg)
![Flip-flop launcher](renders/flip-flop-launcher.jpg)

Up close, each next to its evolution:

![Popcorn cannon and Movie Night](renders/popcorn-cannon-close.jpg)
![Squirt gun and Fire Drill](renders/squirt-gun-close.jpg)
![Flip-flop launcher and Sole Mates](renders/flip-flop-launcher-close.jpg)

## What they do

| | Popcorn cannon | Squirt gun | Flip-flop launcher |
|---|---|---|---|
| **Rule in `weapons.csv`** | `Spray` | `Jet` | `Chain` |
| **At level 1** | 3 kernels every 0.55 s, 6 damage, each hits 1 m around | A jet 18 m long, 3.5 damage every 0.25 s to everybody in it | One flip-flop every 0.9 s, 12 damage, jumps 2 more times |
| **At level 5** | 8 kernels every 0.4 s, 13 damage, 1.5 m | Two jets, 29 m, 10 damage, and they push a little | Three every 0.7 s, 26 damage, 5 more jumps |
| **Hits flyers and bosses** | Yes | Yes | Yes |
| **Different from** | The coconut mortar bombs the biggest crowd, far away and slowly | The water cannon tower fires single big balls and waves | The beach ball rolls along the ground and grows. The boomerang flies one straight line and comes back |

**Strength in the simulation**, damage per second at level 5 in a thick crowd: flip-flop launcher 590, popcorn cannon 779, squirt gun 837. For comparison: beach ball 659, laser headlights 991, boomerang surfboard 1,179, black hole drain 1,577. All the numbers are in [data](../../data), and nobody has played with them yet.

**The road stays visible.** The parts on the car stand behind the driver, and the splashes, pops and slaps are drawn smaller than what they hit. `source/view.py` measures how much of the picture and of the road ahead each weapon covers, from the driver's camera:

| | Picture, at worst | Road, usually | Road, at worst |
|---|---:|---:|---:|
| Popcorn cannon, level 1 | 0.2% | 2.3% | 3.6% |
| Popcorn cannon, level 3 | 0.4% | 4.2% | 7.2% |
| Popcorn cannon, level 5 | 0.8% | 6.3% | 10.7% |
| Movie Night, the tub 12 m ahead | 1.0% | 15.1% | 18.0% |
| Movie Night, it pops | 1.1% | 14.8% | 17.4% |
| Squirt gun, level 1 | 0.4% | 4.6% | 5.8% |
| Squirt gun, level 3 | 0.6% | 4.6% | 7.4% |
| Squirt gun, level 5 | 1.1% | 10.8% | 14.8% |
| Fire Drill, while it swings | 2.1% | 8.2% | 17.5% |
| Flip-flop launcher, level 1 | 0.2% | 1.1% | 2.8% |
| Flip-flop launcher, level 3 | 0.5% | 3.8% | 8.3% |
| Flip-flop launcher, level 5 | 0.8% | 6.4% | 10.3% |
| Sole Mates, the pair 9 m ahead | 1.1% | 14.7% | 17.5% |
| Drive-in | 3.2% | 3.2% | 9.0% |
| Drive-in, while a film runs 27 m away | 3.0% | 2.7% | 10.2% |
| Fire Brigade | 3.5% | 5.0% | 18.3% |

Worst means that everybody stands exactly on the road. Steam on the road ahead is drawn smaller than elsewhere, and a ring on the ground shows how far it really goes.

## Mini evolutions

Each needs the effect of its merge, like all other weapons.

- **Movie Night,** with Chain reaction or Bounce. Every 7 seconds a giant tub lands in the thickest crowd, rather beside the road than on it. Up to nine surfers sit down around it and eat for 4 seconds. Then the whole tub pops.
- **Fire Drill,** with Grudge. As soon as four surfers are close to the car, at most every 8 seconds, the hose gets away and the jet swings around once, 11 m wide.
- **Sole Mates,** with Chain reaction or Bounce. Every 4 seconds, where a flip-flop ends its trip, a left one and a right one, taller than any surfer, finally find each other.

![Movie Night](renders/movie-night.jpg)
![Fire Drill](renders/fire-drill.jpg)
![Sole Mates](renders/sole-mates.jpg)

## The two merges

Built because every weapon keeps a way to merge. The owner hasn't seen them yet, and each can be taken out without touching the rest.

### Drive-in

**Popcorn cannon and flip-flop launcher, with Chain reaction or Bounce.** The centipede has moved into the popcorn cart. He wears an usher's cap, carries the corn cob on his shoulder and throws flip-flops full of popcorn.

- **Its attack:** four flip-flops every 0.6 s. Each slaps up to eight surfers, one after the other, and every slap pops and hits everybody within 3 m.
- **Now showing, its round effect:** a cinema screen gets up behind a crowd far away from the car. Everybody in front sits down and watches *Sunburn III* for 5 seconds. Then all the popcorn blows up.

![Drive-in](renders/drive-in.jpg)
![The Drive-in up close](renders/drive-in-close.jpg)

### Fire Brigade

**Squirt gun and fire trail, with Grudge.** The goldfish is the chief now. His new colleague is a small flame with a helmet that's too big and a match in his hand, and nobody has asked who starts all these fires.

- **Its attack:** two pairs of jets, always water and fire together, through everybody in a row. Where they meet somebody there's steam once a second, 4.5 m around.
- **Bucket chain, its round effect:** every 10 surfers they beat fill a bucket. It flies to the water tank and gives back 5 health, at most 60 per wave. If the tank is full, the car gets 3.

![Fire Brigade](renders/fire-brigade.jpg)
![The Fire Brigade up close](renders/fire-brigade-close.jpg)

**Strength in the simulation:** Drive-in 4,785 damage per second, Fire Brigade 3,825. The other 14 merges do between 1,900 and 13,400, half of them less than about 4,700. How the round effects work in detail is in [merge-effects.md](../../docs/merge-effects.md).

## Pieces

Each weapon has a `.blend` with everything. `package.py` writes three GLB files from it, which aren't in Git: the full one, `-lod1` and `-lod2`.

| File | Piece | What it is | Clips, in frames | Triangles | lod1 | lod2 |
|---|---|---|---|---:|---:|---:|
| `popcorn-cannon` | `Popcorn_Cart` | Stands on the car | | 7,470 | 2,538 | 726 |
| | `Popcorn_Cob` | Turns to the closest one. Sits 0.36 m up | `Cob_Idle` 48 and `Cob_Fire` 12, both loop | 9,502 | 3,230 | 883 |
| | `Kernel` | In the air | `Kernel_Fly` 8, loops | 100 | 98 | 98 |
| | `Pop_Burst` | Where it hits. 1 m around at size 1 | `Pop_Burst` 15 | 3,432 | 1,372 | 477 |
| | `Movie_Cart`, `Movie_Cob` | The same two with 3D glasses and film reels | `MovieCob_Idle`, `MovieCob_Fire` | 17,004 | 5,778 | 1,696 |
| | `Movie_Tub` | 2.3 m tall | `Tub_Land` 13, `Tub_Wait` 24 loops, `Tub_Burst` 18 | 9,460 | 3,784 | 1,133 |
| `squirt-gun` | `Squirt_Stand` | Stands on the car | | 1,412 | 480 | 140 |
| | `Squirt_Gun` | Turns. Sits 0.27 m up, the water leaves 0.45 m ahead | `Gun_Idle` 48 and `Gun_Fire` 8, both loop | 3,892 | 1,323 | 386 |
| | `Squirt_Water` | The water in the bowl | `Water_Level` 25, from full to 20%. Not a loop, the code picks the frame | 248 | 84 | 24 |
| | `Squirt_Fish` | Swims on the water. The origin is the surface | `Fish_Idle` 48, `Fish_Fire` 12, `Fish_Panic` 12, all loop | 2,492 | 845 | 244 |
| | `Water_Jet` | 10 m along −Y, gets stretched | `Jet_Run` 6, loops | 1,926 | 1,058 | 874 |
| | `Jet_Splash` | On everybody in the jet | `Splash_Loop` 12, loops | 1,096 | 656 | 328 |
| | `Drill_Stand`, `Drill_Gun`, `Drill_Fish` | A hydrant, a fire hose and the chief | `Drill_…`, `Chief_…` | 8,130 | 2,762 | 800 |
| `flip-flop-launcher` | `Shoe_Box` | Stands on the car | | 2,348 | 798 | 232 |
| | `Centipede` | Turns in the box | `Pede_Idle` 48 loops, `Pede_Throw` 13, lets go on frame 5 | 9,874 | 3,356 | 969 |
| | `FlipFlop_1` to `_4` | 0.6 m long, four colours | | 539 | 533 | 241 |
| | `Slap_Star` | Where it slaps | `Slap_Hit` 11 | 576 | 344 | 172 |
| | `Mates_Box`, `Mates_Centipede` | The same two in love | `MatesPede_Idle`, `MatesPede_Throw` | 11,898 | 4,044 | 1,170 |
| | `Sole_Mates` | The giant pair | `Mates_Clap` 30, they meet on frame 14 | 4,760 | 1,903 | 570 |
| `drive-in` | `Drive_Cart` | Stands on the car | | 7,158 | 2,432 | 714 |
| | `Drive_Crew` | Turns in the cart, 0.168 m up | `Crew_Idle` 48 loops, `Crew_Throw` 13, lets go on frame 5 | 19,878 | 6,758 | 1,980 |
| | `Corn_Flop_1`, `_2` | Flip-flops full of popcorn | | 2,651 | 1,855 | 794 |
| | `Drive_Screen` | 6.4 m wide and 5.2 m tall | `Screen_Up` 14, `Screen_Film` 61, stretched to the length of the film, `Screen_Down` 10 | 10,922 | 5,460 | 2,729 |
| `fire-brigade` | `Brigade_Engine` | Stands on the car | | 2,530 | 860 | 242 |
| | `Brigade_Gun` | Turns, 0.30 m up. Water leaves on the left, fire on the right | `Brigade_Idle` 48 and `Brigade_Fire` 8, both loop | 4,216 | 1,433 | 420 |
| | `Brigade_Flame` | Sits in the bucket on the right | `Spark_Idle` 48 and `Spark_Fire` 12, both loop | 3,612 | 1,227 | 349 |
| | `Fire_Jet` | 10 m along −Y, like `Water_Jet` | `Fire_Run` 6, loops | 1,622 | 1,604 | 810 |
| | `Steam_Burst` | Where water and fire meet somebody | `Steam_Puff` 16 | 2,398 | 1,438 | 718 |
| | `Brigade_Bucket` | 0.6 m tall | `Bucket_Fly` 12, loops | 1,666 | 998 | 498 |

The Fire Brigade also uses the fish chief, his water, the jet and the splash of the squirt gun, and the Drive-in the pop of the popcorn cannon.

The three weapons share one colour map, one roughness and metal map and one small picture of flowing water. The merges have a copy of their own with signs and a film, and a small picture of flowing fire. In the game they're drawn like all other weapon pieces, many at once with one call.

## In the game

- **Code:** `WeaponPopcornCannon.cpp`, `WeaponSquirtGun.cpp`, `WeaponFlipFlopLauncher.cpp`, `WeaponDriveIn.cpp`, `WeaponFireBrigade.cpp`, and `WeaponSteady.h` for what they share, like aiming and turning on the car.
- **Places on the cars:** [places.json](places.json). On the buggy they start on the rear wing and the two rear fenders. Each may stand wherever a bigger old part may stand, so the eleven long lists stay as they are. `Game/Tools/extra_places.py` works them out, and `python extra_places.py <art folder>` tries every set of six on every car. Every set fits.
- **Sounds:** 20 of them, in [steady.py](../sound/source/steady.py).
- **Try them:** press F1. On the page Loot, "The steady ones" puts all three on the car at level 5. Mini evolutions has the numbers of each evolution. "Everything for a merge, and a chest that asks" has both merges, "Merge effects" switches their round effects on and off or starts them right now, and "Merge numbers" has every number.
- **They're off until somebody has tested them:** `Ready` is `False` in `weapons.csv`, `weapon_evolutions.csv` and `super_weapons.csv`.

## Tested, and not tested

- **Tested in the cloud:** the simulation, the data check, the models at all three levels of detail, the bake of all pieces and clips, all sets of six on all eleven cars, and the code against stand-ins for Unreal's headers.
- **Never compiled in Unreal,** and never seen moving in the game. The pictures here are Blender scenes on the coast map, put together with the code's numbers.
- **Weak spots:** the shoe box and the squirt gun hang a little over the edge of the buggy's rear fenders. When the target is on the other side of the car, the jet goes through the roll cage, and popcorn from the rear wing flies through it, too. On other cars the parts stand on the spots of bigger parts, so a small foot may look lost there.

## Make them again

From `source`, with Blender 5 or its Python module:

```sh
python paint_merges.py       # the maps of the merges, from those of the weapons
python package.py -- popcorn # popcorn, squirt, flipflop, drivein or brigade: the .blend and the GLBs
python check.py -- popcorn
python look.py -- popcorn Popcorn_Cob Cob_Fire 1,4 30 15   # a quick picture of any piece
python icon.py -- popcorn && python finish_icon.py popcorn-cannon
python icon_merge.py drive-in                              # or fire-brigade
python shot.py -- squirt-gun 100 28 renders   # the pictures, needs map-coast.blend
```
