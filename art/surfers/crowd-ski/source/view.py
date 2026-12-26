"""Pictures of clothes on the snow, for any file with the crowd's skeletons: python view.py <file.blend> <picture.jpg> <clip> <frame> [lod] [turn in degrees] [mesh starts, with commas] [m apart] [close]"""
import sys
from math import *
import bpy
from mathutils import Vector as V
file, out, clip, frame, lod, turn, starts, wide, close = (sys.argv[1:] + [''] * 9)[:9]
bpy.ops.wm.open_mainfile(filepath=file, load_ui=False); s = bpy.context.scene; lod = lod or '0'; wide = float(wide or 1.75)
rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']; meshes = sorted((o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_LOD' + lod) and (not starts or o.name.startswith(tuple(starts.split(','))))), key=lambda o: o.name)
for r in rigs:
    r.animation_data_create()
    for t in r.animation_data.nla_tracks: t.mute = True
    a = bpy.data.actions[clip]; r.animation_data.action = a
    if a.slots: r.animation_data.action_slot = a.slots[0]
s.frame_set(int(frame)); new = bpy.data.scenes.new('view'); dg = bpy.context.evaluated_depsgraph_get()
for i, o in enumerate(meshes):
    o.hide_viewport = o.hide_render = False; o.hide_set(False); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); m = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); c = bpy.data.objects.new('v', m); new.collection.objects.link(c); c.location = ((i - (len(meshes) - 1) / 2) * wide, 0, 0); c.rotation_euler.z = radians(float(turn or 0)); c.matrix_world = c.matrix_basis @ o.matrix_world
s = new; bpy.context.window.scene = s; s.render.engine = 'CYCLES'; s.cycles.samples = 8; s.cycles.max_bounces = 3; s.cycles.use_denoising = True; s.render.image_settings.file_format = 'JPEG'; s.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .72, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6; s.world = w
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 2.4; sun.rotation_euler = (.75, .2, .6); s.collection.objects.link(sun)
g = bpy.data.meshes.new('floor'); g.from_pydata([(-300, -300, 0), (300, -300, 0), (300, 300, 0), (-300, 300, 0)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new('floor'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.6, .72, .9, 1); g.materials.append(m); s.collection.objects.link(bpy.data.objects.new('floor', g))
high = max((o.dimensions.z for o in meshes)); cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; W = len(meshes) * wide; cam.data.lens = 70
s.render.resolution_x = 1500; s.render.resolution_y = int(min(1200, max(500, 1500 * high * 1.25 / W))); D = W * 70 / 36 * 1.02; to = V((0, 0, high * .5)); cam.location = (0, -D, high * .5 + D * .16); cam.rotation_euler = (to - V(cam.location)).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = out; bpy.ops.render.render(write_still=True)
