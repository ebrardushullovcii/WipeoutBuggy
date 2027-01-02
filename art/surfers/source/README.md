# Wipeout Buggy · Surfers

Open either Blender file and press Space to play its in-place march. Each file opens in material preview. Toggle overlays to see the rig. The root sits at ground level between the feet. One Blender unit equals one meter and the characters face −Y.

| Asset | Triangles | March at 24 fps | Approximate forward speed |
| --- | ---: | --- | ---: |
| Surfer | 10,988 + 872 for the board | 20 frames plus a matching endpoint | 1.02 m/s |
| Tower breaker | 23,356 | 28 frames plus a matching endpoint | 0.85 m/s |

Both characters use the same 20-bone hierarchy. Each has a root, pelvis, spine, chest, neck, head, and left and right clavicle, upper arm, forearm, hand, thigh, calf and foot bones. The surfer’s board is a separate mesh weighted to hand.L. The faces and finger poses are fixed. The walk cycles have no root translation. Skip the duplicate last frame when looping discrete frames.

The Blender masters contain the individual painted textures and procedural surface details. Each GLB uses one shared material per character with embedded 2048 × 2048 color and roughness/metallic atlases. The GLBs omit Blender’s procedural micro-bump. Both GLBs were reimported into Blender and checked for animation, scale, ground contact and texture assignment. Unreal import and retargeting remain untested.

## Optional rebuild

The finished assets are self-contained. To regenerate them from source, run `source/rebuild.zsh` with Blender 5.3.1 on PATH and Python 3 with Pillow and NumPy. It overwrites both masters and exports. The default uses the supplied paintings. Set `REPAINT=1` to redraw them with the open fonts in `art/lettering.py` and Impact fonts. Set `STILLS=1` to also render the five images with the sibling astra-buggy Blender scene. The scripts open that scene read-only.
