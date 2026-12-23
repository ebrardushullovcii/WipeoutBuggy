# Sublet 12 · the walking tower

> "LOCATION, LOCATION, LOCATION."

A hermit crab who is an estate agent and his own only customer. He gets up, carries his house to a better place, and the place is always full of surfers. The sign on his square says BACK IN 5 MINUTES.

![Sublet walks over the buggy, next to Kicker](renders/coast-walk.jpg)

| | |
|---|---|
| Files | `hermit-crab-tower.blend` is the master with everything packed. `flatmates.blend` has the three small crabs with a skeleton. `parts.json`, `moves.json` and `flatmates.json` are for the game. `icon.png` is the sticker |
| Size | At home 12.8 m high, eyes included. Standing 16.6 m. Grand Hotel 25.3 m standing |
| Origin | On the ground in the middle between his feet. Metres, Z up, he looks and walks to −Y |
| Left and right | His own. `_L` is +X, the side of the huge claw |
| Materials | `M_Sublet_Paint` and `M_Sublet_Glow`, on one 4096 px color map and one 2048 px roughness/metal map (green is roughness, blue is metal) |

**The GLBs on the PC.** From this folder, nothing else needed:

```sh
blender -b hermit-crab-tower.blend --factory-startup --python-exit-code 1 -P source/export.py
blender -b flatmates.blend --factory-startup --python-exit-code 1 -P source/export.py
```

The first writes `hermit-crab-tower.glb`, two lighter ones (`-lod1`, `-lod2`) and `hermit-crab-tower-collision.glb`. The second writes `flatmates.glb`.

![Close up](renders/close-ups.jpg)

## Which parts show at which tier

Names start with `HC_` for the base, `P1_` to `P6_` for Property ladder and `M1_` to `M6_` for Always moving.

**Take the list under `visible` in `parts.json`,** for example `visible["3,2"]` for Property ladder 3 with Always moving 2. All 33 allowed mixes are there. The same file says for each mix which `house` he wears (hut, villa, hotel, van, parcel) and which `mode` of the moves fits (legs, hotel, van, parcel).

![Property ladder](renders/path-property.jpg)

| Property ladder | Looks like | Parts |
|---|---|---|
| Built | A striped beach hut that is much too small. He bulges out of the windows | `HC_Hut` |
| 1 | A brass door knocker on the huge claw. It is a grumpy surfer | `P1_Knocker`, `P1_Ring` |
| 2 | A brick chimney tied to the house with rope, full of glowing coals | `P2_Chimney`, `P2_Rope_<house>` |
| **3** | **Beach villa:** two floors, a pool on the roof, a garden gate and a deck chair | `P3_Villa`, `P3_Lounger` |
| 4 | Two balconies. Granny in glasses and grandpa in braces hold flowerpots over their heads | `P4_Balcony`, `P4_Lobster_*`, `P4_Pot_*` |
| 5 | One more floor in scaffolding, a crane with a bathtub on the hook, a garage that hangs over the edge | `P5_Extension`, `P5_Mast`, `P5_Crane`, `P5_Load` |
| **6** | **Grand Hotel:** five floors, a sign with bulbs, a revolving door with a red carpet and a laundry chute with a pair of shorts in it | `P6_Hotel`, `P6_Door`, `P6_Chute` |

![Always moving](renders/path-moving.jpg)

| Always moving | Looks like | Parts |
|---|---|---|
| 1 | Six huge white running shoes with mint green stripes | `M1_Shoe_*` instead of `HC_Foot_*` |
| 2 | A treasure map of better places, 7 m long, a blanket on his back and a coiled rope | `M2_Map`, `M2_Blanket` |
| **3** | **Camper van:** awning, surfboards, bunting, four big wheels. JUST MOVED AGAIN on the back, with the six shoes tied to it | `M3_*`. All legs are hidden |
| 4 | A key ring as big as a car with a rubber duck | `M4_Keys`, `M4_Duck` |
| 5 | A teapot, a boot and a bucket look out of the van's windows and the roof | `M5_Mate_*` |
| **6** | **Worldwide Shipping:** a parcel 14 m high with stamps, tape, THIS WAY UP pointing down, and a drill under it | `M6_Parcel`, `M6_Drill`. The legs are back |

### Two parts that move house with him

The chimney and the shutter of the knock-out sit in another place on each house. Set position and scale from `places` in `parts.json` when the house changes.

## Driving under him

