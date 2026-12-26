"""Pictures of company.blend: python look.py [model:clip:frame:yaw ...]. Without anything it writes ../renders/company.jpg."""
import os, sys
from math import *
from pathlib import Path
import bpy
from mathutils import Vector as V
from PIL import Image
HERE = Path(__file__).resolve().parent; bpy.ops.wm.open_mainfile(filepath=str(HERE.parent / 'company.blend')); S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.samples = 16; S.cycles.use_denoising = True; S.cycles.max_bounces = 3; S.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background'].inputs; bg[0].default_value = (.5, .72, 1, 1); bg[1].default_value = .75
s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.data.energy = 3.2; c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); [S.collection.objects.link(o) for o in (s, c)]; S.camera = c; c.data.lens = 60; S.render.resolution_x = S.render.resolution_y = 480; S.render.image_settings.file_format = 'JPEG'
shots = sys.argv[1:] or 'Quartet:Waltz:1:20 Quartet:Waltz:16:-35 Buffet::1:20 Queue_Sign::1:15 Guest_Robe:Wait:1:25 Guest_Ring:Wait:20:25 Guest_Hat:Wait:40:25 Guest_Camera:Mind:8:25 Sweeper:Sweep:4:35 Ice_Umbrella::1:30 Counter_Flap:Fall:10:25 Counter_Flap:Fall:37:25'.split(); P = []
roots = [o for o in S.objects if not o.parent and o.type == 'EMPTY']
for i, q in enumerate(shots):
    name, clip, f, yaw = q.split(':'); r = bpy.data.objects[name]; mine = set(r.children_recursive); pts = []
    for o in S.objects:
        if o.type == 'MESH': o.hide_render = o not in mine
        if o.animation_data:
            for t in o.animation_data.nla_tracks: t.mute = t.name != clip
    S.frame_set(int(f)); pts = [o.matrix_world @ V(v) for o in mine if o.type == 'MESH' for v in o.bound_box]; lo, hi = [V([m(p[j] for p in pts) for j in range(3)]) for m in (min, max)]; T = (lo + hi) / 2; y = radians(float(yaw))
    c.location = T + V((sin(y), -cos(y), .28)) * (hi - lo).length * 1.55; c.data.clip_end = 1000; c.rotation_euler = (T - c.location).to_track_quat('-Z', 'Y').to_euler(); s.rotation_euler = (.75, 0, y + .6); S.render.filepath = f'/tmp/company-{i}.jpg'; bpy.ops.render.render(write_still=True); P.append(S.render.filepath)
n = min(4, len(P)); M = Image.new('RGB', (480 * n, 480 * ceil(len(P) / n))); [M.paste(Image.open(p), (i % n * 480, i // n * 480)) for i, p in enumerate(P)]; M.save('/tmp/company.jpg' if sys.argv[1:] else str(HERE.parent / 'renders' / 'company.jpg'), quality=86)
