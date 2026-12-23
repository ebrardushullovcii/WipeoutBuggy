"""Small check pictures: python look.py out.png "azimuth,height,metres wide,x,y,z;..." [px] [samples] [clip] [seconds,seconds...]"""
import os
import sys

from kit import *
import clips
import tower as T


def stage(spp):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.render.use_persistent_data = True; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.55, .76, 1, 1); b.inputs[1].default_value = .8
    l = bpy.data.lights.new('L', 'SUN'); l.energy = 4; l.angle = .05; l.color = (1, .92, .8); o = bpy.data.objects.new('L', l); s.collection.objects.link(o); o.rotation_euler = (.80, 0, -.60); me = bpy.data.meshes.new('floor'); me.from_pydata([(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)], [], [(0, 1, 2, 3)]); s.collection.objects.link(bpy.data.objects.new('floor', me))
    m = bpy.data.materials.new('sand'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.62, .46, .28, 1); me.materials.append(m); s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'


def shoot(path_, view, px):
    s = bpy.context.scene; az, el, wide, x, y, z = view; t = V((x, y, z)); a, e = radians(az), radians(el); c = bpy.data.objects.get('cam') or bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    if c.name not in s.collection.objects: s.collection.objects.link(c)
    c.location = t + V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))) * wide * 50 / 36; c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = 50; c.data.clip_end = 3000; s.camera = c; s.render.resolution_x = s.render.resolution_y = px; s.render.filepath = os.path.abspath(path_); bpy.ops.render.render(write_still=True)


def show(clip, t):
    for n, m in clips.pose(clip, t).items():
        if n in P: P[n].matrix_basis = m
    for n, o in P.items(): o.hide_render = T.solid(n) or (n in clips.FLASHES and (clip != 'Attack' or o.matrix_basis.to_scale().x < .01))


if __name__ == '__main__':
    from PIL import Image
    a = sys.argv[1:]; T.model(); px = int(a[2]) if len(a) > 2 else 700; stage(int(a[3]) if len(a) > 3 else 8); clip = a[4] if len(a) > 4 else 'Idle'; got = []
    for t in [float(q) for q in (a[5] if len(a) > 5 else '0').split(',')]:
        show(clip, t)
        for v in a[1].split(';'): shoot(a[0] + '.tmp.png', [float(q) for q in v.split(',')], px); got.append(Image.open(a[0] + '.tmp.png').convert('RGB'))
    n = min(3, len(got)) if len(got) != 4 else 2; s = Image.new('RGB', (px * n, px * -(-len(got) // n))); [s.paste(g, (i % n * px, i // n * px)) for i, g in enumerate(got)]; s.save(a[0]); print('OUT', s.size)
