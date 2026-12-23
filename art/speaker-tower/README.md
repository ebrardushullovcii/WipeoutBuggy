# Max Volume 10 · the motivational speaker

> "YOU'RE NOT LEAKING. YOU'RE GENEROUS!"

A walnut hi-fi in a powder-blue suit who never shoots at anybody. He talks. The towers near him put on a sweatband and hit harder, and when you drive past he throws a cassette onto your roof, for the next tower on your way.

![YOU! Kicker has just got her sweatband](renders/action.jpg)

The design with all numbers is in [docs/max-volume.md](../../docs/max-volume.md).

| | |
|---|---|
| Files | `speaker-tower.blend` is everything. `parts.json`, `moves.json` and `sweatband.json` are for the game. `icon.png` is the sticker |
| Size | 15.6 m tall and 16 m wide with his arms out. At tier 6 up to 26 m tall |
| Origin | On the ground in the middle. Metres, Z up, he looks to −Y |
| Materials | `M_Max_Enamel` and `M_Max_Glow`, on one 4096 px color map and one 2048 px roughness/metal map (green is roughness, blue is metal) |

**The GLBs on the PC.** From this folder, nothing else needed:

```sh
blender -b speaker-tower.blend --factory-startup --python-exit-code 1 -P source/export.py
```

That writes the tower, its two lighter versions, its collision shapes, the cassette, the sweatband and the drop of sweat.

