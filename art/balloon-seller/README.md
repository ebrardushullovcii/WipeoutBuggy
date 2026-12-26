# Wipeout Buggy · The balloon seller

He hasn't sold a single balloon today. That is why he has so many, and why he is in the air. Each hit pops only one. On the crowd's own body and 21 bones, for all three maps. One unit is one metre, Z is up, everything faces −Y, **30 fps like the crowd**. No downloaded models or generated images were used.

![The third balloon just burst. Behind him two more, one with only a single balloon left](renders/pop.jpg)
![From eight balloons to none](renders/one-by-one.jpg)

![The braces stay on his chest: flying from the front and from behind, with one balloon left, kicking, and sitting on the road](renders/braces.jpg)

A short film of the whole way down: [renders/one-by-one.mp4](renders/one-by-one.mp4)

## The jokes

- **The sign says NOT FOR SALE. I NEED THESE.** Under it you can still read BALLOONS $2, crossed out.
- **The balloons are on sale.** −50%, −70%, −90%, FREE.
- **His trousers are pulled up as far as they go.** His braces run over his shoulders and cross behind him. Until 26 December they ran past his face up to his fists, and in the game that looked like a mistake. The pictures here that show him close up still have the old braces.
- **A moth lives in his money pouch.** Nothing else does.
- **With one balloon left** he holds on with one hand and holds his hat with the other.
- **In the end he sits on the road,** his hat comes down after him and lands on his head, and he shrugs: sold out.

## Tell him apart

| Map | Balloons | He |
|---|---|---|
| Coast | Round ones in pink, yellow, turquoise and white | Straw boater, red and white stripes, bow tie, striped socks |
| Desert | Balloon animals: dogs, giraffes, a cactus with a flower, and a green one that didn't work out | Cowboy hat with a star, blue trousers, boots |
| Dam | Blown-up washing-up gloves in pink, yellow and light blue | A washing-up bowl as a hat, a sponge as a bow tie, an apron that says DISHES, rubber boots |

**Draw him 1.1 times as big**, like the crowd. Before that he is 5.5 m high from his shoes to the highest balloon and 2.7 m wide. In the crowd picture they float 24, 38 and 50 m from the camera, above about 80 surfers.

![About 80 surfers, three sellers above them](renders/crowd.jpg)
![Redwater](renders/desert.jpg)
![The dam](renders/dam.jpg)
![Coast, desert, dam](renders/three-looks.jpg)

## Files

| File | What is in it |
|---|---|
| `balloon-seller.blend` | Coast. All meshes below and all eight clips |
| `balloon-seller-desert.blend`, `balloon-seller-dam.blend` | The same names, bones and clips, other clothes and other balloons |
| `icons/balloon-seller.png` | 512 × 512, transparent, with the edge of the other enemies. The strings are shorter there, so that you can see his face |

| Mesh | What it is |
|---|---|
| `surfer-seller_LOD0` to `_LOD3` | He, without his hat |
| `seller-hat_LOD0` to `_LOD3` | The hat on his head |
| `seller-hat-loose_LOD0` to `_LOD3` | The same hat on the bone `board`, only for `Float_Fall` and `Float_Land` |
| `seller-sign_LOD0` to `_LOD3` | The sign. It hangs on balloon 8, so it stays until the end |
| `balloon_1` to `balloon_8`, each `_LOD0` to `_LOD3` | One balloon with its string each, on the bone `board` |
| `balloon_pop_1` to `balloon_pop_8`, each `_LOD0` and `_LOD1` | Torn pieces in the colour of that balloon, no skeleton. The origin is the middle of the balloon |

| Triangles | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---:|---:|---:|---:|
| Budget | 14,000 | 5,000 | 1,700 | 670 |
| With hat, sign and eight balloons, coast | 13,383 | 4,894 | 1,700 | 662 |
| The same, desert | 13,901 | 4,936 | 1,700 | 652 |
| The same, dam | 13,945 | 4,741 | 1,689 | 604 |
| One `balloon_pop` | 240 | 84 | | |

Each file has one material with one 2048 colour picture and one 2048 roughness/metal picture.

## For the game

| Clip | Frames | When |
|---|---:|---|
| `Float_Fly` | 61, loop | His run. He dangles and pedals |
| `Float_Pop` | 25 | A balloon bursts **on frame 1**. A jolt, he drops, looks up and counts. Begins and ends on frame 1 of `Float_Fly` |
| `Float_Last` | 31 | Instead of `Float_Pop` when balloon 7 bursts. Ends on frame 1 of `Float_One` |
| `Float_One` | 61, loop | With one balloon left |
| `Float_Kick` | 41 | His attack. Both shoes **hit on frame 17** |
| `Float_Fall` | 16, loop | No balloon left, until he touches the road |
| `Float_Land` | 85 | Lands on his seat **on frame 5**, the hat is back on his head on frame 47, then he shrugs |
| `Float_Run` | 13, loop | Pulled down by the fan or a jump: he runs on tiptoe and still holds on |