| Mix | Free way, narrowest | Free height, lowest |
|---|---:|---:|
| Beach hut or villa, bare feet, walking and running | 7.4 m | 4.50 m |
| The same with running shoes | 6.6 m | 4.50 m |
| Grand Hotel | 6.6 m | 4.50 m |
| Camper van, driving | 6.4 m | 4.55 m |
| Parcel | 6.2 m | 4.58 m |

Measured in every frame of standing, walking, running, driving and following. The monster truck needs 4.05 m. While he slams, sits or sits at home there is no way through.

**Use only the shapes in `hermit-crab-tower-collision.glb`.** The legs have none on purpose.

| Shape | When | Hangs on |
|---|---|---|
| `HC_Col_Body` | Always | `HC_Body` |
| `HC_Col_Hut`, `_Villa`, `_Hotel`, `_Van`, `_Parcel` | With that house | `HC_House` |
| `HC_Col_Post` | With the sign post | `HC_Post` |

At home his body is only about 1 m above the ground, so these shapes also stop cars there.

## Moves

![All moves](renders/moves.jpg)

`moves.json` has every move as keys per part, 20 a second and 40 in the quick ones: position in metres, rotation as w, x, y, z and scale, all inside the part's parent and in Blender's axes. Every hit has a key of its own. Play `parts` together with the entry under `modes` that fits the mix. Skip parts that are hidden. **He walks on the spot, the game moves him.**

| Move | Seconds | What happens | Events |
|---|---:|---|---|
| `home` | 4.0 loop | Legs folded, polishes the doorbell on his shoulder and admires himself in it. Show `HC_Cloth` | - |
| `rise`, `settle` | 1.5 | Up, three feet first and then the other three. And down again | - |
| `idle` | 4.0 loop | Standing: looks for something better, checks his list, holds his breath | - |
| `walk` | 1.2 loop | Three feet on the ground all the time. **6.0 m per loop, 5 m/s** | - |
| `run` | 0.6 loop | **6.0 m per loop, 10 m/s** | - |
| `follow` | 1.2 loop | The walk with both eyes bent down to the car under him | - |
| `drive`, `follow_drive` | 1.0 loop | Camper van only. **13.8 m per loop,** or turn the wheels 26° per metre by code | - |
| `slam` | 1.0 | The huge claw comes down flat, middle of the hit 8 m in front of him and 3 m to his left | `hit` 0.42 |
| `sit` | 1.4 | Jumps, tucks in his legs and lands with the whole house | `jump` 0.28, `hit` 0.72 |
| `throw_pot_L`, `_R` | 1.0 | One old lobster throws. Plays on top of any other move | `throw` 0.40, `next_pot` 0.85 |
| `check_in` | 4.5 | Grand Hotel only: sits down, the revolving door spins, his cheeks fill, the laundry chute spits them out | `in` 0.5, `full` 2.0, `out` 3.5 |
| `ship` | 3.0 | Parcel only: tape over the mouth, drills himself in, bursts out. Show `M6_Tape_Mouth` and `M6_FX_Tape`. **Move him to the new place at `under`** | `tape` 0.30, `drill` 0.70, `under` 1.50, `burst` 2.00, `land` 2.58 |
| `knocked_out` | 1.2 | Slips into the house, it drops, the shutter falls: NO VACANCY. Show `HC_KO_Shutter`. Stays in the last pose | `house_lands` 0.62, `shut` 0.90 |
| `revive` | 1.5 | Backwards and a bit slower | `open` 0.40 |

`slam`, `sit` and `ship` begin and end in the first pose of `idle`, `rise` ends there. To watch one in Blender, open the text `play_move.py` in the .blend, set the name and press Run. `show_tier.py` does the same for the tiers.

### Feet on uneven ground

`feet` in `moves.json` has the path of every foot: x, y, height and pitch, measured from his origin. Add the height of the ground below each foot and solve the two joints again. Everything for that is under `legs` in `parts.json`: hip positions, thigh 3.0 m, shin 4.3 m, ankle 0.75 m above the sole, and the side the knee bends to. A foot can go about 1 m down and more than 2 m up from where it stands. Turning the feet with the slope is up to the game.

### For code instead of keys

| Part | How it moves |
|---|---|
| `HC_Eye_L`, `HC_Eye_R` | Turn freely around their centre, about 35° each way looks best |
| `HC_Stalk_L`, `HC_Stalk_R` | Bend them up to 30° in any direction. Together with the eyes he can look at a car below him |
| `HC_Lid_L`, `HC_Lid_R` | X, 0° open to 134° closed. A little below 0° looks surprised |
| `HC_Finger_L`, `HC_Finger_R` | Open and close the claws |
| `P5_Crane` | Turns on Z |
| `M3_Wheel_*` | X |
| `M6_Drill` | Z. The scale on Z makes it longer |

