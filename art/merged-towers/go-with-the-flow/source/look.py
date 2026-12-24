"""Small check pictures: python look.py out.png "azimuth,height,distance,x,y,z;..." [width] [samples] [clip] [seconds]"""
from build import *
from math import *


def scene(M, clip=None, t=0.):
    P = M['P']
    for n, o in P.items(): o.hide_render = solid(n) or n in ROAD
    if clip:
        for n, m in clips.pose(clip, t).items(): P[n].matrix_basis = m
    return P


def stage(spp):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 4
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.55, .76, 1, 1); b.inputs[1].default_value = .8
    l = bpy.data.lights.new('L', 'SUN'); l.energy = 4; l.angle = .05; l.color = (1, .92, .8); o = bpy.data.objects.new('L', l); s.collection.objects.link(o); o.rotation_euler = (.80, 0, -.60)
    me = bpy.data.meshes.new('floor'); me.from_pydata([(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)], [], [(0, 1, 2, 3)]); f = bpy.data.objects.new('floor', me); s.collection.objects.link(f)
    m = bpy.data.materials.new('sand'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.62, .46, .28, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .95; me.materials.append(m)
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'


def shoot(path, view, size, lens=50):
    s = bpy.context.scene; az, el, d, x, y, z = view; t = V((x, y, z)); a, e = radians(az), radians(el); c = bpy.data.objects.get('cam') or bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    if c.name not in s.collection.objects: s.collection.objects.link(c)
    c.location = t + V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))) * d; c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_end = 3000; s.camera = c
    s.render.resolution_x, s.render.resolution_y = size; s.render.filepath = os.path.abspath(path); bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    A = sys.argv[1:]; M = model(); scene(M, A[4] if len(A) > 4 else None, float(A[5]) if len(A) > 5 else 0); W = int(A[2]) if len(A) > 2 else 900; stage(int(A[3]) if len(A) > 3 else 8)
    for k, v in enumerate(A[1].split(';')): shoot(A[0].replace('.png', '%d.png' % k), [float(q) for q in v.split(',')], (W, W)); print('OUT', k, flush=True)
