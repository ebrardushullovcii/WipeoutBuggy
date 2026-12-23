# Wipeout Buggy · The Tank Chasers

Three classes, seven starting slots. Each Blender file and its matching GLB include every colourway for that class. Each slot has a complete, independent rider and vehicle.

| Class | Files | Slot | Distinguishing gear | Triangles with rider |
|---|---|---|---|---:|
| Light | dart.blend / dart.glb | Ria 07 | Ginger ponytail, plumeria, twin scuba jets | 25,718 |
| Light | dart.blend / dart.glb | Lime 17 | Headphones, extra fins, chartreuse deck | 26,182 |
| Light | dart.blend / dart.glb | Plum 27 | Goggles, blonde ponytail, purple rails | 25,930 |
| All-rounder | float.blend / float.glb | Jett 44 | Backwards cap, pink crested flamingo | 29,628 |
| All-rounder | float.blend / float.glb | Soda 48 | Headband, headphones, orange flower float | 31,030 |
| Heavy | tug.blend / tug.glb | Tug 90 | Ribbed watch cap, white whiskers, red shark boat | 33,130 |
| Heavy | tug.blend / tug.glb | Squall 99 | Swept hair, gold headband, high exhausts, blue shark boat | 33,116 |

The Dart doubles as the car hunter. Look for two low jets and a long ponytail. The Float carries a propeller and wings on a foam cooler. The Tug has a tubular ram with tow hooks, tall paddles, a striped buoy and wide tyres. Use the paddle tips for visual clearance only.

## Placement

Blender uses metres, +Z up, −Y forward. GLB uses standard glTF Y up, +Z forward. The top-level `*_Grid` nodes are offset side by side for inspection. Choose a single grid node and set its position and orientation to the spawn transform. Each origin is on the road at the middle of the wheelbase. Both `*_Ride` and `*_Rider` are direct children, with coincident local origins. Keep the whole skeleton and its skinned `*_Surfer` mesh together. Import the hierarchy when using GLB.

| Vehicle | Length | Width including decorative gear | Wheelbase | Wheel centre spacing | Wheel radius |
|---|---:|---:|---:|---:|---:|
| Dart | 2.94 m | 1.49 m | 1.638 m | 0.936 m | 0.202 m |
| Float | 3.59 m | 2.33 m | 1.494 m | 1.832 m | 0.320 m |
| Tug | 3.56 m | 3.00–3.10 m | 1.856 m | 2.310 m | 0.490 m |

These are vehicle mesh bounds, excluding the rider. Use a smaller collision envelope around each hull and wheel set. The floating toys, fins, paddles and rider can overhang it. Wheel origins are at axle centres. In Blender rotate each `*_Wheel_*` about local X for rolling and steer the fronts about Z. The Float propeller spins on local Y. The seated riders' tillers pivot at the middle of the handlebar. Vehicle motion is left to the game.

## Animation and ejection

Each rider has a 20-bone skeleton with a common naming scheme and class-specific bind pose. Each vertex has one or two normalized influences. Use the clips belonging to that rider. In Blender select the rider armature and open the NLA Editor.

- **RideLoop** runs from frame 1 through 49 at 24 fps. Frame 49 repeats the first pose. The 2 s loop includes weight shifts, counter-lean, head turns and bumps. Start duplicates at different phases. The stance is baked onto bones, including grip and foot positioning.
- **Wipeout** is a held, splayed pose, frames 1–9. Mute the RideLoop track and unmute Wipeout. Both clips start at time zero in GLB.
- To eject, detach the Rider subtree with its world transform preserved and switch to Wipeout. Animate or simulate its trajectory independently of Ride. In Blender, use Clear Parent and Keep Transformation on the armature. Its origin remains at the former ground point. For a tumble about the hips, use a pivot at the pelvis and preserve the armature offset.

The splash, balloon, comic stars, course and player in the stills are staging. Wipeout is a pose without flight or ragdoll simulation. No game collision, AI, suspension, particle system or LOD assets are included. Blender and GLB checks have run locally. Unreal import and handling still need an in-engine test.

## Art and rebuilding

Each pair shares one UV material with embedded 2048 × 1216 base colour and roughness/metallic atlases. Green is roughness and blue is metallic. The red channel is neutral. The eye texture, facial construction and geometry helpers come from the original surfers. The new paint, costumes, silhouettes, animation and vehicles are built here. The beach stage comes from the sibling hero buggy file. The bridge, car and seated Nana in the race and chase shots come from the coast scene.

The supplied assets open independently. From this directory run `zsh source/rebuild.zsh` with Blender 5.3.1 on PATH to regenerate models, run checks, then render the five 1600 × 1000 stills. It overwrites outputs in this folder. Use `STILLS=0` to skip rendering. Rebuilding the pictures requires the sibling hero-buggy and map-coast folders, including the coast height grid. The included maps are sufficient for a normal rebuild. To repaint, set `REPAINT=1` and point `PYTHON` to Python with Pillow and NumPy. Repainting also needs the sibling surfers eye map and the macOS supplemental Arial Black and Impact fonts.

`zsh source/run.zsh check` verifies packed images, meshes, skin weights, wheel contact and loop endpoints, compares exported poses, reports planted limb drift above 3 mm and reimports all three GLBs. It detaches and moves each armature, switches to its wipeout, and checks that the vehicle stays put. Run `zsh source/run.zsh wheels` to test each wheel against its hull at 15° rotation increments. Logs go into work. The reference files are read only.

## Renders

- [Scale lineup](renders/lineup.png)
- [Seven variants](renders/variations.png)
- [Chase camera](renders/behind.png)
- [Bridge fight](renders/race.png)
- [Flamingo wipeout](renders/wipeout.png)
