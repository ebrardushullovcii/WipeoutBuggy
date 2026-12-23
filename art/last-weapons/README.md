# Wipeout Buggy · The last four weapons

Sunscreen slick, lightning link, ghost cars and roof tower complete the 27 car weapons.

One unit is one metre, Z is up, everything faces −Y like the buggy, 24 fps. Positions are in Blender axes. No downloaded models or generated images were used.

![The vampire on the roof, and everybody who followed him](renders/sunscreen-slick.jpg)
![The cat between two towers, and everybody who walked into it](renders/lightning-link.jpg)
![The buggy meets its own three ghosts](renders/ghost-cars.jpg)
![The twins at work, with their proud father](renders/roof-tower.jpg)

## The jokes

- **Sunscreen slick.** A vampire has booked a beach holiday. One ray of sun and he starts to smoke, so he pumps sunscreen like mad, and all of it lands on the road. His deckchair is a coffin, his parasol has bat wing edges. The number on the bottle grows with the level: SPF 5, 50, 500, 5000, and then infinity. The surfers slide like penguins. The tower breaker is covered in oil, so he does what everybody covered in oil does: he poses.
- **Lightning link.** Rub a cat with a balloon and see what happens. One balloon sticks to her for every tower she is linked to. Her fur stands on end, her tail is bent like a lightning bolt, and the sign says DO NOT PET. At the other end a paw of lightning holds on to the tower, and it kneads. The sparks that run along the wire look like mice, because to a cat everything does. The surfers light up as X-rays, and one has swallowed a goldfish. The tower breaker has a whole rubber duck in there. He takes the shock for a hair dryer.
- **Ghost cars.** What is a ghost? Somebody under a bed sheet. So your car's ghosts are cars under bed sheets, with two eye holes cut by hand. The sheet is too short, so the wheels stick out. The first ghost gets the good white sheet, the second one grandma's roses, and for the third only the picnic cloth was left. From behind you can read the washing instructions, and baby ghosts come out of the exhaust. On your car, a ghost in a sleeping cap irons the sheet he is wearing. The tower breaker covers his eyes: if he can't see the ghost, the ghost can't see him.
- **Roof tower.** A mini tower is of course a baby tower. It sits in a child seat with a bib, booties and a TOWER ON BOARD sign, and when the pacifier pops out, somebody gets it. "Twin barrels" at level 5 means twins. The surfers think it's sweet and forget to attack. The tower breaker bends down to say coochie coo.

![Riptide, Brain Freeze, Gusto, Livewire, Big Phony and Kicker as babies](renders/roof-tower-babies.jpg)

## Pieces

Each weapon has a `.blend` with everything, and three GLB files: the full one, `-lod1` with about a third of the triangles and `-lod2` with about a tenth. All three have the same skeletons and clips.

| Weapon | Piece | What it is | Triangles | lod1 | lod2 |
|---|---|---|---:|---:|---:|
| Sunscreen slick | `Coffin` | On the car, 15 bones. At level 4 | 9,304 | 3,162 | 918 |
| | `Slick` | One tile of the trail | 966 | 328 | 95 |
| | `Slick_Sun` | A sun somebody drew in the cream | 1,016 | 344 | 100 |
| | `Glob` | What flies out of the bottle, and its splash | 1,840 | 622 | 175 |
| Lightning link | `Cat` | On the car, 17 bones. With all four balloons | 12,896 | 4,377 | 1,254 |
| | `Bolt` | Two metres of lightning, per colour and shape | 314 | 105 | 26 |
| | `Link_Paw` | Paw and one balloon, 7 bones | 3,486 | 1,184 | 343 |
| | `Spark_Mouse` | A spark, 7 bones | 848 | 288 | 84 |
| | `XRay_Surfer`, `XRay_Breaker` | Bodies for the X-ray, in the reaction files | 5,432, 5,668 | | |
| Ghost cars | `IroningBoard` | On the car, 14 bones. At level 5 | 5,248 | 1,778 | 521 |
| | `Ghost_Buggy` | Sheet, eyes and tag, 6 bones | 6,453 | 2,193 | 648 |
| | `Ghost_Motorcycle` | The same for Scorchfin | 3,794 | 1,288 | 384 |
| | `Ghost_Monster` | The same for Cannonball | 6,453 | 2,192 | 642 |
| | `Ghost_Puff` | Baby ghost from the exhaust | 584 | 198 | 57 |
| | `Boo` | The word and a ring of sheet on the ground | 1,622 | 549 | 147 |
| Roof tower | `BabySeat` | Seat, sign and one baby, at level 4 | 9,726 to 10,240 | about 3,300 | about 980 |
| | `Baby_…` | One baby alone, 14 bones | 5,378 to 5,892 | about 1,900 | about 550 |
| | `Shot_…` | What it shoots | 348 to 888 | 118 to 300 | 33 to 85 |

