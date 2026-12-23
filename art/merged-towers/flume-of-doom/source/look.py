"""Small check pictures: python look.py out.png "azimuth,height,distance,x,y,z" [width] [samples] [clip] [seconds]   Workbench-quick with FAST=1"""
import os
import sys

import clips
import path
import towers
from build import *
from math import *

def scene(M, clip=None, t=0.):
    s = bpy.context.scene; P = M['P']
    for n, o in P.items(): o.hide_render = solid(n) or n in HIDDEN
    if clip:
        for n, m in clips.pose(clip, t).items(): P[n].matrix_basis = m
        if clip == 'Ride':
            for n in HIDDEN: P[n].hide_render = min(P[n].matrix_basis.to_scale().x, P[n].parent.matrix_basis.to_scale().x) < .01
    if clip == 'Ride': crew(M, t)
    return P


def crew(M, t):
    """six different surfers on the slide and in the air, only for pictures"""
    s = bpy.context.scene; ART = towers.ART; cut = {}
    with bpy.data.libraries.load(ART + '/surfers/crowd/surfer-crowd.blend') as (a, b): b.objects = [n for n in a.objects if n.endswith('_LOD0')] + ['surfer-crowd']
    with bpy.data.libraries.load(HERE + '/../surfer-flume.blend') as (a, b2): b2.actions = list(a.actions)
    rig = next(o for o in b.objects if o.type == 'ARMATURE'); looks = [o for o in b.objects if o.type == 'MESH']; s.collection.objects.link(rig); rig.hide_render = True
    for o in looks: s.collection.objects.link(o); o.hide_render = True
    acts = {a.name: a for a in b2.actions}

    def body(look, action, frame):
        if (look, action, frame) not in cut:
            rig.animation_data_clear(); rig.animation_data_create(); rig.animation_data.action = acts[action]; rig.animation_data.action_slot = acts[action].slots[0]; s.frame_set(frame); e = looks[look].evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(e)
            board = next((g.index for g in looks[look].vertex_groups if g.name == 'board'), None)
            for v in looks[look].data.vertices:
                if any(q.group == board and q.weight > .5 for q in v.groups): me.vertices[v.index].co = (0, 0, 0)
            cut[look, action, frame] = me
        return cut[look, action, frame]
    P = M['P']
    for i in range(clips.RIDERS):
        m = clips.rider(i, t); f = 1 + int(t * 30 + i * 5) % 24
        if m.to_scale().x > .5: o = bpy.data.objects.new('Rider', body(i % 6, 'Surfer_FlumeRide', f)); s.collection.objects.link(o); o.matrix_world = m
        u = t - clips.OUT[i]
        if u > 0:                                             # a hundred metres in about three seconds
            p, _, _, w = path.RIDE.at(path.RIDE.length); d = V((sin(i * 2.4) * .22, -1, .40)).normalized() * 36; q = p + d * u - V((0, 0, 6)) * u * u; o = bpy.data.objects.new('Flyer', body(i % 6, 'Surfer_FlumeOut', f)); s.collection.objects.link(o); o.matrix_world = Matrix.Translation(q) @ Matrix.Rotation(i * 1.3, 4, 'Z')



def stage(spp, sand=True):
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
