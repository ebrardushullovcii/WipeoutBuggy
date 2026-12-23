# Wipeout Buggy · The two bosses of Redwater

**Captain Gorgeous**, the kite captain, is the boss halfway. **Pony Joanie on Princess**, the shark rider, is the boss on the last wave.

One unit is one metre, Z is up and **forward is −Y**. Origins are on the ground. In the GLB, up is +Y and forward is +Z. Textures are packed.

**Damage steps** work like on the coast: a mesh belongs to a step when that digit is in its `S` code. `SR_S012_LOD0` shows in steps 0, 1 and 2. Show one step at a time. That is 4 to 6 meshes, all on one skeleton with one material.

**Light versions** are separate files with the same skeleton and mesh names, ending in `LOD1` and `LOD2`. They have no clips and no pictures. Give them the material of the full model. Good distances to start with are 35 m and 80 m. That is an estimate, not measured in Unreal.

GLB files are not in Git. The commands at the end write them.

## Shark rider: Pony Joanie and Princess

![She swims up the road](renders/shark-rider.jpg)

![Up close](renders/shark-rider-face.jpg)

Joanie is the proudest rider in the desert. Princess is a pony: she has the ears, the yarn mane, the horseshoes, and it says so on her blanket. Everybody else can see the teeth.

| | |
|---|---|
| Files | `shark-rider.blend`, `.glb`, `-lod1.glb`, `-lod2.glb` |
| Size, W × L × H above the sand | 10.8 × 20.0 × 9.1 m |
| Triangles in steps 0 / 1 / 2 / 3 | 58,046 / 56,370 / 53,680 / 46,686 |
| Light versions, step 0 | 24,370 and 7,490 |
| Skeleton | `SR_Rig`, 40 bones, at most 4 influences per vertex |
| Textures | one 4096 colour, 2048 roughness/metal and 2048 normal map, one material |
| Weak, always hot pink | gills on both sides, gums when she opens her mouth |

**She swims, she doesn't walk.** The ground is z = 0 and her belly is always below it.

### Damage steps

| Step | What is left of the disguise | Blanket |
|---|---|---|
| 0 Healthy | Everything | PONY |
| 1 Damaged | Thinner mane, plasters, a tooth gone | PONY!! |
| 2 Critical | One ear, a lump, loose wool, hardly any mane | PONY? |
| 3 Beaten | Nothing. Joanie holds the ears | SHARK |

### Clips, 30 fps

| Clip | Frames | What the player sees |
|---|---:|---|
| Entrance | 110 | Leaps 18 m high out of the sand, crashes down at frame 48, rears like a show horse while Joanie waves. Start `Bulge_Burst` 15 frames before it, then both break the ground together |
| Swim | 40, loop | 4.8 m per loop, so 3.6 m/s at normal speed |
| Dive | 36 | Hops, goes down nose first, Joanie holds her hat. **Her body is under from frame 26**, the tail from frame 35. Then hide her |
| Pop | 72 | Comes up beside a tower. **Warning, frames 1–30:** she is still below, play `Bulge_Burst` from the same moment. **Hit, frame 38.** Falls forward and swims on |
| Bite | 66 | Exactly her 2.2 s attack. **Warning, frames 1–27:** rears up, mouth wide open. **Hit, frame 32**, up to 10.5 m in front of the root. Then she shakes what she caught |
| Stunned | 60, loop | Spiral eyes, Joanie kicks and pulls |
| Wipeout | 170 | Falls flat at frame 41. **Switch to step 3 at frame 41.** The ears sail into Joanie's hands, she looks at them, at Princess, at them again, understands, and faints |

### Under the ground

Three small models that share one 2048 picture. Their sand is the colour of Redwater's dunes; tint the material on other maps.

| File | Triangles, near / far | Clips |
|---|---|---|
| `shark-fin` | 4,390 / 1,200 | `Fin_Run` 24 loop, `Fin_Rise` 18, `Fin_Sink` 18 |
| `sand-bulge` | 2,362 / 1,100 | `Bulge` 30 is the warning, `Burst` 50 follows, `Bulge_Burst` 80 is both |
| `sand-wake` | 2,540 / 500 | `Wake` 40 loop, the bow wave around her. Same root and speed as `Swim` |

1. `Dive`. At frame 24 start `Fin_Rise` on `shark-fin` at the same place, then `Fin_Run`. Only this piece moves under the ground: pony ears, a hat with a snorkel, a waving hand and a fin 6.6 m high.
2. A step before the tower: `Fin_Sink`, and `Bulge_Burst` where she will come up. Leave about 11 m between that spot and the tower's middle and turn her towards it.
3. `Pop` starts together with `Bulge_Burst`. Both break the ground at about frame 31.

## Kite captain: Captain Gorgeous

![He comes down over the road](renders/kite-captain.jpg)

![Up close](renders/kite-captain-face.jpg)

He commands the kite surfers, and like all of them he hangs from a manta ray by his own underpants. He is the only one who thinks it looks good. He stands on his comb and never puts the mirror down.

| | |
|---|---|
| Files | `kite-captain.blend`, `.glb`, `-lod1.glb`, `-lod2.glb` |
| Size, W × L × H | 12.6 × 12.6 × 12.2 m with the manta. He alone is 5.9 m tall |
| Triangles in steps 0 / 1 / 2 / 3 | 43,184 / 43,650 / 44,700 / 44,544 |
| Light versions, step 0 | 18,126 and 5,630 |
| Skeleton | `KC_Rig`, 45 bones, at most 4 influences per vertex |
| Textures | one 4096 colour, 2048 roughness/metal and 2048 normal map, one material |
| Weak, always hot pink | the underpants with the hearts, stretched from his back to the knot |

