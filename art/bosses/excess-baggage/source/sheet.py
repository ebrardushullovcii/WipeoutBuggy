"""A quick look at the moves. python sheet.py Clip[:f1,f2,...] ... [side|back|front] [px]     12 pictures per clip in work/s-<clip>.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from PIL import Image, ImageDraw
VIEW = {'front': (-.45, -1, .32), 'side': (1, -.18, .12), 'back': (.6, 1, .45), 'top': (0, -.6, 1), 'face': (0, -1, .1)}; a_ = sys.argv[1:]; view = next((a for a in a_ if a in VIEW), 'front'); px = next((int(a) for a in a_ if a.isdigit()), 300); FLAT = 'flat' in a_
bpy.ops.wm.open_mainfile(filepath=ROOT + '/excess-baggage.blend'); S = bpy.context.scene; A = D.objects['EB_Rig']; A.animation_data.use_nla = False
if not FLAT:
    for i in D.images:
        f = WORK + '/' + i.name + '.png'
        if os.path.exists(f): i.unpack(method='REMOVE') if i.packed_file else 0; i.filepath = f; i.reload()
S.render.engine = 'BLENDER_WORKBENCH'; h = S.display.shading; h.light = 'STUDIO'; h.color_type = 'SINGLE' if FLAT else 'TEXTURE'; h.show_cavity = True; h.show_shadows = True; S.display.render_aa = 'FXAA'; S.view_settings.view_transform = 'Standard'; S.render.resolution_x = S.render.resolution_y = px; S.render.resolution_percentage = 100; S.render.image_settings.file_format = 'PNG'
if S.world is None: S.world = D.worlds.new('w')
S.world.color = (.75, .8, .85); me = D.meshes.new('g'); q = 40; me.from_pydata([(-q, -q, 0), (q, -q, 0), (q, q, 0), (-q, q, 0)], [], [(0, 1, 2, 3)]); g = D.objects.new('g', me); S.collection.objects.link(g); c = D.objects.new('c', D.cameras.new('c')); S.collection.objects.link(c); S.camera = c; c.data.type = 'ORTHO'
def step(n, f): return {'Burst_1': 0 if f < 24 else 1, 'Burst_2': 1 if f < 24 else 2, 'Wipeout': 2 if f < 30 else 3}.get(n, 1 if n.startswith('Mid_') else 2 if n.startswith('Small_') else 0)
for spec in a_:
    n = spec.split(':')[0]
    if n not in D.actions: continue
    act = D.actions[n]; last = int(act.frame_range[1]); fr = [int(x) for x in spec.split(':')[1].split(',')] if ':' in spec else [round(1 + (last - 1) * i / 11) for i in range(12)]; A.animation_data.action = act; A.animation_data.action_slot = act.slots[0]; ims = []; big_ = step(n, 1); size, mid_ = ((21, 6.5), (13, 4.2), (6.5, 1.6))[big_]
    if n in ('Entrance', 'Timber', 'Timber_Loop', 'Timber_Up'): size, mid_ = 28, 8
    if n == 'Wrestled' or 'Attack' in n: size *= 1.15
    for f in fr:
        s = step(n, f)
        for o in S.objects:
            if o.type == 'MESH' and o != g: o.hide_render = not (o.name.endswith('LOD0') and str(s) in o.name.split('_S')[1].split('_')[0])
        S.frame_set(f); c.data.ortho_scale = size; d = V(VIEW[view]).normalized(); c.location = V((0, -1, mid_)) + d * 60; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = '/tmp/sheet-%d.png' % os.getpid(); bpy.ops.render.render(write_still=True); im = Image.open(S.render.filepath).convert('RGB'); ImageDraw.Draw(im).text((6, 4), '%s %d' % (n, f), (0, 0, 0)); ims.append(im)
    k = min(6, len(ims)); out = Image.new('RGB', (px * k, px * -(-len(ims) // k)))
    for i, im in enumerate(ims): out.paste(im, (i % k * px, i // k * px))
    out.save(WORK + '/s-%s%s.png' % (n, '' if view == 'front' else '-' + view))
