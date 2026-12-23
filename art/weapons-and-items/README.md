# Wipeout Buggy · Weapons, pickups and race items

| File | What is inside |
|---|---|
| `weapons.blend` / `weapons.glb` | The six car weapons and the part each one bolts onto the buggy |
| `items.blend` / `items.glb` | XP drops, loot box, race item box and the four race items. The blend also holds the small models behind the effect icons |
| `icons/` | 16 icons, 512 × 512 PNG, transparent |
| `renders/` | Five stills, 1600 × 1000 |
| `source/` | Scripts and texture maps that build everything |

One unit is one metre, Z is up and everything faces −Y, the same as the buggy. The GLBs use the standard glTF axes: Y up, forward is +Z. Each piece sits under its own root empty. The roots are spread out in a row for inspection, so set the root position when spawning.

## Weapons

| Weapon | In the world | Triangles | On the car | Triangles |
|---|---|---:|---|---:|
| Personal wave | `Wave_L` + `Wave_R` | 9,502 | `WaveTap_L`, `WaveTap_R`: giant bath taps | 4,512 |
| Shark pack | `Shark_Mesh` | 2,404 | `ChumBucket` | 1,130 |
| | `Shark_Ripple`, the splash ring around it | 1,110 | | |
| Beach ball | `BeachBall_Ball` | 668 | `BeachBlaster`: air pump | 1,912 |
| Coconut mortar | `Coconut_Bomb` | 1,652 | `Mortar` | 2,062 |
| | `Coconut_Target` 896, `Coconut_Halves` 448 | | | |
| Rubber duck army | `Duck` | 2,688 | `DuckDispenser`: gumball machine | 2,900 |
| Boomerang surfboard | `Boomerang` | 1,208 | `Catcher`: glove on a spring | 1,684 |

All six car parts fit on the buggy together. Positions are in the buggy's own space, in Blender axes, and are also in the blend as `Spot_*` empties:

| Part | X | Y | Z | Where |
|---|---:|---:|---:|---|
| `WaveTap_L` / `WaveTap_R` | ±1.12 | 0.02 | 0.72 | Sills |
| `ChumBucket` | 0 | 1.98 | 0.44 | Tow hitch, turned 180° |
| `BeachBlaster` | 0 | −0.42 | 2.13 | Roof, front |
| `Mortar` | 0.93 | 1.02 | 1.31 | Left rear fender |
| `DuckDispenser` | −0.93 | 1.02 | 1.31 | Right rear fender |
| `Catcher` | 0 | 1.00 | 2.24 | Roof, rear |

- **Personal wave.** It is about 9 m across and 2.1 m high. Its origin is the buggy's origin, so attach it at zero. `RideSpot_L1–3` and `RideSpot_R1–3` mark where surfers stand on the crest. In the water texture, U runs along the crest, so scrolling U makes the water flow. The two halves mirror each other and meet at the nose.
- **Shark.** The origin is at ground level. Sinking the root below the ground makes it dive.
- **Beach ball.** The origin is its centre and it is 1 m across. Scale it up with every hit. The render shows 2.7×.
- **Mortar.** Turn `Mortar_Turntable` about Z to aim and `Mortar_Barrel` about X to raise it.

## Pickups and race items

| Piece | Triangles | Size |
|---|---:|---|
| `XP_Small` | 160 | 0.5 m |
| `XP_Large` (star + ring) | 976 | 1.5 m |
| Loot box (chest + shades + bubbles) | 9,842 | 1.7 m wide |
| Race item box (frame + panels + question mark) | 2,624 | 1.4 m |
| `ItemBox_Corner`, a loose corner for the burst, used 8 times | 432 | |
| Water balloon | 1,612 | 0.8 m wide |
| `WaterBalloon_Scrap` | 76 | |
| Banana board | 2,536 | 1.9 m long |
| Mini wave | 4,582 | 2.4 m wide |
| Seagull thief + swag bag | 3,442 | About 3 m wingspan |

- **XP** is violet because nothing else on the coast map is. Small is a plain star. Large has a gold ring, so the two differ in outline too.
- **Loot box.** `Prize_Spot_1–3` are attached to the three bubbles. Put the three offered weapons there, at about 0.8 m or smaller. The shades are a separate mesh on their own bone. Always play a clip on the chest: its unposed state has the tongue out and all three bubbles showing.
- **Race item box.** Keep `ItemBox_Question` facing the camera, or it reads backwards from behind. When a car hits the box, hide the frame and panels and throw eight `ItemBox_Corner` copies.
- **Seagull.** `Seagull_Swag` is a separate mesh, so it can stay hidden until something is stolen.

## What moves

24 fps. Loops end on a copy of their first frame.

| Clip | Length | Type | What happens |
|---|---:|---|---|
| `Wave_Roll` | 24 | Loop, two morph targets | A swell travels along the wave |
| `Shark_Swim` | 24 | Loop, 9 bones | Tail beat, head sway |
| `Shark_Bite` | 30 | Once | Leaps, opens wide, snaps shut, dives |
| `Boomerang_Spin` | 12 | Loop | One full turn |
| `Duck_March` | 16 | Loop | Waddle and hop |
| `Mortar_Fire`, `Pump`, `Catcher_Throw` | 16, 12, 16 | Once per shot | Recoil, pump stroke, throw |
| `XP_Spin`, `XP_Large_Spin` | 36, 48 | Loop | Spin and bob |
| `Loot_Idle` | 48 | Loop, 12 bones | Breathes and clacks its lid |
| `Loot_Open` | 61 | Once | Shakes, squashes, bursts open, shades fly off, tongue rolls out, three bubbles rise |
| `Loot_Open_Hold` | 36 | Loop | Waits for the player to choose |
| `ItemBox_Float`, `Balloon_Wobble`, `MiniWave_Bounce` | 60, 16, 20 | Loop | Float, wobble, bounce |
| `Gull_Fly` | 20 | Loop, 14 bones | Flap |
| `Gull_Grab` | 24 | Once | Swoop with feet forward |

The pieces without bones move as whole objects. For crowds of ducks or XP in Unreal, drive that motion from the material or code instead of playing clips. In Blender, unmute one track at a time in the NLA Editor.

## Materials

Four materials share two 2048 maps, plus one 1024 water map, all packed: `M_Arsenal_Paint`, `M_Arsenal_Glow` (emissive), `M_Arsenal_Glass` (translucent) and `M_Arsenal_Water`. In the ORM map, green is roughness and blue is metallic.

## Only in the renders

Splashes, droplets, explosions, light rays, sparks, trails, crowds and scenery are staging and are not in the GLBs. Surfer riding poses were made for the stills, so the game still needs a ride animation for the surfers.

## Checks

`source/verify.py` reopens both blends and GLBs. It checks triangle limits, packed images, UVs, skin weights, loop seams and mesh sizes, and compares exported poses with the originals. Both files passed. **Import into Unreal has not been tested.** No collision shapes or LODs are included.

## Rebuild

From `source/`, with Blender 5.3.1 and a Python that has Pillow and NumPy:

```sh
python paint.py
SET=weapons blender -b --factory-startup -P package.py
SET=items blender -b --factory-startup -P package.py
SET=weapons blender -b --factory-startup -P verify.py
SET=items blender -b --factory-startup -P verify.py
PY=python ./render_all.sh
blender -b --factory-startup -P icons.py && OUT=renders python finish_icons.py
```

Run renders one at a time on a 16 GB Mac. Two together ran out of graphics memory. The stills read the sibling art folders and never write to them. No downloaded models or generated images were used.
