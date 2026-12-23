# Glare 08, the lighthouse

> "I saw that."

![Glare next to the buggy](renders/hero.png)

A slim striped lighthouse with one enormous eye. She has won every staring contest since 1887, and the sign by her door counts the days since her last blink. When she gets knocked out she blinks, and the sign goes back to zero.

- **Base tower:** 17.8 m to the roof, 18.5 m with the weather vane, 40,105 triangles
- **Heaviest allowed mix:** Searchlight 2 + Lookout 5, 68,158 triangles
- **Tallest:** 24.5 m (Searchlight 6) and 24.0 m (Lookout 6)
- **Units:** meters, Z up, front is -Y, origin at the middle of the base on the ground
- **Not the map's lighthouse:** that one is short and thick with red and white bands. Glare has a navy and cream spiral and an eye

## Files

- `lighthouse-tower.blend` opens on the base tower. For any other tier or mood, open the text `show_tier.py` inside it, set the numbers and press Run.
- `lighthouse-tower.glb` has every part at once. `lighthouse-tower-lod1.glb` and `-lod2.glb` are the lighter versions for the distance, with the same part names, pivots and materials, but without the pictures. GLBs are not in Git, `build.py` writes them.
- `parts.json` has everything on this page for a script: tiers, pivots, triangles, moves.
- `source/Glare_Color.png` (4096) and `source/Glare_ORM.png` (2048, green is roughness, blue is metal) are the only two maps.

## Which parts each tier shows and hides

Start with the base parts, then apply every tier the tower owns, Searchlight first, then Lookout, each from 1 up. For each tier, show its parts, then hide the ones listed. One path can go to 6, the other to 2 at most.

**One extra step:** at Searchlight 6, move `GL_Crane` up by 2.6 m. At Lookout 6, move it up by 5.2 m.

Base parts: `GL_House`, `GL_Counter`, `GL_Shaft`, `GL_Plate`, `GL_Gallery`, `GL_Yoke`, `GL_Hood`, `GL_Roof`, `GL_Vane`, `GL_LidTop`, `GL_LidBottom`, `GL_Brow_L`, `GL_Brow_R`, `GL_Eye`, `GL_Iris`, `GL_Pupil`

| | Does | Looks like | Show | Hide |
|---|---|---|---|---|
| S1 | Brighter bulb | The eye glows orange, with a sunburst of cooling fins | `S1_Iris`, `S1_Fins` | `GL_Iris` |
| S2 | The beam follows your car | A theater lamp frame with four flaps, and a seat for nobody | `S2_Frame`, `S2_Flap_T`, `S2_Flap_B`, `S2_Flap_L`, `S2_Flap_R`, `S2_Seat` | - |
| S3 | One very hot spot | **Magnifying glass**, 7 m across, on a steel arm | `S3_Glass` | - |
| S4 | Sunburn is contagious | Bright red and peeling, cream on her nose, a giant bottle of SPF 0 | `S4_Hood`, `S4_Cream`, `S4_LidTop`, `S4_LidBottom`, `S4_Shaft`, `S4_Bottle` | `GL_Hood`, `GL_LidTop`, `GL_LidBottom`, `GL_Shaft` |
| S5 | Second eye | A second eye on a stalk that looks the other way | `S5_Stalk`, `S5_Eye`, `S5_Lid` | - |
| S6 | High Noon | **Her head is a small sun** with a crown of flames, a cowboy hat, a sheriff's star and a belt of light bulbs. The second eye wears the hat's hat | `S6_Sun`, `S6_Flames`, `S6_Corona`, `S6_Hat`, `S6_SmallEye`, `S6_SmallHat`, `S6_Badge`, `S6_LidTop`, `S6_LidBottom` | `S1_Fins`, `S2_Frame`, `S2_Flap_T`, `S2_Flap_B`, `S2_Flap_L`, `S2_Flap_R`, `S3_Glass`, `S4_Hood`, `S4_Cream`, `S4_LidTop`, `S4_LidBottom`, `S4_Bottle`, `S5_Stalk`, `S5_Eye`, `S5_Lid`, `GL_Roof`, `GL_Vane` |
| L1 | Nearby towers reach farther | Binoculars as long as a bus. She only needs one half, so a gull lives in the other | `L1_Binoculars` | - |
| L2 | Helps towers farther away | Four long lines of signal flags from the gallery to the ground | `L2_Flags` | - |
| L3 | Lit surfers take more damage | **Prison searchlight tower**: steel frame, ring of lamps, red crosshair, peaked cap | `L3_Frame`, `L3_Ring`, `L3_Cap` | `GL_Shaft`, `GL_Plate`, `GL_Roof`, `GL_Vane` |
| L4 | Your weapons cover more ground | Car headlights as earrings, each as big as the buggy | `L4_Hooks`, `L4_Lamp_L`, `L4_Lamp_R` | - |
| L5 | One honk and every nearby tower shoots again | A brass horn 8 m long over her shoulder, held up by a crane | `L5_Crane`, `L5_Horn` | - |
| L6 | Every tower on the map reaches much farther | **The eye floats free** above a striped pyramid, inside two turning brass rings, with small eyes around it like moons | `L6_Pyramid`, `L6_Glow`, `L6_Band`, `L6_Ring_A`, `L6_Ring_B`, `L6_Moons` | `GL_House`, `GL_Counter`, `GL_Gallery`, `GL_Yoke`, `GL_Hood`, `L1_Binoculars`, `L3_Frame`, `L3_Ring`, `L3_Cap`, `L4_Hooks`, `L4_Lamp_L`, `L4_Lamp_R`, `L5_Crane`, `L5_Horn`, `S2_Seat`, `S2_Flap_T`, `S2_Flap_B`, `S2_Flap_L`, `S2_Flap_R` |

