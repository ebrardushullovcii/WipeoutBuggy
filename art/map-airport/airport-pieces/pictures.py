"""python pictures.py <out.jpg> <piece[:clip:second]> ... : a sheet of pieces for looking at them, from airport-pieces.blend."""
import sys
from math import ceil
from pathlib import Path

import bpy
from mathutils import Vector as V

HERE = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
out, *names = args
blend = HERE / "airport-pieces.blend"
if ".blend" in names[0]:
    blend = Path(names.pop(0)).resolve()
bpy.ops.wm.open_mainfile(filepath=str(blend))
s = bpy.context.scene
for o in s.objects:
    o.hide_render = True
wide = min(len(names), 5)
floor = bpy.data.meshes.new("Floor"); floor.from_pydata([(-200, -200, 0), (200, -200, 0), (200, 200, 0), (-200, 200, 0)], [], [(0, 1, 2, 3)])
m = bpy.data.materials.new("Floor"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.42, 0.55, 0.5, 1); floor.materials.append(m)
s.collection.objects.link(bpy.data.objects.new("Floor", floor))
deps = bpy.context.evaluated_depsgraph_get()
boxes = []
for name in names:
    piece, clip, sec = (name.split(":") + ["", "0"])[:3]
    src = bpy.data.objects[piece + "_LOD0"]
    rig = src.parent
    if rig:
        rig.animation_data.action = None
        for t in rig.animation_data.nla_tracks:
            t.mute = t.name != clip
        s.frame_set(1 + round(30 * float(sec)))
    deps.update()
    me = bpy.data.meshes.new_from_object(src.evaluated_get(deps))
    o = bpy.data.objects.new(name, me)
    s.collection.objects.link(o)
    pts = [v.co for v in me.vertices]
    boxes.append((o, V([min(p[i] for p in pts) for i in range(3)]), V([max(p[i] for p in pts) for i in range(3)])))
step = max(max(b.x - a.x, b.y - a.y) for _, a, b in boxes) * 1.15
high = max(b.z - max(a.z, -0.3) for _, a, b in boxes)
rows = ceil(len(names) / wide)
for i, (o, a, b) in enumerate(boxes):
    r = i // wide
    n = min(wide, len(names) - r * wide)
    o.location = ((i % wide - (n - 1) / 2) * step, r * step * 1.3, -a.z if "Suitcase" in o.name or "Hat_" in o.name else 0)
    o.rotation_euler.z = 0.45
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); sun.data.energy = 3.2; sun.data.angle = 0.15; sun.rotation_euler = (0.8, 0.25, 0.6); s.collection.objects.link(sun)
s.world = bpy.data.worlds.new("Sky"); s.world.use_nodes = True; s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.85, 1, 1); s.world.node_tree.nodes["Background"].inputs[1].default_value = 0.75
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); s.collection.objects.link(cam); s.camera = cam
cam.data.lens = 50
mid = V((0, (rows - 1) * step * 0.65, high * 0.42)); w = wide * step; d = max(w * 1.5, rows * step * 2.6 + high)
cam.location = mid + V((0, -d * 0.86, d * 0.45)); cam.rotation_euler = (mid - cam.location).to_track_quat("-Z", "Y").to_euler()
import os
if os.environ.get("NICE"):
    s.render.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = 24
else:  # seconds instead of a minute, without a graphics card
    s.render.engine = "BLENDER_WORKBENCH"; look = s.display.shading; look.light = "STUDIO"; look.color_type = "TEXTURE"; look.show_shadows = True; look.show_cavity = True; s.display.render_aa = "5"
s.view_settings.view_transform = "Standard"
s.render.resolution_x, s.render.resolution_y = 1500, 420 * rows + 180
s.render.image_settings.file_format = "JPEG"; s.render.image_settings.quality = 88
s.render.filepath = str(Path(out).resolve()); bpy.ops.render.render(write_still=True)
