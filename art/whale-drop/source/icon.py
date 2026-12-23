"""Raw icon renders, 640 px, transparent, lit like the other weapon icons. blender -b -P icon.py -- [frame...]   Then: python finish_icon.py work/icon_020.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from anim import use
bpy.ops.wm.open_mainfile(filepath=ROOT + '/whale.blend'); s = bpy.context.scene; arm = next(o for o in D.objects if o.type == 'ARMATURE'); me = [o for o in D.objects if o.type == 'MESH']
gpu(s, 48); s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.render.film_transparent = True; s.render.resolution_x = s.render.resolution_y = 640; s.render.image_settings.color_mode = 'RGBA'
s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = -.12; s.world = D.worlds.new('w'); s.world.use_nodes = True; q = s.world.node_tree.nodes['Background']; q.inputs[0].default_value = (.72, .85, 1, 1); q.inputs[1].default_value = .75
for r, e, c, a in (((46, 0, -34), 4, (1, .94, .84), .25), ((58, 0, 55), 1.3, (.75, .88, 1), .6), ((-62, 0, 20), 3.2, (.8, .95, 1), .3)): l = D.lights.new('L', 'SUN'); l.energy = e; l.color = c; l.angle = a; o = D.objects.new('L', l); s.collection.objects.link(o); o.rotation_euler = [radians(x) for x in r]
from bpy_extras.object_utils import world_to_camera_view as see
c = D.cameras.new('icon'); cam = D.objects.new('icon', c); s.collection.objects.link(cam); s.camera = cam; c.lens = 48; c.clip_end = 900
def turn(n, a, ax):       # extra turn about the bone's own joint, axis in whale space
    b = arm.pose.bones[n]; m = b.matrix.copy(); h = m.to_translation(); b.matrix = Matrix.Translation(h) @ Matrix.Rotation(radians(a), 4, ax) @ Matrix.Translation(-h) @ m; bpy.context.view_layer.update()
for f in [int(a) for a in ARGS] or [21]:
    use(arm, 'Whale_Drop', f)
    for t in arm.animation_data.nla_tracks: t.mute = True      # the pose stays, so it can be adjusted
    for sd, k in (('_L', -1), ('_R', 1)): turn('flip1' + sd, 14 * k, 'Y'); turn('flip2' + sd, 16 * k, 'Y'); turn('lid' + sd, -34, 'X')
    turn('tail1', 20, 'X'); turn('tail2', 14, 'X'); dg = bpy.context.evaluated_depsgraph_get(); P = []; mid = arm.pose.bones['whale'].head.copy()
    for o in me: e = o.evaluated_get(dg); P += [q for q in (e.matrix_world @ e.data.vertices[i].co for i in range(0, len(e.data.vertices), 3)) if (q - mid).length < 12]
    az, el = radians(34), radians(9); v = V((sin(az) * cos(el), -cos(az) * cos(el), sin(el))); cam.rotation_euler = ((-v).to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(radians(8), 3, 'Z')).to_euler(); cam.location = mid + v * 24; R = cam.rotation_euler.to_matrix()
    for _ in range(12):
        bpy.context.view_layer.update(); L = [see(s, cam, q) for q in P]; x0, x1, y0, y1 = min(a.x for a in L), max(a.x for a in L), min(a.y for a in L), max(a.y for a in L); w = max(x1 - x0, y1 - y0); far = (cam.location - mid).length
        cam.location += R @ V(((x0 + x1 - 1) / 2 * far * 1.05, (y0 + y1 - 1) / 2 * far * 1.05, (w / .92 - 1) * far * .6))
    s.render.filepath = WORK + '/icon_%03d.png' % f; bpy.ops.render.render(write_still=True)