All four share one 2048 colour map and one 2048 roughness/metal map (green is roughness, blue is metal). The bed sheets have their own 1024 maps, which tile.

## Sunscreen slick

**On the car.** The origin is the middle of the base. The lotion leaves at `Lotion_Spot`, towards −Y. All places turn the part by 180°, so he faces the player.

| Level | Show | Hide |
|---|---|---|
| 1 | `Bottle_1`, SPF 5 | the other bottles |
| 2 | `Bottle_2`, SPF 50 | the other bottles |
| 3 | `Bottle_3`, SPF 500 | the other bottles |
| 4 | `Bottle_4`, SPF 5000 | the other bottles |
| 5 | `Bottle_5`, the giant, 1.2 m long, SPF ∞ | the other bottles |

At level 5, move `Count_Rig`, `Coffin_Base` and `Lotion_Spot` up by 0.496 m, the height of `Seat_5`. He then stands on the giant bottle.

**In the world**

| Piece | Size at scale 1 | Scale |
|---|---|---|
| `Slick` | 4 m wide, 2 m long, for Radius 2 | X only: Radius ÷ 2 |
| `Slick_Sun` | 2 m across | 1. Put one on about every fourth tile, 5 cm higher |
| `Glob` | 0.3 m thick, points along −Y | 1, and 2 at level 5 |

- Put one tile every 2 m along the drive and lay it on the slope. Front and back edges match. In curves, stretch Y by about 5 to 10% so that no gap opens on the outside.
- The tiles are flat and do not bend over bumps.

**Clips.** Loops end on a copy of their first frame.

| Clip | Frames | What happens |
|---|---:|---|
| `Count_Idle` | 97 | Loop. On frame 35 his hand goes out into the sun, on 46 it smokes. The smoke is an effect for the game |
| `Count_Pump` | 25 | Loop while the trail is on. The plunger is down on frames 3, 11 and 19. Start a `Glob` there |
| `Glob_Fly`, `Glob_Splat` | 13, 13 | In place. Fly loops, Splat plays once on the ground |
| `Slick_Land`, `Slick_Dry` | 10, 25 | A tile appears, and shrinks away when its time is up |

## Lightning link

**On the car.** The origin is the middle of the cushion. Show one balloon per linked tower. Every balloon has its own colour, and so has its link:

| Link | Balloon on the cat | Starts at | Lightning | Balloon at the tower | From level |
|---|---|---|---|---|---|
| 1, red | `Balloon_1` | `Link_Spot_1` | `Bolt_1_A` to `_C` | `Paw_Balloon_1` | 1 |
| 2, teal | `Balloon_2` | `Link_Spot_2` | `Bolt_2_A` to `_C` | `Paw_Balloon_2` | 3 |
| 3, yellow | `Balloon_3` | `Link_Spot_3` | `Bolt_3_A` to `_C` | `Paw_Balloon_3` | 4 |
| 4, pink | `Balloon_4` | `Link_Spot_4` | `Bolt_4_A` to `_C` | `Paw_Balloon_4` | 5 |

A tower keeps its colour as long as it stays linked. `Link_Spot` at the tip of the tail is only for sparks.

**The link**

- Put `Bolt` pieces end to end from the balloon to the paw. They point along −Y and are 2 m long, both ends lie exactly in the middle. Stretch Y a little so that a whole number fits.
- Three shapes A, B and C take turns every two frames in `Bolt_Crackle`. Give neighbouring pieces a different start frame and a different turn about Y, or you see the pattern.
- X and Z: Radius ÷ 1.4, so the lightning gets thicker with the levels.
- `Link_Paw` sits on the wall of the tower about 2.6 m above the ground, with −Y towards the car, at scale 1.5. From there the lightning hangs low enough that it clearly goes through the surfers.
- `Spark_Mouse` runs on the lightning from the cat to the tower, about one every 8 m, at scale 1.5 and 12 m/s.