### Damage steps

| Step | What the player sees |
|---|---|
| 0 Healthy | Perfect |
| 1 Damaged | Cracked mirror, two teeth missing in the comb, plasters on the manta, one strand of hair out of place |
| 2 Critical | The hair sits crooked, and you can see the tape. Patched underpants, more plasters, half a comb |
| 3 Beaten | The elastic snaps. The underpants are on his head and the hair is gone |

### Clips, 30 fps

In the air the game sets the height of the root. On the ground the root is on the ground.

| Clip | Frames | Where | What the player sees |
|---|---:|---|---|
| Entrance | 110 | air | Comes down out of the sun, turns once for the audience, one hand through the hair, winks |
| Fly | 48, loop | air | Hovers and admires himself |
| Dash | 24, loop | air | On to the next road, flat out, one fist first |
| Swoop | 72 | air | **Warning, frames 1–35:** he does his hair in the mirror while the manta climbs. **Hit, frame 44**, comb first |
| Fall | 20, loop | air | After a jump hit or in the fan's wind: the manta folds up. Lower the root to the ground meanwhile |
| Crash | 44 | ground | **Touches down on frame 6.** The manta lands behind him, the elastic sits him down |
| Down_Loop | 60, loop | ground | Runs as fast as he can. The elastic wins. **This is the moment to hit him** |
| Take_Off | 50 | ground, then air | The manta goes first, he follows on the elastic. Ends exactly in `Fly` with the root on the ground, so raise the root afterwards |
| Wipeout | 196 | ground | Starts in the air at 4.5 m by itself. **Switch to step 3 at frame 59**, when the elastic snaps |

The 7 s on the ground from `boss_moves.csv`: `Crash` 1.5 s, `Down_Loop` two times 2 s, `Take_Off` 1.7 s.

**His shadow** is the warning before the swoop: the manta casts a big one, so keep his shadow on at every distance, or put a dark blob under him.

**From above** the portrait on the manta's back tells him apart from his kite surfers.

## For the game's code

| | Shark rider | Kite captain |
|---|---|---|
| Name in `enemies.csv` | `SharkRider` | `KiteCaptain` |
| Basic loop | `Swim`, 3.6 m/s at normal speed | `Fly`, any speed |
| Attack | `Bite`, 66 frames, hit on 32 | `Swoop`, 72 frames, hit on 44 |
| Special move | `Dive`, `shark-fin`, `Bulge_Burst` with `Pop` | `Dash` to another road. `Fall`, `Crash`, `Down_Loop`, `Take_Off` when a fan or a jump brings him down |
| Usual height of the root | the ground | 4.3 m above it |
| Shapes to hit | a capsule from nose to tail, 2.6 m radius, and one for Joanie | a capsule for him, a flat box 11 × 4 × 1 m for the manta |
| Beaten | `Wipeout`, step 3 from frame 41 | `Wipeout`, step 3 from frame 59, root on the ground from its first frame |

Clips hide things by scaling their bones to 0.001: spiral eyes, loose ears, his two mouths and the underpants on his head. So always have a clip playing.

## Do they fit the map?

Measured on Redwater along all four roads, every 2 m, with every point of `Swim` and `Fly`.

| Road | Shark rider, nearest solid thing | Kite captain at 4.5 m |
|---|---:|---:|
| 1 Salt Flats | 5.7 m | 3.4 m |
| 2 Kiln Bend | 5.6 m | 3.3 m |
| 3 Old Mine | 6.4 m | 4.6 m |
| 4 North Rim | 2.8 m | 3.5 m |

- The tightest places for the captain are at the tank, at the end of the roads.
- On sharp dune crests up to 1.1 m of the shark's sides goes into the sand. She lives there, so it looks right.
- The shortcut through the mine was not measured. Keep both bosses on the road.

## Checks

`redwater_check.py` opens every .blend, imports every .glb into an empty scene and compares triangles, bones, clips and poses. It also checks that the clips move, that loops close and that at most four bones move a point. All five files pass, and so do their light versions. **Import into Unreal has not been tried.** Sand, crowd and camera in the pictures are staging, except for the three sand models.

## Rebuild

From this folder, one after the other:

```sh
python source/pony_decals.py && python source/kite_decals.py
./source/run.sh shark.py && ./source/run.sh redwater.py shark bake && ./source/run.sh redwater.py shark rig
./source/run.sh shark_sand.py
./source/run.sh kite.py && ./source/run.sh redwater.py kite bake && ./source/run.sh redwater.py kite rig
./source/run.sh redwater_check.py shark-rider shark-fin sand-bulge sand-wake kite-captain
./source/run.sh redwater_fit.py shark-rider Swim && ./source/run.sh redwater_fit.py kite-captain Fly 4.5
./source/run.sh redwater_shots.py 100 64 work/final driver face        # more scenes: joanie fin pop damage wipeout above
./source/run.sh redwater_shots.py 100 64 work/final k_driver k_face    # more scenes: k_swoop k_down k_damage k_wipeout k_above lineup
```

`tools.py` has the shared helpers. The pictures find open, sunny places on the map by themselves, so they survive changes to Redwater. No downloaded models or generated images were used.