## Loose pieces

![Sign post, flatmates, mound and broken flowerpot](renders/loose.jpg)

| Part | What for |
|---|---|
| `HC_Post` | Stays on the square while he is away. BACK IN 5 MINUTES and a doormat, WIPE ALL SIX FEET. Its origin is at the foot of the post, so put it on a corner of the square |
| `P4_Pot_L` | Copy it for the pot that flies. `P4_Pot_Broken` is what's left on the ground |
| `P2_FX_Coals` | A handful of glowing coals for the chimney |
| `M6_Mound` | Earth around the hole, 14 m across, for `ship` |
| `flatmates.blend` | Teapot 1.5 m, boot 1.8 m, bucket 1.7 m. One skeleton with 12 bones for all three. `Flatmate_Walk` 0.5 s (0.75 m per loop), `Flatmate_Pinch` 0.6 s (hits at 0.23) and `Flatmate_Idle` 2 s, 30 frames a second. In the game they use the tower's material, the small picture in this file is only for looking at them |

## Nightcap and sweatband

![The nightcap on his right eye](renders/nightcap.jpg)

Two heads would need two nightcaps, so it sits on his right eye. The place, the eyelids to shut and the eyebrow to hide are under `nightcap` in `parts.json`, with the same rules as `art/lullaby-singer/nightcap-places.json`. One place fits every tier, because no house touches the eyes. Max Volume's sweatband goes there too.

## Triangles

| Build | Full | LOD1 | LOD2 |
|---|---:|---:|---:|
| Base | 42,324 | 18,635 | 7,655 |
| Property ladder 3 | 41,026 | 18,058 | 7,519 |
| Property ladder 6 | 52,646 | 23,153 | 9,149 |
| Always moving 3 | 48,140 | 21,196 | 7,904 |
| Always moving 6 | 53,644 | 23,601 | 8,977 |
| **Heaviest: Property ladder 5 + Always moving 2** | 66,556 | 29,273 | 10,917 |
| One flatmate, at most | 2,342 | 1,052 | 421 |

The lighter parts have the same names with `_LOD1` or `_LOD2` at the end, and the same pivots.

## What was checked

- All GLB files imported into Blender again: names, parents, pivots, triangles in all 33 mixes and textures match `parts.json`. The flatmates' bones and clips too.
- `moves.json` was played back on the saved parts and compared with the script that made it. The farthest difference between two keys is 18 cm, in a flying flowerpot.
- Loops close, and nothing goes more than 20 cm into the ground, except the parcel while it drills.
- No two faces of one mix lie in each other, so nothing should flicker.
- **Not tested:** Unreal itself, feet on real slopes, and how he looks beside every other tower.

## Worth knowing

- **He's a little bigger than the design page says:** 12.8 m at home instead of 12, 16.6 m standing instead of 15. The free height of 4.5 m with a body above it needs that.
- **At home his feet stay inside 8 × 8 m,** but shoes, claw and knocker reach up to 2 m over the front edge and the map 4 m to his right, higher up. The van is 10.4 m wide and reaches 8 m back. From Always moving 4 on the keys lie on the ground in front of him, up to 7.3 m from the middle.
- **On tiers 3 and up his face covers part of the house** seen from the front. The villa and the hotel look best a little from the side.
- **The front of the hotel hides behind his eyes.** The stalks lean apart there so that the revolving door is free.

**My own ideas, easy to take off:** the doormat, the doorbell on his shoulder, the gold tooth, the bathtub on the crane, the shoes tied to the van, the tape over his mouth, the shorts in the chute, the checklist FOR ME, and the moves `idle`, `check_in` and `drive`.

## Rebuild

From `source`, with Blender 5.3 as a Python module (`pip install bpy==5.3.1 pillow numpy`).

```sh
python paint.py                    # both maps. They aren't in Git, the .blend has them packed
python save.py                     # the .blend, parts.json, moves.json
python flatmates.py                # flatmates.blend, flatmates.json
python check.py                    # size, free way, ground, loops
python verify.py blend             # also moves, flatmates, and after export.py: glb, lod1, lod2, collision, flatmates-glb
python look.py "-30,8,52,0,0,7"    # quick look while building. PROP=3 MOVE=2 POSE=walk:.3
python studio.py face              # large pictures. Names are at the top of the file
python stage.py walk               # on the coast map. Also home, hotel
python pictures.py                 # the pictures of this page
python icon.py
python ../../privacy.py clean ../*.blend      # before committing
```

Everything is our own work, made in Blender from code. No downloaded models, no generated images.