![Searchlight 1 to 6](renders/path-searchlight.png)
![Lookout 1 to 6](renders/path-lookout.png)

## Loose pieces

No tier shows these. The game switches them on.

| Part | What it is | Parent | Pivot (x, y, z in m) |
|---|---|---|---|
| `GL_KO_Counter` | The sign back at zero. Swap it with GL_Counter when she is knocked out | `GL_House` | 1.59, -1.45, 1.25 |
| `GL_FX_Beam` | The beam, 30 m long. Child of the eye, starts at the pupil, runs along local -Y. Scale Y for the length | `GL_Eye` | 0.00, -2.20, 14.20 |
| `GL_FX_Spot` | Hot spot on the ground, 4.4 m across. Spin on Z, scale for the size | `GL_Root` | 0.00, 0.00, 0.00 |
| `GL_FX_Burn` | Flames and smoke for the seat of a burning surfer's shorts, about 1 m tall | `GL_Root` | 0.00, 0.00, 0.00 |
| `S3_FX_Beam` | With Searchlight 3 to 5, instead of GL_FX_Beam: from the eye to the glass | `GL_Eye` | 0.00, -2.20, 14.20 |
| `S3_FX_Focus` | Goes with it: from the glass down to one hot point, 24 m long. Runs along local -Y. Scale Y so the point meets the ground | `S3_Glass` | 0.00, -6.10, 14.20 |
| `L5_FX_Honk` | Three rings in front of the horn. Scale up and fade out with every honk | `L5_Horn` | 4.55, -4.19, 18.21 |

**Beam:** it starts at the pivot of `GL_FX_Beam` and runs along the eye's local -Y. With the magnifying glass, use `S3_FX_Beam` and `S3_FX_Focus` instead. All see-through pieces share the material `M_Glare_Beam`, so one Unreal material can replace them.

## Moving parts

`GL_Root` > `GL_Sway` (shaft) > `GL_Crane` (neck) > `GL_Yaw` (head turns) > `GL_Pitch` (head nods) > `GL_Eye`. All of these except `GL_Eye` are empty pivots without a mesh. Axes are Blender's.