| Clip | Frames | What happens |
|---|---:|---|
| `Cat_Sulk` | 73 | Loop, no tower nearby. The balloons rub up and down, an ear twitches at every squeak |
| `Cat_Zap` | 13 | Loop while she is linked |
| `Bolt_Crackle` | 7 | Loop |
| `Paw_Grab`, `Paw_Knead`, `Paw_Let_Go` | 13, 25, 13 | Knead loops while the link is there |
| `Mouse_Run` | 9 | Loop |

**X-ray.** While a surfer plays `Surfer_Zapped`, swap him with `XRay_Surfer_Body` and `XRay_Surfer_Bones` every two frames. They hang on the same skeleton, so all six looks of the crowd can use them. The tower breaker has his own, `XRay_Breaker_Body` and `XRay_Breaker_Bones`. For players who don't like flashing, show the X-ray all the time instead.

## Ghost cars

**On the car.** `Fold_1` to `Fold_3` are the clean sheets in the laundry basket, one for each ghost: one at levels 1 and 2, two at 3 and 4, three at 5.

**The ghosts.** Each `Ghost_…` has its origin where the car has its own, so put it exactly where the car was.

- Show the car's own wheels underneath, in their lightest version, and nothing else of the car. They turn and steer as they did then.
- **Three sheets.** Give the material `M_Weapons6_Sheet_White` another map for the second and third ghost: `source/maps/Sheet_Roses.png` and `Sheet_Picnic.png`. `Sheet_White.png` is already in the file.
- All ghosts have the same six bones: `root`, `top`, `front`, `back`, `left`, `right`. The clips are named the same but fit each car, so use the ones from its own skeleton. The last four can also follow the wind and the steering.
- Start `Ghost_Puff` at `Puff_Spot_…` about every half second, and mirror every second one to the other exhaust.
- **When a ghost shoots,** play `Ghost_Boo`, and put a `Boo` on it when it scares somebody. `Boo_Ring` is 4 m in radius: Radius ÷ 4. `Boo_Word` always faces the camera.

| Clip | Frames | What happens |
|---|---:|---|
| `Ironing_Loop` | 73 | Loop. To and fro over his own hem, a puff of steam at each end |
| `Ironing_Boo` | 25 | A new ghost sets off: he throws one arm up. Start `Ghost_Appear` on frame 8 |
| `Ghost_Appear` | 19 | The sheet comes down from above and lands on nothing |
| `Ghost_Drift` | 49 | Loop, while driving |
| `Ghost_Boo` | 17 | Rears up, hits on frame 6 |
| `Ghost_Vanish` | 21 | Nobody home: the sheet falls flat on the road. Hide the wheels on frame 1 and the sheet on the last one |
| `Puff_Rise` | 25 | Leaves the exhaust towards +Y and dissolves |
| `Boo_Pop` | 17 | Full size on frame 4 (word) and 9 (ring) |

**A new car** needs a sheet of its own. Add it to `source/cars.py` and to `GC` in `source/ghosts.py` (eyes, hem, tag), then run `drape.py <car>`, which drops a cloth on the model, and `package.py ghosts`. The ice cream truck and the tow truck still need theirs.

## Roof tower

**One seat, six babies so far.** Show the baby of the tower that it copies and hide the others:

| Tower | Baby | Shot | Joke |
|---|---|---|---|
| Water cannon | `Baby_Riptide` | `Shot_Riptide`, water | The pacifier is the cork |
| Freezer | `Baby_BrainFreeze` | `Shot_BrainFreeze`, an ice lolly with a bite out of it | Tired since birth, nods off |
| Giant fan | `Baby_Gusto` | `Shot_Gusto`, a burp | Three months old, and the moustache is already coming |
| Lightning tower | `Baby_Livewire` | `Shot_Livewire`, a spark | Has never slept a minute. Three teeth |
| Decoy | `Baby_BigPhony` | `Shot_BigPhony`, a tomato | A plywood baby. Only the eyes are real |
| Ramp tower | `Baby_Kicker` | `Shot_Kicker`, a coconut | The little sister of the kid with the slingshot |

| Level | Also show | What it is |
|---|---|---|
| 2 | `Seat_Mobile`, `Mobile_Toys` | A mobile to look at |
| 3 | `Seat_Milk` | A milk bottle with a straw |
| 4 | `Seat_Crown` | A crown. By now the baby runs this car |
| 5 | a second `BabySeat` | Twins. Put the two at x = −0.235 and +0.235 of the place, and start their clips at different times |

- Shots leave at `Shot_Spot_…`. Turn the bone `head` about Z towards the target, up to 40° each way. For targets behind that, turn the whole seat.
- `Shot_…` pieces point along −Y. Scale: Radius ÷ 2.5. Use the big tower's own splash, small.
- All babies have the same 14 bones and the same clips, each with its own timing.