**When to show what**

- **Pop them in order, from `balloon_1` to `balloon_8`.** The places are chosen so that the bunch looks right at every number. Hide the balloon and show `balloon_pop_N` where its middle was, scaled up and falling for about 8 frames. In the rest pose the middles are in `middle_1` to `middle_8`, custom properties on the skeleton. They move with the bone `board`.
- **If the next hit comes before `Float_Pop` is over** (it can after 0.15 s), start `Float_Pop` again with a short blend.
- **`Float_Fall` and `Float_Land`:** hide `seller-hat` and `seller-sign`, show `seller-hat-loose`.
- **Height.** The clips stay in place, his shoes are near zero. The game lifts him. A suggestion: 4 m with eight balloons and about 0.35 m lower for each one that is gone. `Float_Pop` drops him by up to 35 cm and brings him back up, so let him sink during the clip. `Float_Last` drops him 34 cm the same way.
- **`Float_Kick` only reaches the tank when he is low.** His shoes hit about 1.2 m above his own zero and 0.95 m in front of him.
- **When gulls or a burglar take the bone `board`,** all balloons and the sign go with it. Then he falls, as in the plan.
- **On the ground without balloons** the crowd's own clips play on him, from `Run` to the wipeouts.

**For the F1 menu**, on the page with the enemies: a button "Balloon seller here", a button "Pop one balloon", one line each for the height with eight balloons (4 m), how much he sinks for each (0.35 m) and how fast he floats (2.6 m/s), and a button for each clip.

**Many parts.** With all eight balloons, one seller is 11 skinned meshes. If that costs too much when several fly at once, the eight balloons can become one mesh that hides them by vertex colour or by shrinking.

## Checked

- Every GLB was loaded again on all three maps: meshes, bones, weights and poses match the .blend, and the loops close.
- The clips fit together without a jump where the table says so.
- His hands stay on the strings, at most 6 cm off, in every frame of every clip in which he holds them.
- The skeleton is the same as the crowd's, bone for bone.
- The crowd's `Run`, `Idle`, `Hit`, `Attack` and one wipeout were looked at on him.
- **Not tested in Unreal.**

## Known limits

- **LOD3 of the animals and gloves is very simple.** With eight of them in 670 triangles, a dog is four spikes. It is only for far away.
- The balloons are stiff. They swing as one bunch, and the gloves wave together, not one by one.
- The strings are straight and don't bend.
- The braces run straight from his shoulders to his fists. When he lowers his arms on the ground they stay tight.
- The money pouch has corners when you look from very close.
- The face is fixed, so he shows his teeth even when he shrugs.

## Pictures

| | |
|---|---|
| ![Face](renders/face.jpg) | ![The moth](renders/moth.jpg) |
| ![From behind](renders/behind.jpg) | ![The bunch and the sign](renders/bunch.jpg) |
| ![The last one](renders/last-one.jpg) | ![He kicks](renders/kick.jpg) |
| ![The animals](renders/desert-animals.jpg) | ![In the desert](renders/desert-close.jpg) |
| ![The gloves](renders/dam-gloves.jpg) | ![At the dam](renders/dam-close.jpg) |

![He lands, and his hat comes after him](renders/landing.jpg)

## Rebuild

From `source/`, with Python 3.13 and `bpy` 5.3.1, Pillow and NumPy. In Blender, use `blender -b -P <script> --` instead of `python <script> --`. GLBs are not in git.

```sh
python paint_seller.py             # the pictures in maps/
python build.py -- coast           # or desert, dam: .blend and .glb
python check.py -- coast           # or desert, dam
python close.py -- face 100 32     # close-ups, the list is in the file
python shot.py -- pop 100 32       # or crowd: on the coast map
python shot_away.py -- dam 100 32  # or desert: on that map, with its crowd
python close.py -- icon 100 32 && python icon.py
python close.py -- film 66 5 0 2   # every second frame of the film, into work/film. ffmpeg joins them at 15 a second
```

`seller.py` has him, the hat, the sign and the balloons, `moves.py` the movements, `regions.py` the colours, and `view.py` draws a quick look. The scripts read the crowd, the maps and the building kit of `../new-enemies` and never change them.