![From the driver's seat, with a cassette on its way](renders/seat.jpg)

| | | |
|---|---|---|
| ![Front](renders/front.jpg) | ![Face](renders/face.jpg) | ![Back](renders/back.jpg) |
| ![The shirt, the tie and the knobs](renders/belly.jpg) | ![Hands](renders/hands.jpg) | ![The jacket full of cassettes](renders/jacket.jpg) |

## Which parts show at which tier

Names start with `MV_` for the base tower, `B1_` to `B6_` for Big Talk and `A1_` to `A6_` for Audiobook.

- Start with the base parts, then apply every tier the tower owns. **A part shows only if neither path hides it.** `parts.json` also lists the finished result for all 33 allowed mixes under `visible`.
- **Parts with `starts_hidden`** are other shapes of his hands, the cassette in his hand and the lit sign. They're in `visible` too, but they stay invisible until a move gives them a scale above 0.01.
- **From Big Talk 5 on he stands on his books:** put `MV_Legs` and `B3_Sign` 4 m higher. It's under `raised` in `parts.json`. The moves don't touch those two parts' height, so it always fits.

![Big Talk](renders/path-talk.jpg)

<!-- big_talk -->
| Tier | Looks like | Show | Hide |
|---|---|---|---|
| 1 | Deep breath: an orange foot pump with a hose into his back. His chest swells with every stroke | `B1_Bellows`, `B1_Hose`, `B1_Pedal`, `B1_Pump` | - |
| 2 | The long cable: a wooden reel behind him and thick orange cable over one shoulder | `B2_Bundle`, `B2_Link`, `B2_Reel` | - |
| 3 | **Power suit:** glowing gold pinstripes, huge shoulder pads, his name in light bulbs, and the suit is plugged in | `B3_Bulbs`, `B3_Forearm_L`, `B3_Forearm_R`, `B3_Hand_L_Open`, `B3_Hand_L_Point`, `B3_Hand_R_Fist`, `B3_Hand_R_Point`, `B3_Hand_R_Thumb`, `B3_Jacket`, `B3_Pads`, `B3_Plug`, `B3_Sign`, `B3_Tape`, `B3_Trousers`, `B3_UpArm_L`, `B3_UpArm_R` | `MV_Forearm_L`, `MV_Forearm_R`, `MV_Hand_L_Open`, `MV_Hand_L_Point`, `MV_Hand_R_Fist`, `MV_Hand_R_Point`, `MV_Hand_R_Thumb`, `MV_Jacket`, `MV_Tape`, `MV_Trousers`, `MV_UpArm_L`, `MV_UpArm_R` |
| 4 | Group hug: four giant foam hands on springs | `B4_Hug_1`, `B4_Hug_2`, `B4_Hug_3`, `B4_Hug_4` | - |
| 5 | Bestseller: he stands on a stack of his own book, 4 m higher | `B5_Books`, `B5_Lines` | `B1_Hose`, `B2_Link`, `B3_Plug` |
| 6 | **Maximum Volume:** face and chest open into one golden cone, a dial like a halo, and the suit is gold | `B6_Brow_L`, `B6_Brow_R`, `B6_Chest`, `B6_Cone`, `B6_Dial`, `B6_Eye_L`, `B6_Eye_R`, `B6_Forearm_L`, `B6_Forearm_R`, `B6_Hair`, `B6_Hand_L_Open`, `B6_Hand_L_Point`, `B6_Hand_R_Fist`, `B6_Hand_R_Point`, `B6_Hand_R_Thumb`, `B6_Head`, `B6_Jacket`, `B6_Lid_L`, `B6_Lid_R`, `B6_Needle`, `B6_Tape`, `B6_Trousers`, `B6_UpArm_L`, `B6_UpArm_R` | `B2_Bundle`, `B3_Bulbs`, `B3_Forearm_L`, `B3_Forearm_R`, `B3_Hand_L_Open`, `B3_Hand_L_Point`, `B3_Hand_R_Fist`, `B3_Hand_R_Point`, `B3_Hand_R_Thumb`, `B3_Jacket`, `B3_Pads`, `B3_Sign`, `B3_Tape`, `B3_Trousers`, `B3_UpArm_L`, `B3_UpArm_R`, `MV_Brow_L`, `MV_Brow_R`, `MV_Chest`, `MV_Cone`, `MV_Eye_L`, `MV_Eye_R`, `MV_Hair`, `MV_Head`, `MV_Headset`, `MV_Lid_L`, `MV_Lid_R`, `MV_Tie` |
<!-- /big_talk -->

![Maximum Volume, with Riptide next to him](renders/keynote.jpg)

![Audiobook](renders/path-book.jpg)

<!-- audiobook -->
| Tier | Looks like | Show | Hide |
|---|---|---|---|
| 1 | Side B: a tape deck in his belly. One reel turns a bit too fast | `A1_Deck`, `A1_Reel_L`, `A1_Reel_R` | `MV_Knobs` |
| 2 | Fast forward: a huge pencil through one reel | `A2_Forearm_L`, `A2_Hand_L_Fist`, `A2_Hand_L_Point`, `A2_Pencil`, `A2_UpArm_L` | `MV_Forearm_L`, `MV_Hand_L_Open`, `MV_Hand_L_Point`, `MV_UpArm_L` |
| 3 | **Box set:** he holds his jacket open like a street seller. The lining is full of cassettes | `A3_Flap_L`, `A3_Flap_R`, `A3_Forearm_L`, `A3_Forearm_R`, `A3_Hand_L_Fist`, `A3_Hand_L_Point`, `A3_Hand_R_Fist`, `A3_Hand_R_Point`, `A3_Hand_R_Thumb`, `A3_Jacket`, `A3_Tape`, `A3_UpArm_L`, `A3_UpArm_R` | `A2_Forearm_L`, `A2_Hand_L_Fist`, `A2_Hand_L_Point`, `A2_UpArm_L`, `MV_Forearm_R`, `MV_Hand_R_Fist`, `MV_Hand_R_Point`, `MV_Hand_R_Thumb`, `MV_Jacket`, `MV_Tape`, `MV_UpArm_R` |
| 4 | In-car audio: furry dice on his arm and a car aerial out of his collar | `A4_Aerial`, `A4_Dice` | - |
| 5 | Podcast: a studio microphone on an arm | `A5_Boom`, `A5_Stand` | - |
| 6 | **Live on Air:** a mast with an ON AIR sign, and dishes for ears | `A6_Dish_L`, `A6_Dish_R`, `A6_Mast`, `A6_Sign`, `A6_SignLit` | `A4_Aerial` |
<!-- /audiobook -->

![Live on Air, with Livewire next to him](renders/on-air.jpg)

**The flip chart** has ten sheets, `MV_Sheet_Nobody` and one for each other tower, like `MV_Sheet_Kicker`. Show exactly one: the tower he's talking to.

## The sweatband

![The nine towers with their sweatbands](renders/bands.jpg)

`speaker-sweatband.glb` is one band for everybody. **Attach it to the part in the table and give it the position, rotation and scale from `sweatband.json`,** measured in that part's own space. Then it follows every nod and every recoil.

<!-- sweatband -->
| Tower | From tier | Goes on the part | Where | Position in that part |
|---|---|---|---|---|
| Riptide | built | `03 • Riptide nozzle [X]` | Around the back of the hose head | 0.00, 0.83, 0.02 |
| Riptide | `Pressure` 3 | `P3_Jaws` | Behind the jaws | 0.00, 0.75, 0.48 |
| Riptide | `Flood` 3 | `F3_Whale` | Behind the shark's eyes | 0.00, 1.36, 0.89 |
| Brain Freeze | built | `Core_Penguin_Yaw` | Around the bobble hat | 0.00, -0.03, 5.46 |
| Brain Freeze | `Blizzard` 6 | `Core_Penguin_Yaw` | Same, a bit higher | 0.00, 0.00, 5.61 |
| Gusto | built | `GF_Tilt` | Over both eyes on top of the fan | 0.00, -0.47, 8.49 |
| Livewire | built | `LW_Head` | Under the hair | 0.00, -0.05, 4.20 |
| Big Phony | built | `BP_Body` | Around the barrel under the hat | 0.00, -0.02, 11.28 |
| Big Phony | `Superstar` 6 | `BP_Body` | Around the head | 0.00, -0.45, 14.40 |
| Gurgle | built | `GU_Lid` | Under the crown, above the eyes | 0.00, -3.48, 3.68 |
| Gurgle | `Plughole` 6 | `GU_Lid` | Under the big crown | 0.00, -2.95, 3.91 |
| Gurgle | `SpinCycle` 3 | `C3_Lid_L` | Left twin | 0.00, -3.36, 3.63 |
| Gurgle | `SpinCycle` 3 | `C3_Lid_R` | Right twin, at the same time | -0.00, -3.36, 3.63 |
| Kicker | built | `KK_Head` | Forehead | 0.00, -0.02, 2.57 |
| Kicker | `StuntShow` 3 | `KK_Head` | Around the helmet | 0.00, 1.05, 2.78 |
| Glare | built | `GL_Pitch` | Around the lamp's roof | 0.00, -0.02, 2.46 |
| Glare | `Lookout` 3 | `GL_Pitch` | Around the cap | 0.00, -1.25, 3.78 |
| Glare | `Lookout` 6 | `GL_Pitch` | Around the mirror ball | 0.00, 0.27, 0.22 |
| Glare | `Searchlight` 6 | `GL_Pitch` | Around the hat | 0.00, -0.13, 3.80 |
| Whistler | built | `LP_Head` | Around the cap | 0.00, -0.22, 2.82 |
| Whistler | `BeachPatrol` 3 | `LP_Head` | Under the flames | 0.00, -0.30, 2.38 |
<!-- /sweatband -->

- **Gurgle's twins get two bands,** one on each head, at the same time.
- Some towers change their head with an upgrade. Then the line with that path and tier counts, from that tier on. Paths are named like in `data/towers.csv`.
- **Its own moves** are under `_moves` in `sweatband.json`: `on` (0.45 s, drops from above and snaps tight at 0.20), `off` (0.35 s, jumps away) and `stronger` (0.6 s, loops while somebody turns him all the way up, with drops of sweat flying off at 0.40). `lift` is in metres along the band's own Z, `wide` and `tall` multiply its scale.
- `speaker-sweat.glb` is one drop. The directions of eight of them are in the same place.
- **Merged towers have no place for the band yet.** The design wants Max to motivate them too.

## The cassette

![The cassette](renders/cassette.jpg)

`speaker-cassette.glb` is the one that flies and the one on your roof: 0.62 m wide, on a suction cup, with two reels that turn (`X_Cassette_Reel_L` and `_R`, on their own Y).

- **It leaves his hand** at the event `release` of `tape_throw`. The cassette in his hand is a part of the tower and disappears by itself. Start the flying one at `MV_Tape`, `B3_Tape`, `B6_Tape` or `A3_Tape`, whichever the tier shows.
- **On the buggy:** at (0, −0.32, 2.215) in the car's own axes, on the front of the surfboard. With three tapes, put the next ones 0.45 m behind each other. The weapons on the roof can be in the way, so try it with a full car.

## Moves

![Moves](renders/moves.jpg)

`moves.json` has every move as keys per part, 20 a second: position in metres, rotation as w, x, y, z and scale, all inside the part's parent. **Set the values as they are,** in Blender's axes. A part that isn't listed keeps its rest pose from `parts.json`. Skip parts that are hidden. The keys for all four sets of arms are in there, so every move works at every tier.

<!-- moves -->
| Move | Seconds | What happens | Events |
|---|---:|---|---|
| `idle` | 6.0 | Straightens his tie, checks his hair, gives a thumbs up. For a second, when nobody looks, he is very tired. Loops | - |
| `talk` | 3.0 | The cone moves with the words and one hand counts the points. Loops | - |
| `point` | 1.2 | YOU! The whole upper body points at one tower. Turn `MV_Torso` to it | `you` 0.42 |
| `flip` | 1.0 | Turns the sheet on the flip chart | `new_sheet_visible` 0.18 |
| `tape_throw` | 1.1 | Pulls a cassette out of his jacket and throws it | `show_tape` 0.26, `release` 0.50 |
| `keynote` (Big Talk 6) | 6.0 | Leans back, breathes in, and the cone goes wild while the needle climbs to MAX | `full_volume` 1.20, `over` 5.40 |
| `on_air` (Audiobook 6) | 1.6 | Finger on his ear, the sign lights up. The sign stays lit until you go back to `idle` | `sign_on` 0.55 |
| `knocked_out` | 4.0 | His battery runs down: slower, lower, and he stops in the middle of a word. Stays in the last pose | - |
| `revive` | 1.2 | Jumps up: "...IT!" | `it` 0.30 |
<!-- /moves -->

`flip` also has `sheet_out`, the way the old sheet leaves: show old and new together, move the old one, and hide it at the end.

**For code instead of keys:**

| Part | How it moves |
|---|---|
| `MV_Torso` | Z, up to 40° each way, on top of the move. This is how he turns to a tower or to your car. The cable, the pencil and the open jacket brush the flip chart a little on the way |
| `MV_Head` | Z, up to 30° more |
| `MV_Stage` | For somebody behind him, turn the whole tower. The stage is round |
| `MV_Eye_L`, `MV_Eye_R`, `B6_Eye_L`, `B6_Eye_R` | Turn freely around their center |
| `MV_Cone`, `B6_Cone` | Y, 0 to −0.3 m. Drive it with the loudness of his voice, if you like |
| `B6_Needle` | Turns on Y |

## Collision

Use only `speaker-tower-collision.glb`: `MV_Col_Stage` and `MV_Col_Body`. From Big Talk 5 on the body goes up 4 m with him. Nothing on him is a wall for shots of other towers.

## Triangles

<!-- triangles -->
| | Full | LOD1 | LOD2 |
|---|---:|---:|---:|
| As built | 47,968 | 19,178 | 6,777 |
| Heaviest mix, Big Talk 5 with Audiobook 2 | 85,528 | 34,194 | 11,979 |
| `X_Cassette` | 532 | 212 | 150 |
| `X_Cassette_Reel_L` | 288 | 114 | 150 |
| `X_Cassette_Reel_R` | 288 | 114 | 150 |
| `X_Band` | 528 | 210 | 150 |
| `X_Sweat` | 140 | 60 | 140 |
<!-- /triangles -->

The two lighter versions have the same part names with `_LOD1` or `_LOD2` at the end, and the same pivots.

![Full, lighter and lightest](renders/levels.jpg)

## What the game needs from this

- The parts per tier, the raised legs, one sheet and one set of hands at a time.
- The band on the part from the table, and the cassette on the car.
- `idle` most of the time, `talk` when something changes or you're close, `point` when a tower gets its band, `flip` when he looks at another tower.
- **F1:** the page **Max Volume** from the design. For the looks I'd add: every move as a button, which sheet shows, the band on all towers at once, and the size of the cassette on the roof.
- Icon rules in `art/icons`: he isn't in `NEWER` in `source/towers.py` yet.
- **His voice** needs the events `you`, `new_sheet_visible`, `show_tape`, `release`, `full_volume`, `over`, `sign_on` and `it`, and the snap of the band.

## What I made up or changed

- He's a hi-fi with a face of speaker cloth, sideburns included, a paisley tie, and a name tag that says HELLO, YOU ARE GREAT.
- **Podcast's microphone hangs beside his mouth,** so the mouth stays visible.
- **The flip chart stands with one leg on the ground,** beside the stage, so he can turn without knocking it over.
- **The mast of Live on Air** hangs on his upper body and turns with it.
- The two dishes take the place of his headset's ear cups.
- A second plate-sized book leans on the stack so that you can read the title.

## Known limits

- **Not tested in Unreal.** Everything below was checked in Blender only.
- In `tape_throw` a hand reaches 9.7 m from the middle, and 10.6 m with the power suit. The design says 9 m at most. Standing still he stays inside.
- **At Maximum Volume the cone covers half his face.** From below you see the eyes and the hair, and the dial is mostly behind his head.
- From the side, the books hide a part of the flip chart from Big Talk 5 on.
- On Glare and Gurgle the brows cover some of the band.
- At Podcast he wears the foam ball like a clown's nose from some directions.
- I looked at him next to Kicker, Riptide, Whistler and Livewire, and not next to every other tower.

## What was checked

- All GLB files imported into Blender again: names, parents, pivots, triangles and collision shapes match `parts.json`.
- Every move in seven mixes: how high, how far from the middle, and that every loop closes.
- The band on all nine towers, in every tier that changes a head.

## Rebuild

From `source`, with Blender as a Python module (`pip install bpy==5.3.1 pillow numpy`). No graphics card needed. `GPU=1` uses one for the pictures.

```sh
python paint.py                    # both maps. They aren't in Git, the .blend has them packed
python save.py                     # the .blend, parts.json, moves.json
python band.py                     # sweatband.json, from the nine finished towers
python export.py                   # the GLBs
python verify.py blend             # also glb, lod1, lod2, collision, extras, moves
python icon.py shot && python icon.py
python studio.py face 1600         # close-ups, names as in the file
python shots.py bands              # also path-talk, path-book, moves
PCT=100 SPP=32 python coast.py action    # also seat, keynote, on-air
python pictures.py                 # small JPGs for renders/
python readme.py                   # the tables above
```

The scripts read the nine other towers, `hero-buggy`, `surfers`, `map-coast`, `icons` and `screens`, and never change them. Before committing: `python ../../privacy.py clean ../speaker-tower.blend`

Everything is our own work, made in Blender from code. No downloaded models, no generated images.