| Clip | Frames | What happens |
|---|---:|---|
| `Baby_Suck` | 73 | Loop. Sucks the pacifier, looks around, kicks its feet |
| `Baby_Fire` | 19 | Holds its breath, the pacifier pops out, shot on frame 6, giggles. Fits into the fastest interval of 1.2 s |
| `Shot_Fly` | 13 | Loop, in place |

**A new tower** needs one function in `source/babies.py`: call `body()` for nappy, bib and belts, model the head on the bones `head`, `lids`, `hair`, `jaw` and `gun` with the mouth at `MZ`, and end with `pacifier()`. Add it to `BABIES`, add a shot, and run `package.py babies`.

## Reactions

`surfer-last` has the clips for the surfer's own 20-bone skeleton, `breaker-last` those for the tower breaker. Use the clips on the characters already in the game, not the meshes in these files. Hide the surfer's board, on the crowd by shrinking the bone `board` to zero. The root is on the ground.

| Clip | Frames | What happens |
|---|---:|---|
| `Surfer_Slip` | 25 | Once. Feet out, up in the air, and down on the seat of the shorts on frame 15. Then `Surfer_Slide` |
| `Surfer_Slide` | 25 | Loop. On his belly like a penguin, head first towards −Y. Spin him slowly while he slides |
| `Surfer_Skate` | 17 | Loop, for slowed surfers. The feet run and he stays where he is |
| `Surfer_Zapped` | 13 | Loop, in the lightning. Everything straight out |
| `Surfer_Frazzled` | 31 | Once, after the shock. Sways, twitches one last time on frame 19 |
| `Surfer_Spooked` | 33 | Loop, near a ghost. Jumps up on frame 5, lands on 16, then bites his nails with knocking knees |
| `Surfer_Aww` | 49 | Loop, for a moment, when he sees a baby tower. Both hands at his mouth, one foot up |
| `Breaker_Coochie` | 49 | Loop, near a baby tower. Bends down and wiggles one hand |
| `Breaker_CantSeeMe` | 49 | Loop, near a ghost. Both hands over his eyes, one careful look on frame 19 |
| `Breaker_Blowdry` | 49 | Loop, in the lightning. Combs his hair back |
| `Breaker_Pose` | 97 | Loop. Three bodybuilder poses while he glides past. He turns once, so don't spin him |

## Places on the car

`places.json` has all places with what blocks what, in the same format as `more-weapons/places.json`. Use both lists together with the same rule: give each part its first place that nothing blocks, and move the others if a new part finds none.

**Checked.** `source/places.py` tests the four parts at all levels and through all their clips, on real triangles, against the car, Nana and all parts of the other weapons and the first six super weapons. It then tries all 266,352 sets of six with at least one of the four. **Every set fits.**

## Known limits

- The places are for the buggy. On the motorcycle, monster truck and ice cream truck these four parts still have to be placed and tested.
- On the rear fenders, the last choice, the cat and the seats sink a few centimetres into the car.
- Flashing X-rays and crackling lightning need a calm option in the settings.
- Import into Unreal is not tested, and there are no collision shapes.
- The surfer's face is fixed, so he smiles through everything.
- Sprays and smoke need real effects in the game.

## Export and rebuild

Git ignores GLB files. To write them again, run `package.py` for the weapon, from `source/`, with Blender 5.3.1:

```sh
./run.sh package.py sunscreen      # writes the .blend, the .glb and the two lighter ones
./run.sh check.py sunscreen        # imports the GLB again and compares it
./run.sh drape.py buggy            # drops the bed sheet on a car, needed before package.py ghosts
./run.sh surfers.py save           # surfer-last, and breakers.py save for breaker-last
./run.sh check.py surfers          # or breakers
./run.sh sweep.py Coffin           # the space a part needs, and then places.py tests every set of six
./run.sh icon.py sunscreen && python finish_icon.py sunscreen-slick
./run.sh shot.py sunscreen-slick scene && ./run.sh draft.py sunscreen-slick 85 16
```

`run.sh` queues in a shared line for heavy jobs if the machine has one. On Windows use `blender -b --factory-startup -P script.py -- args`. `paint.py` redraws the maps and needs Pillow, NumPy and Mac fonts, but the finished maps are included. `places.py` reads the shapes that `more-weapons/source/places.py` leaves in its `work` folder, so run that first. Pictures read the sibling art folders and never write to them.