| Part | Movement | Parent | Pivot (x, y, z in m) |
|---|---|---|---|
| `GL_Yaw` | Head and everything on it, Z, all the way around | `GL_Crane` | 0.00, 0.00, 10.30 |
| `GL_Pitch` | Head, X, -10 (up) to +15 (down). The eyeball does the rest | `GL_Yaw` | 0.00, 0.00, 14.20 |
| `GL_Eye` | Eyeball inside the head, X and Z, -28 to +28 each. With Searchlight 3 to 5: X -10 to +23, and Z within 6, so the beam meets the glass | `GL_Pitch` | 0.00, 0.00, 14.20 |
| `GL_Pupil` | Pupil, scale X and Z, 0.4 (burning) to 1.4 (delighted, so never) | `GL_Eye` | 0.00, -2.15, 14.20 |
| `GL_LidTop`, `S4_LidTop`, `S6_LidTop` | Upper eyelid, X, -24 (shocked) to +40 (shut). GL_, S4_ or S6_, whichever is visible | `GL_Pitch` | 0.00, 0.00, 14.20 |
| `GL_LidBottom`, `S4_LidBottom`, `S6_LidBottom` | Lower eyelid, X, +16 (open) to -22 (shut). Add 0.8 times the downward angle of GL_Eye, so it never covers the pupil | `GL_Pitch` | 0.00, 0.00, 14.20 |
| `GL_Brow_L` | Eyebrow, Y, +14 (angry) to -12 (worried), and up to 0.35 m up | `GL_Pitch` | -1.02, -1.95, 16.34 |
| `GL_Brow_R` | Eyebrow, Y, -14 (angry) to +12 (worried), and up to 0.35 m up | `GL_Pitch` | 1.02, -1.95, 16.34 |
| `GL_Crane` | Neck: slides up on Z on top of the tier lift, 0 to +1.0, and leans on X, -4 to +6 | `GL_Sway` | 0.00, 0.00, 9.10 |
| `GL_Sway` | The striped shaft leans on X and Y, up to 3. Keep it at 0 from Lookout 3 on, the steel frame does not bend | `GL_Root` | 0.00, 0.00, 2.95 |
| `GL_Vane` | Weather vane, Z, turns with the wind | `GL_Pitch` | 0.00, 0.00, 17.73 |
| `S2_Flap_T` | Lamp flap, X, 0 to +30 closes it | `GL_Pitch` | 0.00, -2.38, 17.18 |
| `S2_Flap_B` | Lamp flap, X, 0 to -30 closes it | `GL_Pitch` | -0.00, -2.38, 11.22 |
| `S2_Flap_L` | Lamp flap, Z, 0 to +30 closes it | `GL_Pitch` | -2.98, -2.38, 14.20 |
| `S2_Flap_R` | Lamp flap, Z, 0 to -30 closes it | `GL_Pitch` | 2.98, -2.38, 14.20 |
| `S3_Glass` | Magnifying glass on its arm, X, always the same X as GL_Eye | `GL_Pitch` | 0.00, 0.00, 14.20 |
| `S5_Eye` | Second eye, Z all the way around, X -25 to +25. It looks where the big one does not | `GL_Yaw` | 3.30, 1.30, 19.70 |
| `S6_Flames` | Crown of flames, Y, rocks -6 to +6. Scale 0.95 to 1.05 to flicker | `GL_Pitch` | 0.00, 0.00, 14.20 |
| `S6_SmallEye` | Eye on the hat, Z, all the way around | `S6_Hat` | 0.00, 0.00, 20.23 |
| `L4_Lamp_L` | Earring, X, swings -12 to +12 | `GL_Yaw` | -5.50, 0.00, 14.20 |
| `L4_Lamp_R` | Earring, X, swings -12 to +12 | `GL_Yaw` | 5.50, 0.00, 14.20 |
| `L5_Horn` | Horn, slides back up to 0.35 on Y and swells to 1.08 with every honk | `GL_Yaw` | 4.55, 3.50, 17.75 |
| `L6_Ring_A` | Inner ring, its own Z, continuous spin | `GL_Yaw` | 0.00, 0.00, 14.20 |
| `L6_Ring_B` | Outer ring, its own Z, continuous spin the other way | `GL_Yaw` | 0.00, 0.00, 14.20 |
| `L6_Moons` | Small eyes, their own Z, continuous slow spin | `GL_Yaw` | 0.00, 0.00, 14.20 |
| `L6_Glow` | Light that carries the eye. Scale X and Y 0.9 to 1.1 to pulse | `GL_Root` | 0.00, 0.00, 11.40 |

The two rings and the moons of Lookout 6 are tilted in the file. Keep that tilt and spin them on their own axis, then they stay out of her gaze from a distance. Close up and from below, one can still drift across.

**Aiming:** turn `GL_Yaw` to the target. The head nods first, up to 15 degrees, and the eyeball does the rest, up to 28 more. With the glass it's 23 more, and `S3_Glass` gets the same angle as the eye. That covers everything farther than about 15 m from her foot, or 18 m with the glass. Closer than that, lean the neck forward.

## Moods and moves

![Rest, unimpressed, saw that, watching, burning, knocked out](renders/moods.png)

The seven poses are in `parts.json` as angles, shifts and scales for each part. Everything is slow except being knocked out. Ease in and out between the poses.

