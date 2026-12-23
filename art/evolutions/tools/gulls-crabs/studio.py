"""Large pictures on a plain background: python studio.py <finders-keepers|wobbly-tower> [name ...] [pixels]  -> <evolution>/work/<name>.png

What stands where is in source/closeups.py of each evolution.
"""
import os
import sys
from math import *

import bpy
from mathutils import Euler, Matrix, Vector as V

TOOLS = os.path.dirname(os.path.abspath(__file__)); EVOLUTIONS = os.path.normpath(os.path.join(TOOLS, '..', '..')); ART = os.path.dirname(EVOLUTIONS)
HOME = os.path.join(EVOLUTIONS, sys.argv[1]); WANT = [a for a in sys.argv[2:] if not a.isdigit()]; PX = next((int(a) for a in sys.argv[2:] if a.isdigit()), 1600)
D = bpy.data; X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
CROWD = 'surfers/crowd/surfer-crowd.blend'; CLIPS = ('evolutions/finders-keepers/surfer-robbed.blend', 'more-weapons/surfer-actions.blend')


def T(p=(0, 0, 0), r=(0, 0, 0), s=1): return Matrix.Translation(V(p)) @ Euler([radians(a) for a in r]).to_matrix().to_4x4() @ Matrix.Scale(s, 4)


def library(file):
    if file not in LIBS:
        with D.libraries.load(os.path.join(ART, file)) as (a, b): b.objects = list(a.objects)
        c = D.collections.new('source'); bpy.context.scene.collection.children.link(c); LIBS[file] = {o.name.split('.')[0]: o for o in b.objects}
        for o in b.objects: c.objects.link(o); o.hide_viewport = False; o.hide_set(False); o.location = (0, 0, 0) if o.parent is None else o.location
    return LIBS[file]


def freeze(o, M):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = D.meshes.new_from_object(e); m.transform(M @ e.matrix_world); DONE.append(m)


def piece(file, meshes, clip, frame, M=T()):
    """Meshes of a finished file in one frame of a clip"""
    L = library(file)
    for o in L.values():
        if o.animation_data:
            for t in o.animation_data.nla_tracks: t.mute = t.name != clip
    bpy.context.scene.frame_set(frame)
    for n in meshes: freeze(L[n], M)


def surfer(look, clip, frame, M=T(), steam=0, crowd=CROWD):
    """One of the six looks without his board, with steam if he is furious"""
    o = library(crowd)['surfer-%s_LOD0' % look]; a = o.find_armature()
    if clip not in ACTS:
        for f in CLIPS:
            with D.libraries.load(os.path.join(ART, f)) as (x, y): y.actions = [n for n in x.actions if n == clip]
            for q in y.actions: ACTS.setdefault(clip, q)
    a.animation_data_create(); a.animation_data.use_nla = False; a.animation_data.action = ACTS[clip]; a.animation_data.action_slot = ACTS[clip].slots[0]
    for b in a.pose.bones: b.matrix_basis = Matrix()
    bpy.context.scene.frame_set(frame); a.pose.bones['board'].scale = (.0001,) * 3; bpy.context.view_layer.update(); freeze(o, M)
    if steam:
        p = a.pose.bones['head']; r = p.bone.matrix_local; H = p.matrix @ r.inverted() @ Matrix.Translation(r.translation)
        piece('evolutions/finders-keepers/finders-keepers.blend', ('Fury_Mesh',), 'Fury_Steam', steam, M @ H)


def picture(name, az, el, floor, target=None, view=None, aspect=1.):
    s = bpy.context.scene; pts = [v.co.copy() for m in DONE for v in m.vertices]
    for o in list(D.objects): D.objects.remove(o)
    for m in DONE: s.collection.objects.link(D.objects.new('v', m))
    a, e = radians(az), radians(el); v = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); q = (-v).to_track_quat('-Z', 'Y').to_matrix(); right, up = q @ X, q @ Y
    if target is None:
        w = [p.dot(right) for p in pts]; h = [p.dot(up) for p in pts]; mid = sum(pts, V((0, 0, 0))) / len(pts)
        target = mid + right * ((min(w) + max(w)) / 2 - mid.dot(right)) + up * ((min(h) + max(h)) / 2 - mid.dot(up)); view = max(max(w) - min(w), (max(h) - min(h)) * aspect) * 1.09 / min(1, aspect)      # the longer side of the picture
    target = V(target); low = min(p.z for p in pts); R = view * 4
    prof = [(-R * 2, 0)] + [(R + view * 2 * sin(t), view * 2 * (1 - cos(t))) for t in [pi / 2 * k / 24 for k in range(25)]] + [(R + view * 2, view * 30)]      # floor and wall in one sweep, so there is no horizon
    g = D.meshes.new('floor'); g.from_pydata([(x, y, z) for y, z in prof for x in (-view * 40, view * 40)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)])
    g.polygons.foreach_set('use_smooth', [True] * len(g.polygons)); f = D.objects.new('floor', g); s.collection.objects.link(f); f.rotation_euler.z = a; f.location = (target.x, target.y, floor if floor is not None else low - view * .35)
    m = D.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.40, .50, .60, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m)
    big = view * 1.3
    for daz, h, energy, colour, width in ((-42, 40, 38, (1, .95, .87), 1.), (58, 16, 13, (.80, .90, 1), 1.4), (172, 46, 34, (1, 1, 1), .9)):
        b, c = radians(az + daz), radians(h); d = V((sin(b) * cos(c), -cos(b) * cos(c), sin(c))); l = D.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = big * width; l.energy = energy * big * big; l.color = colour
        o = D.objects.new('L', l); s.collection.objects.link(o); o.location = target + d * big * 2.2; o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    s.world = D.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .55
    c = D.objects.new('c', D.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.lens = 85; c.data.clip_end = 5000; c.location = target + v * view * 85 / 36 * 1.03; c.rotation_euler = q.to_euler()
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = int(os.getenv('SPP', '48')); s.cycles.use_adaptive_sampling = True; s.cycles.use_denoising = True; s.cycles.max_bounces = 5
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .32
    s.render.resolution_x, s.render.resolution_y = (PX, int(PX / aspect)) if aspect >= 1 else (int(PX * aspect), PX); s.render.resolution_percentage = 100
    os.makedirs(HOME + '/work', exist_ok=True); s.render.filepath = HOME + '/work/%s.png' % name; bpy.ops.render.render(write_still=True); print('OUT studio', name, flush=True)


exec(open(HOME + '/source/closeups.py', encoding='utf8').read())
for name in WANT or SHOTS:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 24; LIBS, ACTS, DONE = {}, {}, []
    put, view = SHOTS[name]; put(); picture(name, **view)
