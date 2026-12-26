# icon_noodles.py: the wave preview's picture of the pool noodle surfer (step 1 of toughness).
# Open ../../surfers/crowd/surfer-crowd.blend and run it with: luna Idle 10 768 96 ../work/icon_noodles-surfer.png
# It puts tough1 from tough-coast.blend on that surfer. Then: python3 finish_icon.py noodles-surfer, and scale icons/noodles-surfer.png
# to 256 px as ../../screens/img/icons/enemy-noodles.png.
import bpy, sys, math
from mathutils import Vector
who, action, frame, size, samples, out = sys.argv[-6:]
frame = int(frame); size = int(size); samples = int(samples)
import os
A = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tough-coast.blend')
with bpy.data.libraries.load(A, link=False) as (src, dst): dst.objects = ['tough1_LOD0']
arm = bpy.data.objects['surfer-crowd']; gear = dst.objects[0]
bpy.context.scene.collection.objects.link(gear); gear.parent = arm
for m in gear.modifiers:
    if m.type == 'ARMATURE': m.object = arm
if not any(m.type == 'ARMATURE' for m in gear.modifiers): gear.modifiers.new('a', 'ARMATURE').object = arm
gear.hide_render = False
for o in bpy.data.objects:
    if o.type == 'MESH' and o is not gear: o.hide_render = o.name != 'surfer-%s_LOD0' % who
arm.animation_data_create(); arm.animation_data.action = bpy.data.actions[action]
sc = bpy.context.scene; sc.frame_set(frame)
dg = bpy.context.evaluated_depsgraph_get(); lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
for o in (gear, bpy.data.objects['surfer-%s_LOD0' % who]):
    e = o.evaluated_get(dg); me = e.to_mesh()
    for v in me.vertices:
        p = e.matrix_world @ v.co
        for i in range(3): lo[i] = min(lo[i], p[i]); hi[i] = max(hi[i], p[i])
    e.to_mesh_clear()
print('BOUNDS', tuple(round(v, 2) for v in lo), tuple(round(v, 2) for v in hi))
c = (lo + hi) / 2; r = (hi - lo).length / 2
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 85
d = Vector((0.55, -1.0, 0.22)).normalized()
cam.location = c + d * r * 4.6
cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
def light(name, at, energy, sz, col=(1, 1, 1)):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = sz; l.color = col
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = c + Vector(at) * r
    o.rotation_euler = (c - o.location).to_track_quat('-Z', 'Y').to_euler()
light('key', (2.5, -3, 3), 380 * r * r, 3 * r, (1, .97, .9))
light('fill', (-3, -2, 1), 110 * r * r, 4 * r, (.85, .93, 1))
light('rim', (-1.5, 3, 2.5), 330 * r * r, 2 * r, (1, .95, .85))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.75, .85, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .38
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True
sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = size; sc.render.resolution_percentage = 100
sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.render.filepath = out; bpy.ops.render.render(write_still=True); print('RENDERED', out)