| Move | Plays | Poses | Notes |
|---|---|---|---|
| `idle` | loop | 0 s rest, 2.5 s rest, 4.5 s unimpressed, 7 s unimpressed, 9 s rest |  |
| `follow_car` | once | 0 s rest, 0.8 s watching | GL_Yaw turns to the car at up to 70 degrees a second, GL_Eye leads by up to 16 degrees |
| `burn` | once | 0 s watching, 0.35 s burning | Hold for as long as the beam is on. The beam fades in at 0.35 s |
| `spot` | once | 0 s rest, 0.25 s saw_that, 1.1 s saw_that, 1.9 s watching | A new surfer comes into reach. I SAW THAT. |
| `honk` | once | 0 s watching, 0.24 s unimpressed, 0.3 s honk, 0.7 s honk, 1.3 s watching | The honk is at 0.30 s. L5_FX_Honk grows from 0.6 to 3 and fades until 1.0 s |
| `knocked_out` | once | 0 s watching, 0.2 s saw_that, 0.9 s knocked_out | Beam and lamps go off at 0.2 s. At 0.9 s the eye shuts and GL_KO_Counter takes the place of GL_Counter. To wake up, play it backwards at half speed |

## Triangles

Full model / lighter / lightest. The base tower has 40,105 / 18,058 / 6,522.

| Tier | Searchlight | with Lookout 2 | Lookout | with Searchlight 2 |
|---|---|---|---|---|
| 1 | 42,465 / 19,120 / 6,899 | 50,033 / 22,524 / 8,107 | 44,489 / 20,030 / 7,222 | 49,141 / 22,114 / 8,099 |
| 2 | 44,757 / 20,142 / 7,399 | 52,325 / 23,546 / 8,607 | 47,673 / 21,462 / 7,730 | 52,325 / 23,546 / 8,607 |
| 3 | 49,437 / 22,247 / 8,147 | 57,005 / 25,651 / 9,355 | 54,914 / 24,711 / 8,823 | 59,566 / 26,795 / 9,700 |
| 4 | 52,009 / 23,404 / 8,556 | 59,577 / 26,808 / 9,764 | 58,694 / 26,411 / 9,424 | 63,346 / 28,495 / 10,301 |
| 5 | 58,369 / 26,265 / 9,570 | 65,937 / 29,669 / 10,778 | 63,506 / 28,574 / 10,192 | 68,158 / 30,658 / 11,069 |
| 6 | 50,401 / 22,684 / 8,139 | 57,969 / 26,088 / 9,347 | 40,084 / 18,025 / 6,406 | 42,948 / 19,313 / 6,863 |

## Materials

`M_Glare_Paint`, `M_Glare_Glow` (same color map, also as light), `M_Glare_Glass` and `M_Glare_Beam` (both see-through, no picture).

## Room she needs

- **Ground:** everything below 6 m stays on the 8 x 8 m square.
- **Up high:** the magnifying glass reaches 7.9 m from the middle, the horn 7.8 m, the small moons 7.7 m and the binoculars 7.1 m. Linked squares are 18 m apart, so two towers can only touch if both reach straight at each other.
- `clearance.py` moves every part through its whole range in all 33 allowed mixes. What still touches is meant to: eyelids slide over the eye, eyebrows brush the fins, and the neck sits inside the shaft.

## On the coast map

![Magnifying glass at work](renders/action.png)
![From the driver's seat, 60 m away](renders/seat.png)

## Rebuild

From `source`, with Blender 5.3 and Python with Pillow and NumPy. The signs use Arial Black and Bahnschrift from Windows.

```sh
python paint.py                                   # both maps
python look.py look.png "0,0 6,0" front,face      # quick look without Blender, in seconds
python clearance.py                               # moving parts, sizes. Also without Blender
blender -b -P build.py -- save                    # blend, three GLBs, parts.json
python ../../privacy.py clean ../lighthouse-tower.blend   # takes folder names out of the file. Needs zstandard, Blender's own Python has it
blender -b -P verify.py                           # opens all of them again and compares
blender -b -P shots.py -- hero,searchlight,lookout,moods 100 64 ../renders
blender -b -P coast.py -- action,seat 100 64 ../renders
blender -b -P icon.py && python icon.py
python readme.py
```

`build.py` is the base tower, `searchlight.py`, `lookout.py` and `effects.py` are the rest, `tiers.py` and `moves.py` hold the tables. The pictures use an NVIDIA card through OptiX, and `coast.py` borrows its scene helpers from `more-weapons`.
