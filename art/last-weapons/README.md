# Wipeout Buggy · The last four weapons

Sunscreen slick, lightning link, ghost cars and roof tower complete the 27 car weapons. The sunscreen slick is finished, the other three follow one at a time.

One unit is one metre, Z is up, everything faces −Y like the buggy, 24 fps. Positions are in Blender axes. No downloaded models or generated images were used.

![The vampire on the roof, and everybody who followed him](renders/sunscreen-slick.jpg)

## The jokes

- **Sunscreen slick.** A vampire has booked a beach holiday. One ray of sun and he starts to smoke, so he pumps sunscreen like mad, and all of it lands on the road. His deckchair is a coffin, his parasol has bat wing edges. The number on the bottle grows with the level: SPF 5, 50, 500, 5000, and then infinity. The surfers slide like penguins. The tower breaker is covered in oil, so he does what everybody covered in oil does: he poses.

## Pieces

Each weapon has a `.blend` with everything, and three GLB files: the full one, `-lod1` with about a third of the triangles and `-lod2` with about a tenth. All three have the same skeletons and clips.

| Weapon | Piece | What it is | Triangles | lod1 | lod2 |
|---|---|---|---:|---:|---:|
| Sunscreen slick | `Coffin` | On the car, 15 bones. At level 4 | 9,304 | 3,162 | 918 |
| | `Slick` | One tile of the trail | 966 | 328 | 95 |
| | `Slick_Sun` | A sun somebody drew in the cream | 1,016 | 344 | 100 |
| | `Glob` | What flies out of the bottle, and its splash | 1,840 | 622 | 175 |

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

## Reactions

`surfer-last` has the clips for the surfer's own 20-bone skeleton, `breaker-last` those for the tower breaker. Use the clips on the characters already in the game, not the meshes in these files. Hide the surfer's board, on the crowd by shrinking the bone `board` to zero. The root is on the ground.

| Clip | Frames | What happens |
|---|---:|---|
| `Surfer_Slip` | 25 | Once. Feet out, up in the air, and down on the seat of the shorts on frame 15. Then `Surfer_Slide` |
| `Surfer_Slide` | 25 | Loop. On his belly like a penguin, head first towards −Y. Spin him slowly while he slides |
| `Surfer_Skate` | 17 | Loop, for slowed surfers. The feet run and he stays where he is |
| `Breaker_Pose` | 97 | Loop. Three bodybuilder poses while he glides past. He turns once, so don't spin him |

## Known limits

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
