# Wipeout Buggy · The last four weapons

Sunscreen slick, lightning link, ghost cars and roof tower complete the 27 car weapons. The sunscreen slick and the lightning link are finished, the other two follow one at a time.

One unit is one metre, Z is up, everything faces −Y like the buggy, 24 fps. Positions are in Blender axes. No downloaded models or generated images were used.

![The vampire on the roof, and everybody who followed him](renders/sunscreen-slick.jpg)
![The cat between two towers, and everybody who walked into it](renders/lightning-link.jpg)

## The jokes

- **Sunscreen slick.** A vampire has booked a beach holiday. One ray of sun and he starts to smoke, so he pumps sunscreen like mad, and all of it lands on the road. His deckchair is a coffin, his parasol has bat wing edges. The number on the bottle grows with the level: SPF 5, 50, 500, 5000, and then infinity. The surfers slide like penguins. The tower breaker is covered in oil, so he does what everybody covered in oil does: he poses.
- **Lightning link.** Rub a cat with a balloon and see what happens. One balloon sticks to her for every tower she is linked to. Her fur stands on end, her tail is bent like a lightning bolt, and the sign says DO NOT PET. At the other end a paw of lightning holds on to the tower, and it kneads. The sparks that run along the wire look like mice, because to a cat everything does. The surfers light up as X-rays, and one has swallowed a goldfish. The tower breaker has a whole rubber duck in there. He takes the shock for a hair dryer.

## Pieces

Each weapon has a `.blend` with everything, and three GLB files: the full one, `-lod1` with about a third of the triangles and `-lod2` with about a tenth. All three have the same skeletons and clips.

| Weapon | Piece | What it is | Triangles | lod1 | lod2 |
|---|---|---|---:|---:|---:|
| Sunscreen slick | `Coffin` | On the car, 15 bones. At level 4 | 9,304 | 3,162 | 918 |
| | `Slick` | One tile of the trail | 966 | 328 | 95 |
| | `Slick_Sun` | A sun somebody drew in the cream | 1,016 | 344 | 100 |
| | `Glob` | What flies out of the bottle, and its splash | 1,840 | 622 | 175 |
| Lightning link | `Cat` | On the car, 21 bones. With all four balloons | 12,896 | 4,377 | 1,254 |
| | `Bolt` | Two metres of lightning, per colour and shape | 314 | 105 | 26 |
| | `Link_Paw` | Paw and one balloon, 7 bones | 3,486 | 1,184 | 343 |
| | `Spark_Mouse` | A spark, 7 bones | 848 | 288 | 84 |
| | `XRay_Surfer`, `XRay_Breaker` | Bodies for the X-ray, in the reaction files | 5,432, 5,668 | | |

All four share one 2048 colour map and one 2048 roughness/metal map (green is roughness, blue is metal).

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

## Reactions

`surfer-last` has the clips for the surfer's own 20-bone skeleton, `breaker-last` those for the tower breaker. Use the clips on the characters already in the game, not the meshes in these files. Hide the surfer's board, on the crowd by shrinking the bone `board` to zero. The root is on the ground.

| Clip | Frames | What happens |
|---|---:|---|
| `Surfer_Slip` | 25 | Once. Feet out, up in the air, and down on the seat of the shorts on frame 15. Then `Surfer_Slide` |
| `Surfer_Slide` | 25 | Loop. On his belly like a penguin, head first towards −Y. Spin him slowly while he slides |
| `Surfer_Skate` | 17 | Loop, for slowed surfers. The feet run and he stays where he is |
| `Surfer_Zapped` | 13 | Loop, in the lightning. Everything straight out |
| `Surfer_Frazzled` | 31 | Once, after the shock. Sways, twitches one last time on frame 19 |
| `Breaker_Blowdry` | 49 | Loop, in the lightning. Combs his hair back |
| `Breaker_Pose` | 97 | Loop. Three bodybuilder poses while he glides past. He turns once, so don't spin him |

## Places on the car

`places.json` has all places with what blocks what, in the same format as `more-weapons/places.json`. Use both lists together with the same rule: give each part its first place that nothing blocks, and move the others if a new part finds none.

**Checked.** `source/places.py` tests the four parts at level 5 through all their clips, on real triangles, against the car, Nana and all parts of the other weapons and the first six super weapons. It then tries all 266,352 sets of six with at least one of the four. **Every set fits.**

## Known limits

- Flashing X-rays and crackling lightning need a calm option in the settings.
- Import into Unreal is not tested, and there are no collision shapes.
- The surfer's face is fixed, so he smiles through everything.
- Sprays and smoke need real effects in the game.

## Export and rebuild

Git ignores GLB files. To write them again, run `package.py` for the weapon, from `source/`, with Blender 5.3.1:

```sh
./run.sh package.py sunscreen      # writes the .blend, the .glb and the two lighter ones
./run.sh check.py sunscreen        # imports the GLB again and compares it
./run.sh surfers.py save           # surfer-last, and breakers.py save for breaker-last
./run.sh check.py surfers          # or breakers
./run.sh sweep.py Coffin           # the space a part needs, and then places.py tests every set of six
./run.sh icon.py sunscreen && python finish_icon.py sunscreen-slick
./run.sh shot.py sunscreen-slick scene && ./run.sh draft.py sunscreen-slick 85 16
```

`run.sh` queues in a shared line for heavy jobs if the machine has one. On Windows use `blender -b --factory-startup -P script.py -- args`. `paint.py` redraws the maps and needs Pillow, NumPy and Mac fonts, but the finished maps are included. `places.py` reads the shapes that `more-weapons/source/places.py` leaves in its `work` folder, so run that first. Pictures read the sibling art folders and never write to them.
